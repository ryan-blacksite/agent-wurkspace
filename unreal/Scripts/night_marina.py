"""335. night_marina (prefix nl335x_, folder City/Night/Marina).

Job (unreal/Jobs/SWARM.md, table row 335): "Night lights for the marina and bay front: string lights
over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots".
Section "Wonders and night lights (327-338)": festoon strings between posts or buildings over patios
and terraces, uplights at the foot of palms and trees, lit edges on pools and water features, lanterns
on paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Lights
cast no shadows, and at most 150 real light actors; the rest is emissive.

Where (runtime-checked, nothing built blind): the marina (job 29 city_marina.py, prefix marx_: fixed
landing x 6510..7200 y 5700..8200 deck top -3690; floating walkway x 7202..16202 y 7800..8200 deck top
-3705; six finger piers y 8202..10000; fuel dock x 16204..17404 y 7600..8400; superyacht quay
x 6750..17248 y 11400..11800) and its hangout layer (job 270 hang_marina.py, prefix hmrx_: the SUNSET
DECK pontoon x 17406..19606 y 7520..8480 deck top -3705, the landing lounge strip, the promenade patio
stretches on the west deck x 5600..6440 y -7950..4950 and north deck y 5600..6440, paving top -3698.6,
and the north-pad harbour-walk patios x 8500..9000 y 26600..37200, walk top -3723). Every candidate
spot is traced to its known deck level (within 60 cm) and clearance-checked before anything is placed;
anything else is skipped and logged.

What it builds (all additive; never touches another job's actors):
- lit deck-edge strips along the walkway, finger, fuel-dock, quay, landing and sunset deck edges
  (the marina answer to "lit pool edges"): a slim dark housing channel on the deck with a warm
  emissive lens in it;
- bollard lanterns along the landing, walkway, promenade strips and harbour walk: a turned dark
  base and pole, a warm glass head with a lit bulb inside, four cage bars and a stepped drip cap;
  a real warm point light on every fourth bollard only;
- in-ground uplight cans (steel can, trim ring and lit lens) at deck level where the
  promenade/landing/quay planting and palms stand; emissive only;
- festoon strands (two turned posts with collars and eyelets, a sagging wire, a steel socket and a
  warm bulb hanging under every ~90 cm of wire) over the landing lounge, the sunset deck, the
  promenade strips and the harbour-walk patios; one real warm point light per strand;
- glow pylons (stepped plinth, dark totem, a framed warm face panel, a light slot under a proud
  cap) marking the gangway head, fuel dock, quay west end, sunset-deck entrance and promenade
  stretch ends; emissive only (no faces are added onto other jobs' walls, so nothing can sit
  coplanar with existing glass).

Real lights: about two dozen warm shadowless points (bollards + festoon middles), far under the 150
cap, at the levels hang_marina's own patio lights use (550-650 cd). Everything else glows from
emissive materials. Turned assemblies of the engine shapes (Cube/Cylinder/Sphere, 100 cm at scale
1, centred) - the Content kit has no bollard/festoon/uplight mesh to reuse - with existing
materials only, every path checked under unreal/Content on this branch and loaded before anything
is destroyed, so a missing material stops the run with the old build intact and creates no assets.

Photoreal pass (job 501, pass_night_marina): edits this script in place, same prefix nl335x_, same
folder City/Night/Marina. The spots and the real light positions stay as the 335 pass chose them,
except where a spot could never build (its own earlier claim, or another job's fixture, was in the
way) - those moves are listed at the end and logged here. What changed:
  1. P1: materials were made/overwritten after the old nl335x_ actors were destroyed, so a missing
     or failed material left nothing built. Existing materials are now loaded first and a missing
     one stops the run before anything is destroyed; no assets are created.
  2. P1: the festoon wire pitch sign was inverted, so each segment tilted against the sag instead
     of along it. It is the plain acos(dz/span) form the 448/449 night passes settled on.
  3. P1: a festoon was checked as one ground-to-top box over its whole rectangle, so a bollard
     beside a post, an uplight can under the wire or the strip's own midpoint uplight rejected the
     whole strand. Posts are now checked as their own small footprints (margin 15 cm on a claim
     box already sized to the 20 cm base flange; hang_marina checks its own festoon posts at a
     5 cm margin in these same places) and the wire corridor is checked in short boxes at wire
     height along the catenary. Claims match: post boxes full height, corridor box at wire height.
  4. P1: several pylons stood 50-80 cm from a bollard or uplight this same run had just claimed, so
     the default 50 cm margin always rejected them. They are moved 200-330 cm along the same edge
     (fuel, quay, promB, promC, harbS, harbN below), and the pylon check now uses margin 15 cm on
     its 50 cm claim box (the plinth is 38 cm across), like the post checks.
  5. P1: three edge strips ran through existing fixtures and were lost whole: the walkway strips
     through each segment's lamp post (y 7840), the finger strips through the power pedestals
     (y 8305-8337), and the one 23 m landing strip through the harbourmaster kiosk (x 6800-7120).
     The walkway strips now break either side of each lamp, the finger strips start north of the
     pedestals in two pieces, and the landing strip is three pieces clear of the kiosk.
  6. P2: bollard heads were solid emissive cubes with caps floating 0.5 cm over them. The bollard
     is now a turned assembly (cast flange bedded 2 cm into the deck, body, waist, collar, glass
     head with the lit bulb inside, cage bars, stepped drip cap, finial), same spot, same 110 cm
     light height, glass in M_RB_Lantern and cap in M_Lifex_BollardCap.
  7. P2: festoon posts were plain 5 cm cylinders ending in a steel ball, and the bulbs were bare
     6 cm spheres centred on the wire, 7 to a strand however long. Posts are now turned (flange,
     body, waist, mid and top collars, eyelet at the same 260 cm tie point, finial bulb) and each
     bulb hangs from a steel socket under the wire every ~90 cm.
  8. P2: uplight lenses floated 0.5 cm over their rims and pylons were plain cubes with a glowing
     lid floating 0.5 cm over the top. Uplights are steel cans with trim rings and butted lenses;
     pylons have a stepped plinth, a frame of bars round the face panel, and a light slot butted
     between body and cap. Every base is bedded 1-2 cm into its deck instead of floating 0.5 cm.
  9. P2: the west promenade strands crossed hang_marina's own west-edge festoon strand (x 5985) at
     the same height - the wires would have intersected, and clearance rejected them. They now run
     along the west strip at x 5700, posts 800 cm apart centred on the same patio stretches
     (promA-D below), clear of hang_marina's posts, planters and sign (x >= 5942). The sunset
     deck's second strand crossed hang_marina's lx 1450 strand the same way; it now runs west of
     it, parallel to the first sunset strand.
Moves (each logged in the site lists): walkway/finger/landing edge strips as in 5; uplight sunset0
(17500,7620) -> (17900,7580) (28 cm from bollard sunset0, always rejected by its claim); festoon promA
(5700,-7050)-(6050,-7050) -> (5700,-7300)-(5700,-6500), promB -> (5700,-3350)-(5700,-2550),
promC -> (5700,-550)-(5700,250), promD -> (5700,3200)-(5700,4000), sunset1 (18600,8300)-(19400,8300)
-> (17800,8300)-(18600,8300) (its light follows the midpoint); pylons fuel (16260,7740) ->
(16520,7740), quay (6900,11540) -> (7150,11540), promB (5630,-2850) -> (5630,-3200), promC
(5630,-50) -> (5630,-450), harbS (8880,26650) -> (8880,26850), harbN (8880,37150) -> (8880,36950).
No new assets, no new level edits, no people, no brands, no browns.

Run in the live editor (PC session only): py "Scripts/night_marina.py"
Log: night_marina.txt next to this script. Safe to re-run: destroys every nl335x_* actor first.
Units are cm, z is up, +x toward the bay, +y north.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "nl335x_"
FOLDER = "City/Night/Marina"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

LAND_Z = -3690.0    # city_marina fixed landing deck top
DECK_Z = -3705.0    # city_marina floating pontoon deck top (walkway, fingers, fuel, quay, sunset deck)
PROM_Z = -3698.6    # out_promenade paving top on the west/north decks
PAD_Z = -3723.0     # north-pad harbour-walk top
TRACE_TOL = 60.0    # traced ground must be within this of the expected deck, else skip
MAX_LIGHTS = 150    # hard cap from the night-lights section
POST_HALF = 14.0    # claim half-width of a festoon post (its 20 cm base flange + 4)
BOL_HALF = 12.0     # claim half-width of a bollard lantern (its 19 cm flange + 2.5)
UP_HALF = 10.0      # claim half-width of an uplight can (its 16.8 cm trim ring + 1.6)
PYL_HALF = 25.0     # claim half-width of a glow pylon (its 38 cm plinth + 6)
SMALL_MARGIN = 15.0  # check margin for the small fixtures above: their claim boxes are already
                     # sized to the fixture, and the scan boxes are the pieces' true bounds
                     # (hang_marina checks its festoon posts in these same places at margin 5)

L = []
CNT = {}
LIGHT_Q = []        # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[nl335x] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ transforms + instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def _flag_ism(mat):
    """Flag the material's base as usable on instanced static meshes (once per base material)."""
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is None or base.get_path_name() in _flagged:
        return
    _flagged.add(base.get_path_name())
    try:
        unreal.MaterialEditingLibrary.set_base_material_usage(
            base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as ex:  # noqa: BLE001
        log("material %s: ISM usage not flagged (%s)" % (base.get_name(), ex))


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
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
        _flag_ism(mat)
    for t in transforms:
        comp.add_instance(t)
    try:
        comp.set_editor_property("cast_shadow", bool(shadow))
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        if a.root_component is not None:
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + "/Parts")
    return a


