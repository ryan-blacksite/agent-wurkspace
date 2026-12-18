"""392. par_boardwalk (label prefix pbwx_, folder City/Paradise/Boardwalk).

SWARM.md table row 392, word for word:
    "A pier boardwalk off one beach: carousel, a small Ferris ring, prize-game stalls (no gambling),
    snack bars, lamps along the rail | pbwx_ | City/Paradise/Boardwalk | | open"

Governing section "Play and wonder (386-395, Dec 13): add-only", word for word in substance:
still Ryan's utopia rule, in new places only; additions only, own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y) (on the water's surface
for 394 only), and where that finds nothing usable skip the spot and log it; invented names,
no people, no real brands, no browns on furniture; never build on Ryan's tower or inside
another job's footprint, skip and log instead; 392 stays off the River Walk keep-out
(rw_keepout.py), shipping lanes, the port piers and the marina berths; 392's pier is a new
piece and never cuts a beach built by 318-323. Every RULES.md pass holds.

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): one pier boardwalk
off the bay's west beach deck (the boardwalk deck of tower_city_bay.py / out_promenade.py,
x 5600..6500, deck top about z -3699, the same shore jobs 271 and 318 build their beach
clubs on, land side). The pier is a new piece east of the deck edge (x 6500) over the bay
water (z -3750), so it cuts no beach: every beach-club tray of jobs 271 (hbcx_) and 318
(bchbx_) stands land-side at x 5650..6100, west of the promenade walkway this pier butts
against, and the bay rail at x 6485 crosses the pier root exactly as it crosses the two
existing bay piers (the PC opens a gate there; this script touches nothing existing).
Local frame: origin at (6500, cy) on the deck edge, +lx east over the water, +ly north
along the shore, lz up from the traced deck top. The centre cy is found at run time: bases
along the west deck (preferred y 3400, north of pier 1) with offsets, each candidate fully
checked (root ground traced flat at deck height, rw_keepout sampled over the footprint,
hard exclusion rectangles for the two bay piers, the marina, the port search water, the
three par_island_clubs islands and the four par_party_barges, the city_ocean ship channel
test, and city_clear boxes for the stem, the head, the Ferris disc, the carousel and the
entry sign) before anything is queued; the first candidate that passes every check wins
and is claimed, the rest are logged and skipped. If no candidate passes, nothing is built.

Pieces (all inside the checked stem/head boxes):
  - pier deck: grey composite planks (new M_Pbwx deck materials in this job's folder, the
    city_marina grey-composite precedent: no brown wood) on a dark substrate with steel
    edge fascia, transverse and edge beams and steel piles run down to the traced seabed.
    Stem lx 0..3700 (37 m out), 12 m wide; T-head lx 3700..6500, 26 m across.
  - railings: posts with top and mid rails along both stem edges and round the whole
    head (behind the snack bars too, and down the head's west edge either side of the
    stem); lamps along the rail (17 pier lamps: post, globe, cap).
  - entry sign at the root: two posts, a panel and a lit strip, "AZURE PIER" on both faces.
  - six prize-game stalls lining the stem (RING TOSS, DUCK POND, BALLOON POP, TIN CAN
    ALLEY, PRIZE SPIN, HOOK A DUCK), fronts facing the centre walkway: counter with a
    stone top, prize shelves with wrapped prize boxes and balls, hanging prizes, a
    striped canopy, a lit name sign and game props on the counter. Skill games with
    prizes only; no gambling wording anywhere.
  - two snack bars on the head ("TIDE TREATS" south, "SCOOPS AND SODA" north): stone
    floor, back cabinet with shelves and lit bottles, counter with a foot rail and
    stools, a slatted pergola roof, a menu board and a lit name sign.
  - carousel at the head's west end ("THE AZURE GALLOPER" sign): platform with an entry
    step and a rail with a west gap, a glass centre column, crown and glow rings, a teal
    cone canopy with a coral-and-white valance and perimeter bulbs, and eight painted
    horses on poles (bodies, arched necks, galloping legs, manes, tails, saddles),
    staggered in height. Static, like every other ride piece in these scripts.
  - a small Ferris ring at the head's east end ("PIER WHEEL" sign on its west frame):
    16 m rim (outer and inner chords with zigzag bracing and 16 spokes), hub on two
    A-frame supports with feet, pads, bolts and cross bracing, rim lights, and ten
    upright glass cabins with warm interiors hung from the rim, a boarding platform
    with a step and rope queues at the bottom cabin.
  - dressing: four benches facing the water/centre, two palm planters at the head's
    east corners, seven warm shadowless point lights.
Invented names only, no people, no real brands, no browns (grey composite deck, white,
steel, dark metal, teal and coral canvas). Instanced: one ISM actor per part+material.
New materials go in /Game/City/Paradise/Boardwalk; every reused mesh/material path was
verified under unreal/Content/ on this branch, and is re-checked at run time before any
of this job's own old actors are destroyed, so a missing asset leaves the old build intact.
Safety: the ONLY actors ever destroyed are pbwx_* from a previous run of this script;
nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Photoreal pass (job 431 `pass_par_boardwalk`, edits this script in place, same pbwx_
prefix and folder; every placement kept unless listed here): benches rebuilt from the
real ParkX slat/bar meshes (SM_ParkX_SlatSeat/SlatBack/Bar in M_ParkX_BenchSlat and
M_ParkX_BlackMetal, the out_park pass meshes) instead of engine slat boxes, on the same
centres, facing and 180 cm length (seat depth 44->51 cm, back top 92->79 cm); deck
plank tones hashed per segment so no dark plank line runs the length of the pier;
edge support beams and piles added under all deck edges (the head/stem edges were
carried only by inset transverse beams); a collar at each lamp globe and a coping
stone rim on each planter; bottle bodies given necks (shelf, stall and snack-counter
bottles); stall canopy corner posts and stall-sign hangers (the canopy and sign
previously floated); the stem rail segmented around the stalls (it previously ran
through the stall backs and prize shelves); snack-bar stools and foot rail moved to
the customer (centre) side of the counter (they stood behind it, in the work area);
the snack LED strip seated under its beam (it floated 4 cm below it); the prize
ring-stack discs seated touching (they floated 2 cm apart); the Ferris cabin door
moved to the west boarding face with the step and queues (it was on the east face),
glazed mullions added to the cabins and their glass seated on the cabin floor; the
Ferris rim lights moved onto the outer face of the rim (they were buried inside the
rim chord); a second ear and painted eyes on the carousel horses; the carousel
sign posts are no longer duplicated by rail posts at the same spots; the head-side
lamps moved 5 cm in (their bases tangent the rail); sign lettering enlarged to fill
its panels. No browns, no people, invented names unchanged. There is no carousel-
horse, cabin or pier-globe-lamp mesh in Content (checked), so those pieces keep
their assembled primitive construction, tightened as above.

Fix (SWARM.md job 1192 `use_existing_wheels`, the "Everything works" contract of rows 1162-1196): the
Ferris ring is a `wheel` ride. Each of the ten cabins is now its own actor, origin at its rim hang
point (previously every cabin's parts were baked into shared ISM actors), tagged WurkFerrisCabin
with `ride:<id>`, `car:<n>` and `seat:<cm>`. A WurkRideHub marker actor stands at the axle centre, a
WurkRideStation pad on the boarding step, and every actor of the ring carries `ride:pbwx_ferris`.
Geometry, materials, sizes and placements are unchanged.

Run in the live editor (PC session only):
    py "Scripts/fix_par_boardwalk.py"
Log: fix_par_boardwalk.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750, west deck top about z -3699 (traced at run time).
Model: Muse Ember 1.1 Free (job 392 original and job 431 photoreal pass)
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pbwx_"
FOLDER = "City/Paradise/Boardwalk"
GAME = "/Game/City/Paradise/Boardwalk"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                # bay water surface (tower_city_bay.WZ)
ROOT_X = 6500.0             # west deck water edge: coping east face, existing piers start here
WEST_DECK_Y = (-9900.0, 6500.0)
DECK_G_HI = (-3715.0, -3685.0)   # traced root ground must sit in this band (beach_bayfront recipe)

STEM_LX1 = 3700.0           # stem runs lx 0..3700 off the deck edge
HEAD_LX1 = 6500.0           # head east edge: world x 13000 at most
STEM_HALF = 600.0
HEAD_HALF = 1300.0
CAROUSEL_LX = 4450.0
CAROUSEL_R = 500.0
FERRIS_LX = 5650.0
FERRIS_R = 800.0
FERRIS_HUB_Z = 1150.0

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "gelwhite": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "gelgrey": "/Game/Bay/BoatsDetail/M_Boatd_GelGrey",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"    # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"    # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"          # 100 x 100 x 100 chamfered bar, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED_CACHE = {}

# ------------------------------------------------------------------ ride tags (SWARM.md 1192)
RIDE_ID = "ride:" + P + "ferris"       # the ride id starts with this script's prefix
SEAT_CM = -246.0                      # a rider's feet in a cabin, below its rim hang point
RIDE_PARTS = {
    "fer_pad", "fer_baseplate", "fer_bolt", "fer_leg", "fer_leg_tie", "fer_xbrace",
    "fer_bearing", "fer_tiebeam", "fer_axle", "fer_disc", "fer_hublight",
    "fer_rim_out", "fer_rim_in", "fer_rim_brace", "fer_rim_light_warm", "fer_rim_light_cool",
    "fer_spoke", "fer_platform", "fer_step", "fer_queue_post", "fer_queue_base",
    "fer_queue_rope", "fer_sign", "fer_sign_mount",
}


def set_ride_tags(a, extra):
    """Tag one actor as part of this ride: ride:<id> first, then its wheel, cabin or station tags."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in (RIDE_ID,) + tuple(extra)])
    except Exception as ex:  # noqa: BLE001
        log("tags not set on %s: %s" % (a.get_actor_label(), ex))


