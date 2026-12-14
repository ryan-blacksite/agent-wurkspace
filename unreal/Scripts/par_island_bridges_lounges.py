"""915. par_island_bridges_lounges (label prefix pibix_, folder City/Paradise/IslandBridges).

SWARM.md job 915 row, word for word: "Island footbridges with lounges: walkways from the beach
to small islets, each with a seating lounge at the end | pibix_ | City/Paradise/IslandBridges | | open"

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules (SWARM.md "City build-out" in RULES.md, Dec 13 utopia/beach notes, Wave 2 layers):
additions only; destroy only pibix_* actors from a previous run of this script (checked after every
reused asset below is verified to exist, so a missing asset leaves the old build intact); nothing
existing is moved, hidden, re-materialled or deleted, and nothing is hidden by this job. Every
footprint is checked with Scripts/city_clear.py Clearance(own_prefix="pibix_", allow_water=True)
before anything is queued and claimed after; a spot that is not clear is skipped and logged. Root
ground is traced with CLEAR.ground(x, y, -3400) just above the boardwalk deck (never from the sky),
seabed is traced from just above the water with water-surface actors ignored (the par_island_clubs.py
recipe). Invented names only, no people, no real brands, no browns on furniture (grey composite
deck, white/pale stone, black metal, steel, bronze, cream/sage/navy canvas; sand is the beach
surface itself, as in jobs 318-323). Stay off the River Walk keep-out (rw_keepout.py, sampled over
every footprint), the marina berths (job 29), the port_entry island search water (job 61), the
three par_island_clubs islands, the four par_party_barges, job 392's pier boardwalk preferred
ground and the two bay piers (hard rectangles below, on top of the real Clearance boxes), and the
north-east ship channel (city_ocean.py heading 40 deg, half width 12 + falloff 10 deg, ramp from
40000 cm; these sites near the bayfront decks never reach it). No light actor casts shadows.

What it builds and where (runtime-checked, nothing guessed in advance): three planned footbridges
off the bayfront boardwalk decks, each from the deck edge over open bay water (z -3750) to a new
small sand islet with a stone lounge platform at its end. For each plan the search tries along-shore
offsets nearest the preferred anchor first and, at each anchor, islet-centre distances offshore of
32, 38, 45, 52, 65 and 80 m (a longer bridge where a nearer islet would hit a pier, a swim platform
or a neighbouring island); the first candidate that passes every check wins and is claimed, the
rest are logged and skipped. If fewer than two bridges build, the log says so as an ERROR (the job
asks for bridges, plural; a blocked third site is logged, not forced).
  A SHELLBACK CAY  south deck (deck edge y -9000), preferred anchor x 10920 east of bay pier 2's
                    deck end (x 6500..9900 at y -4300) and west of SOLSTICE CAY, bridge north,
                    yaw 90; a nearer islet on this stretch would swallow pier 2's deck end or
                    hit SOLSTICE CAY, so the fitting candidate here is the long offshore one.
  B LANTERN CAY    west deck (deck edge x 6500), preferred anchor y 4200, bridge east, yaw 0.
  C HERON CAY      west deck south stretch, preferred anchor y -5600 (north of the west rock-beach
                    strip), bridge east, yaw 0.
Local frame per bridge: origin at the deck-edge anchor, +lx over the water, +ly along the shore,
lz up from the traced deck top + 10 cm (the bridge deck top, level all the way to the islet).
Each bridge: a stone landing slab at the deck edge with a lit name sign beside the walkway (the
bay rail at the deck edge crosses the root exactly as it crosses the two existing bay piers and
job 392's pier root; this script touches nothing existing there and the PC opens a gate), a grey
composite plank deck on a dark substrate with steel fascia, pile pairs run down to the traced
seabed with caps and cross braces, and glass-panel railings (posts, top rail, bottom shoe) that
open onto the islet. Each islet: fill down to the traced seabed, stepped sand tiers (base, wet,
dry) with a riprap rock ring at the waterline, a two-step stone platform flush with the bridge
deck, and a seating lounge on it: a pergola over a fire-pit seating pair (two sofas facing the
fire, coffee and side tables), two daybeds facing out to sea with an umbrella between them, a bar
kiosk with stools, back-bar shelves and lit bottles under its own layered canvas roof, two palm
planters, ground lanterns, string lights under the pergola, a gantry name sign you walk under
(arriving face and lounge face), and warm shadowless point lights (fire, bar, landing sign).
Islet sizes: dry sand 29 x 37 m across, base 35 x 43 m, stone platform 18 x 25 m. Bridge deck
2.8 m wide. Everything is instanced (one ISM actor per part and material, Batch after
par_island_clubs.py). New materials: none; every reused mesh/material path below was verified
under unreal/Content/ on this branch before the old build is touched, and is re-checked at run time.

Run in the live editor (PC session only): py "Scripts/par_island_bridges_lounges.py"
Log: par_island_bridges_lounges.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750.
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
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "pibix_"
FOLDER = "City/Paradise/IslandBridges"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WZ = -3750.0              # bay water surface (tower_city_bay.WZ)
SEA_FALLBACK = -4550.0    # fill depth when no seabed traces under an islet cell (logged there)
DECK_G_HI = (-3715.0, -3685.0)   # traced boardwalk-deck top band (par_boardwalk.py recipe)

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
WHITE = "/Game/City/Plazas/M_PLZ_White"
SOIL = "/Game/City/Plazas/M_PLZ_Soil"
TILE = "/Game/City/Plazas/M_PLZ_StoneDark"
FABRIC = "/Game/City/StreetLife/M_Lifex_UmbCream"
FABRIC_SAGE = "/Game/City/StreetLife/M_Lifex_UmbSage"
FABRIC_NAVY = "/Game/City/StreetLife/M_Lifex_UmbNavy"
BRONZE = "/Game/City/StreetLife/M_Lifex_Bronze"
GLASS_DARK = "/Game/Bay/BoatsDetail/M_Boatd_Glass"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []   # (label, text, x, y, z, yaw, size)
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

    def cone(self, key, mat, x, y, z, r, h, yaw=0.0):
        if self._ok(key, r * 2.0, h):
            self.add(key, CONE, mat, tf(x, y, z, r * 2.0, r * 2.0, h, yaw))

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
        log("par_island_bridges_lounges: %d instanced actors, %d instances" % (len(self.q), total))
        bump("instances", total)
        bump("ism_actors", len(self.q))


B = Batch()


class Frame:
    """Local frame at (ox, oy, oz) turned by yaw: lx forward (over the water), ly to its left,
    lz up from oz. Boxes keep the frame yaw; z arguments are local offsets from oz."""

    def __init__(self, ox, oy, oz, yaw):
        self.ox, self.oy, self.oz, self.yaw = float(ox), float(oy), float(oz), yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.pt(lx, ly)
        return Frame(x, y, self.oz + dz, self.yaw + dyaw)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.pt(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        B.obox(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(lx1 - lx0), abs(ly1 - ly0),
               abs(z1 - z0), self.yaw)

    def obox(self, key, mat, lx, ly, z, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.pt(lx, ly)
        B.obox(key, mat, x, y, self.oz + z, sx, sy, sz, self.yaw + dyaw, pitch, roll)

    def cyl(self, key, mat, lx, ly, z0, z1, d, d2=None):
        x, y = self.pt(lx, ly)
        B.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, d, d2, self.yaw)

    def cone(self, key, mat, lx, ly, z, r, h, dyaw=0.0):
        x, y = self.pt(lx, ly)
        B.cone(key, mat, x, y, self.oz + z, r, h, self.yaw + dyaw)

    def seg(self, key, mat, lx0, ly0, lx1, ly1, z, thick=3.0, tall=3.0):
        """A horizontal bar from (lx0, ly0) to (lx1, ly1) at local height z, turned to its span."""
        x0, y0 = self.pt(lx0, ly0)
        x1, y1 = self.pt(lx1, ly1)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        B.obox(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + z,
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
        if z is None or z > WZ - 50.0:
            bump("seabed_fallback")
            z = SEA_FALLBACK
        SEABED[key] = z
    return SEABED[key]


# ------------------------------------------------------------------ site search
# Hard exclusion rectangles (x0, x1, y0, y1), each expanded past the built piece it protects:
# the two bay piers (tower_city_bay.py), the marina (job 29 bounds), the port search water
# (district_plan.PORT_SEARCH), job 392's pier boardwalk preferred ground (stem and T-head off
# the west deck at y 3400) and the four par_party_barges at their preferred centres; job 371's
# islands are tested ellipse-to-ellipse in check_candidate. city_clear still checks every real
# obstacle box on top of these; the rectangles refuse a whole footprint at once for a named reason.
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("job 392 boardwalk pier (preferred)", 6200.0, 13300.0, 1800.0, 5000.0),
    ("NEON TIDE barge (job 372)", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge (job 372)", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge (job 372)", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge (job 372)", 18400.0, 22600.0, 4300.0, 6700.0),
]

# Job 371's three islands at their preferred centres, as sand-base ellipses (centre x, centre y,
# base radii rx, ry axis-aligned there: Solstice yaw 0, Palmira yaw 270, Coraline yaw 90). The
# islet centre is tested ellipse-to-ellipse against these (their AABB corners would refuse clear
# water), and the root/bridge rects against the smaller dry-sand-plus-300 rects below; the real
# pisx_* boxes in city_clear remain the backstop wherever job 371 actually built.
PISX_PREF = [
    (15000.0, -5500.0, 3350.0, 2600.0),    # SOLSTICE CAY
    (20000.0, -1500.0, 2600.0, 3350.0),    # PALMIRA CAY
    (21500.0, 3500.0, 2600.0, 3350.0),     # CORALINE CAY
]
PISX_RECTS = [
    (11950.0, 18050.0, -7800.0, -3200.0),
    (16950.0, 23050.0, -3800.0, 800.0),
    (18450.0, 24550.0, 1200.0, 5800.0),
]

BASE_LX, BASE_LY = 1750.0, 2150.0     # islet sand-base ellipse radii (lx over water, ly along shore)
PLAT_LX, PLAT_LY = 900.0, 1250.0      # stone lounge platform radii
BRIDGE_HALF = 140.0                   # bridge deck half width (2.8 m walkway)

SHORES = {
    # shore: (deck-edge along-range lo, hi) in world along-shore cm
    "west": (-8500.0, 5200.0),        # west deck x 6500, y -9900..6500 (marina takes y >= 5700)
    "south": (7000.0, 23000.0),       # south deck y -9000, x 6500..24000
}

PLANS = [
    # key, shore, preferred along-shore anchor, island name, bar name
    ("shellback", "south", 10920.0, "SHELLBACK CAY", "SHELLBACK BAR"),
    ("lantern", "west", 4200.0, "LANTERN CAY", "LANTERN BAR"),
    ("heron", "west", -5600.0, "HERON CAY", "HERON BAR"),
]

ALONG_OFFSETS = (0.0, 600.0, -600.0, 1200.0, -1200.0, 1800.0, -1800.0, 2400.0, -2400.0,
                 3000.0, -3000.0, 3800.0, -3800.0, 4600.0, -4600.0, 5400.0, -5400.0,
                 6200.0, -6200.0, 7000.0, -7000.0)
OFFSHORE = (3200.0, 3800.0, 4500.0, 5200.0, 6500.0, 8000.0)   # islet centre off the deck edge, nearest first


def anchor_of(shore, along):
    """(x, y, yaw) of the deck-edge anchor: west deck faces east, south deck faces north."""
    if shore == "west":
        return 6500.0, along, 0.0
    return along, -9000.0, 90.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def in_shipping_lane(x, y):
    """city_ocean.py channel: heading 40 deg, half width 12 + falloff 10 deg, ramp from 40000 cm."""
    if math.hypot(x, y) < 40000.0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - 40.0 + 180.0) % 360.0 - 180.0)
    return d <= 22.0


def footprint_points(f, offshore):
    """Sample points over root, bridge and islet (keep-out and ship-channel tests)."""
    pts = [(-100.0, 0.0), (40.0, 0.0), (55.0, -430.0),
           (offshore * 0.5, 0.0), (offshore * 0.5, -BRIDGE_HALF), (offshore * 0.5, BRIDGE_HALF),
           (offshore - PLAT_LX, 0.0), (offshore, 0.0),
           (offshore, -PLAT_LY), (offshore, PLAT_LY),
           (offshore - BASE_LX, -BASE_LY), (offshore - BASE_LX, BASE_LY),
           (offshore + BASE_LX, -BASE_LY), (offshore + BASE_LX, BASE_LY)]
    return [f.pt(lx, ly) for (lx, ly) in pts]


def check_candidate(plan, along, offshore):
    """(True, deck_top_Bd) when a bridge to an islet at this anchor/offshore fits, else (False, why)."""
    key, shore = plan[0], plan[1]
    lo, hi = SHORES[shore]
    if not (lo <= along <= hi):
        return False, "anchor runs off the %s deck" % shore
    ax, ay, yaw = anchor_of(shore, along)
    probe = Frame(ax, ay, 0.0, yaw)
    samples = [(-300.0, 0.0), (-200.0, -300.0), (-200.0, 300.0),
               (-350.0, -550.0), (-350.0, 550.0)]
    zs = []
    for (lx, ly) in samples:
        x, y = probe.pt(lx, ly)
        z = CLEAR.ground(x, y, -3400.0)   # just above the deck, never from the sky
        if z is None:
            return False, "no deck ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 5.0 or not (DECK_G_HI[0] <= ghi <= DECK_G_HI[1]):
        return False, "root ground %.1f..%.1f is not the flat boardwalk deck" % (glo, ghi)
    bd = ghi + 10.0       # bridge/islet deck top: a 10 cm threshold over the traced deck
    f = Frame(ax, ay, bd, yaw)
    for (x, y) in footprint_points(f, offshore):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
        if in_shipping_lane(x, y):
            return False, "inside the north-east ship channel wedge at (%.0f, %.0f)" % (x, y)
    # Open water under the islet centre and the bridge mid-span.
    for (lx, ly, what) in ((offshore, 0.0, "islet"), (offshore * 0.5, 0.0, "bridge mid-span")):
        x, y = f.pt(lx, ly)
        zb = raw_seabed(x, y)
        if zb is None:
            log("candidate %s along %.0f offshore %.0f: no floor traced under %s, using the fallback depth"
                % (key, along, offshore, what))
        elif zb > WZ - 50.0:
            return False, "not open water under the %s (traced %.0f, water %.0f)" % (what, zb, WZ)
    # Hard exclusions for the other jobs' built pieces and waters (root, bridge and islet rects).
    subrects = [
        f.aabb(0.0, 80.0, -560.0, 190.0),
        f.aabb(0.0, offshore - PLAT_LX, -BRIDGE_HALF - 10.0, BRIDGE_HALF + 10.0),
        f.aabb(offshore - BASE_LX, offshore + BASE_LX, -BASE_LY, BASE_LY),
    ]
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        for r in subrects:
            if rects_overlap(r, (x0, x1, y0, y1)):
                return False, "footprint touches %s" % name
    for r in subrects[:2]:   # root and bridge rects against job 371's preferred island ground
        for pr in PISX_RECTS:
            if rects_overlap(r, pr):
                return False, "footprint touches a job 371 island (preferred ground)"
    icx, icy = f.pt(offshore, 0.0)
    irx, iry = (BASE_LX, BASE_LY) if yaw % 180.0 == 0.0 else (BASE_LY, BASE_LX)
    for (px, py, prx, pry) in PISX_PREF:
        if ((icx - px) / (irx + prx)) ** 2 + ((icy - py) / (iry + pry)) ** 2 < 1.0:
            return False, "islet ellipse touches a job 371 island (preferred centre)"
    # city_clear boxes: the root slab butts the coping east face (margin 0, the slab starts exactly
    # at lx 0); an inset copy of the bridge span with the usual 50 cm margin catches anything
    # standing close alongside. allow_water=True waives only the coarse bay-water plan rectangle.
    cx, cy = f.pt(offshore, 0.0)
    checks = [
        ("root slab", f.aabb(0.0, 80.0, -560.0, 190.0), bd - 70.0, bd + 2.0, 0.0),
        ("root sign", f.aabb(30.0, 90.0, -580.0, -280.0), bd, bd + 210.0, 0.0),
        ("bridge span", f.aabb(30.0, offshore - PLAT_LX, -BRIDGE_HALF - 10.0, BRIDGE_HALF + 10.0),
         bd - 80.0, bd + 130.0, 0.0),
        ("bridge near-miss", f.aabb(90.0, offshore - PLAT_LX - 60.0, -90.0, 90.0),
         bd - 80.0, bd + 130.0, 50.0),
        ("islet", (cx - BASE_LX, cx + BASE_LX, cy - BASE_LY, cy + BASE_LY)
         if yaw % 180.0 == 0.0 else f.aabb(offshore - BASE_LX, offshore + BASE_LX, -BASE_LY, BASE_LY),
         WZ - 250.0, bd + 750.0, 50.0),
    ]
    for (what, r, z0, z1, margin) in checks:
        if not CLEAR.is_clear(r[0], r[1], r[2], r[3], z0, z1, margin=margin,
                              what="candidate %s along %.0f offshore %.0f %s" % (key, along, offshore, what)):
            return False, "%s blocked (see skip line above)" % what
    return True, bd


# ------------------------------------------------------------------ small pieces (islet frame, lz from platform top)
def lantern(g, lx, ly):
    g.box("lantern_base", BLACK, lx - 14.0, lx + 14.0, ly - 14.0, ly + 14.0, 0.0, 6.0)
    g.box("lantern_glow", BULB, lx - 11.0, lx + 11.0, ly - 11.0, ly + 11.0, 6.0, 46.0)
    g.box("lantern_cap", BLACK, lx - 16.0, lx + 16.0, ly - 16.0, ly + 16.0, 46.0, 52.0)
    bump("lanterns")


def side_table(g, lx, ly):
    g.cyl("table_base", BLACK, lx, ly, 0.0, 6.0, 60.0)
    g.cyl("table_post", BLACK, lx, ly, 6.0, 54.0, 8.0)
    g.cyl("table_top", STONE, lx, ly, 54.0, 60.0, 70.0)
    g.cyl("table_bottle", GLASS_DARK, lx + 10.0, ly - 6.0, 60.0, 88.0, 9.0)
    for dy in (-18.0, 12.0):
        g.cyl("table_glass", GLASS_DARK, lx - 14.0, ly + dy, 60.0, 74.0, 7.0)
    bump("side_tables")


def umbrella(g, lx, ly):
    g.cyl("umbrella_base", CONCRETE, lx, ly, 0.0, 10.0, 90.0)
    g.cyl("umbrella_pole", STEEL, lx, ly, 0.0, 240.0, 7.0)
    g.cyl("umbrella_collar", BRONZE, lx, ly, 205.0, 212.0, 13.0)
    g.cone("umbrella_top", FABRIC, lx, ly, 249.0, 128.0, 46.0)
    g.cyl("umbrella_rim", FABRIC_SAGE, lx, ly, 223.0, 229.0, 257.0)
    g.cyl("umbrella_finial", WHITE, lx, ly, 271.0, 284.0, 6.0)
    bump("umbrellas")


def daybed(g, lx, ly, dyaw=0.0):
    h = g.sub(lx, ly, dyaw)
    h.box("bed_plinth", BLACK, -92.0, 92.0, -44.0, 44.0, 0.0, 8.0)
    for a in (-80.0, 80.0):
        for b in (-34.0, 34.0):
            h.box("bed_foot", BLACK, a - 4.0, a + 4.0, b - 4.0, b + 4.0, 8.0, 24.0)
    h.box("bed_base", CONCRETE, -110.0, 110.0, -55.0, 55.0, 24.0, 38.0)
    h.box("bed_mattress", FABRIC, -105.0, 105.0, -50.0, 50.0, 38.0, 56.0)
    h.box("bed_mattress_top", FABRIC, -100.0, 100.0, -46.0, 46.0, 56.0, 60.0)
    h.box("bed_head", CONCRETE, -110.0, -96.0, -55.0, 55.0, 24.0, 70.0)
    h.box("bed_head_cush", FABRIC_NAVY, -98.0, -88.0, -48.0, 48.0, 60.0, 74.0)
    h.box("bed_towel", WHITE, 10.0, 80.0, -35.0, 35.0, 60.0, 64.0)
    bump("daybeds")


def sofa(g, lx, ly, dyaw):
    h = g.sub(lx, ly, dyaw)
    for a in (-92.0, 92.0):
        for b in (-36.0, 36.0):
            h.box("sofa_leg", BLACK, a - 4.0, a + 4.0, b - 4.0, b + 4.0, 0.0, 12.0)
    h.box("sofa_base", CONCRETE, -110.0, 110.0, -42.0, 42.0, 12.0, 42.0)
    h.box("sofa_back", CONCRETE, -110.0, -92.0, -42.0, 42.0, 42.0, 110.0)
    for b in (-40.0, 40.0):
        h.box("sofa_arm", CONCRETE, -110.0, 110.0, b - 6.0, b + 6.0, 42.0, 74.0)
    h.box("sofa_cushion", FABRIC, -90.0, 100.0, -34.0, 34.0, 42.0, 62.0)
    h.box("sofa_cushion_top", FABRIC, -85.0, 95.0, -30.0, 30.0, 62.0, 66.0)
    h.box("sofa_pillow", FABRIC_NAVY, -88.0, -58.0, -30.0, -2.0, 66.0, 88.0)
    h.box("sofa_pillow_b", FABRIC_SAGE, -88.0, -58.0, 2.0, 30.0, 66.0, 88.0)
    bump("sofas")


def firepit(g, key, lx, ly):
    n = 12
    for k in range(n):
        a = 360.0 * k / n
        s = 0.9 + 0.12 * (k % 3)
        g.obox("fire_stone", STONE, lx + math.cos(math.radians(a)) * 92.0,
               ly + math.sin(math.radians(a)) * 92.0, 14.0 * s, 44.0,
               30.0, 28.0 * s, dyaw=a + 90.0)
    g.cyl("fire_bowl", BLACK, lx, ly, 0.0, 24.0, 132.0)
    g.cyl("fire_rim", STEEL, lx, ly, 24.0, 30.0, 138.0)
    g.cyl("fire_coal", BLACK, lx, ly, 30.0, 34.0, 104.0)
    for k in range(8):
        a = math.radians(45.0 * k)
        g.obox("fire_ember", BULB, lx + math.cos(a) * 36.0, ly + math.sin(a) * 36.0,
               36.0, 22.0, 14.0, 6.0, dyaw=45.0 * k)
    g.cone("fire_flame", BULB, lx, ly, 62.0, 22.0, 56.0)
    g.cone("fire_flame_b", BULB, lx + 6.0, ly - 4.0, 82.0, 10.0, 30.0)
    bump("firepits")
    light("fire_%s" % key, *g.pt(lx, ly), g.oz + 150.0, 45.0, 750.0, rgb=(255, 150, 80))


def palm_planter(g, rng, lx, ly, size=260.0):
    h, t = 60.0, 20.0
    x0, x1, y0, y1 = lx - size / 2.0, lx + size / 2.0, ly - size / 2.0, ly + size / 2.0
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                           (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        g.box("planter_wall", STONE, a0, a1, b0, b1, 0.0, h)
    g.box("planter_soil", SOIL, x0 + t, x1 - t, y0 + t, y1 - t, 0.0, h - 8.0)
    g.box("planter_coping", STONE, x0 - 4.0, x0 + t + 2.0, y0 - 4.0, y1 + 4.0, h, h + 5.0)
    g.box("planter_coping", STONE, x1 - t - 2.0, x1 + 4.0, y0 - 4.0, y1 + 4.0, h, h + 5.0)
    x, y = g.pt(lx, ly)
    B.mesh("palm", PALM, x, y, g.oz + h - 8.0, rng.uniform(0.0, 360.0), rng.uniform(0.8, 0.95))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x, y = g.pt(lx + sx * (size / 2.0 - 45.0), ly + sy * (size / 2.0 - 45.0))
            B.mesh("planter_shrub", SHRUB, x, y, g.oz + h - 8.0,
                   rng.uniform(0.0, 360.0), rng.uniform(0.45, 0.6))
    bump("palms")


def string_run(g, a, b, z):
    """One festoon span between two local points at height z: wire plus hanging bulbs."""
    g.seg("string_wire", BLACK, a[0], a[1], b[0], b[1], z, thick=2.0, tall=2.0)
    bump("string_wires")
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(ln / 140.0))
    for i in range(1, n):
        t = i / float(n)
        lx = a[0] + (b[0] - a[0]) * t
        ly = a[1] + (b[1] - a[1]) * t
        g.box("string_bulb", BULB, lx - 4.0, lx + 4.0, ly - 4.0, ly + 4.0, z - 13.0, z - 1.0)
        bump("string_bulbs")


def bottles(g, ly0, ly1, z, lx, n=6):
    """A row of lit bottles along ly on a shelf at lx, z (the bar back-bar pattern)."""
    mats = (BULB, GLASS_DARK, GLASS_DARK, BULB)
    for i in range(n):
        t = ly0 + (ly1 - ly0) * (i + 0.5) / n
        body = mats[i % len(mats)]
        h = 24.0 + 8.0 * (i % 3)
        g.cyl("bottle_body", body, lx, t, z, z + h - 8.0, 8.0)
        g.cyl("bottle_shoulder", GLASS_DARK, lx, t, z + h - 8.0, z + h - 3.0, 5.0)
        g.cyl("bottle_neck", GLASS_DARK, lx, t, z + h - 3.0, z + h, 3.0)
    bump("bottles", n)


def build_bar(g, rng, key, bar_name):
    """Bar kiosk on the shore-side of the platform, offset from the bridge landing (ly +180..680):
    counter with stools facing the lounge, back-bar shelves with lit bottles, layered canvas roof
    on four posts inside the platform ellipse."""
    # counter: plinth, body, front panel, stone top, bronze nosing, LED, foot rail and brackets
    g.box("bar_plinth", BLACK, -620.0, -400.0, 200.0, 740.0, 0.0, 10.0)
    g.box("bar_base", CONCRETE, -610.0, -410.0, 210.0, 730.0, 10.0, 100.0)
    g.box("bar_panel", TILE, -410.0, -408.0, 220.0, 720.0, 24.0, 92.0)
    g.box("bar_top", STONE, -630.0, -390.0, 190.0, 750.0, 100.0, 108.0)
    g.box("bar_edge", BRONZE, -390.0, -386.0, 190.0, 750.0, 100.0, 108.0)
    g.box("bar_led", BULB, -408.0, -405.0, 210.0, 730.0, 92.0, 100.0)
    g.seg("bar_foot", STEEL, -340.0, 240.0, -340.0, 700.0, 22.0, thick=6.0, tall=6.0)
    for sy in (300.0, 470.0, 640.0):
        g.seg("bar_foot_bracket", STEEL, -410.0, sy, -340.0, sy, 12.0, thick=4.0, tall=4.0)
    for sy in (300.0, 470.0, 640.0):
        g.cyl("bar_stool_seat", FABRIC_NAVY, -325.0, sy, 62.0, 72.0, 45.0)
        g.cyl("bar_stool_post", STEEL, -325.0, sy, 0.0, 62.0, 6.0)
        g.cyl("bar_stool_ring", STEEL, -325.0, sy, 20.0, 24.0, 26.0)
    for i in range(4):
        g.cyl("bar_glass", GLASS_DARK, -500.0 - i * 18.0, 300.0 + i * 110.0, 108.0, 124.0, 9.0)
    # back-bar: posts, glass backing, two shelves with lit bottles
    for sy in (220.0, 680.0):
        g.box("bar_shelf_post", BLACK, -730.0, -718.0, sy - 6.0, sy + 6.0, 0.0, 240.0)
    g.box("bar_shelf_glass", GLASS, -732.0, -730.0, 226.0, 674.0, 146.0, 230.0)
    for z in (140.0, 190.0):
        g.box("bar_shelf", CONCRETE, -730.0, -690.0, 226.0, 674.0, z, z + 6.0)
        bottles(g, 240.0, 700.0, z + 6.0, -710.0, n=6)
    # roof: front posts beside the counter top, layered canvas slabs, LED under the front edge
    for sy in (220.0, 680.0):
        g.box("bar_roof_post", BLACK, -384.0, -372.0, sy - 6.0, sy + 6.0, 0.0, 240.0)
    g.box("bar_roof", FABRIC, -750.0, -370.0, 180.0, 730.0, 240.0, 248.0)
    g.box("bar_roof_top", FABRIC_SAGE, -710.0, -410.0, 220.0, 690.0, 248.0, 254.0)
    g.box("bar_roof_led", BULB, -374.0, -372.0, 220.0, 690.0, 232.0, 240.0)
    x, y = g.pt(-368.0, 470.0)
    text("barsign_%s" % key, bar_name, x, y, g.oz + 205.0, g.yaw, 20.0)
    g.box("bar_sign_panel", BLACK, -378.0, -372.0, 330.0, 610.0, 185.0, 225.0)
    for sy in (365.0, 575.0):   # hangers from the panel top to the roof slab underside
        g.box("bar_sign_hanger", BRONZE, -377.0, -373.0, sy - 4.0, sy + 4.0, 225.0, 240.0)
    bump("bars")
    light("bar_%s" % key, *g.pt(-520.0, 470.0), g.oz + 220.0, 35.0, 700.0)


# ------------------------------------------------------------------ the islet
def build_islet_sand(g, rng, key):
    cx, cy = g.pt(0.0, 0.0)
    zb = seabed_at(cx, cy)
    # fill columns from below the seabed to under the sand base, in islet-frame cells
    step = 1000.0
    a, b = BASE_LX, BASE_LY
    nx, ny = int(a / step), int(b / step)
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            lx, ly = i * step, j * step
            if (lx / a) ** 2 + (ly / b) ** 2 > 1.0:
                continue
            ym = min(b, abs(ly) + step / 2.0)
            ax = a * math.sqrt(max(0.0, 1.0 - (ym / b) ** 2))
            x0 = max(lx - step / 2.0, -ax)
            x1 = min(lx + step / 2.0, ax)
            if x1 - x0 < 40.0:
                continue
            x, y = g.pt(lx, ly)
            g.box("islet_fill", CONCRETE, x0, x1, ly - step / 2.0, ly + step / 2.0,
                  seabed_at(x, y) - 100.0 - g.oz, WZ - 130.0 - g.oz)
            bump("fill_cells")
    # stepped sand tiers: base (below the waterline top), wet band, dry top
    g.cyl("sand_base", SAND, 0.0, 0.0, -210.0, -55.0, BASE_LX * 2.0, BASE_LY * 2.0)
    g.cyl("sand_wet", SAND, 0.0, 0.0, -70.0, -38.0, (BASE_LX - 150.0) * 2.0, (BASE_LY - 150.0) * 2.0)
    g.cyl("sand_dry", SAND, 0.0, 0.0, -50.0, -18.0, (BASE_LX - 300.0) * 2.0, (BASE_LY - 300.0) * 2.0)
    bump("sand_tiers", 3)
    # riprap ring at the waterline, embedded in the base tier edge
    n = 20
    for k in range(n):
        ang = 360.0 * k / n
        r = math.radians(ang)
        rr = 1.0 + rng.uniform(-0.05, 0.05)
        lx = math.cos(r) * (BASE_LX - 100.0) * rr
        ly = math.sin(r) * (BASE_LY - 100.0) * rr
        s = rng.uniform(0.85, 1.2)
        g.obox("sand_rock", ROCK, lx, ly, -45.0 + rng.uniform(-12.0, 12.0),
               380.0 * s, 240.0 * s, 150.0 * s, dyaw=ang + 90.0 + rng.uniform(-8.0, 8.0))
    bump("sand_rocks", n)
    log("islet %s sand: fill from seabed %.0f, tiers to platform %.0f (water %.0f)" % (key, zb, g.oz, WZ))


def build_islet_lounge(g, rng, plan):
    key, island_name, bar_name = plan[0], plan[3], plan[4]
    # two-step stone platform flush with the bridge deck (lower step proud 40 cm all round)
    g.cyl("platform_low", STONE, 0.0, 0.0, -70.0, -14.0, (PLAT_LX + 40.0) * 2.0, (PLAT_LY + 40.0) * 2.0)
    g.cyl("platform_top", CONCRETE, 0.0, 0.0, -14.0, 0.0, PLAT_LX * 2.0, PLAT_LY * 2.0)
    bump("platforms")
    # pergola over the fire seating: four posts, beams butt-jointed at the corners, slats on top
    for px in (-260.0, 260.0):
        for py in (-620.0, 620.0):
            g.box("pergola_post", BLACK, px - 8.0, px + 8.0, py - 8.0, py + 8.0, 0.0, 260.0)
    for py in (-620.0, 620.0):
        g.box("pergola_beam", BLACK, -300.0, 300.0, py - 7.0, py + 7.0, 260.0, 274.0)
    for px in (-260.0, 260.0):
        g.box("pergola_beam", BLACK, px - 7.0, px + 7.0, -613.0, 613.0, 260.0, 274.0)
    for i in range(7):
        lx = -260.0 + i * (520.0 / 6.0)
        g.box("pergola_slat", BLACK, lx - 7.0, lx + 7.0, -600.0, 600.0, 274.0, 280.0)
    bump("pergolas")
    firepit(g, key, 0.0, 0.0)
    sofa(g, 0.0, 430.0, -90.0)     # north sofa faces the fire (-ly)
    sofa(g, 0.0, -430.0, 90.0)     # south sofa faces the fire (+ly)
    side_table(g, 0.0, 215.0)
    side_table(g, 0.0, -215.0)
    side_table(g, 165.0, 430.0)
    side_table(g, -165.0, -430.0)
    daybed(g, 520.0, 380.0, 0.0)   # daybeds face out to sea (+lx), heads toward the fire
    daybed(g, 520.0, -380.0, 0.0)
    umbrella(g, 520.0, 0.0)
    string_run(g, (-260.0, -620.0), (-260.0, 620.0), 246.0)
    string_run(g, (260.0, -620.0), (260.0, 620.0), 246.0)
    build_bar(g, rng, key, bar_name)
    palm_planter(g, rng, 350.0, 850.0)
    palm_planter(g, rng, 350.0, -850.0)
    for (lx, ly) in ((-780.0, 260.0), (-780.0, -260.0), (770.0, 0.0)):
        lantern(g, lx, ly)
    # gantry name sign over the landing: posts either side of the bridge, panel overhead
    for py in (-230.0, 230.0):
        g.box("gantry_post", BLACK, -822.0, -814.0, py - 8.0, py + 8.0, 0.0, 255.0)
    g.box("gantry_panel", BLACK, -826.0, -818.0, -260.0, 260.0, 205.0, 255.0)
    g.box("gantry_cap", BRONZE, -830.0, -814.0, -266.0, 266.0, 255.0, 261.0)
    x, y = g.pt(-830.0, 0.0)
    text("gantry_%s_in" % key, island_name, x, y, g.oz + 230.0, g.yaw + 180.0, 20.0)
    x, y = g.pt(-812.0, 0.0)
    text("gantry_%s_out" % key, island_name, x, y, g.oz + 230.0, g.yaw, 20.0)
    bump("signs", 2)
    light("lounge_%s" % key, *g.pt(0.0, 0.0), g.oz + 230.0, 45.0, 850.0)
    bump("lounges")


# ------------------------------------------------------------------ the bridge
def build_bridge(f, offshore, plan, rng):
    key, island_name = plan[0], plan[3]
    lend = offshore - PLAT_LX
    # root landing slab at the deck edge (starts at lx 0, the coping east face, as the bay piers do)
    f.box("root_slab", STONE, 0.0, 80.0, -560.0, 190.0, -16.0, 0.0)
    f.box("root_nosing", STEEL, 0.0, 8.0, -560.0, 190.0, 0.0, 1.5)
    bump("root_slabs")
    # lit name sign beside the walkway on the slab, facing back to the beach (-lx)
    for py in (-520.0, -340.0):
        f.box("rootsign_post", BLACK, 56.0, 64.0, py - 4.0, py + 4.0, 0.0, 170.0)
    f.box("rootsign_panel", BLACK, 52.0, 58.0, -580.0, -280.0, 120.0, 170.0)
    f.box("rootsign_cap", BRONZE, 50.0, 60.0, -586.0, -274.0, 170.0, 176.0)
    x, y = f.pt(48.0, -430.0)
    text("rootsign_%s" % key, island_name, x, y, f.oz + 145.0, f.yaw + 180.0, 18.0)
    bump("signs")
    light("root_%s" % key, *f.pt(40.0, -430.0), f.oz + 190.0, 30.0, 600.0)
    # plank deck: dark substrate, ~20 cm boards in 3 m butt-jointed lengths, staggered joints
    f.box("deck_substrate", TILE, 80.0, lend, -132.0, 132.0, -14.0, -6.0)
    span_y = 280.0
    n_rows = 14
    pitch = span_y / n_rows
    bw = pitch - 2.0
    for i in range(n_rows):
        ly = -140.0 + (i + 0.5) * pitch
        start = 80.0 - (i % 3) * 110.0
        j = 0
        x = start
        while x < lend:
            s0, s1 = max(x, 80.0), min(x + 300.0, lend)
            if s1 - s0 >= 40.0:
                mat = TILE if (i * 3 + j) % 7 == 0 else CONCRETE
                f.box("deck_plank", mat, s0, s1, ly - bw / 2.0, ly + bw / 2.0, -6.0, 0.0)
                bump("deck_planks")
            x += 302.0
            j += 1
    for s in (-1.0, 1.0):
        f.box("deck_fascia", STEEL, 80.0, lend, s * 140.0, s * 146.0, -14.0, -2.0)
    bump("bridges")
    # piles to the traced seabed, caps butt under the substrate, cross braces between pile pairs
    piles = []
    px = 200.0
    while px < lend - 80.0:
        piles.append(px)
        px += 400.0
    for i, lx in enumerate(piles):
        for s in (-1.0, 1.0):
            x, y = f.pt(lx, s * 95.0)
            zb = seabed_at(x, y) - 80.0 - f.oz
            f.cyl("bridge_pile", STEEL, lx, s * 95.0, zb, -30.0, 36.0)
            bump("bridge_piles")
        f.box("pile_cap", STEEL, lx - 18.0, lx + 18.0, -140.0, 140.0, -30.0, -14.0)
        if i % 2 == 0:
            f.box("pile_brace", STEEL, lx - 4.0, lx + 4.0, -77.0, 77.0, -105.0, -95.0)
            bump("pile_braces")
    # glass railings: posts, top rail, glazing panels seated in a bottom shoe, opening at both ends
    n = max(1, int(round((lend - 160.0) / 170.0)))
    posts = [120.0 + (lend - 160.0) * k / n for k in range(n + 1)]
    posts[-1] = lend - 40.0
    for s in (-1.0, 1.0):
        ly = s * 128.0
        for lx in posts:
            f.box("rail_post", STEEL, lx - 2.5, lx + 2.5, ly - 2.5, ly + 2.5, 0.0, 103.0)
        f.box("rail_top", STEEL, 120.0, lend - 40.0, ly - 3.0, ly + 3.0, 103.0, 108.0)
        for k in range(n):
            cx = (posts[k] + posts[k + 1]) / 2.0
            ln = posts[k + 1] - posts[k] - 5.0
            f.box("rail_glass", GLASS_DARK, cx - ln / 2.0, cx + ln / 2.0, ly - 0.6, ly + 0.6, 8.0, 103.0)
            f.box("rail_shoe", STEEL, cx - ln / 2.0, cx + ln / 2.0, ly - 3.0, ly + 3.0, 0.0, 8.0)
        bump("rail_runs")
    bump("rail_posts", 2 * len(posts))


def build_site(plan):
    key, shore, pref_along, island_name = plan[0], plan[1], plan[2], plan[3]
    seen = set()
    tried = 0
    for off in ALONG_OFFSETS:
        along = pref_along + off
        for offshore in OFFSHORE:
            if (along, offshore) in seen:
                continue
            seen.add((along, offshore))
            tried += 1
            if tried > 96:
                break
            ok, info = check_candidate(plan, along, offshore)
            if not ok:
                bump("candidates_rejected")
                continue
            bd = info
            ax, ay, yaw = anchor_of(shore, along)
            f = Frame(ax, ay, bd, yaw)
            g = f.sub(offshore, 0.0)
            rng = random.Random(915000 + int(abs(ax)) + int(abs(ay)) + int(offshore))
            log("%s (%s) at anchor along %.0f offshore %.0f: bridge deck top %.1f, islet centre (%.0f, %.0f)"
                % (island_name, key, along, offshore, bd, g.ox, g.oy))
            build_islet_sand(g, rng, key)
            build_bridge(f, offshore, plan, rng)
            build_islet_lounge(g, rng, plan)
            # claim root, bridge and islet so later sites keep clear of this one
            CLEAR.claim(*(f.aabb(0.0, 80.0, -560.0, 190.0) + (bd - 70.0, bd + 210.0)))
            bx0, bx1, by0, by1 = f.aabb(0.0, offshore - PLAT_LX, -BRIDGE_HALF, BRIDGE_HALF)
            CLEAR.claim(bx0, bx1, by0, by1, WZ - 200.0, bd + 150.0)
            ix0, ix1, iy0, iy1 = f.aabb(offshore - BASE_LX, offshore + BASE_LX, -BASE_LY, BASE_LY)
            CLEAR.claim(ix0, ix1, iy0, iy1, WZ - 250.0, bd + 750.0)
            bump("bridges_built")
            bump("candidates_tried", tried)
            return True
        if tried > 96:
            break
    bump("candidates_tried", tried)
    log("ERROR: no clear candidate for %s (%s) after %d tries; that bridge is skipped this run"
        % (island_name, key, tried))
    bump("bridges_skipped")
    return False


# ------------------------------------------------------------------ spawn
def spawn_texts():
    mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        try:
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
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("signs: %d lit invented-name text signs" % len(TEXTS))
    bump("texts", len(TEXTS))


def spawn_lights():
    n = 0
    for (label, x, y, z, inten, radius, rgb) in LIGHTS:
        try:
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
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    log("lights: %d warm point lights (no shadows)" % n)
    bump("lights_spawned", n)


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    for path in (SAND, ROCK, STONE, CONCRETE, GLASS, GLASS_DARK, BLACK, STEEL, BULB, WHITE,
                 SOIL, TILE, FABRIC, FABRIC_SAGE, FABRIC_NAVY, BRONZE, PALM, SHRUB):
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("missing reused asset: %s" % path)
        M[path] = mat
    log("reused %d existing meshes/materials, no new assets made" % len(M))
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("removed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)" % (removed, P, P))
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    built = []
    for plan in PLANS:
        if build_site(plan):
            built.append(plan[3])
    if len(built) < 2:
        log("ERROR: only %d bridge(s) built (%s); job 915 asks for walkways to small islets (plural)"
            % (len(built), ", ".join(built) or "none"))
    B.flush()
    spawn_texts()
    spawn_lights()
    log("bridges built (%d): %s" % (len(built), ", ".join(built) or "none"))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden; nothing removed except %s* actors from the previous run; the bay rail crossing "
        "each root is left for the PC to gate (the accepted pier/boardwalk root), this script touches "
        "nothing existing there" % P)


try:
    run()
except Exception:
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PIBIX " + " | ".join(L))
except Exception:
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:
    pass