class Batch:
    """Queues (part key -> mesh + material + transforms); flushes to one ISM actor per key."""

    def __init__(self):
        self.q = {}
        self.mesh_of = {}
        self.mat_of = {}

    def add(self, key, mesh, mat, t, shadow=True):
        if key in self.q and (self.mesh_of[key] != mesh or self.mat_of[key] != mat):
            raise ValueError("nl335x part %s mixes meshes/materials" % key)
        self.mesh_of[key] = mesh
        self.mat_of[key] = mat
        self.q.setdefault(key, []).append((t, shadow))

    def flush(self):
        actors, inst = 0, 0
        for key in sorted(self.q):
            with_shadow = [t for t, s in self.q[key] if s]
            no_shadow = [t for t, s in self.q[key] if not s]
            if with_shadow:
                ism_actor(P + key, self.mesh_of[key], self.mat_of[key], with_shadow, shadow=True)
                actors += 1
                inst += len(with_shadow)
            if no_shadow:
                ism_actor(P + key + "_glow", self.mesh_of[key], self.mat_of[key], no_shadow, shadow=False)
                actors += 1
                inst += len(no_shadow)
        self.q.clear()
        return actors, inst


# ------------------------------------------------------------------ materials
MAT = {}

# Existing materials only (RULES checklist item 8: every path checked under unreal/Content on this
# branch). Loaded in run() before anything is destroyed, so a missing one stops the run cleanly.
MAT_PATHS = {
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "uplens": "/Game/City/StreetLife/M_Lifex_UplightLens",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "collar": "/Game/City/StreetLife/M_Lifex_PoleCollar",
    "bollcap": "/Game/City/StreetLife/M_Lifex_BollardCap",
    "strip": "/Game/City/Storefronts/MI/MI_SF_WarmStrip",
    "disc": "/Game/City/Storefronts/MI/MI_SF_WarmDisc",
    "lantern": "/Game/City/RealBuildings/M_RB_Lantern",
}