def rel(t, origin):
    """A world transform expressed in the space of an actor standing at `origin` (no rotation)."""
    tr = t.translation
    return unreal.Transform(unreal.Vector(tr.x - origin[0], tr.y - origin[1], tr.z - origin[2]),
                            t.rotation.rotator(), t.scale3d)


def tag_ride_parts():
    """Give every Ferris ring structure actor of this ride the ride:<id> tag the contract asks for."""
    n = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P) and label[len(P):] in RIDE_PARTS:
            set_ride_tags(a, ())
            n += 1
    log("ride tags: %d Ferris ring actors tagged %s" % (n, RIDE_ID))


def ride_markers(f):
    """The hub and station tag actors: a WurkRideHub at the axle centre and a WurkRideStation pad on the
    upper boarding step (0.5 cm over its top, so no faces are coplanar), under the bottom cabin."""
    hx, hy, hz = f.pt3(FERRIS_LX, 0.0, FERRIS_HUB_Z)
    try:
        h = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(hx, hy, hz))
        h.set_actor_label(P + "ride_hub")
        h.set_folder_path("City/Attractions/Use/Wheels")
        set_ride_tags(h, ("WurkRideHub",))
    except Exception as ex:  # noqa: BLE001
        log("ride hub not made: %s" % ex)
    sx, sy, sz = f.pt3(FERRIS_LX - 135.0, 0.0, 79.5)
    try:
        s = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(sx, sy, sz),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        s.set_actor_label(P + "ride_station")
        s.set_actor_scale3d(unreal.Vector(0.8, 2.6, 0.02))
        s.set_folder_path("City/Attractions/Use/Wheels")
        s.static_mesh_component.set_material(0, MAT["glowwarm"])
        set_ride_tags(s, ("WurkRideStation", "type:wheel"))
    except Exception as ex:  # noqa: BLE001
        log("ride station not made: %s" % ex)
    log("ride markers: WurkRideHub at the axle, WurkRideStation on the boarding step")


