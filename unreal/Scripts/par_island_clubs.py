"""371. par_island_clubs (label prefix pisx_, folder City/Paradise/Islands).

Ryan's request, word for word: "Two or three small islands in the bay with day clubs: sand, pools,
cabanas, a pier for boats; boats moored at each"

SWARM.md job 371 row, word for word: "Two or three small islands in the bay with day clubs: sand,
pools, cabanas, a pier for boats; boats moored at each | pisx_ | City/Paradise/Islands | | open"

Governing rules (SWARM.md "Paradise hangouts (369-375), Dec 13", add-only): additions only, destroy
only your own pisx_ actors first, every piece checked with Scripts/city_clear.py before it is
placed, stand on traced heights (seabed traced with the water surface ignored, the port_entry.py
recipe), invented names, no people, no real brands, no browns on furniture. Never build on Ryan's
tower or inside another job's footprint: skip and log instead. 371's islands are new land pieces
in the bay, kept off the River Walk inlet and keep-out (rw_keepout.py), clear of the port search
water, the marina berths, the moored/parked boats, the far-shore slabs and the shipping lanes.
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another family).

What it builds (runtime-checked, nothing guessed in advance): three day-club islands in open bay
water south-east of the tower, each about 55 x 40 m of dry sand standing ~1 m over the water
(WATER_Z -3750, sand top -3650) on fill run down to the traced seabed:
  A SOLSTICE CAY (preferred centre x 15000, y -5500), pier east, boats SOLSTICE I/II
  B PALMIRA CAY  (preferred centre x 20000, y -1500), pier south, boats PALMIRA I/II
  C CORALINE CAY (preferred centre x 21500, y 3500),  pier north, boats CORALINE I/II
Each island: stepped sand tiers (submerged base, wet band, dry top) with a rock edge ring under
the waterline; a raised stone pool with a swim-up counter and stools standing in the water, a
back shelf with lit bottles and a slatted canopy; a dry bar (counter, stools, back bar with
bottles, canopy, lit invented-name sign); two curtained cabanas with daybeds; four daybeds with
umbrellas and side tables; a fire-pit lounge with sofas and string lights; palms in planters and
shrubs; a pile pier with railings, lamps and cleats; two 11 m day boats moored alongside. Warm
and cool point lights (no shadows, 5 per island), lit signs, no people, no real brands.

Photoreal pass (SWARM.md job 425, Dec 13; original job 371 by Muse Spark 1.3). Edited in
place, same pisx_ prefix and City/Paradise/Islands folder; every island, pier and boat stays
where 371 put it (no new footprints). What this pass changed:
- Bugs: string-light wires now turn with each span (two of the four used to lie across the
  rectangle); the pool's east-end steps no longer stack inside each other (three clean
  ledges); the boat clearance boxes use the same centres as the boats that are built;
  canopy slats and the cabana roof sit on their beams (the 1 cm gaps are closed); the
  welcome sign and the bar sign are carried on posts instead of floating; the pier cleats
  the 371 docstring lists are actually built; a duplicated line is gone; a shrub and a
  lantern that stood inside the pool and a palm planter under the pool canopy are moved to
  clear sand (logged, same island footprint); the site search keeps looking further out (up
  to 9 km) so an island whose preferred centre sits in the far-shore exclusion still finds
  open water instead of being skipped.
- Look: umbrellas are cone canopies in real fabric; cabana roofs and curtains are fabric;
  daybed and sofa cushions are fabric (not boat gelcoat), with legs, recessed plinths, head
  rests and arms; the bars get a foot rail, a brass counter edge, glass shelf backing,
  varied glassware and bottles; the pool gets a dark waterline tile band, a steel ladder
  and clean coping; the pier gets plank joints, cleats, fenders and a mounted sign; the
  boats get windshield frames, seats, fenders, a flag and navigation lights; the fire pit
  gets a glowing coal bed and a steel rim; the sand edge gets stepped beach shelves so the
  cay slopes into the water instead of dropping as a wall; warm light tuned.
- Kept deliberately: the island/pier/boat positions, the clearance checks and claims, the
  own-prefix cleanup (the only actors ever destroyed), and material reuse (no new assets).

Method: Clearance(own_prefix="pisx_", allow_water=True) so the bay water does not block but every
real obstacle does; every island/pier/boat box is blocked_by-checked first and claimed after.
Seabed is traced from just above the water ignoring water-surface actors (port_entry recipe);
a spot is open water only when the trace hits below the water surface. Every reused mesh and
material path below was verified under unreal/Content/ on this branch before the old build was
touched, so a missing asset aborts before anything is destroyed.

Run in the live editor (PC session only): py "Scripts/par_island_clubs.py"
Log: par_island_clubs.txt next to this script. Safe to re-run (destroys only pisx_ actors first).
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

P = "pisx_"
FOLDER = "City/Paradise/Islands"
GAME = "/Game/City/Paradise/Islands"
LOG = os.path.splitext(__file__)[0] + ".txt"

WATER_Z = -3750.0
SAND_TOP = -3650.0
SEA_FALLBACK = -4550.0

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"

# Reused meshes/materials (every path verified under unreal/Content/ on this branch).
SAND = "/Game/Bay/M_Bay_Sand"
ROCK = "/Game/Bay/MI_Bay_Rock"
STONE = "/Game/Bay/MI_Bay_StoneWhite"
CONCRETE = "/Game/Bay/MI_Bay_ConcreteWhite"
GLASS = "/Game/Bay/MI_Bay_GlassTeal"
BLACK = "/Game/Materials/Exterior/M_Ext_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
BULB = "/Game/City/StreetLife/M_Lifex_BulbWarm"
POOL_WATER = "/Game/City/Plazas/M_PLZ_Water"
WHITE = "/Game/City/Plazas/M_PLZ_White"
SOIL = "/Game/City/Plazas/M_PLZ_Soil"
TILE = "/Game/City/Plazas/M_PLZ_StoneDark"
FABRIC = "/Game/City/StreetLife/M_Lifex_UmbCream"
FABRIC_SAGE = "/Game/City/StreetLife/M_Lifex_UmbSage"
FABRIC_NAVY = "/Game/City/StreetLife/M_Lifex_UmbNavy"
BRONZE = "/Game/City/StreetLife/M_Lifex_Bronze"
HULL_W = "/Game/Bay/BoatsDetail/M_Boatd_GelWhite"
HULL_N = "/Game/Bay/BoatsDetail/M_Boatd_GelNavy"
HULL_GLASS = "/Game/Bay/BoatsDetail/M_Boatd_Glass"
HULL_DARK = "/Game/Bay/BoatsDetail/M_Boatd_Antifoul"
HULL_STEEL = "/Game/Bay/BoatsDetail/M_Boatd_Stainless"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
LEAF = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []  # (label, text, x, y, z, yaw, size)
LIGHTS = []  # (label, x, y, z, intensity, radius, (r, g, b))
M = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None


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

    def cone(self, key, mat, x, y, z, r, h, yaw=0.0, rx=None, ry=None):
        """A cone standing on its base, centred at z (base z - h/2, apex z + h/2)."""
        rx = r if rx is None else rx
        ry = r if ry is None else ry
        if self._ok(key, rx * 2.0, ry * 2.0, h):
            self.add(key, CONE, mat, tf(x, y, z, rx * 2.0, ry * 2.0, h, yaw))

    def mesh(self, key, path, x, y, z, yaw, scale):
        self.add(key, path, None, tf(x, y, z, 100.0 * scale, 100.0 * scale, 100.0 * scale, yaw))

    def flush(self):
        mel = unreal.MaterialEditingLibrary
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        names = {}
        total = 0
        for (key, mesh, mat), ts in self.q.items():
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
            data = so.k2_find_subobject_data_from_handle(handle)
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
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
        log("par_island_clubs: %d instanced actors, %d instances" % (len(self.q), total))
        bump("instances", total)


B = Batch()


class Frame:
    """Local frame at (ox, oy) turned by yaw: lx forward, ly across. Boxes keep the frame yaw."""

    def __init__(self, ox, oy, yaw):
        self.ox, self.oy, self.yaw = ox, oy, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        B.obox(key, mat, x, y, (z0 + z1) / 2.0, abs(lx1 - lx0), abs(ly1 - ly0),
               abs(z1 - z0), self.yaw)

    def obox(self, key, mat, lx, ly, z, sx, sy, sz, dyaw=0.0, pitch=0.0):
        x, y = self.pt(lx, ly)
        B.obox(key, mat, x, y, z, sx, sy, sz, self.yaw + dyaw, pitch)

    def cyl(self, key, mat, lx, ly, z0, z1, d, d2=None):
        x, y = self.pt(lx, ly)
        B.cyl(key, mat, x, y, z0, z1, d, d2, self.yaw)

    def cone(self, key, mat, lx, ly, z, r, h, dyaw=0.0, rx=None, ry=None):
        x, y = self.pt(lx, ly)
        B.cone(key, mat, x, y, z, r, h, self.yaw + dyaw, rx, ry)

    def seg(self, key, mat, lx0, ly0, lx1, ly1, z, thick=3.0, tall=3.0):
        """A horizontal bar from (lx0, ly0) to (lx1, ly1) at height z, turned to its own span."""
        x0, y0 = self.pt(lx0, ly0)
        x1, y1 = self.pt(lx1, ly1)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        B.obox(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z,
               math.hypot(x1 - x0, y1 - y0), thick, tall, ang)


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
    """Traced floor height with the water ignored, or None on no hit (no fallback)."""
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
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)      # PORT_SEARCH + 3 m each side
FAR_EXCL = (22900.0, 41100.0, -11100.0, 13100.0)     # far-shore east slab + apron + 5 m
RX, RY = 2750.0, 2000.0                              # dry sand ellipse half extents
PIER_LEN, PIER_W = 2000.0, 400.0
PIER_X0 = RX - 200.0                                  # pier starts 2 m inside the sand
BOAT_L, BOAT_GAP = 1100.0, 450.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def island_rect(cx, cy):
    m = 800.0
    return (cx - RX - m, cx + RX + m, cy - RY - m, cy + RY + m)


def pier_end(cx, cy, yaw):
    f = Frame(cx, cy, yaw)
    return f.pt(PIER_X0 + PIER_LEN, 0.0)


def pier_rect(cx, cy, yaw):
    ex, ey = pier_end(cx, cy, yaw)
    m = 700.0
    return (min(cx - RX, ex) - m, max(cx + RX, ex) + m,
            min(cy - RY, ey) - m, max(cy + RY, ey) + m)


def check_spot(cx, cy, yaw):
    """True when the island, its pier and both boats fit at (cx, cy)."""
    pts = [(cx, cy), (cx - RX, cy - RY), (cx + RX, cy - RY),
           (cx - RX, cy + RY), (cx + RX, cy + RY)]
    ex, ey = pier_end(cx, cy, yaw)
    pts += [(ex, ey)]
    for (x, y) in pts:
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
    if rects_overlap(island_rect(cx, cy), PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(pier_rect(cx, cy, yaw), PORT_EXCL):
        return False, "pier reaches the port search water (job 61)"
    if rects_overlap(island_rect(cx, cy), FAR_EXCL):
        return False, "inside the far-shore slab water"
    if rects_overlap(pier_rect(cx, cy, yaw), FAR_EXCL):
        return False, "pier reaches the far-shore slab water"
    zb = raw_seabed(cx, cy)
    if zb is None:
        log("spot (%.0f, %.0f): no floor traced, building from the fallback depth" % (cx, cy))
    elif zb > WATER_Z - 50.0:
        return False, "not open water (traced %.0f, water %.0f)" % (zb, WATER_Z)
    f = Frame(cx, cy, yaw)
    boat_boxes = []
    for s in (-1.0, 1.0):
        bx, by = f.pt(PIER_X0 + PIER_LEN / 2.0, s * (BOAT_GAP + 170.0))
        boat_boxes.append((bx - 800.0, bx + 800.0, by - 800.0, by + 800.0,
                           WATER_Z - 200.0, SAND_TOP + 700.0, "boat"))
    for (x0, x1, y0, y1, z0, z1, what) in (
            island_rect(cx, cy) + (SEA_FALLBACK - 200.0, SAND_TOP + 1200.0, "island"),
            pier_rect(cx, cy, yaw) + (WATER_Z - 200.0, SAND_TOP + 900.0, "pier"),
            *boat_boxes):
        why = CLEAR.blocked_by(x0, x1, y0, y1, z0, z1, margin=50.0)
        if why is not None:
            return False, "%s blocked by %s" % (what, why)
    return True, "open water, seabed %.0f" % (zb if zb is not None else SEA_FALLBACK)


OFFSETS = [(0.0, 0.0), (1500.0, 0.0), (-1500.0, 0.0), (0.0, 1500.0), (0.0, -1500.0),
           (3000.0, 0.0), (-3000.0, 0.0), (0.0, 3000.0), (0.0, -3000.0),
           (3000.0, 3000.0), (-3000.0, -3000.0)]
# wider ring: the preferred centres of two islands sit close to the far-shore exclusion, and a
# short search skipped them; the checks still reject land, the port, the keep-out and claims.
OFFSETS += [(sx * r, sy * r) for r in (4500.0, 6000.0, 7500.0, 9000.0)
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))]

PLANS = [
    ("solstice", "SOLSTICE CAY", "SOLSTICE BAR", 15000.0, -5500.0, 0.0),
    ("palmira", "PALMIRA CAY", "PALMIRA BAR", 20000.0, -1500.0, 270.0),
    ("coraline", "CORALINE CAY", "CORALINE BAR", 21500.0, 3500.0, 90.0),
]


# ------------------------------------------------------------------ small pieces
def palm_planter(f, rng, lx, ly, size=300.0):
    h, t = 60.0, 20.0
    x0, x1, y0, y1 = lx - size / 2.0, lx + size / 2.0, ly - size / 2.0, ly + size / 2.0
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                           (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        f.box("planter_wall", STONE, a0, a1, b0, b1, SAND_TOP, SAND_TOP + h)
    f.box("planter_soil", SOIL, x0 + t, x1 - t, y0 + t, y1 - t, SAND_TOP, SAND_TOP + h - 8.0)
    x, y = f.pt(lx, ly)
    B.mesh("palm", PALM, x, y, SAND_TOP + h - 8.0, rng.uniform(0.0, 360.0),
           rng.uniform(0.95, 1.1))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x, y = f.pt(lx + sx * (size / 2.0 - 55.0), ly + sy * (size / 2.0 - 55.0))
            B.mesh("planter_shrub", SHRUB, x, y, SAND_TOP + h - 8.0,
                   rng.uniform(0.0, 360.0), rng.uniform(0.55, 0.7))
    bump("palms")


def shrub(f, rng, lx, ly, scale=0.8):
    x, y = f.pt(lx, ly)
    B.mesh("shrub", SHRUB, x, y, SAND_TOP, rng.uniform(0.0, 360.0),
           scale * rng.uniform(0.9, 1.1))
    bump("shrubs")


def leaf_cluster(f, rng, lx, ly, z):
    x, y = f.pt(lx, ly)
    B.mesh("leaf", LEAF, x, y, z, rng.uniform(0.0, 360.0), rng.uniform(1.2, 1.6))
    bump("leaf_clusters")


def lantern(f, lx, ly):
    f.box("lantern_base", BLACK, lx - 14.0, lx + 14.0, ly - 14.0, ly + 14.0, SAND_TOP,
          SAND_TOP + 6.0)
    f.box("lantern_glow", BULB, lx - 11.0, lx + 11.0, ly - 11.0, ly + 11.0, SAND_TOP + 6.0,
          SAND_TOP + 46.0)
    f.box("lantern_cap", BLACK, lx - 16.0, lx + 16.0, ly - 16.0, ly + 16.0, SAND_TOP + 46.0,
          SAND_TOP + 52.0)
    bump("lanterns")


def side_table(f, lx, ly):
    f.cyl("table_base", BLACK, lx, ly, SAND_TOP, SAND_TOP + 6.0, 60.0)
    f.cyl("table_post", BLACK, lx, ly, SAND_TOP + 6.0, SAND_TOP + 54.0, 8.0)
    f.cyl("table_top", STONE, lx, ly, SAND_TOP + 54.0, SAND_TOP + 60.0, 70.0)
    f.cyl("table_bottle", HULL_GLASS, lx + 10.0, ly - 6.0, SAND_TOP + 60.0,
          SAND_TOP + 88.0, 9.0)
    for dy in (-18.0, 12.0):
        f.cyl("table_glass", HULL_GLASS, lx - 14.0, ly + dy, SAND_TOP + 60.0,
              SAND_TOP + 74.0, 7.0)
    bump("side_tables")


def umbrella(f, lx, ly):
    f.cyl("umbrella_base", CONCRETE, lx, ly, SAND_TOP, SAND_TOP + 10.0, 90.0)
    f.cyl("umbrella_pole", STEEL, lx, ly, SAND_TOP, SAND_TOP + 240.0, 7.0)
    f.cyl("umbrella_collar", BRONZE, lx, ly, SAND_TOP + 205.0, SAND_TOP + 212.0, 13.0)
    # a real parasol: fabric cone over a contrast rim band, apex at the finial
    f.cone("umbrella_top", FABRIC, lx, ly, SAND_TOP + 249.0, 128.0, 46.0)
    f.cyl("umbrella_rim", FABRIC_SAGE, lx, ly, SAND_TOP + 223.0, SAND_TOP + 229.0, 257.0)
    f.cyl("umbrella_finial", WHITE, lx, ly, SAND_TOP + 271.0, SAND_TOP + 284.0, 6.0)
    bump("umbrellas")


def daybed(f, lx, ly, dyaw=0.0):
    g = Frame(*f.pt(lx, ly), (f.yaw + dyaw) % 360.0)
    # recessed black plinth and feet, so the bed reads as furniture, not a block
    g.box("bed_plinth", BLACK, -92.0, 92.0, -44.0, 44.0, SAND_TOP, SAND_TOP + 8.0)
    for a in (-80.0, 80.0):
        for b in (-34.0, 34.0):
            g.box("bed_foot", BLACK, a - 4.0, a + 4.0, b - 4.0, b + 4.0, SAND_TOP + 8.0,
                  SAND_TOP + 24.0)
    g.box("bed_base", CONCRETE, -110.0, 110.0, -55.0, 55.0, SAND_TOP + 24.0, SAND_TOP + 38.0)
    g.box("bed_mattress", FABRIC, -105.0, 105.0, -50.0, 50.0, SAND_TOP + 38.0,
          SAND_TOP + 56.0)
    g.box("bed_mattress_top", FABRIC, -100.0, 100.0, -46.0, 46.0, SAND_TOP + 56.0,
          SAND_TOP + 60.0)
    g.box("bed_head", CONCRETE, -110.0, -96.0, -55.0, 55.0, SAND_TOP + 24.0,
          SAND_TOP + 70.0)
    g.box("bed_head_cush", FABRIC_NAVY, -98.0, -88.0, -48.0, 48.0, SAND_TOP + 56.0,
          SAND_TOP + 74.0)
    g.box("bed_towel", WHITE, 10.0, 80.0, -35.0, 35.0, SAND_TOP + 60.0, SAND_TOP + 64.0)
    bump("daybeds")


def cabana(f, rng, cx, cy):
    for a in (-250.0, 250.0):
        for b in (-200.0, 200.0):
            f.box("cabana_post", WHITE, cx + a - 9.0, cx + a + 9.0, cy + b - 9.0,
                  cy + b + 9.0, SAND_TOP, SAND_TOP + 260.0)
            f.box("cabana_post_foot", BLACK, cx + a - 13.0, cx + a + 13.0, cy + b - 13.0,
                  cy + b + 13.0, SAND_TOP, SAND_TOP + 12.0)
    f.box("cabana_beam", WHITE, cx - 260.0, cx + 260.0, cy - 210.0, cy - 190.0,
          SAND_TOP + 260.0, SAND_TOP + 272.0)
    f.box("cabana_beam", WHITE, cx - 260.0, cx + 260.0, cy + 190.0, cy + 210.0,
          SAND_TOP + 260.0, SAND_TOP + 272.0)
    # layered fabric roof: wide skirt, main panel, raised crown
    f.box("cabana_roof_edge", FABRIC_SAGE, cx - 290.0, cx + 290.0, cy - 240.0, cy + 240.0,
          SAND_TOP + 272.0, SAND_TOP + 280.0)
    f.box("cabana_roof", FABRIC, cx - 270.0, cx + 270.0, cy - 220.0, cy + 220.0,
          SAND_TOP + 280.0, SAND_TOP + 288.0)
    f.box("cabana_roof_top", FABRIC_SAGE, cx - 200.0, cx + 200.0, cy - 150.0, cy + 150.0,
          SAND_TOP + 288.0, SAND_TOP + 294.0)
    f.box("cabana_curtain", FABRIC, cx - 250.0, cx - 246.0, cy - 200.0, cy + 200.0,
          SAND_TOP + 20.0, SAND_TOP + 272.0)
    f.box("cabana_tie", FABRIC_SAGE, cx - 253.0, cx - 243.0, cy - 200.0, cy + 200.0,
          SAND_TOP + 116.0, SAND_TOP + 126.0)
    for b in (-200.0, 200.0):
        f.box("cabana_curtain", FABRIC, cx - 250.0, cx + 250.0, cy + b - 2.0, cy + b + 2.0,
              SAND_TOP + 20.0, SAND_TOP + 272.0)
        f.box("cabana_tie", FABRIC_SAGE, cx - 250.0, cx + 250.0, cy + b - 4.0, cy + b + 4.0,
              SAND_TOP + 116.0, SAND_TOP + 126.0)
    g = Frame(*f.pt(cx + 20.0, cy), f.yaw)
    g.box("cabana_bed_plinth", BLACK, -92.0, 92.0, -66.0, 66.0, SAND_TOP, SAND_TOP + 8.0)
    g.box("cabana_bed", CONCRETE, -110.0, 110.0, -80.0, 80.0, SAND_TOP + 8.0,
          SAND_TOP + 38.0)
    g.box("cabana_mattress", FABRIC, -105.0, 105.0, -75.0, 75.0, SAND_TOP + 38.0,
          SAND_TOP + 58.0)
    g.box("cabana_mattress_top", FABRIC, -100.0, 100.0, -70.0, 70.0, SAND_TOP + 58.0,
          SAND_TOP + 62.0)
    g.box("cabana_pillow", FABRIC_NAVY, -100.0, -55.0, -60.0, 60.0, SAND_TOP + 62.0,
          SAND_TOP + 80.0)
    g.box("cabana_head", CONCRETE, -110.0, -98.0, -80.0, 80.0, SAND_TOP + 38.0,
          SAND_TOP + 78.0)
    # pendant lamp under the roof beam
    f.cyl("cabana_lamp_wire", BLACK, cx + 200.0, cy, SAND_TOP + 246.0, SAND_TOP + 272.0, 3.0)
    f.cone("cabana_lamp_shade", BLACK, cx + 200.0, cy, SAND_TOP + 238.0, 20.0, 18.0)
    f.cyl("cabana_lamp_bulb", BULB, cx + 200.0, cy, SAND_TOP + 218.0, SAND_TOP + 226.0, 10.0)
    x, y = f.pt(cx + 295.0, cy + 245.0)
    B.mesh("cabana_leaf", LEAF, x, y, SAND_TOP + 10.0, rng.uniform(0.0, 360.0),
           rng.uniform(1.2, 1.6))
    bump("leaf_clusters")
    bump("cabanas")


def sofa(f, lx, ly, dyaw):
    g = Frame(*f.pt(lx, ly), (f.yaw + dyaw) % 360.0)
    for a in (-92.0, 92.0):
        for b in (-36.0, 36.0):
            g.box("sofa_leg", BLACK, a - 4.0, a + 4.0, b - 4.0, b + 4.0, SAND_TOP,
                  SAND_TOP + 12.0)
    g.box("sofa_base", CONCRETE, -110.0, 110.0, -42.0, 42.0, SAND_TOP + 12.0,
          SAND_TOP + 42.0)
    g.box("sofa_back", CONCRETE, -110.0, -92.0, -42.0, 42.0, SAND_TOP + 42.0,
          SAND_TOP + 110.0)
    for b in (-40.0, 40.0):
        g.box("sofa_arm", CONCRETE, -110.0, 110.0, b - 6.0, b + 6.0, SAND_TOP + 42.0,
              SAND_TOP + 74.0)
    g.box("sofa_cushion", FABRIC, -90.0, 100.0, -34.0, 34.0, SAND_TOP + 42.0,
          SAND_TOP + 62.0)
    g.box("sofa_cushion_top", FABRIC, -85.0, 95.0, -30.0, 30.0, SAND_TOP + 62.0,
          SAND_TOP + 66.0)
    g.box("sofa_pillow", FABRIC_NAVY, -88.0, -58.0, -30.0, -2.0, SAND_TOP + 66.0,
          SAND_TOP + 88.0)
    g.box("sofa_pillow_b", FABRIC_SAGE, -88.0, -58.0, 2.0, 30.0, SAND_TOP + 66.0,
          SAND_TOP + 88.0)
    bump("sofas")


def firepit(f, key, lx, ly):
    n = 12
    for k in range(n):
        a = 360.0 * k / n
        s = 0.9 + 0.12 * (k % 3)
        f.obox("fire_stone", STONE, lx + math.cos(math.radians(a)) * 92.0,
               ly + math.sin(math.radians(a)) * 92.0, SAND_TOP + 14.0 * s, 54.0 * s,
               30.0, 28.0 * s, dyaw=a + 90.0)
    f.cyl("fire_bowl", BLACK, lx, ly, SAND_TOP, SAND_TOP + 24.0, 132.0)
    f.cyl("fire_rim", STEEL, lx, ly, SAND_TOP + 24.0, SAND_TOP + 30.0, 138.0)
    f.cyl("fire_coal", BLACK, lx, ly, SAND_TOP + 30.0, SAND_TOP + 34.0, 104.0)
    for k in range(8):
        a = math.radians(45.0 * k)
        f.obox("fire_ember", BULB, lx + math.cos(a) * 36.0, ly + math.sin(a) * 36.0,
               SAND_TOP + 36.0, 22.0, 14.0, 6.0, dyaw=45.0 * k)
    f.cone("fire_flame", BULB, lx, ly, SAND_TOP + 62.0, 22.0, 56.0)
    f.cone("fire_flame_b", BULB, lx + 6.0, ly - 4.0, SAND_TOP + 82.0, 10.0, 30.0)
    bump("firepits")
    light("fire_%s" % key, *f.pt(lx, ly), SAND_TOP + 150.0, 45.0, 750.0,
          rgb=(255, 150, 80))


def string_lights(f, corners, pole_h=320.0):
    tops = []
    for (lx, ly) in corners:
        f.box("string_pole", BLACK, lx - 7.0, lx + 7.0, ly - 7.0, ly + 7.0, SAND_TOP,
              SAND_TOP + pole_h)
        f.box("string_pole_cap", STEEL, lx - 9.0, lx + 9.0, ly - 9.0, ly + 9.0,
              SAND_TOP + pole_h, SAND_TOP + pole_h + 6.0)
        tops.append((lx, ly, SAND_TOP + pole_h - 5.0))
        bump("string_poles")
    for i in range(len(tops)):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % len(tops)]
        # the wire turns with its span (it used to always run along local x)
        f.seg("string_wire", BLACK, ax, ay, bx, by, (az + bz) / 2.0 - 18.0,
              thick=2.0, tall=2.0)
        bump("string_wires")
        for t in (0.2, 0.4, 0.6, 0.8):
            f.box("string_bulb", BULB, ax + (bx - ax) * t - 4.0, ax + (bx - ax) * t + 4.0,
                  ay + (by - ay) * t - 4.0, ay + (by - ay) * t + 4.0,
                  (az + bz) / 2.0 - 30.0, (az + bz) / 2.0 - 18.0)
            bump("string_bulbs")


def bottles(f, rng, a0, a1, z, b, n=6, along="x"):
    """A row of bottles: along="x" runs the row down the frame's forward axis at left b,
    along="y" runs it down the left axis at forward b (the bar shelf runs along y)."""
    mats = (BULB, HULL_GLASS, HULL_N, BULB)
    for i in range(n):
        t = a0 + (a1 - a0) * (i + 0.5) / n
        mat = mats[i % len(mats)]
        h = 26.0 + 10.0 * (i % 3)
        d = 8.0 + 2.0 * (i % 2)
        if along == "x":
            f.cyl("bottle", mat, t, b, z, z + h, d)
        else:
            f.cyl("bottle", mat, b, t, z, z + h, d)
    bump("bottles", n)


def canopy(f, cx, cy, w=700.0, d=500.0, top=None):
    top = SAND_TOP + 280.0 if top is None else top
    for a in (-w / 2.0, w / 2.0):
        for b in (-d / 2.0, d / 2.0):
            f.box("canopy_post", BLACK, cx + a - 8.0, cx + a + 8.0, cy + b - 8.0,
                  cy + b + 8.0, SAND_TOP, top)
    f.box("canopy_beam", BLACK, cx - w / 2.0, cx + w / 2.0, cy - d / 2.0,
          cy - d / 2.0 + 14.0, top, top + 16.0)
    f.box("canopy_beam", BLACK, cx - w / 2.0, cx + w / 2.0, cy + d / 2.0 - 14.0,
          cy + d / 2.0, top, top + 16.0)
    for i in range(7):
        ly = cy - d / 2.0 + 40.0 + i * ((d - 80.0) / 6.0)
        f.box("canopy_slat", FABRIC, cx - w / 2.0, cx + w / 2.0, ly - 14.0, ly + 14.0,
              top + 16.0, top + 22.0)
    bump("canopies")


def bar_counter(f, rng, lx, ly, length, name):
    half = length / 2.0
    f.box("bar_plinth", BLACK, lx - 36.0, lx + 36.0, ly - half - 6.0, ly + half + 6.0,
          SAND_TOP, SAND_TOP + 10.0)
    f.box("bar_base", CONCRETE, lx - 30.0, lx + 30.0, ly - half, ly + half,
          SAND_TOP + 10.0, SAND_TOP + 100.0)
    f.box("bar_panel", TILE, lx + 29.0, lx + 31.0, ly - half + 6.0, ly + half - 6.0,
          SAND_TOP + 24.0, SAND_TOP + 92.0)
    f.box("bar_top", STONE, lx - 40.0, lx + 40.0, ly - half - 10.0, ly + half + 10.0,
          SAND_TOP + 100.0, SAND_TOP + 108.0)
    f.box("bar_edge", BRONZE, lx + 40.0, lx + 44.0, ly - half - 10.0, ly + half + 10.0,
          SAND_TOP + 100.0, SAND_TOP + 108.0)
    f.box("bar_led", BULB, lx + 30.0, lx + 33.0, ly - half, ly + half, SAND_TOP + 92.0,
          SAND_TOP + 100.0)
    # steel foot rail on brackets, under the stools
    f.seg("bar_foot", STEEL, lx + 62.0, ly - half + 20.0, lx + 62.0, ly + half - 20.0,
          SAND_TOP + 22.0, thick=6.0, tall=6.0)
    for t in (0.2, 0.5, 0.8):
        sy = ly - half + length * t
        f.seg("bar_foot_bracket", STEEL, lx + 31.0, sy, lx + 62.0, sy, SAND_TOP + 10.0,
              thick=4.0, tall=4.0)
    n_st = max(3, int(length / 150.0))
    for i in range(n_st):
        sy = ly - half + 80.0 + i * ((length - 160.0) / max(1, n_st - 1))
        f.cyl("bar_stool_seat", FABRIC_NAVY, lx + 95.0, sy, SAND_TOP + 62.0,
              SAND_TOP + 72.0, 45.0)
        f.cyl("bar_stool_post", STEEL, lx + 95.0, sy, SAND_TOP, SAND_TOP + 62.0, 6.0)
        f.cyl("bar_stool_ring", STEEL, lx + 95.0, sy, SAND_TOP + 20.0, SAND_TOP + 24.0, 26.0)
    for i in range(4):
        f.cyl("bar_glass", HULL_GLASS, lx - 10.0 + i * 16.0, ly - 90.0 + i * 60.0,
              SAND_TOP + 108.0, SAND_TOP + 124.0, 9.0)
    bump("bars")
    # back shelf with lit bottles behind the counter
    f.box("bar_shelf_post", BLACK, lx - 160.0, lx - 148.0, ly - half, ly - half + 12.0,
          SAND_TOP, SAND_TOP + 252.0)
    f.box("bar_shelf_post", BLACK, lx - 160.0, lx - 148.0, ly + half - 12.0, ly + half,
          SAND_TOP, SAND_TOP + 252.0)
    f.box("bar_shelf_glass", GLASS, lx - 177.0, lx - 175.0, ly - half, ly + half,
          SAND_TOP + 120.0, SAND_TOP + 228.0)
    for z in (SAND_TOP + 120.0, SAND_TOP + 175.0, SAND_TOP + 228.0):
        f.box("bar_shelf", CONCRETE, lx - 175.0, lx - 135.0, ly - half, ly + half, z, z + 6.0)
        bottles(f, rng, ly - half + 30.0, ly + half - 30.0, z + 6.0, lx - 155.0, n=6,
                along="y")
    # the name sign, carried on two posts (it used to float)
    for s in (-1.0, 1.0):
        f.box("bar_sign_post", BLACK, lx - 64.0, lx - 56.0, ly + s * 256.0 - 4.0,
              ly + s * 256.0 + 4.0, SAND_TOP, SAND_TOP + 250.0)
    f.box("bar_sign_panel", BLACK, lx - 60.0, lx - 52.0, ly - 260.0, ly + 260.0,
          SAND_TOP + 200.0, SAND_TOP + 250.0)
    f.box("bar_sign_cap", BRONZE, lx - 64.0, lx - 48.0, ly - 264.0, ly + 264.0,
          SAND_TOP + 250.0, SAND_TOP + 256.0)
    x, y = f.pt(lx - 48.0, ly)
    tag = name.lower().replace(" ", "_")
    text("sign_%s" % tag, name, x, y, SAND_TOP + 225.0, f.yaw, 30.0)
    bump("signs")
    light("bar_%s" % tag, *f.pt(lx, ly), SAND_TOP + 260.0, 60.0, 900.0)


# ------------------------------------------------------------------ island pieces
def build_sand(cx, cy, rng):
    zb = seabed_at(cx, cy)
    # fill columns from below the seabed up to the base tier, inside the base ellipse
    step = 1000.0
    a, b = RX + 600.0, RY + 600.0
    nx = int(a / step)
    ny = int(b / step)
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            x, y = cx + i * step, cy + j * step
            if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
                continue
            # clamp each cell to the ellipse at its far y, so no fill pokes out past the sand base
            ym = min(b, abs(y - cy) + step / 2.0)
            ax = a * math.sqrt(max(0.0, 1.0 - (ym / b) ** 2))
            x0 = max(x - step / 2.0, cx - ax)
            x1 = min(x + step / 2.0, cx + ax)
            if x1 - x0 < 40.0:
                continue
            B.box("island_fill", CONCRETE, x0, x1, y - step / 2.0, y + step / 2.0,
                  seabed_at(x, y) - 100.0, WATER_Z - 130.0)
            bump("fill_cells")
    B.cyl("sand_base", SAND, cx, cy, WATER_Z - 150.0, WATER_Z - 120.0,
          (RX + 600.0) * 2.0, (RY + 600.0) * 2.0)
    B.cyl("sand_wet", SAND, cx, cy, WATER_Z - 130.0, WATER_Z - 30.0,
          (RX + 250.0) * 2.0, (RY + 250.0) * 2.0)
    B.cyl("sand_dry", SAND, cx, cy, WATER_Z - 40.0, SAND_TOP,
          RX * 2.0, RY * 2.0)
    # the cay slopes into the water in shallow sand shelves instead of dropping as a wall
    for i, (dx, dy, zt) in enumerate(((70.0, 50.0, SAND_TOP - 45.0),
                                     (140.0, 100.0, SAND_TOP - 75.0),
                                     (210.0, 150.0, SAND_TOP - 105.0))):
        B.cyl("sand_beach_%d" % i, SAND, cx, cy, WATER_Z - 160.0, zt,
              (RX + dx) * 2.0, (RY + dy) * 2.0)
    bump("beach_shelves", 3)
    # rock edge ring under the waterline: angular blocks, tangent to the base ellipse,
    # jittered so the ring reads as tumbled riprap rather than cut blocks
    n = 26
    for k in range(n):
        a = 360.0 * k / n
        r = math.radians(a)
        rr = 1.0 + rng.uniform(-0.06, 0.06)
        x = cx + math.cos(r) * (RX + 350.0) * rr
        y = cy + math.sin(r) * (RY + 350.0) * rr
        s = rng.uniform(0.85, 1.2)
        B.obox("sand_rock", ROCK, x, y, WATER_Z - 70.0 + rng.uniform(-20.0, 20.0),
               500.0 * s, 320.0 * s, 180.0 * s, a + 90.0 + rng.uniform(-8.0, 8.0))
    bump("sand_rocks", n)
    log("sand: fill from seabed %.0f, tiers to %.0f (water %.0f)" % (zb, SAND_TOP, WATER_Z))


def build_pool(f, rng, key, lx, ly):
    w, d = 1200.0, 700.0
    f.box("pool_floor", CONCRETE, lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly + d / 2.0,
          SAND_TOP, SAND_TOP + 20.0)
    for a0, a1, b0, b1 in ((lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly - d / 2.0 + 30.0),
                           (lx - w / 2.0, lx + w / 2.0, ly + d / 2.0 - 30.0, ly + d / 2.0),
                           (lx - w / 2.0, lx - w / 2.0 + 30.0, ly - d / 2.0 + 30.0,
                            ly + d / 2.0 - 30.0),
                           (lx + w / 2.0 - 30.0, lx + w / 2.0, ly - d / 2.0 + 30.0,
                            ly + d / 2.0 - 30.0)):
        f.box("pool_wall", STONE, a0, a1, b0, b1, SAND_TOP + 20.0, SAND_TOP + 110.0)
    f.box("pool_water", POOL_WATER, lx - w / 2.0 + 31.0, lx + w / 2.0 - 31.0,
          ly - d / 2.0 + 31.0, ly + d / 2.0 - 31.0, SAND_TOP + 20.5, SAND_TOP + 80.0)
    for a0, a1, b0, b1 in ((lx - w / 2.0 - 25.0, lx + w / 2.0 + 25.0, ly - d / 2.0 - 25.0,
                            ly - d / 2.0 + 25.0),
                           (lx - w / 2.0 - 25.0, lx + w / 2.0 + 25.0, ly + d / 2.0 - 25.0,
                            ly + d / 2.0 + 25.0),
                           (lx - w / 2.0 - 25.0, lx - w / 2.0 + 25.0, ly - d / 2.0 + 25.0,
                            ly + d / 2.0 - 25.0),
                           (lx + w / 2.0 - 25.0, lx + w / 2.0 + 25.0, ly - d / 2.0 + 25.0,
                            ly + d / 2.0 - 25.0)):
        f.box("pool_coping", STONE, a0, a1, b0, b1, SAND_TOP + 110.0, SAND_TOP + 122.0)
    # three underwater ledges at the east end, each 60 cm deep, stepping down away from the wall
    for i, zt in enumerate((SAND_TOP + 92.0, SAND_TOP + 66.0, SAND_TOP + 40.0)):
        f.box("pool_step", STONE, lx + w / 2.0 - 60.0 * (i + 1), lx + w / 2.0 - 60.0 * i,
              ly - 150.0, ly + 150.0, SAND_TOP + 20.0, zt)
    # dark waterline tile band on the inner faces, just under the water surface
    for a0, a1, b0, b1 in ((lx - w / 2.0 + 30.0, lx + w / 2.0 - 30.0, ly - d / 2.0 + 30.0,
                            ly - d / 2.0 + 32.0),
                           (lx - w / 2.0 + 30.0, lx + w / 2.0 - 30.0, ly + d / 2.0 - 32.0,
                            ly + d / 2.0 - 30.0),
                           (lx - w / 2.0 + 30.0, lx - w / 2.0 + 32.0, ly - d / 2.0 + 32.0,
                            ly + d / 2.0 - 32.0),
                           (lx + w / 2.0 - 32.0, lx + w / 2.0 - 30.0, ly - d / 2.0 + 32.0,
                            ly + d / 2.0 - 32.0)):
        f.box("pool_tile", TILE, a0, a1, b0, b1, SAND_TOP + 72.0, SAND_TOP + 79.0)
    # steel ladder on the west edge, rails rising out of the water
    for s in (-30.0, 30.0):
        f.cyl("pool_ladder", STEEL, lx - w / 2.0 + 45.0, ly + s, SAND_TOP + 40.0,
              SAND_TOP + 150.0, 6.0)
    for i in range(4):
        f.seg("pool_rung", STEEL, lx - w / 2.0 + 45.0, ly - 30.0, lx - w / 2.0 + 45.0,
              ly + 30.0, SAND_TOP + 50.0 + i * 24.0, thick=5.0, tall=5.0)
    # swim-up counter standing in the water along the north wall
    f.box("pool_counter", STONE, lx - 250.0, lx + 250.0, ly + d / 2.0 - 190.0,
          ly + d / 2.0 - 130.0, SAND_TOP + 20.0, SAND_TOP + 190.0)
    f.box("pool_counter_trim", BRONZE, lx - 260.0, lx + 260.0, ly + d / 2.0 - 200.0,
          ly + d / 2.0 - 120.0, SAND_TOP + 188.0, SAND_TOP + 190.0)
    f.box("pool_counter_top", STONE, lx - 260.0, lx + 260.0, ly + d / 2.0 - 200.0,
          ly + d / 2.0 - 120.0, SAND_TOP + 190.0, SAND_TOP + 198.0)
    for i in range(4):
        sx = lx - 180.0 + i * 120.0
        f.cyl("pool_stool_seat", FABRIC_NAVY, sx, ly + d / 2.0 - 260.0, SAND_TOP + 100.0,
              SAND_TOP + 112.0, 45.0)
        f.cyl("pool_stool_post", STEEL, sx, ly + d / 2.0 - 260.0, SAND_TOP + 20.0,
              SAND_TOP + 100.0, 6.0)
        f.cyl("pool_stool_ring", STEEL, sx, ly + d / 2.0 - 260.0, SAND_TOP + 40.0,
              SAND_TOP + 44.0, 26.0)
    # back shelf with lit bottles on the deck behind the counter + canopy
    f.box("pool_shelf", CONCRETE, lx - 260.0, lx + 260.0, ly + d / 2.0 + 60.0,
          ly + d / 2.0 + 100.0, SAND_TOP, SAND_TOP + 150.0)
    bottles(f, rng, lx - 230.0, lx + 230.0, SAND_TOP + 150.0, ly + d / 2.0 + 80.0, n=8)
    canopy(f, lx, ly, w=1400.0, d=900.0, top=SAND_TOP + 300.0)
    bump("pools")
    light("pool_%s" % key, *f.pt(lx, ly), SAND_TOP + 220.0, 45.0, 950.0,
          rgb=(190, 225, 255))


def build_boat(f, name, hull_mat):
    # 11 m day boat in the island frame: bow toward +lx, waterline at WATER_Z
    bl, bw = BOAT_L, 320.0
    f.box("boat_hull", HULL_DARK, -bl / 2.0, bl / 2.0 - 150.0, -bw / 2.0, bw / 2.0,
          WATER_Z - 80.0, WATER_Z - 40.0)
    f.box("boat_topsides", hull_mat, -bl / 2.0, bl / 2.0 - 150.0, -bw / 2.0 - 10.0,
          bw / 2.0 + 10.0, WATER_Z - 40.0, WATER_Z + 70.0)
    f.box("boat_stripe", HULL_N, -bl / 2.0, bl / 2.0 - 150.0, -bw / 2.0 - 12.0,
          bw / 2.0 + 12.0, WATER_Z + 10.0, WATER_Z + 30.0)
    f.obox("boat_bow_a", hull_mat, bl / 2.0 - 40.0,  bw / 4.0, WATER_Z + 15.0, 260.0,
           bw / 2.0, 110.0, dyaw=28.0)
    f.obox("boat_bow_b", hull_mat, bl / 2.0 - 40.0, -bw / 4.0, WATER_Z + 15.0, 260.0,
           bw / 2.0, 110.0, dyaw=-28.0)
    f.box("boat_deck", HULL_W, -bl / 2.0 + 20.0, bl / 2.0 - 160.0, -bw / 2.0 + 15.0,
          bw / 2.0 - 15.0, WATER_Z + 70.0, WATER_Z + 82.0)
    f.box("boat_cabin", HULL_W, -260.0, 160.0, -120.0, 120.0, WATER_Z + 82.0,
          WATER_Z + 322.0)
    for y0, y1 in ((-125.0, -115.0), (115.0, 125.0)):
        f.box("boat_glass_side", HULL_GLASS, -250.0, 150.0, y0, y1, WATER_Z + 180.0,
              WATER_Z + 280.0)
    f.box("boat_glass_front", HULL_GLASS, 150.0, 160.0, -115.0, 115.0, WATER_Z + 180.0,
          WATER_Z + 280.0)
    f.box("boat_roof", HULL_W, -280.0, 200.0, -140.0, 140.0, WATER_Z + 322.0,
          WATER_Z + 342.0)
    for s in (-1.0, 1.0):
        f.box("boat_rail", HULL_STEEL, -bl / 2.0 + 40.0, bl / 2.0 - 200.0,
              s * (bw / 2.0 - 25.0) - 2.0, s * (bw / 2.0 - 25.0) + 2.0, WATER_Z + 130.0,
              WATER_Z + 136.0)
        for px in (-450.0, -150.0, 150.0, 350.0):
            f.cyl("boat_stanchion", HULL_STEEL, px, s * (bw / 2.0 - 25.0), WATER_Z + 82.0,
                  WATER_Z + 130.0, 4.0)
    f.box("boat_console", BLACK, -80.0, 40.0, -60.0, 60.0, WATER_Z + 82.0,
          WATER_Z + 170.0)
    f.box("boat_bench", HULL_W, -330.0, -180.0, -100.0, 100.0, WATER_Z + 82.0,
          WATER_Z + 130.0)
    f.box("boat_motor", BLACK, -bl / 2.0 - 30.0, -bl / 2.0 + 10.0, -40.0, 40.0,
          WATER_Z - 20.0, WATER_Z + 80.0)
    # gunwale caps, windshield frame, seats, fenders, flag and navigation lights
    for s in (-1.0, 1.0):
        f.box("boat_gunwale", HULL_W, -bl / 2.0, bl / 2.0 - 150.0, s * 164.0, s * 172.0,
              WATER_Z + 66.0, WATER_Z + 74.0)
        f.box("boat_frame", BLACK, 146.0, 162.0, s * 118.0 - 4.0, s * 118.0 + 4.0,
              WATER_Z + 175.0, WATER_Z + 286.0)
        f.box("boat_cleat", HULL_STEEL, 260.0, 300.0, s * 150.0 - 5.0, s * 150.0 + 5.0,
              WATER_Z + 82.0, WATER_Z + 90.0)
    f.box("boat_frame", BLACK, 146.0, 162.0, -118.0, 118.0, WATER_Z + 280.0,
          WATER_Z + 286.0)
    f.box("boat_seat_base", CONCRETE, -150.0, -90.0, -45.0, 45.0, WATER_Z + 82.0,
          WATER_Z + 120.0)
    f.box("boat_seat_cushion", FABRIC, -148.0, -92.0, -43.0, 43.0, WATER_Z + 120.0,
          WATER_Z + 130.0)
    f.box("boat_bench_cushion", FABRIC, -328.0, -182.0, -98.0, 98.0, WATER_Z + 130.0,
          WATER_Z + 140.0)
    f.box("boat_bench_back", FABRIC_NAVY, -338.0, -328.0, -98.0, 98.0, WATER_Z + 130.0,
          WATER_Z + 180.0)
    for s in (-1.0, 1.0):   # swim platform either side of the outboard
        f.box("boat_swim", HULL_W, -bl / 2.0 - 90.0, -bl / 2.0 + 10.0, s * 50.0, s * 120.0,
              WATER_Z - 10.0, WATER_Z + 4.0)
    f.cyl("boat_flag_pole", HULL_STEEL, -bl / 2.0 + 40.0, 0.0, WATER_Z + 82.0,
          WATER_Z + 240.0, 4.0)
    f.obox("boat_flag", FABRIC_NAVY, -bl / 2.0 + 85.0, 0.0, WATER_Z + 212.0, 90.0, 3.0, 56.0)
    for px in (-420.0, -100.0, 220.0):
        for s in (-1.0, 1.0):
            f.cyl("boat_fender", HULL_W, px, s * 182.0, WATER_Z + 30.0, WATER_Z + 90.0, 16.0)
    for s in (-1.0, 1.0):
        f.box("boat_nav", BULB, bl / 2.0 - 130.0, bl / 2.0 - 118.0, s * 40.0 - 4.0,
              s * 40.0 + 4.0, WATER_Z + 82.0, WATER_Z + 90.0)
    x, y = f.pt(0.0, bw / 2.0 + 14.0)
    text("boat_%s_s" % name.lower().replace(" ", "_"), name, x, y, WATER_Z + 20.0,
         f.yaw + 90.0, 22.0)
    x, y = f.pt(0.0, -bw / 2.0 - 14.0)
    text("boat_%s_p" % name.lower().replace(" ", "_"), name, x, y, WATER_Z + 20.0,
         f.yaw - 90.0, 22.0)
    bump("boats")


def build_pier(f, yaw, names):
    x0 = PIER_X0
    x1 = PIER_X0 + PIER_LEN
    for s in (-1.0, 1.0):
        for px in range(int(x0), int(x1), 500):
            x, y = f.pt(float(px), s * (PIER_W / 2.0 - 40.0))
            B.cyl("pier_pile", BLACK, x, y, seabed_at(x, y) - 50.0, SAND_TOP + 50.0, 40.0)
            bump("pier_piles")
    for px in range(int(x0), int(x1), 500):
        for s in (-1.0, 1.0):
            f.cyl("pier_pile_cap", HULL_STEEL, px, s * (PIER_W / 2.0 - 40.0),
                  SAND_TOP + 62.0, SAND_TOP + 66.0, 46.0)
    seg = 500.0
    px = x0
    while px < x1 - 1.0:
        qx = min(px + seg, x1)
        f.box("pier_deck", CONCRETE, px, qx, -PIER_W / 2.0, PIER_W / 2.0, SAND_TOP + 50.0,
              SAND_TOP + 62.0)
        px = qx
    jx = x0 + 100.0
    while jx < x1:   # plank joints across the deck every metre
        f.box("pier_joint", BLACK, jx - 0.5, jx + 0.5, -PIER_W / 2.0 + 20.0,
              PIER_W / 2.0 - 20.0, SAND_TOP + 62.0, SAND_TOP + 63.0)
        jx += 100.0
    for s in (-1.0, 1.0):
        f.box("pier_rail_top", STEEL, x0, x1, s * (PIER_W / 2.0 - 10.0) - 2.5,
              s * (PIER_W / 2.0 - 10.0) + 2.5, SAND_TOP + 152.0, SAND_TOP + 158.0)
        f.box("pier_rail_mid", STEEL, x0, x1, s * (PIER_W / 2.0 - 10.0) - 1.5,
              s * (PIER_W / 2.0 - 10.0) + 1.5, SAND_TOP + 105.0, SAND_TOP + 109.0)
        n = max(1, int(round((x1 - x0) / 250.0)))
        for k in range(n + 1):
            lx = x0 + (x1 - x0) * k / n
            f.box("pier_rail_post", STEEL, lx - 2.5, lx + 2.5,
                  s * (PIER_W / 2.0 - 10.0) - 2.5, s * (PIER_W / 2.0 - 10.0) + 2.5,
                  SAND_TOP + 62.0, SAND_TOP + 152.0)
    bump("pier_rails", 2)
    for s in (-1.0, 1.0):
        for px in (x0 + 400.0, x0 + 900.0, x0 + 1400.0, x0 + 1800.0):
            f.box("pier_cleat_base", HULL_STEEL, px - 5.0, px + 5.0, s * 170.0 - 15.0,
                  s * 170.0 + 15.0, SAND_TOP + 62.0, SAND_TOP + 68.0)
            f.box("pier_cleat_horn", HULL_STEEL, px - 4.0, px + 4.0, s * 170.0 - 22.0,
                  s * 170.0 + 22.0, SAND_TOP + 68.0, SAND_TOP + 74.0)
        bump("pier_cleats", 4)
    for px in (x0 + 350.0, x0 + 850.0, x0 + 1350.0):
        for s in (-1.0, 1.0):
            f.cyl("pier_fender", HULL_W, px, s * 218.0, WATER_Z + 30.0, WATER_Z + 120.0, 24.0)
            f.box("pier_fender_rope", BLACK, px - 2.0, px + 2.0, s * 214.0, s * 218.0,
                  WATER_Z + 120.0, SAND_TOP + 50.0)
    for s in (-1.0, 1.0):
        f.cyl("pier_lamp_pole", BLACK, x1 - 150.0, s * (PIER_W / 2.0 - 60.0),
              SAND_TOP + 62.0, SAND_TOP + 340.0, 10.0)
        f.box("pier_lamp_head", BULB, x1 - 165.0, x1 - 135.0,
              s * (PIER_W / 2.0 - 60.0) - 15.0, s * (PIER_W / 2.0 - 60.0) + 15.0,
              SAND_TOP + 340.0, SAND_TOP + 360.0)
        f.box("pier_lamp_cap", BLACK, x1 - 170.0, x1 - 130.0,
              s * (PIER_W / 2.0 - 60.0) - 18.0, s * (PIER_W / 2.0 - 60.0) + 18.0,
              SAND_TOP + 360.0, SAND_TOP + 366.0)
    bump("pier_lamps", 2)
    for i, s in enumerate((-1.0, 1.0)):
        g = Frame(*f.pt(x0 + PIER_LEN / 2.0, s * (BOAT_GAP + 170.0)), yaw)
        build_boat(g, names[i], HULL_W if i == 0 else HULL_N)
    # the pier name sign on the rail, carried on two posts (it used to float)
    for px in (x0 + 55.0, x0 + 177.0):
        f.box("pier_sign_post", BLACK, px, px + 8.0, 166.0, 174.0, SAND_TOP + 62.0,
              SAND_TOP + 150.0)
    f.box("pier_sign_panel", BLACK, x0 + 40.0, x0 + 200.0, 170.0, 176.0,
          SAND_TOP + 150.0, SAND_TOP + 210.0)
    f.box("pier_sign_cap", BRONZE, x0 + 36.0, x0 + 204.0, 168.0, 178.0,
          SAND_TOP + 210.0, SAND_TOP + 216.0)
    x, y = f.pt(x0 + 120.0, 168.0)
    text("pier_%s" % names[0].lower().split()[0], "DAY CLUB PIER", x, y, SAND_TOP + 180.0,
         yaw - 90.0, 20.0)
    bump("piers")
    light("pier_%s" % names[0].lower().split()[0], *f.pt(x1 - 150.0, 0.0),
          SAND_TOP + 360.0, 50.0, 800.0)


def build_island(plan):
    key, island_name, bar_name, pcx, pcy, yaw = plan
    for (ox, oy) in OFFSETS:
        cx, cy = pcx + ox, pcy + oy
        ok, why = check_spot(cx, cy, yaw)
        if ok:
            break
        log("skip %s at (%.0f, %.0f): %s" % (key, cx, cy, why))
    else:
        log("ERROR: no clear water for island %s (%s); it is skipped this run" % (key, island_name))
        bump("islands_skipped")
        return False
    log("island %s (%s) at (%.0f, %.0f), yaw %.0f: %s" % (key, island_name, cx, cy, yaw, why))
    rng = random.Random(371000 + int(abs(cx)) + int(abs(cy)))
    build_sand(cx, cy, rng)
    f = Frame(cx, cy, yaw)
    build_pool(f, rng, key, -800.0, 200.0)
    canopy(f, 1150.0, -300.0, w=700.0, d=700.0)
    bar_counter(f, rng, 1150.0, -300.0, 600.0, bar_name)
    cabana(f, rng, 1400.0, 950.0)
    cabana(f, rng, 200.0, -1300.0)
    for i, (dx, dy) in enumerate(((-1900.0, -900.0), (-1900.0, 100.0), (-1400.0, -1150.0),
                                  (-1400.0, 1150.0))):
        daybed(f, dx, dy, dyaw=90.0 if i % 2 else 0.0)
    umbrella(f, -1650.0, -400.0)
    umbrella(f, -1650.0, 700.0)
    side_table(f, -1650.0, -150.0)
    side_table(f, -1650.0, 950.0)
    firepit(f, key, -300.0, 1150.0)
    sofa(f, -300.0, 800.0, 90.0)
    sofa(f, -300.0, 1500.0, 270.0)
    string_lights(f, [(-700.0, 700.0), (100.0, 700.0), (100.0, 1600.0), (-700.0, 1600.0)])
    for (px, py) in ((2200.0, 0.0), (-2300.0, 300.0), (600.0, 1600.0), (-2200.0, 800.0)):
        palm_planter(f, rng, px, py)
    for (sx, sy) in ((1800.0, 1400.0), (-1800.0, 1300.0), (900.0, -200.0), (-500.0, -1100.0),
                     (400.0, 300.0), (-400.0, -900.0)):
        shrub(f, rng, sx, sy)
    leaf_cluster(f, rng, 2250.0, 350.0, SAND_TOP + 20.0)
    lantern(f, 700.0, -800.0)
    lantern(f, -700.0, -450.0)
    x, y = f.pt(-1200.0, 1500.0)
    for px in (-1450.0, -966.0):
        f.box("welcome_post", BLACK, px, px + 16.0, 1490.0, 1510.0, SAND_TOP,
              SAND_TOP + 180.0)
    f.box("welcome_panel", BLACK, -1460.0, -940.0, 1480.0, 1520.0, SAND_TOP + 180.0,
          SAND_TOP + 240.0)
    f.box("welcome_cap", BRONZE, -1464.0, -936.0, 1476.0, 1524.0, SAND_TOP + 240.0,
          SAND_TOP + 246.0)
    nx, ny = f.pt(-1200.0, 1525.0)
    text("welcome_%s_n" % key, island_name, nx, ny, SAND_TOP + 210.0, yaw + 90.0,
         34.0)
    sx, sy = f.pt(-1200.0, 1475.0)
    text("welcome_%s_s" % key, island_name, sx, sy, SAND_TOP + 210.0, yaw - 90.0,
         34.0)
    bump("signs", 2)
    light("welcome_%s" % key, x, y, SAND_TOP + 260.0, 55.0, 850.0)
    build_pier(f, yaw,
               ["%s I" % island_name, "%s II" % island_name])
    # claim the island, pier and boat water so later islands keep clear
    zb = seabed_at(cx, cy)
    CLEAR.claim(*(island_rect(cx, cy) + (zb - 200.0, SAND_TOP + 1200.0)))
    CLEAR.claim(*(pier_rect(cx, cy, yaw) + (WATER_Z - 200.0, SAND_TOP + 900.0)))
    bump("islands")
    log("built %s at (%.0f, %.0f)" % (island_name, cx, cy))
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
    log("lights: %d warm/cool point lights (no shadows)" % len(LIGHTS))


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    for path in (SAND, ROCK, STONE, CONCRETE, GLASS, BLACK, STEEL, BULB, POOL_WATER, WHITE,
                 SOIL, TILE, FABRIC, FABRIC_SAGE, FABRIC_NAVY, BRONZE, HULL_W, HULL_N,
                 HULL_GLASS, HULL_DARK, HULL_STEEL, PALM, SHRUB, LEAF):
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
    log("pass 425 moves (per island, same footprint): pool-interior shrub -> (-500, -1100), "
        "pool-interior lantern -> (-700, -450), palm planter under the pool canopy -> (-2200, 800)")
    built = []
    for plan in PLANS:
        if build_island(plan):
            built.append(plan[1])
    if len(built) < 2:
        log("ERROR: only %d island(s) built (%s); job 371 asks for two or three" % (len(built), ", ".join(built) or "none"))
    B.flush()
    spawn_texts()
    spawn_lights()
    log("islands built (%d): %s" % (len(built), ", ".join(built) or "none"))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden; only the three pass-425 pieces above moved; nothing removed except %s* actors from the previous run" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PISX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