def build_materials():
    for key, path in sorted(MAT_PATHS.items()):
        mat = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if mat is None:
            raise RuntimeError("material %s missing at %s (nothing destroyed)" % (key, path))
        MAT[key] = mat
        bump("materials_reused")
    log("materials: %d existing assets loaded, none created" % len(MAT))


# ------------------------------------------------------------------ fixture piece helpers
def cyl_z(bt, key, mesh, mat, x, y, z0, z1, r, shadow=True):
    """A vertical cylinder from z0 to z1, radius r cm (the engine cylinder is 100 across, 100 tall, centred)."""
    h = z1 - z0
    if h < 0.5 or r < 0.3:
        return
    bt.add(key, mesh, mat,
           xform(x, y, (z0 + z1) / 2.0, sx=r / 50.0, sy=r / 50.0, sz=h / 100.0), shadow=shadow)


def box_c(bt, key, mesh, mat, x, y, zc, sx, sy, sz, yaw=0.0, shadow=True):
    """A box sx by sy by sz cm centred at zc (the engine cube is 100 cm across, centred)."""
    if min(sx, sy, sz) < 0.5:
        return
    bt.add(key, mesh, mat,
           xform(x, y, zc, yaw=yaw, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow=shadow)


def sph_r(bt, key, mesh, mat, x, y, zc, r, shadow=False):
    """A sphere of radius r cm centred at zc (the engine sphere is 100 cm across, centred)."""
    if r < 0.3:
        return
    bt.add(key, mesh, mat,
           xform(x, y, zc, sx=r / 50.0, sy=r / 50.0, sz=r / 50.0), shadow=shadow)


def local_xy(x, y, yaw, lx, ly):
    """World x, y of a local offset (lx forward, ly left) on an object at (x, y) turned yaw degrees."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ spot checks
def deck_ok(clear, x, y, expect, what):
    """Traced ground at x, y, or None (logged) when it is missing or not the expected deck."""
    z = clear.ground(x, y, z_top=expect + 6000.0)
    if z is None:
        log("skip %s: no ground at (%.0f, %.0f)" % (what, x, y))
        return None
    if abs(z - expect) > TRACE_TOL:
        log("skip %s: ground %.0f, expected deck %.0f at (%.0f, %.0f)" % (what, z, expect, x, y))
        return None
    return z


# ------------------------------------------------------------------ builders (all sizes in cm, engine shapes centred)
def edge_strip(bt, clear, x0, x1, y0, y1, deck, tag):
    """Recessed deck-edge light: a dark housing channel bedded into the deck edge with a warm
    emissive lens butted on top of it (housing top 1.1, lens 1.1-2.5 over the deck)."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    z = deck_ok(clear, cx, cy, deck, "edge strip " + tag)
    if z is None:
        return False
    lx, ly = abs(x1 - x0), abs(y1 - y0)
    if not clear.is_clear(x0, x1, y0, y1, z, z + 8.0, margin=10.0, what="edge strip " + tag):
        return False
    yaw = 0.0 if lx >= ly else 90.0
    length = max(lx, ly)
    # local x runs along the strip (yaw turns it onto y for the north-south strips); the housing
    # is exactly the checked 8 cm footprint, the 6 cm lens centred in it
    box_c(bt, "edge_house", CUBE, MAT["black"], cx, cy, z + 0.3, length, 8.0, 1.6, yaw=yaw, shadow=True)
    box_c(bt, "edge_lens", CUBE, MAT["strip"], cx, cy, z + 1.8, length, 6.0, 1.4, yaw=yaw, shadow=False)
    clear.claim(x0, x1, y0, y1, z, z + 8.0)
    bump("edge_strips")
    return True


def bollard(bt, clear, x, y, deck, tag, with_light):
    """Lantern bollard (~108 cm): turned cast base bedded into the deck, slim pole with a collar,
    a warm glass head with the lit bulb inside and four cage bars, stepped drip cap and finial.
    A real light only when asked, at the same height as before (110 cm, just over the finial)."""
    z = deck_ok(clear, x, y, deck, "bollard " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - BOL_HALF, x + BOL_HALF, y - BOL_HALF, y + BOL_HALF, z, z + 110.0,
                           what="bollard " + tag):
        return False
    cyl_z(bt, "bol_base", CYL, MAT["black"], x, y, z - 2.0, z + 4.0, 9.5)    # cast flange, bedded in
    cyl_z(bt, "bol_base", CYL, MAT["black"], x, y, z + 4.0, z + 16.0, 7.0)   # base body
    cyl_z(bt, "bol_base", CYL, MAT["black"], x, y, z + 16.0, z + 22.0, 5.0)  # waist
    cyl_z(bt, "bol_base", CYL, MAT["black"], x, y, z + 22.0, z + 28.0, 6.4)  # base cap
    cyl_z(bt, "bol_post", CYL, MAT["black"], x, y, z + 26.0, z + 62.0, 3.0)  # pole
    cyl_z(bt, "bol_collar", CYL, MAT["collar"], x, y, z + 60.0, z + 65.0, 3.8)
    cyl_z(bt, "bol_cap", CYL, MAT["bollcap"], x, y, z + 62.0, z + 68.0, 8.2)   # bottom ring of the head
    cyl_z(bt, "bol_glass", CYL, MAT["lantern"], x, y, z + 67.5, z + 94.0, 7.2, shadow=False)
    sph_r(bt, "bol_bulb", SPHERE, MAT["bulb"], x, y, z + 81.0, 2.9)           # lit bulb inside the glass
    for k in range(4):                                                        # cage bars round the glass
        a = math.radians(45.0 + k * 90.0)
        box_c(bt, "bol_cage", CUBE, MAT["black"],
              x + math.cos(a) * 7.6, y + math.sin(a) * 7.6, z + 81.0, 1.4, 1.4, 28.0)
    cyl_z(bt, "bol_cap", CYL, MAT["bollcap"], x, y, z + 94.0, z + 98.5, 8.6)   # drip cap
    cyl_z(bt, "bol_cap", CYL, MAT["bollcap"], x, y, z + 98.5, z + 102.0, 7.2)
    cyl_z(bt, "bol_cap", CYL, MAT["bollcap"], x, y, z + 102.0, z + 105.0, 5.2)
    sph_r(bt, "bol_finial", SPHERE, MAT["bulb"], x, y, z + 106.0, 2.0)
    if with_light:
        LIGHT_Q.append(("bol_%s" % tag, x, y, z + 110.0, 500.0, 900.0))
    clear.claim(x - BOL_HALF, x + BOL_HALF, y - BOL_HALF, y + BOL_HALF, z, z + 110.0)
    bump("bollards")
    return True


def uplight(bt, clear, x, y, deck, tag):
    """In-ground uplight can at a palm/planter foot: steel can bedded into the deck, trim ring,
    lit lens butted into the ring. Emissive only."""
    z = deck_ok(clear, x, y, deck, "uplight " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - UP_HALF, x + UP_HALF, y - UP_HALF, y + UP_HALF, z, z + 14.0, margin=5.0,
                           what="uplight " + tag):
        return False
    cyl_z(bt, "up_can", CYL, MAT["steel"], x, y, z - 2.0, z + 9.0, 7.2)       # can, bedded in
    cyl_z(bt, "up_can", CYL, MAT["steel"], x, y, z + 8.5, z + 11.0, 8.4)      # trim ring
    cyl_z(bt, "up_lens", CYL, MAT["uplens"], x, y, z + 10.5, z + 13.0, 5.8, shadow=False)
    clear.claim(x - UP_HALF, x + UP_HALF, y - UP_HALF, y + UP_HALF, z, z + 14.0)
    bump("uplights")
    return True


def festoon(bt, clear, x0, y0, x1, y1, deck, tag):
    """Two turned 260 cm posts + a sagging wire with a socket and bulb hanging under every ~90 cm
    of wire + one warm light in the middle. The posts are checked as their own footprints and the
    wire corridor in short boxes at wire height, so pieces standing beside a post or under the
    wire (a bollard, an uplight can) do not reject the whole strand."""
    z0 = deck_ok(clear, x0, y0, deck, "festoon post A " + tag)
    z1 = deck_ok(clear, x1, y1, deck, "festoon post B " + tag)
    if z0 is None or z1 is None:
        return False
    if abs(z0 - z1) > TRACE_TOL:
        log("skip festoon %s: deck steps %.0f between posts" % (tag, abs(z0 - z1)))
        return False
    z = min(z0, z1)
    top = z + 260.0
    span = math.hypot(x1 - x0, y1 - y0)
    if span < 300.0 or span > 2400.0:
        log("skip festoon %s: span %.0f out of range" % (tag, span))
        return False
    for px, py in ((x0, y0), (x1, y1)):
        if not clear.is_clear(px - POST_HALF, px + POST_HALF, py - POST_HALF, py + POST_HALF,
                               z, top + 10.0, margin=SMALL_MARGIN, what="festoon post " + tag):
            return False
    # the hanging wire's corridor (bulbs under it), checked along the catenary at wire height
    sag_max = 45.0
    for i in range(1, 8):
        f = i / 8.0
        wx = x0 + (x1 - x0) * f
        wy = y0 + (y1 - y0) * f
        wz = top - sag_max * 4.0 * f * (1.0 - f)
        if not clear.is_clear(wx - 20.0, wx + 20.0, wy - 20.0, wy + 20.0, wz - 95.0, wz + 15.0,
                               margin=25.0):
            log("skip festoon %s: wire corridor blocked near (%.0f, %.0f)" % (tag, wx, wy))
            return False
    for px, py in ((x0, y0), (x1, y1)):
        cyl_z(bt, "fest_base", CYL, MAT["black"], px, py, z - 2.0, z + 5.0, 10.0)    # flange, bedded in
        cyl_z(bt, "fest_base", CYL, MAT["black"], px, py, z + 5.0, z + 17.0, 6.8)    # base body
        cyl_z(bt, "fest_base", CYL, MAT["black"], px, py, z + 17.0, z + 23.0, 4.8)   # waist
        cyl_z(bt, "fest_base", CYL, MAT["black"], px, py, z + 23.0, z + 29.0, 6.2)   # base cap
        cyl_z(bt, "fest_post", CYL, MAT["black"], px, py, z + 27.0, z + 140.0, 2.9)  # lower pole
        cyl_z(bt, "fest_post", CYL, MAT["black"], px, py, z + 138.0, z + 248.0, 2.5)  # upper pole
        cyl_z(bt, "fest_collar", CYL, MAT["collar"], px, py, z + 136.0, z + 142.0, 3.6)
        cyl_z(bt, "fest_collar", CYL, MAT["collar"], px, py, z + 244.0, z + 252.0, 4.0)  # top collar
        cyl_z(bt, "fest_post", CYL, MAT["black"], px, py, z + 252.0, z + 258.0, 1.7)  # hook stub
        cyl_z(bt, "fest_collar", CYL, MAT["collar"], px, py, z + 254.0, z + 260.0, 3.4)  # eyelet
        sph_r(bt, "fest_finial", SPHERE, MAT["bulb"], px, py, top + 1.5, 2.0)
    # wire points: both post tops (the eyelets) plus the bulb points (sagging catenary between)
    n = max(3, int(math.ceil(span / 90.0)))
    pts = [(x0, y0, top)]
    for i in range(1, n):
        f = i / float(n)
        sag = sag_max * 4.0 * f * (1.0 - f)
        wx, wy, wz = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, top - sag
        pts.append((wx, wy, wz))
        cyl_z(bt, "fest_sock", CYL, MAT["steel"], wx, wy, wz - 7.5, wz - 0.5, 1.2, shadow=False)
        sph_r(bt, "fest_bulb", SPHERE, MAT["bulb"], wx, wy, wz - 10.0, 2.8)
    pts.append((x1, y1, top))
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        mx, my, mz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0
        seg = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        if seg < 1.0:
            continue
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        # the engine cylinder's long axis is +z: pitch it by acos(dz/seg) so +z turns onto the
        # segment's direction (the original negated pitch tilted segments against the sag)
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, (bz - az) / seg))))
        bt.add("fest_wire", CYL, MAT["wire"],
               xform(mx, my, mz, yaw=yaw, sx=0.010, sy=0.010, sz=seg / 100.0,
                     pitch=pitch), shadow=False)
    LIGHT_Q.append(("fest_%s" % tag, (x0 + x1) / 2.0, (y0 + y1) / 2.0, top - 30.0, 650.0, 1200.0))
    for px, py in ((x0, y0), (x1, y1)):
        clear.claim(px - POST_HALF, px + POST_HALF, py - POST_HALF, py + POST_HALF, z, top + 10.0)
    clear.claim(min(x0, x1) - 20, max(x0, x1) + 20, min(y0, y1) - 20, max(y0, y1) + 20,
                top - sag_max - 20.0, top + 10.0)
    bump("festoons")
    return True


def pylon(bt, clear, x, y, deck, yaw, tag):
    """Glow pylon (~217 cm): stepped plinth bedded into the deck, dark totem, a warm face panel
    in a frame of bars toward the walkway, a light slot butted under a proud cap. Emissive only.
    Every piece butts the next (plinth 5, step 5-10, body 10-208, slot 208-211, cap 211-215)."""
    z = deck_ok(clear, x, y, deck, "pylon " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - PYL_HALF, x + PYL_HALF, y - PYL_HALF, y + PYL_HALF, z, z + 230.0,
                           margin=SMALL_MARGIN, what="pylon " + tag):
        return False
    box_c(bt, "py_plinth", CUBE, MAT["black"], x, y, z + 2.0, 38.0, 38.0, 6.0, yaw=yaw)
    box_c(bt, "py_plinth", CUBE, MAT["black"], x, y, z + 7.5, 34.0, 34.0, 5.0, yaw=yaw)
    box_c(bt, "py_body", CUBE, MAT["black"], x, y, z + 109.0, 28.0, 28.0, 198.0, yaw=yaw)
    fx, fy = local_xy(x, y, yaw, 15.0, 0.0)
    box_c(bt, "py_face", CUBE, MAT["disc"], fx, fy, z + 148.0, 2.0, 22.0, 80.0, yaw=yaw, shadow=False)
    for ly in (-11.5, 11.5):
        bx, by = local_xy(x, y, yaw, 15.5, ly)
        box_c(bt, "py_frame", CUBE, MAT["black"], bx, by, z + 148.0, 1.4, 3.0, 88.0, yaw=yaw)
    for lz in (106.5, 189.5):
        bx, by = local_xy(x, y, yaw, 15.5, 0.0)
        box_c(bt, "py_frame", CUBE, MAT["black"], bx, by, z + lz, 1.4, 26.0, 3.0, yaw=yaw)
    box_c(bt, "py_slot", CUBE, MAT["strip"], x, y, z + 209.5, 30.0, 30.0, 3.0, yaw=yaw, shadow=False)
    box_c(bt, "py_cap", CUBE, MAT["black"], x, y, z + 213.0, 34.0, 34.0, 4.0, yaw=yaw)
    box_c(bt, "py_top", CUBE, MAT["steel"], x, y, z + 216.0, 20.0, 20.0, 2.0, yaw=yaw)
    clear.claim(x - PYL_HALF, x + PYL_HALF, y - PYL_HALF, y + PYL_HALF, z, z + 230.0)
    bump("pylons")
    return True


def spawn_lights():
    n = 0
    if len(LIGHT_Q) > MAX_LIGHTS:
        log("WARNING: %d lights queued, capping at %d (rest stay emissive-only)"
            % (len(LIGHT_Q), MAX_LIGHTS))
        del LIGHT_Q[MAX_LIGHTS:]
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
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    bump("lights", n)
    log("real point lights: %d (cap %d), all warm 2700K, no shadows" % (n, MAX_LIGHTS))


# ------------------------------------------------------------------ sites
def build_marina_edges(bt, clear):
    # walkway south edge: six ~15 m segments, each split either side of the segment's lamp post
    # (city_marina puts one at segment x0+799, y 7840 - a whole-segment strip ran through it and
    # was rejected), inset off the open edge
    for i in range(6):
        seg0 = 7202.0 + i * 1500.0
        x0 = seg0 + 20.0
        x1 = seg0 + 1500.0 - 20.0
        if x1 > 16202.0 - 20.0:
            x1 = 16202.0 - 20.0
        lampx = seg0 + 799.0
        edge_strip(bt, clear, x0, lampx - 50.0, 7826.0, 7834.0, DECK_Z, "walk_s%da" % i)
        edge_strip(bt, clear, lampx + 50.0, x1, 7826.0, 7834.0, DECK_Z, "walk_s%db" % i)
    # finger piers: two strips along each finger's east edge, starting north of the power pedestal
    # at the walkway end (y 8305-8337, city_marina) that a full-length strip ran through
    for i, fx in enumerate((7800.0, 9300.0, 10800.0, 12300.0, 13800.0, 15300.0)):
        edge_strip(bt, clear, fx + 63.0, fx + 71.0, 8400.0, 9180.0, DECK_Z, "finger_e%da" % i)
        edge_strip(bt, clear, fx + 63.0, fx + 71.0, 9200.0, 9980.0, DECK_Z, "finger_e%db" % i)
    # fuel dock: north + east edges
    edge_strip(bt, clear, 16224.0, 17384.0, 8326.0, 8334.0, DECK_Z, "fuel_n")
    edge_strip(bt, clear, 17326.0, 17334.0, 7620.0, 8380.0, DECK_Z, "fuel_e")
    # superyacht quay south (berthing) edge, per 15 m segment
    for i in range(7):
        x0 = 6750.0 + i * 1499.0 + 20.0
        x1 = 6750.0 + (i + 1) * 1499.0 - 20.0
        if x1 > 17248.0:
            x1 = 17248.0 - 20.0
        edge_strip(bt, clear, x0, x1, 11426.0, 11434.0, DECK_Z, "quay_s%d" % i)
    # landing east edge in three pieces clear of the harbourmaster kiosk (x 6800-7120,
    # y 6260-6580, city_marina) that one 23 m strip ran beside and was rejected by
    edge_strip(bt, clear, 7126.0, 7134.0, 5800.0, 6200.0, LAND_Z, "landing_e0")
    edge_strip(bt, clear, 7126.0, 7134.0, 6650.0, 7600.0, LAND_Z, "landing_e1")
    edge_strip(bt, clear, 7126.0, 7134.0, 7620.0, 8100.0, LAND_Z, "landing_e2")
    # sunset deck south/north/east edges
    edge_strip(bt, clear, 17426.0, 19586.0, 7546.0, 7554.0, DECK_Z, "sunset_s")
    edge_strip(bt, clear, 17426.0, 19586.0, 8454.0, 8462.0, DECK_Z, "sunset_n")
    edge_strip(bt, clear, 19526.0, 19534.0, 7560.0, 8450.0, DECK_Z, "sunset_e")