def log(msg):
    L.append(str(msg))
    print("[pbwx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]


def add_ism_component(a, sm, mat, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent to an actor and fill it. world_space=False for the parts of
    a placed actor (a cabin), whose instances are in the actor's own space."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    add_ism_component(a, sm, mat, transforms, shadow)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError(f"pbwx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"pbwx part {key} mixes materials")
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log(f"actor {P}{key}: {len(ts)} instances")
        self.q = {}
        return actors, instances


class Frame:
    """Local frame: lx east over the water, ly north along the shore, lz up from the traced deck top."""

    def __init__(self, bt, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = bt, ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def pt3(self, lx, ly, lz):
        x, y = self.pt(lx, ly)
        return (x, y, self.oz + lz)

    def boxr(self, key, mat_key, lx0, lx1, ly0, ly1, lz0, lz1, shadow=True):
        """A box from local ranges (centre placed through the frame, yaw kept)."""
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        lz0, lz1 = sorted((lz0, lz1))
        sx, sy, sz = lx1 - lx0, ly1 - ly0, lz1 - lz0
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def boxc(self, key, mat_key, lx, ly, lz, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at a local point; sizes along the frame axes turned by dyaw."""
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r):
        """A vertical cylinder from lz0 to lz1 at (lx, ly), radius r."""
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0))

    def ell(self, key, mat_key, lx, ly, lz, rx, ry, rz, dyaw=0.0, shadow=True):
        """An ellipsoid (engine sphere scaled) centred at a local point."""
        x, y = self.pt(lx, ly)
        self.b.add(key, SPHERE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def cone(self, key, mat_key, lx, ly, lz, r, h):
        """An engine cone centred at a local point (base down, apex up)."""
        x, y = self.pt(lx, ly)
        self.b.add(key, CONE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw,
                         sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0))

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
        """A round bar between local points p0 and p1 (cylinder axis recipe of out_park.py:
        negative pitch leans +z toward the yaw, so the centred cylinder joins both points)."""
        a = self.pt3(*p0)
        b = self.pt3(*p1)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            bump("degenerate_skipped")
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.add(key, CYL, MAT[mat_key],
                   xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                         yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0), shadow)

    def ybar(self, key, mat_key, lx, ly0, lz0, ly1, lz1, w, h, shadow=True):
        """A straight bar in a fixed-lx y-z plane (the Ferris rim recipe of wonder_wheel.py:
        local y runs along the bar, roll turns it from (ly0, lz0) to (ly1, lz1))."""
        dy, dz = ly1 - ly0, lz1 - lz0
        ln = math.hypot(dy, dz)
        if ln < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=w / 100.0, sy=ln / 100.0, sz=h / 100.0,
                         roll=math.degrees(math.atan2(dz, dy))), shadow)


def add_text(f, label, text, lx, ly, lz, yaw, size):
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + yaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 205, 150)):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if it exists (the beach_bayfront recipe)."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    MAT["deck_a"] = make_mat("M_Pbwx_DeckA", (0.30, 0.31, 0.32), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pbwx_DeckB", (0.23, 0.24, 0.26), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pbwx_DeckDark", (0.07, 0.07, 0.08), rough=0.9, metal=0.2)
    MAT["coral"] = make_mat("M_Pbwx_Coral", (0.50, 0.13, 0.09), rough=0.75)
    bump("materials_made", 4)
    log(f"materials: {CNT.get('materials_reused', 0)} reused from main, 4 made in {GAME}")


# ------------------------------------------------------------------ seabed (piles)
def _trace_floor(x, y):
    """Floor height with the water surface actors ignored (the par_island_clubs recipe)."""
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


def seabed_at(x, y):
    """Traced seabed under a pile, cached per metre; falls back deep (and logs) off the bay floor."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED_CACHE:
        z = _trace_floor(x, y)
        if z is None or z > WZ - 20.0:
            bump("seabed_fallback")
            z = WZ - 800.0
        SEABED_CACHE[key] = z
    return SEABED_CACHE[key]


# ------------------------------------------------------------------ site search
# Hard exclusion rectangles (x0, x1, y0, y1), each expanded 300 cm past the built piece it
# protects: the two bay piers (tower_city_bay.py), the marina (city_marina.py bounds),
# the port search water (district_plan.PORT_SEARCH), the three day-club islands
# (par_island_clubs.py centres with their 55 x 40 m sand half-extents 2750 x 2000) and the
# four party barges (par_party_barges.py, 30 x 12 m). city_clear still checks every real
# obstacle box on top of these; the rectangles exist so a whole footprint is refused at
# once for a named reason, the way par_island_clubs.py refuses its spots.
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]

CANDIDATE_BASES = (3400.0, -1400.0, -7600.0, 4200.0, -2200.0, 2600.0,
                   -8200.0, 4800.0, 800.0, -3000.0, 5400.0, -5400.0)
CANDIDATE_OFFSETS = (0.0, 600.0, -600.0, 1200.0, -1200.0, 2000.0, -2000.0,
                     3000.0, -3000.0, 4200.0, -4200.0)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def footprint_points(cy):
    """Sample points over the stem and head (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 1000.0, 1900.0, 2800.0, 3650.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (3750.0, 4500.0, 5400.0, 6100.0, 6450.0):
        for ly in (-HEAD_HALF, -650.0, 0.0, 650.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_candidate(cy):
    """(True, deck_top) when a pier centred at cy fits, else (False, reason)."""
    if cy - STEM_HALF < WEST_DECK_Y[0] or cy + STEM_HALF > WEST_DECK_Y[1]:
        return False, "pier root runs off the west deck"
    # Root ground: flat, dry boardwalk deck at the traced height (never a guessed z).
    samples = [(6200.0, cy), (6300.0, cy - 300.0), (6300.0, cy + 300.0),
               (6150.0, cy - 550.0), (6150.0, cy + 550.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)   # trace from just above the deck, never from the sky
        if z is None:
            return False, f"no ground traced at ({x:.0f}, {y:.0f})"
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 5.0 or not (DECK_G_HI[0] <= ghi <= DECK_G_HI[1]):
        return False, f"root ground {glo:.1f}..{ghi:.1f} is not the flat boardwalk deck"
    top = ghi
    # River Walk keep-out over the whole footprint.
    for (x, y) in footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, f"inside the River Walk keep-out ({'+'.join(why)}) at ({x:.0f}, {y:.0f})"
    # Ship channel (city_ocean.py: heading 40 deg, half width 12 + falloff 10, ramp from 40000 cm):
    # refuse any sample that far out inside the widened wedge. This pier never gets near it.
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, f"inside the north-east ship channel wedge at ({x:.0f}, {y:.0f})"
    # Hard exclusions for the other jobs' built pieces and waters.
    stem_rect = (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, f"footprint touches {name}"
    # city_clear boxes: the pieces that butt the coping are checked edge-on (margin 0, the
    # stem starts exactly at its east face x 6500); an inset copy with the usual 50 cm
    # margin catches anything standing close alongside. allow_water=True (created in run)
    # waives only the coarse bay-water plan rectangle; real obstacles still block.
    checks = [
        ("stem footprint", ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF,
         top - 700.0, top + 400.0, 0.0),
        ("head footprint", ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF,
         top - 700.0, top + 2100.0, 0.0),
        ("stem near-miss", ROOT_X + 60.0, ROOT_X + STEM_LX1 - 60.0, cy - STEM_HALF + 60.0, cy + STEM_HALF - 60.0,
         top - 700.0, top + 400.0, 50.0),
        ("head near-miss", ROOT_X + STEM_LX1 + 60.0, ROOT_X + HEAD_LX1 - 60.0, cy - HEAD_HALF + 60.0, cy + HEAD_HALF - 60.0,
         top - 700.0, top + 2100.0, 50.0),
        ("ferris disc", ROOT_X + FERRIS_LX - 350.0, ROOT_X + FERRIS_LX + 350.0, cy - 950.0, cy + 950.0,
         top, top + FERRIS_HUB_Z + FERRIS_R + 150.0, 50.0),
        ("carousel", ROOT_X + CAROUSEL_LX - 650.0, ROOT_X + CAROUSEL_LX + 650.0, cy - 650.0, cy + 650.0,
         top, top + 520.0, 50.0),
        ("entry sign", ROOT_X + 80.0, ROOT_X + 180.0, cy - 560.0, cy + 560.0,
         top, top + 420.0, 50.0),
    ]
    for (what, x0, x1, y0, y1, z0, z1, margin) in checks:
        if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=f"candidate y {cy:.0f} {what}"):
            return False, f"{what} blocked (see skip line above)"
    return True, top


def find_site():
    """The first candidate centre along the west deck that passes every check, or None."""
    seen = set()
    tried = 0
    for base in CANDIDATE_BASES:
        for off in CANDIDATE_OFFSETS:
            cy = base + off
            if cy in seen or not (-9000.0 <= cy <= 5600.0):
                continue
            seen.add(cy)
            tried += 1
            if tried > 48:
                break
            ok, info = check_candidate(cy)
            if ok:
                log(f"site: pier centre y {cy:.0f} (base {base:.0f} offset {off:+.0f}), "
                    f"root x {ROOT_X:.0f}, head east x {ROOT_X + HEAD_LX1:.0f}, traced deck top {info:.2f}")
                bump("candidates_tried", tried)
                return cy, info
            bump("candidates_rejected")
            log(f"site candidate y {cy:.0f}: refused, {info}; next")
        if tried > 48:
            break
    bump("candidates_tried", tried)
    return None


# ------------------------------------------------------------------ the pier deck
def plank_field(f, lx0, lx1, ly0, ly1, seg_len):
    """Deck planks with 2 cm gaps over the dark substrate, butt-jointed every seg_len."""
    span = ly1 - ly0
    n = max(1, int(round(span / 30.0)))
    step = span / n
    width = step - 2.0
    segs = []
    x = lx0
    while x < lx1 - 1.0:
        segs.append((x, min(lx1, x + seg_len)))
        x += seg_len
    for seg_i, (sx0, sx1) in enumerate(segs):
        for i in range(n):
            y0 = ly0 + i * step + 1.0
            # Photoreal pass: tone hashed per plank segment, so no single dark plank
            # line runs the length of the pier (the old every-5th-plank stripe).
            key = "plank_b" if (i * 37 + seg_i * 17) % 11 < 2 else "plank_a"
            f.boxr(key, "deck_a" if key == "plank_a" else "deck_b",
                   sx0 + 1.0, sx1 - 1.0, y0, y0 + width, -9.0, 0.0, shadow=False)
            bump("planks")


def pile(f, lx, ly):
    """One steel pile from the traced seabed up to the substrate underside."""
    wx, wy = f.pt(lx, ly)
    zb = seabed_at(wx, wy)
    f.cylv("pile", "steel", lx, ly, zb - 60.0 - f.oz, -34.0, 24.0)
    bump("piles")


def build_deck(f):
    # Substrates inset 8 cm from the edges so the fascia faces are single surfaces (no
    # coplanar overlap), edge to edge at lx 3700, then planks over them.
    f.boxr("substrate", "deck_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0, -34.0, -9.0, shadow=False)
    f.boxr("substrate", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0, -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0,
           shadow=False)
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 925.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 560.0)
    # Steel edge fascia framing the plank ends.
    for (lx0, lx1, ly0, ly1) in (
            (0.0, STEM_LX1, -STEM_HALF, -STEM_HALF + 8.0),
            (0.0, STEM_LX1, STEM_HALF - 8.0, STEM_HALF),
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    # Transverse support beams under the substrate (tops touching its underside at lz -34).
    for lx in (300.0, 850.0, 1400.0, 1950.0, 2500.0, 3050.0, 3600.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -520.0, 520.0, -115.0, -34.0)
        for ly in (-480.0, 480.0):
            pile(f, lx, ly)
    for ly in (-1100.0, 1100.0):
        f.boxr("beam_long", "darkmetal", STEM_LX1, HEAD_LX1, ly - 25.0, ly + 25.0, -115.0, -34.0)
    for lx in (3950.0, 4600.0, 5250.0, 5900.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -1100.0, 1100.0, -115.0, -34.0)
    for lx in (3950.0, 4600.0, 5250.0, 5900.0, 6450.0):
        for ly in (-1100.0, 1100.0):
            pile(f, lx, ly)
    for ly in (-550.0, 0.0, 550.0):
        pile(f, 6450.0, ly)
    # Photoreal pass: edge support beams under every deck edge (tops touching the
    # substrate underside at lz -34), on their own piles at the transverse beam
    # spacings, so no edge cantilevers past an inset beam.
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 545.0 - 25.0, side * 545.0 + 25.0,
               -115.0, -34.0)
        f.boxr("beam_edge", "darkmetal", STEM_LX1, HEAD_LX1 - 8.0, side * 1245.0 - 25.0,
               side * 1245.0 + 25.0, -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0, -HEAD_HALF, HEAD_HALF,
           -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", STEM_LX1 - 25.0, STEM_LX1 + 25.0,
           -(HEAD_HALF - 55.0), HEAD_HALF - 55.0, -115.0, -34.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0, 2500.0, 3050.0, 3600.0):
        for ly in (-545.0, 545.0):
            pile(f, lx, ly)
    for lx in (3950.0, 4600.0, 5250.0, 5900.0, 6450.0):
        for ly in (-1245.0, 1245.0):
            pile(f, lx, ly)
    for ly in (-1245.0, 1245.0):
        pile(f, STEM_LX1, ly)
    log(f"deck: stem 0..{STEM_LX1:.0f} x {2 * STEM_HALF:.0f}, head {STEM_LX1:.0f}..{HEAD_LX1:.0f} x "
        f"{2 * HEAD_HALF:.0f}, top lz 0, piles to the traced seabed on transverse and edge beams")


# ------------------------------------------------------------------ rails and lamps
def rail_x(f, lx0, lx1, ly):
    n = max(1, int(round((lx1 - lx0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx0 + (lx1 - lx0) * i / n, ly, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx0, lx1, ly - 3.5, ly + 3.5, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx0, lx1, ly - 3.0, ly + 3.0, 55.0, 61.0)
    bump("rail_posts", n + 1)


def rail_y(f, ly0, ly1, lx):
    n = max(1, int(round((ly1 - ly0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx, ly0 + (ly1 - ly0) * i / n, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx - 3.5, lx + 3.5, ly0, ly1, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx - 3.0, lx + 3.0, ly0, ly1, 55.0, 61.0)
    bump("rail_posts", n + 1)


def build_railings(f):
    # Photoreal pass: the stem rails are segmented around the six stalls (centres
    # lx 900/1750/2600, cheeks at centre +-350). The rail previously ran straight
    # through each stall's back wall and prize shelves; the stall back now closes
    # the edge behind its bay, and the rail butts its side cheeks in the gaps.
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        for (x0, x1) in ((0.0, 545.0), (1255.0, 1395.0), (2105.0, 2245.0), (2955.0, STEM_LX1)):
            rail_x(f, x0, x1, ly)
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 40.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 40.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    # The head's west edge either side of the stem (the stem junction itself stays open).
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 15.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 15.0)
    bump("railings")
    log("railings: both stem edges and round the whole head, west edge flanking the stem")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def build_lamps(f):
    # Stem lamps stand in the gaps between the stalls, just inside the rails.
    for lx in (350.0, 1325.0, 2175.0, 3150.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
    for ly in (-1100.0, -550.0, 0.0, 550.0, 1100.0):
        pier_lamp(f, HEAD_LX1 - 80.0, ly)
    for lx in (4800.0, 6100.0):
        for side in (-1.0, 1.0):
            # 5 cm in from the old spot: the lamp base (r17) no longer tangents the rail post.
            pier_lamp(f, lx, side * (HEAD_HALF - 65.0))
    log("lamps along the rail: stem gaps, head east edge and head sides (globe lamps, emissive)")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 480.0, 0.0, 12.0, 20.0)
        f.cylv("sign_post", "white", 120.0, side * 480.0, 0.0, 360.0, 9.0)
    f.boxr("sign_panel", "black", 105.0, 145.0, -540.0, 540.0, 295.0, 390.0)
    f.boxr("sign_trim", "white", 102.0, 148.0, -540.0, 540.0, 390.0, 398.0)
    f.boxr("sign_led", "glowwarm", 100.0, 106.0, -520.0, 520.0, 300.0, 307.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 144.0, 150.0, -520.0, 520.0, 300.0, 307.0, shadow=False)
    add_text(f, "entry_w", "AZURE PIER", 102.0, 0.0, 342.0, 180.0, 64.0)
    add_text(f, "entry_e", "AZURE PIER", 148.0, 0.0, 342.0, 0.0, 64.0)
    bump("entry_signs")
    log("entry sign at the pier root: posts, panel, lit strip, AZURE PIER on both faces")


# ------------------------------------------------------------------ prize stalls
def prize_row(f, lx_c, ly, z_top, ak):
    """A row of wrapped prize boxes and prize balls on a shelf whose top is z_top."""
    mats = ("white", "teal", "coral", "white")
    for i, off in enumerate((-260.0, -130.0, 0.0, 130.0, 260.0)):
        lx = lx_c + off
        if i % 2 == 0:
            f.boxc(f"prize_box_{ak}", ak, lx, ly, z_top + 19.0, 44.0, 36.0, 38.0)
            f.boxc("prize_ribbon", "white", lx, ly, z_top + 19.0, 48.0, 10.0, 42.0, shadow=False)
        else:
            f.ell(f"prize_ball_{mats[i % 4]}", mats[i % 4], lx, ly, z_top + 17.0,
                  18.0, 18.0, 17.0, shadow=False)
    bump("prize_rows")


def stall(f, side, lx_c, name, ak):
    """One prize-game stall at lx_c on side (-1 south / +1 north), front facing the walkway centre."""
    s = side
    ly_back = s * 595.0
    # Floor mat, back wall with battens, side cheeks.
    f.boxr("stall_floor", "stone", lx_c - 350.0, lx_c + 350.0,
           min(s * 380.0, s * 600.0), max(s * 380.0, s * 600.0), 0.0, 4.0, shadow=False)
    f.boxr("stall_back", "white", lx_c - 350.0, lx_c + 350.0, min(ly_back - s * 5.0, ly_back + s * 5.0),
           max(ly_back - s * 5.0, ly_back + s * 5.0), 4.0, 250.0)
    for off in (-340.0, -170.0, 0.0, 170.0, 340.0):
        f.boxc("stall_batten", "darkmetal", lx_c + off, s * 587.0, 127.0, 10.0, 6.0, 246.0)
    for off in (-345.0, 345.0):
        f.boxr("stall_side", "white", lx_c + off - 5.0, lx_c + off + 5.0,
               min(s * 390.0, s * 590.0), max(s * 390.0, s * 590.0), 4.0, 250.0)
    # Photoreal pass: canopy corner posts (the sloped canopy previously floated
    # 5-33 cm above the side/back wall tops). Front posts stand on the floor at the
    # counter corners, rising past the stone top ends against the side cheeks;
    # rear posts just inside the back wall, clear of the shelves (ends at +-310)
    # and battens. Tops embed into the canopy stripes.
    for off in (-338.0, 338.0):
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 398.0, 4.0, 256.0, 4.5)
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 578.0, 4.0, 282.0, 4.5)
    # Counter: dark plinth set back, stone top overhanging toward the walkway.
    f.boxr("stall_plinth", "black", lx_c - 330.0, lx_c + 330.0,
           min(s * 410.0, s * 455.0), max(s * 410.0, s * 455.0), 4.0, 102.0)
    f.boxr("stall_top", "stone", lx_c - 340.0, lx_c + 340.0,
           min(s * 375.0, s * 460.0), max(s * 375.0, s * 460.0), 102.0, 112.0)
    f.boxr("stall_led", "glowwarm", lx_c - 330.0, lx_c + 330.0,
           min(s * 378.0, s * 384.0), max(s * 378.0, s * 384.0), 112.0, 117.0, shadow=False)
    # Prize shelves on the back wall, above counter height so the prizes show.
    for z_top in (128.0, 184.0):
        f.boxr("stall_shelf", "white", lx_c - 310.0, lx_c + 310.0,
               min(s * 545.0, s * 590.0), max(s * 545.0, s * 590.0), z_top - 5.0, z_top)
        prize_row(f, lx_c, s * 562.0, z_top, ak)
    # Hanging prizes under the canopy front.
    for off in (-210.0, 0.0, 210.0):
        f.seg("stall_string", "black", (lx_c + off, s * 430.0, 260.0), (lx_c + off, s * 430.0, 222.0),
              1.6, shadow=False)
        f.ell("stall_hangprize", ak, lx_c + off, s * 430.0, 204.0, 17.0, 17.0, 18.0, shadow=False)
    # Game props on the counter: a bottle trio (with necks) and a stack of rings
    # seated touching (the discs previously floated 2 cm apart).
    for off in (-180.0, -120.0, -60.0):
        f.cylv("bottle_glass", "glass", lx_c + off, s * 425.0, 112.0, 140.0, 6.0)
        f.cylv("bottle_glass", "glass", lx_c + off, s * 425.0, 140.0, 149.0, 2.3)
    for i in range(3):
        f.cylv("ring_stack", "darkmetal", lx_c + 170.0, s * 425.0, 112.0 + i * 7.0, 119.0 + i * 7.0, 21.0)
    # Striped canopy sloped down toward the walkway, with a valance along the front edge.
    roll = s * math.degrees(math.atan2(30.0, 210.0))
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mat_key = ak if i % 2 == 0 else "white"
        key = f"stall_canopy_{ak}" if i % 2 == 0 else "stall_canopy_white"
        f.boxc(key, mat_key, lx_c + off, s * 480.0, 270.0, 95.0, 260.0, 7.0, roll=roll)
    f.boxr(f"stall_valance_{ak}", ak, lx_c - 350.0, lx_c + 350.0,
           min(s * 348.0, s * 358.0), max(s * 348.0, s * 358.0), 228.0, 258.0)
    # Name sign over the counter, facing the walkway centre.
    f.boxr("stall_sign", "black", lx_c - 260.0, lx_c + 260.0,
           min(s * 374.0, s * 382.0), max(s * 374.0, s * 382.0), 192.0, 246.0)
    # Sign hangers up to the canopy front underside (the sign previously floated).
    for off in (-200.0, 200.0):
        f.seg("stall_sign_rod", "steel", (lx_c + off, s * 378.0, 246.0), (lx_c + off, s * 402.0, 257.0),
              2.5, shadow=False)
    add_text(f, "stall", name, lx_c, s * 370.0, 219.0, -s * 90.0, 36.0)
    # Lanterns hanging from the canopy front corners on short cords.
    for off in (-320.0, 320.0):
        f.seg("stall_lantern_cord", "black", (lx_c + off, s * 400.0, 258.0), (lx_c + off, s * 400.0, 230.0),
              1.6, shadow=False)
        f.ell("stall_lantern", "bulb", lx_c + off, s * 400.0, 216.0, 11.0, 11.0, 13.0, shadow=False)
    bump("stalls")
    log(f"stall {name}: centre lx {lx_c:.0f}, side {'north' if s > 0 else 'south'}, prizes, canopy, sign")


def build_stalls(f):
    plans = (
        (-1.0, 900.0, "RING TOSS", "coral"),
        (-1.0, 1750.0, "DUCK POND", "teal"),
        (-1.0, 2600.0, "BALLOON POP", "coral"),
        (1.0, 900.0, "TIN CAN ALLEY", "teal"),
        (1.0, 1750.0, "PRIZE SPIN", "coral"),
        (1.0, 2600.0, "HOOK A DUCK", "teal"),
    )
    for (side, lx_c, name, ak) in plans:
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            stall(f, side, lx_c, name, ak)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"stall {name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue


# ------------------------------------------------------------------ snack bars
def stool_at(f, lx, ly):
    f.cylv("stool_base", "darkmetal", lx, ly, 0.0, 6.0, 18.0)
    f.cylv("stool_post", "darkmetal", lx, ly, 6.0, 68.0, 4.0)
    f.cylv("stool_footring", "darkmetal", lx, ly, 20.0, 23.0, 19.0)
    f.cylv("stool_seat", "white", lx, ly, 68.0, 76.0, 22.0)


def snack_bar(f, side, name):
    """A snack bar on the head at lx 3750..4450, side -1/+1, front facing the head centre."""
    s = side
    lx0, lx1 = 3750.0, 4450.0
    f.boxr("snack_floor", "stone", lx0, lx1, min(s * 790.0, s * 1230.0), max(s * 790.0, s * 1230.0),
           0.0, 5.0, shadow=False)
    f.boxr("snack_back", "white", lx0, lx1, min(s * 1130.0, s * 1210.0), max(s * 1130.0, s * 1210.0),
           5.0, 205.0)
    # Back shelves with lit bottles, on the cabinet's inner face.
    for z_top in (138.0, 178.0):
        f.boxr("snack_shelf", "white", lx0 + 40.0, lx1 - 40.0,
               min(s * 1105.0, s * 1130.0), max(s * 1105.0, s * 1130.0), z_top - 5.0, z_top)
        for i, lx in enumerate(range(int(lx0 + 80.0), int(lx1 - 70.0), 55)):
            mat_key = ("glass", "glowwarm", "white")[i % 3]
            key = ("bottle_glass", "bottle_warm", "bottle_white")[i % 3]
            f.cylv(key, mat_key, float(lx), s * 1116.0, z_top, z_top + 28.0, 6.0)
            f.cylv(key, mat_key, float(lx), s * 1116.0, z_top + 28.0, z_top + 37.0, 2.3)
    # Menu board with printed lines on the cabinet face.
    f.boxr("snack_menu", "white", lx0 + 60.0, lx0 + 300.0,
           min(s * 1122.0, s * 1130.0), max(s * 1122.0, s * 1130.0), 118.0, 192.0, shadow=False)
    for i, zc in enumerate((168.0, 150.0, 132.0)):
        f.boxr("snack_menu_line", "black", lx0 + 85.0, lx0 + 275.0 - i * 30.0,
               min(s * 1118.0, s * 1123.0), max(s * 1118.0, s * 1123.0), zc - 3.0, zc + 3.0, shadow=False)
    # Counter with a stone top, a foot rail and stools in front of it.
    f.boxr("snack_counter", "black", lx0 + 20.0, lx1 - 20.0,
           min(s * 805.0, s * 875.0), max(s * 805.0, s * 875.0), 5.0, 100.0)
    f.boxr("snack_top", "stone", lx0 + 10.0, lx1 - 10.0,
           min(s * 795.0, s * 895.0), max(s * 795.0, s * 895.0), 100.0, 110.0)
    # Photoreal pass (a move): stools and foot rail on the customer (centre) side of
    # the counter. They previously stood at s*990/940, behind the counter in the
    # work area between counter and back cabinet.
    f.seg("snack_footrail", "steel", (lx0 + 40.0, s * 772.0, 28.0), (lx1 - 40.0, s * 772.0, 28.0), 4.0)
    for lx in (3880.0, 4080.0, 4280.0):
        stool_at(f, lx, s * 735.0)
        f.seg("snack_rail_bracket", "steel", (lx, s * 815.0, 28.0), (lx, s * 772.0, 28.0), 3.0)
    # Counter props: bottles (with necks), a napkin box and cups.
    for lx in (3850.0, 4200.0):
        f.cylv("bottle_glass", "glass", lx, s * 845.0, 110.0, 138.0, 6.0)
        f.cylv("bottle_glass", "glass", lx, s * 845.0, 138.0, 147.0, 2.3)
    f.boxc("snack_napkins", "white", 4020.0, s * 845.0, 122.0, 34.0, 24.0, 24.0)
    for lx in (4340.0, 4370.0):
        f.cylv("snack_cup", "white", lx, s * 845.0, 110.0, 124.0, 7.0)
    # Pergola: posts, beams, slatted roof, LED strip and the name sign facing the centre.
    for lx in (3780.0, 4420.0):
        for ly in (s * 830.0, s * 1180.0):
            f.cylv("snack_post", "steel", lx, ly, 5.0, 290.0, 6.0)
    # Flanges where the pergola posts pass through the counter top (z110) and the
    # back cabinet top (z205), so the posts read as bolted through to the floor.
    for lx in (3780.0, 4420.0):
        f.cylv("snack_post_flange", "steel", lx, s * 830.0, 110.0, 115.0, 11.0)
        f.cylv("snack_post_flange", "steel", lx, s * 1180.0, 205.0, 211.0, 11.0)
    f.boxr("snack_beam", "steel", lx0 + 20.0, lx1 - 20.0,
           min(s * 815.0, s * 845.0), max(s * 815.0, s * 845.0), 282.0, 292.0)
    f.boxr("snack_beam", "steel", lx0 + 20.0, lx1 - 20.0,
           min(s * 1165.0, s * 1195.0), max(s * 1165.0, s * 1195.0), 282.0, 292.0)
    x = lx0 + 30.0
    while x < lx1 - 30.0:
        f.boxr("snack_roof", "white", x, x + 36.0, min(s * 800.0, s * 1210.0), max(s * 800.0, s * 1210.0),
               292.0, 300.0)
        x += 45.0
    # LED strip seated under the front beam (it previously floated 4 cm below it).
    f.boxr("snack_led", "glowwarm", lx0 + 40.0, lx1 - 40.0,
           min(s * 818.0, s * 838.0), max(s * 818.0, s * 838.0), 276.0, 282.0, shadow=False)
    f.boxr("snack_sign", "black", lx0 + 100.0, lx1 - 100.0,
           min(s * 798.0, s * 812.0), max(s * 798.0, s * 812.0), 224.0, 282.0)
    for lx in (3920.0, 4280.0):
        f.boxr("snack_sign_rod", "steel", lx - 3.0, lx + 3.0,
               min(s * 805.0, s * 830.0), max(s * 805.0, s * 830.0), 260.0, 292.0)
    add_text(f, "snack", name, 4100.0, s * 794.0, 253.0, -s * 90.0, 34.0)
    bump("snack_bars")
    log(f"snack bar {name}: head side {'north' if s > 0 else 'south'}, counter, stools, pergola, sign")


def build_snack_bars(f):
    for (side, name) in ((-1.0, "TIDE TREATS"), (1.0, "SCOOPS AND SODA")):
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            snack_bar(f, side, name)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"snack bar {name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue


# ------------------------------------------------------------------ carousel
def horse(f, hx, hy, yaw_deg, lift, body_key, body_mat, ak):
    """One carousel horse at (hx, hy) in pier-local coords, facing its tangent (yaw_deg)."""
    ty = math.radians(yaw_deg)
    fx, fy = math.cos(ty), math.sin(ty)      # forward
    lx_, ly_ = -math.sin(ty), math.cos(ty)   # left

    def hp(u, v, w):
        return (hx + fx * u + lx_ * v, hy + fy * u + ly_ * v, w + lift)

    f.ell(body_key + "_body", body_mat, *hp(0.0, 0.0, 150.0), 78.0, 28.0, 34.0, dyaw=yaw_deg)
    f.ell(body_key + "_chest", body_mat, *hp(48.0, 0.0, 152.0), 34.0, 26.0, 32.0, dyaw=yaw_deg)
    f.ell(body_key + "_rump", body_mat, *hp(-48.0, 0.0, 154.0), 36.0, 27.0, 33.0, dyaw=yaw_deg)
    f.seg(body_key + "_neck", body_mat, hp(52.0, 0.0, 165.0), hp(92.0, 0.0, 212.0), 19.0)
    f.ell(body_key + "_head", body_mat, *hp(112.0, 0.0, 222.0), 38.0, 17.0, 21.0, dyaw=yaw_deg)
    f.seg(body_key + "_muzzle", body_mat, hp(98.0, 0.0, 214.0), hp(132.0, 0.0, 202.0), 12.0)
    # A pair of ears (the single centred ear read as a horn) and painted eyes.
    for v in (8.0, -8.0):
        f.seg(body_key + "_ear", body_mat, hp(86.0, v, 234.0), hp(78.0, v, 252.0), 5.0)
        f.ell("horse_eye", "black", *hp(112.0, v * 2.0, 228.0), 4.0, 2.0, 3.0, dyaw=yaw_deg, shadow=False)
    f.seg("horse_mane", "black", hp(86.0, 4.0, 230.0), hp(38.0, 4.0, 182.0), 9.0)
    f.seg("horse_mane", "black", hp(100.0, 0.0, 238.0), hp(88.0, 0.0, 222.0), 7.0)
    # Galloping legs: near pair reaching further than the far pair.
    # (side offset v, front knee u, front hoof u, back knee u, back hoof u)
    for (v, fk, fh, bk, bh) in ((17.0, 72.0, 108.0, -72.0, -108.0),
                                (-17.0, 58.0, 88.0, -58.0, -90.0)):
        f.seg(body_key + "_leg", body_mat, hp(42.0, v, 132.0), hp(fk, v, 92.0), 11.0)
        f.seg(body_key + "_leg", body_mat, hp(fk, v, 92.0), hp(fh - 6.0, v, 78.0), 8.0)
        f.boxc("horse_hoof", "black", *hp(fh, v, 74.0), 26.0, 14.0, 12.0, dyaw=yaw_deg)
        f.seg(body_key + "_leg", body_mat, hp(-42.0, v, 132.0), hp(bk, v, 90.0), 11.0)
        f.seg(body_key + "_leg", body_mat, hp(bk, v, 90.0), hp(bh + 6.0, v, 76.0), 8.0)
        f.boxc("horse_hoof", "black", *hp(bh, v, 72.0), 26.0, 14.0, 12.0, dyaw=yaw_deg)
    f.seg("horse_tail", "black", hp(-72.0, 0.0, 168.0), hp(-104.0, 0.0, 138.0), 10.0)
    f.seg("horse_tail", "black", hp(-104.0, 0.0, 138.0), hp(-112.0, 0.0, 102.0), 7.0)
    f.boxc(f"horse_blanket_{ak}", ak, *hp(-2.0, 0.0, 172.0), 82.0, 66.0, 12.0, dyaw=yaw_deg)
    f.boxc("horse_saddle", "black", *hp(-2.0, 0.0, 184.0), 58.0, 44.0, 16.0, dyaw=yaw_deg)


def build_carousel(f):
    cx = CAROUSEL_LX
    f.cylv("car_platform", "black", cx, 0.0, 0.0, 20.0, CAROUSEL_R)
    f.cylv("car_top", "deck_b", cx, 0.0, 20.0, 26.0, CAROUSEL_R - 22.0)
    f.boxr("car_step", "stone", cx - CAROUSEL_R - 70.0, cx - CAROUSEL_R, -170.0, 170.0, 0.0, 13.0)
    # Centre column: white core, glass panels and mullions round it.
    f.cylv("car_core", "white", cx, 0.0, 26.0, 240.0, 88.0)
    for k in range(8):
        a = math.radians(k * 45.0)
        px, py = cx + 105.0 * math.cos(a), 105.0 * math.sin(a)
        f.boxc("car_glass", "glass", px, py, 150.0, 12.0, 80.0, 170.0, dyaw=math.degrees(a))
        ma = math.radians(k * 45.0 + 22.5)
        f.boxc("car_mullion", "darkmetal", cx + 105.0 * math.cos(ma), 105.0 * math.sin(ma),
               145.0, 16.0, 10.0, 190.0, dyaw=math.degrees(ma))
    f.cylv("car_glowring", "glowwarm", cx, 0.0, 228.0, 238.0, 142.0)
    f.cylv("car_crown", "coral", cx, 0.0, 238.0, 272.0, 140.0)
    # Canopy: teal cone, radial arms under it, a hanging valance ring and perimeter bulbs.
    f.cone("car_canopy", "teal", cx, 0.0, 357.0, 600.0, 170.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        f.seg("car_arm", "steel", (cx, 0.0, 262.0),
              (cx + 575.0 * math.cos(a), 575.0 * math.sin(a), 277.0), 4.0)
    for k in range(16):
        a = math.radians(k * 22.5)
        key = "car_valance_coral" if k % 2 == 0 else "car_valance_white"
        mat_key = "coral" if k % 2 == 0 else "white"
        f.boxc(key, mat_key, cx + 595.0 * math.cos(a), 595.0 * math.sin(a), 258.0,
               8.0, 120.0, 30.0, dyaw=math.degrees(a))
    for k in range(12):
        a = math.radians(k * 30.0)
        f.ell("car_bulb", "bulb", cx + 602.0 * math.cos(a), 602.0 * math.sin(a), 248.0,
              9.0, 9.0, 9.0, shadow=False)
    f.cylv("car_finial_post", "steel", cx, 0.0, 442.0, 460.0, 5.0)
    f.ell("car_finial", "coral", cx, 0.0, 454.0, 15.0, 15.0, 15.0)
    # Horses and their poles, with crank arms back to the column.
    for k in range(8):
        a_deg = k * 45.0 + 10.0
        a = math.radians(a_deg)
        hx, hy = cx + 360.0 * math.cos(a), 360.0 * math.sin(a)
        lift = 22.0 * math.sin(math.radians(k * 90.0))
        body_key = "horse_w" if k % 2 == 0 else "horse_g"
        body_mat = "gelwhite" if k % 2 == 0 else "gelgrey"
        ak = "coral" if k % 2 == 0 else "teal"
        f.cylv("car_pole", "steel", hx, hy, 26.0, 248.0, 7.0)
        f.seg("car_crank", "steel", (hx, hy, 248.0), (cx, 0.0, 256.0), 5.0)
        horse(f, hx, hy, a_deg + 90.0, lift, body_key, body_mat, ak)
        bump("carousel_horses")
    # Platform rail ring with a gap on the west (entry) side: posts every 15 degrees
    # outside 165..195, rails only between neighbouring posts (never across the gap).
    rail_angles = [k * 15.0 for k in range(24) if not (160.0 < k * 15.0 < 200.0)]
    tops = []
    for a_deg in rail_angles:
        a = math.radians(a_deg)
        px, py = cx + 520.0 * math.cos(a), 520.0 * math.sin(a)
        # At 150/210 degrees the thicker white sign post already stands on this
        # spot; do not duplicate it with a rail post inside it.
        if a_deg not in (150.0, 210.0):
            f.cylv("car_rail_post", "steel", px, py, 0.0, 126.0, 3.5)
        tops.append((a_deg, px, py))
    for i in range(len(tops)):
        a0, x0, y0 = tops[i]
        a1, x1, y1 = tops[(i + 1) % len(tops)]
        gap = (a1 - a0) % 360.0
        if gap > 20.0:
            continue
        f.seg("car_rail_top", "steel", (x0, y0, 126.0), (x1, y1, 126.0), 3.0)
        f.seg("car_rail_mid", "steel", (x0, y0, 76.0), (x1, y1, 76.0), 2.5)
    # Name sign arched over the west entry gap on the two rail end posts (150/210 degrees,
    # upgraded to thicker posts that carry the panel), readable from both sides.
    for ly in (-260.0, 260.0):
        f.cylv("car_sign_post", "white", cx - 450.0, ly, 0.0, 285.0, 7.0)
    f.boxr("car_sign", "black", cx - 462.0, cx - 438.0, -310.0, 310.0, 215.0, 285.0)
    f.boxr("car_sign_trim", "coral", cx - 466.0, cx - 434.0, -310.0, 310.0, 285.0, 293.0)
    add_text(f, "carousel_w", "THE AZURE GALLOPER", cx - 467.0, 0.0, 250.0, 180.0, 36.0)
    add_text(f, "carousel_e", "THE AZURE GALLOPER", cx - 433.0, 0.0, 250.0, 0.0, 36.0)
    bump("carousels")
    log(f"carousel: centre lx {cx:.0f}, platform r {CAROUSEL_R:.0f}, 8 horses on poles, cone canopy, "
        f"entry step and west rail gap, name sign facing the ride")


# ------------------------------------------------------------------ Ferris ring
def ferris_cabin(f, lx, ang_deg):
    a = math.radians(ang_deg)
    ry = FERRIS_R * math.cos(a)
    rz = FERRIS_HUB_Z + FERRIS_R * math.sin(a)
    f.cylv("fer_cabin_hanger", "steel", lx, ry, rz - 84.0, rz + 5.0, 8.0)
    f.boxc("fer_cabin_roof", "white", lx, ry, rz - 92.0, 180.0, 200.0, 16.0)
    # Glass seated on the cabin floor (it previously floated 3 cm above it, held
    # only by the corner posts), aligned with the corner posts.
    f.boxc("fer_cabin_glass", "glass", lx, ry, rz - 176.0, 150.0, 170.0, 154.0)
    f.boxc("fer_cabin_glow", "glowwarm", lx, ry, rz - 175.0, 100.0, 120.0, 100.0, shadow=False)
    f.boxc("fer_cabin_floor", "white", lx, ry, rz - 260.0, 170.0, 190.0, 14.0)
    for dx in (-75.0, 75.0):
        for dy in (-85.0, 85.0):
            f.boxc("fer_cabin_post", "darkmetal", lx + dx, ry + dy, rz - 176.0, 12.0, 12.0, 154.0)
    # Glazed mullions on the east and side faces: pane divisions over the lit glass.
    for dy in (-42.0, 42.0):
        f.boxc("fer_cabin_mullion", "darkmetal", lx + 76.5, ry + dy, rz - 176.0, 3.0, 6.0, 154.0)
    for sg in (-1.0, 1.0):
        for dx in (-38.0, 0.0, 38.0):
            f.boxc("fer_cabin_mullion", "darkmetal", lx + dx, ry + sg * 86.5, rz - 176.0, 6.0, 3.0, 154.0)
    # Door on the west face, where the boarding step and queue ropes are (a move:
    # it was on the east face, opposite the step). Floor top to glass top.
    f.boxc("fer_cabin_door", "darkmetal", lx - 78.0, ry, rz - 179.0, 6.0, 90.0, 148.0)
    bump("ferris_cabins")


def cabin_actor(n, hang, parts):
    """One cabin as its own actor, origin at its rim hang point, its parts in the actor's own space, tagged
    WurkFerrisCabin (+ ride id, car and seat) so the ride system can turn the wheel and keep it upright."""
    try:
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(hang[0], hang[1], hang[2]),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (sm, mats, ts, shadow) in parts.q.items():
            add_ism_component(a, sm, mats, [rel(t, hang) for t in ts], shadow=shadow, world_space=False)
        a.set_actor_label(f"{P}cabin_{n:02d}")
        a.set_folder_path(FOLDER + "/Cabins")
        set_ride_tags(a, ("WurkFerrisCabin", "WurkRideCar", f"car:{n}", f"seat:{SEAT_CM:.0f}"))
        return True
    except Exception as ex:  # noqa: BLE001
        log(f"cabin {n} not made: {ex}")
        return False


def build_ferris(f):
    lx = FERRIS_LX
    hub = FERRIS_HUB_Z
    # A-frame supports: pads, base plates, bolts, legs, cross ties and X braces.
    for sx in (lx - 260.0, lx + 260.0):
        for sy in (-700.0, 700.0):
            f.boxr("fer_pad", "stone", sx - 170.0, sx + 170.0, sy - 170.0, sy + 170.0, 0.0, 35.0)
            f.boxr("fer_baseplate", "darkmetal", sx - 130.0, sx + 130.0, sy - 130.0, sy + 130.0, 35.0, 48.0)
            for bx in (-95.0, 95.0):
                for by in (-95.0, 95.0):
                    f.cylv("fer_bolt", "steel", sx + bx, sy + by, 48.0, 58.0, 4.0)
            f.ybar("fer_leg", "white", sx, sy, 40.0, 0.0, 1120.0, 80.0, 80.0)
        f.ybar("fer_leg_tie", "steel", sx, -441.0, 450.0, 441.0, 450.0, 36.0, 36.0)
        f.ybar("fer_xbrace", "steel", sx, -594.0, 200.0, 220.0, 800.0, 26.0, 26.0)
        f.ybar("fer_xbrace", "steel", sx, 594.0, 200.0, -220.0, 800.0, 26.0, 26.0)
        f.boxr("fer_bearing", "darkmetal", sx - 60.0, sx + 60.0, -70.0, 70.0, hub - 70.0, hub + 70.0)
    for sy in (-700.0, 700.0):
        f.boxr("fer_tiebeam", "darkmetal", lx - 260.0, lx + 260.0, sy - 35.0, sy + 35.0, 70.0, 130.0)
    # Hub axle, end discs and a lit centre cap.
    f.seg("fer_axle", "white", (lx - 300.0, 0.0, hub), (lx + 300.0, 0.0, hub), 45.0)
    for sx in (lx - 330.0, lx + 330.0):
        f.seg("fer_disc", "steel", (sx - 30.0, 0.0, hub), (sx + 30.0, 0.0, hub), 72.0)
    f.seg("fer_hublight", "glowwarm", (lx - 50.0, 0.0, hub), (lx + 50.0, 0.0, hub), 52.0, shadow=False)
    # Rim: outer and inner chords, zigzag braces, spokes and rim lights.
    n_seg = 32
    for i in range(n_seg):
        a0 = math.radians(360.0 * i / n_seg)
        a1 = math.radians(360.0 * (i + 1) / n_seg)
        f.ybar("fer_rim_out", "white", lx,
               FERRIS_R * math.cos(a0), hub + FERRIS_R * math.sin(a0),
               FERRIS_R * math.cos(a1), hub + FERRIS_R * math.sin(a1), 36.0, 36.0)
        f.ybar("fer_rim_in", "steel", lx,
               (FERRIS_R - 85.0) * math.cos(a0), hub + (FERRIS_R - 85.0) * math.sin(a0),
               (FERRIS_R - 85.0) * math.cos(a1), hub + (FERRIS_R - 85.0) * math.sin(a1), 22.0, 22.0)
        if i % 2 == 0:
            p, q = (FERRIS_R, a0), (FERRIS_R - 85.0, a1)
        else:
            p, q = (FERRIS_R - 85.0, a0), (FERRIS_R, a1)
        f.ybar("fer_rim_brace", "steel", lx,
               p[0] * math.cos(p[1]), hub + p[0] * math.sin(p[1]),
               q[0] * math.cos(q[1]), hub + q[0] * math.sin(q[1]), 16.0, 16.0)
        # Rim beads on the outer face of the rim chord (they were centred on the
        # chord and buried inside its 36 cm box).
        if i % 4 == 0:
            f.ell("fer_rim_light_warm", "glowwarm", lx, (FERRIS_R + 20.0) * math.cos(a0),
                  hub + (FERRIS_R + 20.0) * math.sin(a0), 9.0, 9.0, 9.0, shadow=False)
        elif i % 4 == 2:
            f.ell("fer_rim_light_cool", "glowwhite", lx, (FERRIS_R + 20.0) * math.cos(a0),
                  hub + (FERRIS_R + 20.0) * math.sin(a0), 9.0, 9.0, 9.0, shadow=False)
    for k in range(16):
        a = math.radians(k * 22.5)
        f.ybar("fer_spoke", "white", lx,
               40.0 * math.cos(a), hub + 40.0 * math.sin(a),
               (FERRIS_R - 85.0) * math.cos(a), hub + (FERRIS_R - 85.0) * math.sin(a), 14.0, 14.0)
    # Ten upright cabins, one at the bottom boarding point; each its own actor at its hang point.
    for k in range(10):
        ang = -90.0 + k * 36.0
        sub = Batch()
        keep = f.b
        f.b = sub
        ferris_cabin(f, lx, ang)
        f.b = keep
        a = math.radians(ang)
        cabin_actor(k, f.pt3(lx, FERRIS_R * math.cos(a), hub + FERRIS_R * math.sin(a)), sub)
    # Boarding platform with a step up to the bottom cabin floor, and rope queues.
    f.boxr("fer_platform", "stone", lx - 180.0, lx + 180.0, -270.0, 270.0, 0.0, 45.0)
    f.boxr("fer_step", "stone", lx - 270.0, lx - 180.0, -180.0, 180.0, 0.0, 22.0)
    f.boxr("fer_step", "stone", lx - 180.0, lx - 90.0, -140.0, 140.0, 45.0, 78.0)
    for side in (-1.0, 1.0):
        pts = [(lx - 550.0, side * 230.0), (lx - 270.0, side * 270.0)]
        for (px, py) in pts:
            f.cylv("fer_queue_post", "steel", px, py, 0.0, 90.0, 5.0)
            f.cylv("fer_queue_base", "darkmetal", px, py, 0.0, 6.0, 13.0)
        mid = ((pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0, 74.0)
        f.seg("fer_queue_rope", "black", (pts[0][0], pts[0][1], 88.0), mid, 3.0, shadow=False)
        f.seg("fer_queue_rope", "black", mid, (pts[1][0], pts[1][1], 88.0), 3.0, shadow=False)
    # Name sign across the west support frame, facing the approach from the carousel.
    sx = lx - 270.0
    f.boxr("fer_sign", "black", sx - 6.0, sx + 4.0, -500.0, 500.0, 240.0, 320.0)
    for side in (-1.0, 1.0):
        f.boxr("fer_sign_mount", "steel", sx - 4.0, sx + 4.0, side * 500.0, side * 548.0, 272.0, 288.0)
    add_text(f, "ferris", "PIER WHEEL", sx - 10.0, 0.0, 280.0, 180.0, 56.0)
    ride_markers(f)
    bump("ferris_wheels")
    log(f"ferris ring: plane lx {lx:.0f}, rim r {FERRIS_R:.0f}, hub {hub:.0f} over the deck, "
        f"10 cabins, A-frame supports, boarding platform")


# ------------------------------------------------------------------ furniture
def bench(f, lx, ly, dyaw):
    """A modern bench facing dyaw (0 = east over the water), on the real ParkX meshes
    (photoreal pass, the out_park.py bench recipe): chamfered composite seat/back slats
    (180 cm long, mesh local y along the bench) on chamfered black bar frames. Same
    centre, facing and length as the engine-cube bench it replaces; seat depth 51 cm
    (was 44), back top 79 cm (was 92). Local u forward, v left."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (lx + math.cos(d) * u - math.sin(d) * v, ly + math.sin(d) * u + math.cos(d) * v, z)

    def add(key, mesh, mat, u, v, z, sx=1.0, sy=1.0, sz=1.0):
        px, py, _pz = at(u, v, z)
        wx, wy = f.pt(px, py)
        f.b.add(key, mesh, mat, xform(wx, wy, f.oz + z, yaw=f.yaw + dyaw, sx=sx, sy=sy, sz=sz))

    for k in range(5):                       # seat slats, 9 cm wide, 1.5 cm gaps
        add("bench_slat", BENCH_SEAT, MAT["benchslat"], -20.0 + k * 10.5, 0.0, 46.0)
    for k in range(2):                       # back slats (own key: a different mesh)
        add("bench_slat_back", BENCH_BACK, MAT["benchslat"], -26.0, 0.0, 64.0 + k * 11.0)
    for sg in (-1.0, 1.0):
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], 22.0, sg * 80.0, 22.0, 0.04, 0.05, 0.44)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, sg * 80.0, 39.0, 0.04, 0.05, 0.78)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -2.0, sg * 80.0, 42.0, 0.52, 0.04, 0.04)
    add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, 0.0, 76.0, 0.035, 1.68, 0.04)
    bump("benches")