def build_bollards(bt, clear):
    spots = []  # (x, y, deck, tag)
    # landing lounge strip + walkway north edge every ~30 m
    for i, y in enumerate((5900.0, 6300.0, 6700.0, 7100.0, 7500.0, 7900.0)):
        spots.append((6700.0, y, LAND_Z, "landing%d" % i))
    for i in range(10):
        spots.append((7500.0 + i * 950.0, 8120.0, DECK_Z, "walk%d" % i))
    # fuel dock corners + quay west end + sunset deck entrance
    spots += [(16260.0, 7660.0, DECK_Z, "fuel0"), (17340.0, 8340.0, DECK_Z, "fuel1"),
              (6820.0, 11470.0, DECK_Z, "quay0"), (10000.0, 11730.0, DECK_Z, "quay1"),
              (17480.0, 7600.0, DECK_Z, "sunset0"), (19530.0, 8400.0, DECK_Z, "sunset1")]
    # promenade west deck: bollards on the land-side edge (x 5680), uplights east of them
    # (x 6050, see build_uplights); every spot is clearance-checked against hang_marina's
    # seating, planters and signs on the deck (x 5600..6440) before it builds
    for i, y in enumerate((-7400.0, -5900.0, -3600.0, -2800.0, -800.0, 0.0, 800.0, 3000.0, 4600.0)):
        spots.append((5680.0, y, PROM_Z, "promw%d" % i))
    for i, x in enumerate((5200.0, 4300.0, 3400.0, 2500.0, 1600.0, 700.0)):
        spots.append((x, 6180.0, PROM_Z, "promn%d" % i))
    # harbour walk east side every ~90 m (patio strip x 8500..9000, lane x 8500..8800 kept clear)
    for i in range(12):
        spots.append((8920.0, 26700.0 + i * 950.0, PAD_Z, "harb%d" % i))
    for i, (x, y, deck, tag) in enumerate(spots):
        bollard(bt, clear, x, y, deck, tag, with_light=(i % 4 == 0))


def build_uplights(bt, clear):
    spots = []
    # promenade palm/planter line: east edge of the club strip, off the walkway
    for y in (-7700.0, -7000.0, -6300.0, -5600.0, -3800.0, -3100.0, -2400.0, -1700.0,
              -1000.0, -300.0, 400.0, 1100.0, 2600.0, 3300.0, 4000.0, 4700.0):
        spots.append((6050.0, y, PROM_Z, "promw%d" % int(y)))
    for x in (5400.0, 4700.0, 4000.0, 3300.0, 2600.0, 1900.0, 1200.0, 500.0):
        spots.append((x, 6300.0, PROM_Z, "promn%d" % int(x)))
    # landing corners + quay west end + harbour walk planters
    spots += [(6580.0, 5800.0, LAND_Z, "landing0"), (6580.0, 8100.0, LAND_Z, "landing1"),
              (7100.0, 5800.0, LAND_Z, "landing2"),
              (6820.0, 11540.0, DECK_Z, "quay0"),
              # sunset0 moved east along the south edge (was 17500,7620): it stood 28 cm from
              # bollard sunset0 (17480,7600), whose claim always rejected it
              (17900.0, 7580.0, DECK_Z, "sunset0")]
    for i in range(6):
        spots.append((8880.0, 27000.0 + i * 1900.0, PAD_Z, "harb%d" % i))
    for x, y, deck, tag in spots:
        uplight(bt, clear, x, y, deck, tag)


def build_festoons(bt, clear):
    sites = [
        (6700.0, 6200.0, 6700.0, 7000.0, LAND_Z, "landing"),      # over the landing lounge strip
        (17800.0, 7700.0, 18600.0, 7700.0, DECK_Z, "sunset0"),    # over the sunset deck lounge
        # sunset1 moved west (was 18600-19400 at y 8300): it crossed hang_marina's lx 1450
        # festoon strand (x 18856) at the same height; this run stays west of it, parallel
        # to sunset0, over the same deck
        (17800.0, 8300.0, 18600.0, 8300.0, DECK_Z, "sunset1"),
        # promenade patio stretches A-D: strands now run ALONG the west strip at x 5700, posts
        # 800 cm apart centred on each stretch. The original cross-strip strands (x 5700-6050)
        # crossed hang_marina's west-edge festoon strand (x 5985, posts at its stretch origins
        # +0/640/1280/1760) at the same height - intersecting wires, always rejected. At x 5700
        # the strands stay 285 cm west of hang_marina's strand and clear of its planters/sign
        # (x >= 5942); post ys sit between this run's bollards on x 5680 (200+ cm away).
        (5700.0, -7300.0, 5700.0, -6500.0, PROM_Z, "promA"),       # stretch A y -7950..-5550
        (5700.0, -3350.0, 5700.0, -2550.0, PROM_Z, "promB"),       # stretch B y -3950..-1750
        (5700.0, -550.0, 5700.0, 250.0, PROM_Z, "promC"),          # stretch C y -1150..1250
        (5700.0, 3200.0, 5700.0, 4000.0, PROM_Z, "promD"),         # stretch D y 2750..4950
        (4400.0, 6300.0, 3600.0, 6300.0, PROM_Z, "promN"),        # north deck patio (between
        # hang_marina's north strands at y 5985 and 6415, crossing neither)
        (8880.0, 27200.0, 8880.0, 28000.0, PAD_Z, "harb0"),       # harbour-walk patios
        (8880.0, 34200.0, 8880.0, 35000.0, PAD_Z, "harb1"),
    ]
    for x0, y0, x1, y1, deck, tag in sites:
        festoon(bt, clear, x0, y0, x1, y1, deck, tag)


def build_pylons(bt, clear):
    # fuel/quay/promB/promC/harbS/harbN moved along their edges away from the bollard or uplight
    # this run places 50-80 cm away (the old spots were always rejected by that earlier claim);
    # gangway/sunset/promA/promD keep their original spots
    sites = [
        (6650.0, 6050.0, LAND_Z, 90.0, "gangway"),    # beside the gangway head
        (16520.0, 7740.0, DECK_Z, 0.0, "fuel"),       # fuel dock south edge (was the west corner,
        # 80 cm from bollard fuel0; now 260 cm east of it, under the canopy's south edge)
        (7150.0, 11540.0, DECK_Z, 0.0, "quay"),       # quay west end (was 80 cm from bollard
        # quay0 and the quay0 uplight at x 6820; now 330 cm east of them, still at the west end)
        (17560.0, 8000.0, DECK_Z, 180.0, "sunset"), # sunset-deck entrance (faces the fuel dock)
        (5630.0, -6750.0, PROM_Z, 0.0, "promA"),      # promenade stretch ends (face the strip/walkway)
        (5630.0, -3200.0, PROM_Z, 0.0, "promB"),      # (was 50 cm from bollard promw at y -2800)
        (5630.0, -450.0, PROM_Z, 0.0, "promC"),       # (was 50 cm from bollard promw at y 0)
        (5630.0, 3850.0, PROM_Z, 0.0, "promD"),
        (8880.0, 26850.0, PAD_Z, 180.0, "harbS"),    # harbour-walk patio ends (face the lane);
        # harbS was beside bollard harb0 (8920, 26700) - now on the uplight line between that
        # bollard and the harb0 uplight (8880, 27000), ~155 and 150 cm from their centres
        (8880.0, 36950.0, PAD_Z, 180.0, "harbN"),     # harbN was on bollard harb11's spot
        # (8920, 37150); now 200 cm south of it, still inside the patio's north end (37200)
    ]
    for x, y, deck, yaw, tag in sites:
        pylon(bt, clear, x, y, deck, yaw, tag)


# ------------------------------------------------------------------ run
def run():
    # materials first: build_materials() raises on a missing path, and the old build must survive
    # that - it is only destroyed once everything needed to rebuild it is in hand
    build_materials()
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old %s actors (only %s actors are ever destroyed; nothing hidden)" % (len(prior), P, P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()
    build_marina_edges(bt, clear)
    build_bollards(bt, clear)
    build_uplights(bt, clear)
    build_festoons(bt, clear)
    build_pylons(bt, clear)
    actors, inst = bt.flush()
    bump("actors", actors)
    bump("instances", inst)
    log("instanced %d pieces in %d ISM actors" % (inst, actors))
    spawn_lights()
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden, no existing actor moved or re-materialled, nothing removed except "
        "%s actors from the previous run" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("NL335X " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