def planter(f, lx, ly):
    """A stone planter with soil, one palm and two shrubs (the promenade palm mesh)."""
    for (lx0, lx1, ly0, ly1) in (
            (lx - 150.0, lx + 150.0, ly - 150.0, ly - 136.0),
            (lx - 150.0, lx + 150.0, ly + 136.0, ly + 150.0),
            (lx - 150.0, lx - 136.0, ly - 136.0, ly + 136.0),
            (lx + 136.0, lx + 150.0, ly - 136.0, ly + 136.0)):
        f.boxr("planter_wall", "stone", lx0, lx1, ly0, ly1, 0.0, 52.0)
    # Coping stones on the wall tops: an 8 cm outer overhang, inner face flush with
    # the soil box, seated on the walls (tops at 52).
    for (lx0, lx1, ly0, ly1) in (
            (lx - 158.0, lx + 158.0, ly + 136.0, ly + 158.0),
            (lx - 158.0, lx + 158.0, ly - 158.0, ly - 136.0),
            (lx - 158.0, lx - 136.0, ly - 136.0, ly + 136.0),
            (lx + 136.0, lx + 158.0, ly - 136.0, ly + 136.0)):
        f.boxr("planter_cap", "stone", lx0, lx1, ly0, ly1, 52.0, 58.0)
    f.boxr("planter_soil", "soil", lx - 136.0, lx + 136.0, ly - 136.0, ly + 136.0, 42.0, 50.0, shadow=False)
    yaw = float(int(abs(lx) * 7 + abs(ly) * 13) % 360)
    wx, wy = f.pt(lx, ly)
    f.b.add("palm", PALM, None, xform(wx, wy, f.oz + 50.0, yaw=yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-75.0, 75.0):
        sx_, sy_ = f.pt(lx + off, ly)
        f.b.add("shrub", SHRUB, None, xform(sx_, sy_, f.oz + 50.0, yaw=yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def build_furniture(f):
    snap = f.b.snapshot()
    n_texts = len(TEXTS)
    cnt_before = dict(CNT)
    try:
        bench(f, 6150.0, -420.0, 0.0)
        bench(f, 6150.0, 420.0, 0.0)
        bench(f, 4800.0, -1080.0, 90.0)
        bench(f, 4800.0, 1080.0, 270.0)
        planter(f, 6200.0, -1060.0)
        planter(f, 6200.0, 1060.0)
    except Exception:  # noqa: BLE001
        f.b.rollback(snap)
        del TEXTS[n_texts:]
        CNT.clear()
        CNT.update(cnt_before)
        log("furniture: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
        return
    log("furniture: 4 benches, 2 palm planters at the head's east corners")


def build_lights_queue(f):
    add_light(f, "entry", 300.0, 0.0, 300.0, 70.0, 1100.0)
    add_light(f, "midstem", 1900.0, 0.0, 300.0, 60.0, 1000.0)
    add_light(f, "carousel", CAROUSEL_LX, 0.0, 300.0, 80.0, 1200.0)
    add_light(f, "ferris", FERRIS_LX, 0.0, 1000.0, 60.0, 1100.0, color=(220, 235, 255))
    add_light(f, "snack_s", 4100.0, -1000.0, 240.0, 55.0, 900.0)
    add_light(f, "snack_n", 4100.0, 1000.0, 240.0, 55.0, 900.0)
    add_light(f, "head_east", 6200.0, 0.0, 280.0, 55.0, 1000.0)


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log(f"text material {TEXT_MAT} missing: signs use the default text material")
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=238, b=210, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log(f"text {label}: alignment not set ({ex})")
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"text {label} not made: {ex}")
    log(f"texts: {n} lit invented-name signs")


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {label} failed: {ex}")
    log(f"lights: {n} warm/cool point lights (no shadows)")


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    log("par_boardwalk: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{key}: {path}")
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
                       (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{what}: {path}")
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed; nothing is hidden)")

    build_materials()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    site = find_site()
    if site is None:
        log("NO SITE: no candidate centre along the west deck passed every check; nothing built")
        return False
    cy, top = site
    CLEAR.claim(ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF, top - 700.0, top + 400.0)
    CLEAR.claim(ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF, top - 700.0, top + 2100.0)
    log(f"site claimed: stem x {ROOT_X:.0f}..{ROOT_X + STEM_LX1:.0f} y {cy - STEM_HALF:.0f}..{cy + STEM_HALF:.0f}; "
        f"head x {ROOT_X + STEM_LX1:.0f}..{ROOT_X + HEAD_LX1:.0f} y {cy - HEAD_HALF:.0f}..{cy + HEAD_HALF:.0f}")

    bt = Batch()
    f = Frame(bt, ROOT_X, cy, top, 0.0)
    build_deck(f)
    build_railings(f)
    build_lamps(f)
    build_entry_sign(f)
    build_stalls(f)
    build_snack_bars(f)
    build_carousel(f)
    build_ferris(f)
    build_furniture(f)
    build_lights_queue(f)

    actors, instances = bt.flush()
    tag_ride_parts()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log(f"par_boardwalk: done: site centre y {cy:.0f}, deck top {top:.2f}, "
        f"{actors} ISM actors, {instances} instances, {len(TEXTS)} signs, {len(LIGHTS)} lights, "
        f"{CLEAR.skipped} is_clear refusals during the site search")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pbwx_* actors from the previous run; "
        "the bay rail still crosses the pier root as it crosses the two bay piers (PC opens a gate)")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PBWX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    if LOG_PATH:
        try:
            with open(LOG_PATH, "w", encoding="utf-8") as _f:
                _f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass
