"""865 par_bay_view_ferris (label prefix pbvfx_, folder City/Paradise/NorthWheel).

SWARM.md table row 865, word for word:
    "Second big wheel on the north pier: a lit observation wheel with a plaza, cafes and benches around its base
    (rideable: turning cabins)"

SWARM.md section for jobs 861-880 (Dec 13), word for word:
    "861-880 are add-only hangouts for every family, with the same rules as 739-758: own prefix and folder,
    `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
    nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
    every earlier job's pieces. The rideable ones (861 cascade pools, 863 sea caves kayak, 865 bay view ferris,
    868 canyon bridges, 873 climbing towers) must be usable by the user. Anything in the bay stays clear of
    every boat lane. Every RULES.md pass holds. No final pass."

What it builds and where: the second big observation wheel, on the north pier. The bay front has two piers
(tower_city_bay pier1 at y 1700, the north one, and pier2 at y -4300); wonder_wheel (job 328) already stands on
the shore plaza west of them. This wheel stands at the head of pier1: a connector deck continues pier1 east from
its end (x 10700, deck top z -3700, butted edge to edge) to a new pier-head platform (about 34 x 72 m, slab top
z -3690 on steel piles, granite coping, railings on the open edges), clear east of the moored and under-way
boats by the pier (the runtime site search proves the platform and connector footprints and the whole wheel
disc clear of every earlier piece, boat lanes included, before anything is placed). On the platform: a 99 m
wheel (hub 52 m over the plaza top, rim radius 47 m, two white steel rim trusses on 88 segments with zigzag
bracing, 128 tension spokes, a lit hub drum, four splayed legs on concrete feet), 32 glass cabins hung upright
from the rim, soft-white rim lights, a boarding deck with glass rails and steps, and round the base a paved
plaza with a granite inlay ring, two cafes ("PIERHEAD CAFE" north, "LANTERN BAR" south-east) with counters, lit
bottle shelves, stools and pergolas, a ticket kiosk, a lit switchback queue garden with hedge beds on the south
wing, benches facing the bay, bistro sets, planters with palms and shrubs, bollard lights and a few warm
shadowless point lights.

Rideable: the cabins are not instanced into the static wheel. Each cabin is its own actor, origin at its rim
hang point, labelled pbvfx_cabin_<n> and tagged WurkFerrisCabin (the wonder_cablecar pattern, job 329), so the
PC can turn the wheel and swing the cabins later; they stand still and upright on this run. The boarding deck
lines up with the lowest cabin's floor, as on wonder_wheel.

Additions only: it destroys only pbvfx_* actors at the start, hides nothing, and never moves, re-materials or
edits any existing actor. The existing pier1 deck, its rails and piles are only butted against. Every piece or
group is checked with city_clear.Clearance(own_prefix="pbvfx_", allow_water=True) before it is placed and
claimed after (allow_water because the pier head stands over the bay, like city_marina job 29 and
par_island_clubs job 371; the footprint and disc checks are what keep it clear of the boats). No save step.

Fix (SWARM.md job 1192 `use_existing_wheels`, the "Everything works" contract of rows 1162-1196): the
wheel is a `wheel` ride. The cabins were already separate actors at their hang points; each now also
carries `ride:<id>`, `car:<n>` and `seat:<cm>`. A WurkRideHub marker actor stands at the axle centre,
a WurkRideStation pad on the boarding deck, and every actor of the wheel carries `ride:pbvfx_wheel`.
Geometry, materials, sizes and placements are unchanged.

Run in the live editor (PC session only):
    py "Scripts/fix_par_bay_view_ferris.py"
Log: fix_par_bay_view_ferris.txt next to this script. Units are cm, z is up. Bay water z -3750, pier1 deck top
z -3700 (tower_city_bay.WZ / DECK).
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

PREFIX = "pbvfx_"
FOLDER = "City/Paradise/NorthWheel"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Every asset path this script loads (checked at start, RULES.md checklist 8; all exist under unreal/Content).
MAT = {
    "pave": "/Game/City/Grid/MI_Grid_Pavers",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "concrete": "/Game/City/Furniture/M_Furn_Concrete",
    "black": "/Game/City/Furniture/M_Furn_Black",
    "dark": "/Game/City/Furniture/M_Furn_DarkMetal",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "glow": "/Game/City/Signage/M_SGN_GlowWhite",
    "warm": "/Game/City/Signage/M_SGN_GlowWarm",
    "boardwalk": "/Game/Bay/MI_Bay_Boardwalk",
    "baysteel": "/Game/Bay/M_Bay_Steel",
}
MESH = {"palm": "/Game/Exterior/Props/SM_ext_palm", "shrub": "/Game/Exterior/Props/SM_ext_shrub"}

# ------------------------------------------------------------------ the pier head and the wheel
PIER_END_X = 10700.0         # east end of the existing pier1 deck (tower_city_bay pier1: x 6500..6500+4200)
PIER_TOP = -3700.0           # pier1 deck top (tower_city_bay DECK)
CONN_TOP = PIER_TOP          # connector deck top: butts the pier end edge to edge at the same height
PLAT_TOP = -3690.0           # pier-head slab top: 10 cm over the connector, 60 cm over the water (-3750)
SLAB_BOT = PLAT_TOP - 35.0   # slab underside
PILE_BOT = -4100.0           # pile feet, as on pier1 (tower_city_bay piles to -4100)
PLAT_HALF_X = 1700.0         # platform half length along x (about 34 m)
PLAT_HALF_Y = 3600.0         # platform half width along y (about 72 m)
HUB_H = 5200.0               # hub centre over the plaza top: 52 m
RIM_R = 4700.0               # rim radius: 47 m; top = 99 m over the plaza
RIM_DX = 400.0               # half the gap between the two rims (cabins hang between them)
N_SEG = 88                   # rim truss segments per ring
N_CAB = 32                   # glass cabins (32 to 40, as job 328 asks for its wheel)
N_SPOKE = 64                 # spokes per side
LEG_SPREAD = 2400.0          # each A-frame leg lands this far from the centre along y
PAVE_T = 7.0                 # paving slab thickness: plaza top = slab top + PAVE_T

WX, WY = 0.0, 0.0            # wheel centre, set by find_site()
PX0, PX1 = 0.0, 0.0          # platform x range, set by find_site()
PY0, PY1 = 0.0, 0.0          # platform y range, set by find_site()
ZP = 0.0                     # plaza top (PLAT_TOP + paving 7), set in main()
ZP0 = PLAT_TOP               # slab top
HZ = 0.0                     # hub centre z, set in main()

LOG = []
CLEAR = None
M = {}
RNG = random.Random(865)

# ------------------------------------------------------------------ ride tags (SWARM.md 1192)
RIDE_ID = "ride:" + PREFIX + "wheel"   # the ride id starts with this script's prefix
SEAT_CM = -272.0                      # a rider's feet in a cabin, below its rim hang point
RIDE_PARTS = {
    "rim_out", "rim_in", "rim_brace", "rim_light", "rim_cross", "spoke",
    "hub", "hub_disc", "hub_light",
    "leg", "leg_foot", "leg_bolt", "leg_collar", "leg_brace", "leg_beam", "leg_tie",
    "board_deck", "board_top", "board_step", "board_rail_post", "board_glass",
    "board_rail", "board_rail_led", "board_gate",
}


def set_ride_tags(a, extra):
    """Tag one actor as part of this ride: ride:<id> first, then its wheel, cabin or station tags."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in (RIDE_ID,) + tuple(extra)])
    except Exception as ex:  # noqa: BLE001
        log("tags not set on %s: %s" % (a.get_actor_label(), ex))


def tag_ride_parts():
    """Give every wheel structure actor of this ride the ride:<id> tag the contract asks for."""
    n = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(PREFIX) and label[len(PREFIX):] in RIDE_PARTS:
            set_ride_tags(a, ())
            n += 1
    log("ride tags: %d wheel actors tagged %s" % (n, RIDE_ID))


def ride_markers():
    """The hub and station tag actors: a WurkRideHub at the axle centre and a WurkRideStation pad on the
    boarding deck (a low warm pad, 0.5 cm over the deck top so no faces are coplanar)."""
    try:
        h = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(WX, WY, HZ))
        h.set_actor_label(PREFIX + "ride_hub")
        h.set_folder_path("City/Attractions/Use/Wheels")
        set_ride_tags(h, ("WurkRideHub",))
    except Exception as ex:  # noqa: BLE001
        log("ride hub not made: %s" % ex)
    try:
        s = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(WX, WY, ZP + 147.5),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        s.set_actor_label(PREFIX + "ride_station")
        s.set_actor_scale3d(unreal.Vector(4.0, 3.0, 0.02))
        s.set_folder_path("City/Attractions/Use/Wheels")
        s.static_mesh_component.set_material(0, M["warm"])
        set_ride_tags(s, ("WurkRideStation", "type:wheel"))
    except Exception as ex:  # noqa: BLE001
        log("ride station not made: %s" % ex)
    log("ride markers: WurkRideHub at the axle, WurkRideStation on the boarding deck")


def log(msg):
    LOG.append(str(msg))
    print("[pbvfx] " + str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(ox, oy, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return ox + c * lx - s * ly, oy + s * lx + c * ly


# ------------------------------------------------------------------ instancing
_sds = [None]


def _subobject_system():
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    return _sds[0]


def add_ism_component(actor, sm, mat_list, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent to an existing actor and fill it. world_space=False for parts of a
    placed actor (a cabin), whose instances are in the actor's own space."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    so = _subobject_system()
    root = so.k2_gather_subobject_data_for_instance(actor)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    add_ism_component(a, sm, mat_list, transforms, shadow)
    a.set_actor_label(PREFIX + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by key (one key = one part and material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                          (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, x, y, z0, z1, r, mat, shadow=True):
        if z1 - z0 < 0.05 or r <= 0.0:
            return
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def flush(self):
        counts = {}
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat_list, ts, shadow)
            counts[key] = counts.get(key, 0) + len(ts)
        self.q = {}
        return counts


def plane_piece(P, key, mat, x, y0, z0, y1, z1, w=26.0, h=26.0, shadow=True):
    """A straight bar in a y-z plane at fixed x: local x is the axial thickness w, local y runs along the bar,
    local z is the depth h. Used for the rim truss, spokes and legs."""
    dy, dz = y1 - y0, z1 - z0
    ln = math.hypot(dy, dz)
    if ln < 0.05:
        return
    P.add(key, CUBE, [mat], xform(x, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 0.0, w / 100.0, ln / 100.0, h / 100.0,
                                  roll=math.degrees(math.atan2(dz, dy))), shadow)


def lbox(P, key, mat, ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1, shadow=True):
    """An axis-aligned box in a yawed local frame (local x across, y forward)."""
    cx, cy = to_world(ox, oy, yaw, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    P.add(key, CUBE, [mat], xform(cx, cy, (z0 + z1) / 2.0, yaw, abs(lx1 - lx0) / 100.0,
                                  abs(ly1 - ly0) / 100.0, abs(z1 - z0) / 100.0), shadow)


def lcyl(P, key, mat, ox, oy, yaw, lx, ly, z0, z1, r, shadow=True):
    cx, cy = to_world(ox, oy, yaw, lx, ly)
    P.cyl(key, cx, cy, z0, z1, r, mat, shadow)


# ------------------------------------------------------------------ clearance
def rect_ok(x0, x1, y0, y1, z0, z1, what, margin=50.0):
    """Clearance for a piece standing on the pier-head plaza: the box must also lie on the platform (inset
    50 cm), so nothing ever overhangs the slab edge over the water."""
    if x0 < PX0 + 50.0 or x1 > PX1 - 50.0 or y0 < PY0 + 50.0 or y1 > PY1 - 50.0:
        CLEAR.skipped += 1
        log(f"skip {what}: box ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}) reaches past the platform edge")
        return False
    return CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def rect_claim(x0, x1, y0, y1, z0, z1):
    return CLEAR.claim(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ pier head
def connector_and_platform(P):
    """The connector deck from pier1's east end to the platform, the pier-head slab on piles, its steel fascia
    and granite coping, the entry step plate and the edge railings. The site search already proved the
    connector and platform footprints clear (margin 0, butting the pier end); both are claimed here."""
    # connector: pier1's own cross-section (400 wide, top CONN_TOP, piles to PILE_BOT), from 2 cm east of the
    # pier end so the decks butt without overlapping; the 2 cm joint shows as an expansion gap.
    cx0 = PIER_END_X + 2.0
    P.box("conn_deck", cx0, PX0 + 200.0, WY - 200.0, WY + 200.0, CONN_TOP - 25.0, CONN_TOP, M["boardwalk"])
    x = cx0 + 100.0
    while x < PX0 + 100.0:
        for yy in (WY - 190.0, WY + 190.0):
            P.cyl("conn_pile", x, yy, PILE_BOT, CONN_TOP - 25.0, 14.0, M["baysteel"])
        x += 500.0
    for yy in (WY - 195.0, WY + 195.0):       # side rails on posts, pier1's own look
        P.box("conn_rail", cx0, PX0, yy - 3.0, yy + 3.0, CONN_TOP + 102.0, CONN_TOP + 108.0, M["baysteel"])
        P.box("conn_rail", cx0, PX0, yy - 3.0, yy + 3.0, CONN_TOP + 54.0, CONN_TOP + 60.0, M["baysteel"])
        nx = max(1, int((PX0 - cx0) // 400.0))
        for i in range(nx + 1):
            P.cyl("conn_rail_post", cx0 + (PX0 - cx0) * i / nx, yy, CONN_TOP, CONN_TOP + 108.0, 3.0, M["baysteel"])
    rect_claim(cx0, PX0 + 200.0, WY - 200.0, WY + 200.0, PILE_BOT, CONN_TOP + 108.0)

    # the pier-head slab on piles
    P.box("plat_slab", PX0, PX1, PY0, PY1, SLAB_BOT, PLAT_TOP, M["concrete"])
    P.box("plat_fascia", PX0 - 4.0, PX1 + 4.0, PY0 - 4.0, PY0 + 6.0, SLAB_BOT + 4.0, PLAT_TOP + 2.0, M["baysteel"])
    P.box("plat_fascia", PX0 - 4.0, PX1 + 4.0, PY1 - 6.0, PY1 + 4.0, SLAB_BOT + 4.0, PLAT_TOP + 2.0, M["baysteel"])
    P.box("plat_fascia", PX0 - 4.0, PX0 + 6.0, PY0, PY1, SLAB_BOT + 4.0, PLAT_TOP + 2.0, M["baysteel"])
    P.box("plat_fascia", PX1 - 6.0, PX1 + 4.0, PY0, PY1, SLAB_BOT + 4.0, PLAT_TOP + 2.0, M["baysteel"])
    P.box("plat_cope", PX0 + 55.0, PX1 - 55.0, PY0 + 60.0, PY0 + 90.0, PLAT_TOP, PLAT_TOP + 5.0, M["granite"])
    P.box("plat_cope", PX0 + 55.0, PX1 - 55.0, PY1 - 90.0, PY1 - 60.0, PLAT_TOP, PLAT_TOP + 5.0, M["granite"])
    P.box("plat_cope", PX0 + 60.0, PX0 + 90.0, PY0 + 55.0, PY1 - 55.0, PLAT_TOP, PLAT_TOP + 5.0, M["granite"])
    P.box("plat_cope", PX1 - 90.0, PX1 - 60.0, PY0 + 55.0, PY1 - 55.0, PLAT_TOP, PLAT_TOP + 5.0, M["granite"])
    px = PX0 + 120.0
    while px <= PX1 - 100.0:
        for yy in (PY0 + 120.0, PY1 - 120.0):
            P.cyl("plat_pile", px, yy, PILE_BOT, SLAB_BOT, 16.0, M["baysteel"])
        px += 500.0
    py = PY0 + 620.0
    while py <= PY1 - 100.0:
        for xx in (PX0 + 120.0, PX1 - 120.0):
            P.cyl("plat_pile", xx, py, PILE_BOT, SLAB_BOT, 16.0, M["baysteel"])
        py += 500.0
    # entry step plate: connector top (-3700) to platform top (-3690) at the corridor
    P.box("entry_plate", PX0 - 60.0, PX0 + 60.0, WY - 190.0, WY + 190.0, CONN_TOP, PLAT_TOP + 2.0, M["baysteel"])
    rect_claim(PX0, PX1, PY0, PY1, PILE_BOT, PLAT_TOP)

    # railings on the open edges: east, north and south full length; west in two runs leaving the entry gap
    def rail(x0, x1, y0, y1):
        if x1 - x0 > y1 - y0:      # runs along x
            yy = (y0 + y1) / 2.0
            P.box("plat_rail", x0, x1, yy - 3.0, yy + 3.0, PLAT_TOP + 104.0, PLAT_TOP + 110.0, M["baysteel"])
            P.box("plat_rail", x0, x1, yy - 3.0, yy + 3.0, PLAT_TOP + 54.0, PLAT_TOP + 60.0, M["baysteel"])
            n = max(1, int((x1 - x0) // 200.0))
            for i in range(n + 1):
                P.cyl("plat_rail_post", x0 + (x1 - x0) * i / n, yy, PLAT_TOP, PLAT_TOP + 110.0, 3.0, M["baysteel"])
        else:                      # runs along y
            xx = (x0 + x1) / 2.0
            P.box("plat_rail", xx - 3.0, xx + 3.0, y0, y1, PLAT_TOP + 104.0, PLAT_TOP + 110.0, M["baysteel"])
            P.box("plat_rail", xx - 3.0, xx + 3.0, y0, y1, PLAT_TOP + 54.0, PLAT_TOP + 60.0, M["baysteel"])
            n = max(1, int((y1 - y0) // 200.0))
            for i in range(n + 1):
                P.cyl("plat_rail_post", xx, y0 + (y1 - y0) * i / n, PLAT_TOP, PLAT_TOP + 110.0, 3.0, M["baysteel"])

    rail(PX1 - 18.0, PX1 - 12.0, PY0 + 18.0, PY1 - 18.0)                    # east edge, over the bay
    rail(PX0 + 12.0, PX1 - 12.0, PY1 - 18.0, PY1 - 12.0)                    # north edge
    rail(PX0 + 12.0, PX1 - 12.0, PY0 + 12.0, PY0 + 18.0)                    # south edge
    rail(PX0 + 12.0, PX0 + 18.0, PY0 + 18.0, WY - 260.0)                    # west edge, south of the entry
    rail(PX0 + 12.0, PX0 + 18.0, WY + 260.0, PY1 - 18.0)                    # west edge, north of the entry
    log(f"pier head: connector x {cx0:.0f}..{PX0 + 200:.0f} at y {WY:.0f} (top {CONN_TOP:.0f}), platform "
        f"x {PX0:.0f}..{PX1:.0f}, y {PY0:.0f}..{PY1:.0f} (slab top {PLAT_TOP:.0f}), piles to {PILE_BOT:.0f}, "
        f"railings on the open edges with the entry gap at the west corridor")


def paving(P):
    """The plaza field: 5 m paving slabs 7 cm over the slab top, inside the granite coping ring, with a
    granite inlay ring round the wheel base."""
    fx0, fx1 = PX0 + 90.0, PX1 - 90.0
    fy0, fy1 = PY0 + 90.0, PY1 - 90.0
    nx = int(math.ceil((fx1 - fx0) / 500.0))
    ny = int(math.ceil((fy1 - fy0) / 500.0))
    for i in range(nx):
        x0 = fx0 + i * 500.0
        x1 = min(fx1, x0 + 500.0)
        for j in range(ny):
            y0 = fy0 + j * 500.0
            y1 = min(fy1, y0 + 500.0)
            P.box("pave", x0, x1, y0, y1, ZP0, ZP0 + PAVE_T, M["pave"])
    n = 56                                                # granite inlay ring round the wheel base
    r = 1400.0
    chord = 2.0 * r * math.sin(math.pi / n)
    for i in range(n):
        am = math.radians(360.0 * (i + 0.5) / n)
        P.add("pave_ring", CUBE, [M["granite"]],
              xform(WX + r * math.cos(am), WY + r * math.sin(am), ZP + 0.4,
                    math.degrees(am) + 90.0, chord / 100.0, 0.5, 0.008))
    log(f"plaza paving: {nx * ny} slabs ({fx1 - fx0:.0f} x {fy1 - fy0:.0f}), inlay ring r {r:.0f}")


# ------------------------------------------------------------------ the wheel
def rim_ring(P):
    """Two rim trusses (one per side): outer and inner chord on 88 segments, a zigzag diagonal in each bay, a
    soft-white light at every other joint on the outer face."""
    for side in (-1, 1):
        x = WX + side * RIM_DX
        r_out, r_in = RIM_R + 25.0, RIM_R - 75.0
        for i in range(N_SEG):
            t0 = 360.0 * i / N_SEG
            t1 = 360.0 * (i + 1) / N_SEG
            a0 = math.radians(t0)
            a1 = math.radians(t1)
            plane_piece(P, "rim_out", M["white"], x,
                        WY + r_out * math.cos(a0), HZ + r_out * math.sin(a0),
                        WY + r_out * math.cos(a1), HZ + r_out * math.sin(a1), 30.0, 36.0)
            plane_piece(P, "rim_in", M["white"], x,
                        WY + r_in * math.cos(a0), HZ + r_in * math.sin(a0),
                        WY + r_in * math.cos(a1), HZ + r_in * math.sin(a1), 30.0, 36.0)
            if i % 2 == 0:      # zigzag: outer at t0 down to inner at t1 (and back next bay)
                a, b = (r_out, a0), (r_in, a1)
            else:
                a, b = (r_in, a0), (r_out, a1)
            plane_piece(P, "rim_brace", M["steel"], x,
                        WY + a[0] * math.cos(a[1]), HZ + a[0] * math.sin(a[1]),
                        WY + b[0] * math.cos(b[1]), HZ + b[0] * math.sin(b[1]), 18.0, 18.0)
            if i % 2 == 0:
                rm = RIM_R + 40.0
                h0, h1 = math.radians(t0 - 0.22), math.radians(t0 + 0.22)
                plane_piece(P, "rim_light", M["glow"], x,
                            WY + rm * math.cos(h0), HZ + rm * math.sin(h0),
                            WY + rm * math.cos(h1), HZ + rm * math.sin(h1), 14.0, 12.0, shadow=False)
    log(f"wheel rim: 2 trusses x {N_SEG} segments (outer + inner chord + zigzag brace), soft-white light every other joint")


def rim_cross(P):
    """Axle-wise connectors tying the two rim trusses together at every cabin station."""
    for k in range(N_CAB):
        a = math.radians(360.0 * k / N_CAB)
        y, z = WY + RIM_R * math.cos(a), HZ + RIM_R * math.sin(a)
        P.box("rim_cross", WX - RIM_DX, WX + RIM_DX, y - 14.0, y + 14.0, z - 14.0, z + 14.0, M["steel"])


def spokes(P):
    """Tension spokes from the hub drum to the inner chord, 64 per side, in the wheel plane."""
    r0, r1 = 270.0, RIM_R - 75.0
    for side in (-1, 1):
        x = WX + side * 390.0
        for k in range(N_SPOKE):
            a = math.radians(360.0 * k / N_SPOKE)
            plane_piece(P, "spoke", M["white"], x,
                        WY + r0 * math.cos(a), HZ + r0 * math.sin(a),
                        WY + r1 * math.cos(a), HZ + r1 * math.sin(a), 10.0, 10.0)
    log(f"wheel spokes: {2 * N_SPOKE} tension spokes ({N_SPOKE} a side) from the hub to the rim")


def hub(P):
    """The axle drum between the rims, with two end discs and a lit ring on each outer face."""
    P.add("hub", CYL, [M["white"]], xform(WX, WY, HZ, 0.0, 5.6, 5.6, 12.0, pitch=90.0))
    for side in (-1, 1):
        P.add("hub_disc", CYL, [M["steel"]], xform(WX + side * 610.0, WY, HZ, 0.0, 7.0, 7.0, 1.2, pitch=90.0))
        P.add("hub_light", CYL, [M["glow"]], xform(WX + side * 684.0, WY, HZ, 0.0, 6.2, 6.2, 0.3, pitch=90.0),
              shadow=False)


def legs(P):
    """Four splayed legs (an A-frame each side), two cross braces per frame, feet on concrete pads."""
    for sx in (-1, 1):
        x = WX + sx * 700.0
        for sy in (-1, 1):
            fy = WY + sy * LEG_SPREAD
            plane_piece(P, "leg", M["white"], x, WY, HZ, fy, ZP, 90.0, 90.0)
            P.box("leg_foot", x - 150.0, x + 150.0, fy - 150.0, fy + 150.0, ZP, ZP + 90.0, M["concrete"])
            P.box("leg_bolt", x - 170.0, x + 170.0, fy - 170.0, fy + 170.0, ZP + 90.0, ZP + 96.0, M["steel"])
            yA = fy + (WY - fy) * 90.0 / HUB_H       # steel cladding round the leg base, following the
            yB = fy + (WY - fy) * 420.0 / HUB_H      # diagonal up from the foot (the leg drifts ~70 cm
            plane_piece(P, "leg_collar", M["dark"], x, yA, ZP + 90.0, yB, ZP + 420.0, 140.0, 140.0)
            LIGHTS.append((x + sx * 300.0, fy, ZP + 80.0, 700.0, 1000.0))
            rect_claim(x - 170.0, x + 170.0, fy - 170.0, fy + 170.0, ZP, ZP + 96.0)
        for h in (1600.0, 3100.0):
            half = LEG_SPREAD * (1.0 - h / HUB_H)
            P.box("leg_brace", x - 20.0, x + 20.0, WY - half, WY + half, ZP + h - 20.0, ZP + h + 20.0, M["steel"])
    for sy in (-1, 1):
        P.box("leg_beam", WX - 700.0, WX + 700.0, WY + sy * LEG_SPREAD - 18.0, WY + sy * LEG_SPREAD + 18.0,
              ZP + 40.0, ZP + 76.0, M["steel"])
    for h in (1200.0, 2600.0):                            # cross ties between the two A-frames at the leg line
        half = LEG_SPREAD * (1.0 - h / HUB_H)
        for sy in (-1, 1):
            P.box("leg_tie", WX - 700.0, WX + 700.0, WY + sy * half - 14.0, WY + sy * half + 14.0,
                  ZP + h - 14.0, ZP + h + 14.0, M["steel"])
    log("wheel legs: 4 splayed legs on concrete feet (bolted, dark collars), 2 cross braces a side, "
        "ground beams, cross ties, 1 warm uplight per foot")


def build_cabin(n, py, pz):
    """One glass cabin as its own actor: origin at the rim hang point (WX, py, pz), parts hanging upright below
    it in the actor's own space, tagged WurkFerrisCabin so the PC can turn the wheel and swing the cabins.
    Returns True if made."""
    parts = {}

    def add(key, sm, mat, t, shadow=True):
        parts.setdefault(key, (sm, [mat], [], shadow))[2].append(t)

    def box(key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        add(key, CUBE, mat, xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 0.0,
                                  (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cylz(key, mat, z0, z1, r, shadow=True):
        add(key, CYL, mat, xform(0.0, 0.0, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    box("cab_bracket", M["steel"], -35.0, 35.0, -35.0, 35.0, -62.0, -8.0)
    cylz("cab_roof", M["white"], -52.0, -26.0, 215.0)
    cylz("cab_band", M["white"], -166.0, -154.0, 207.0)
    cylz("cab_ring", M["white"], -104.0, -96.0, 177.0)
    cylz("cab_ring", M["white"], -224.0, -216.0, 177.0)
    cylz("cab_sill", M["steel"], -276.0, -268.0, 198.0)
    cylz("cab_rub", M["dark"], -274.0, -270.0, 202.0)
    cylz("cab_ceiling", M["warm"], -72.0, -69.0, 120.0, shadow=False)
    add("cab_glass", SPHERE, M["glass"], xform(0.0, 0.0, -160.0, 0.0, 4.1, 4.1, 2.3), shadow=False)
    cylz("cab_glow", M["warm"], -248.0, -72.0, 150.0, shadow=False)
    cylz("cab_floor", M["white"], -300.0, -272.0, 200.0)
    cylz("cab_light", M["glow"], -25.0, -23.0, 205.0, shadow=False)

    try:
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(WX, py, pz),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (sm, mats, ts, shadow) in parts.items():
            add_ism_component(a, sm, mats, ts, shadow=shadow, world_space=False)
        a.set_actor_label(f"{PREFIX}cabin_{n:02d}")
        a.set_folder_path(FOLDER + "/Cabins")
        set_ride_tags(a, ("WurkFerrisCabin", "WurkRideCar", f"car:{n}", f"seat:{SEAT_CM:.0f}"))
        return True
    except Exception as ex:  # noqa: BLE001
        log(f"cabin {n} not made: {ex}")
        return False


def cabins():
    """32 upright glass cabins hung from the rim, each its own tagged actor (rideable: turning cabins)."""
    made = 0
    for k in range(N_CAB):
        a = math.radians(360.0 * k / N_CAB)
        if build_cabin(k, WY + RIM_R * math.cos(a), HZ + RIM_R * math.sin(a)):
            made += 1
    log(f"cabins: {made} of {N_CAB} made as separate actors {PREFIX}cabin_<n> tagged WurkFerrisCabin, "
        f"{RIDE_ID} (hang point at the rim, floor 300 cm below it, warm interior glow, soft-white roof light)")
    return made


# ------------------------------------------------------------------ boarding
def boarding(P):
    """Boarding deck under the wheel, reached from the entry corridor: a raised deck with steps on the west
    side, glass rails on the east side and gate posts at the west corners."""
    bx0, bx1 = WX - 800.0, WX + 800.0
    by0, by1 = WY - 400.0, WY + 500.0
    what = "boarding deck"
    if not rect_ok(bx0, bx1, by0, by1, ZP, ZP + 260.0, what, margin=10.0):
        return False
    P.box("board_deck", bx0, bx1, by0, by1, ZP, ZP + 140.0, M["concrete"])
    P.box("board_top", bx0 + 8.0, bx1 - 8.0, by0 + 8.0, by1 - 8.0, ZP + 140.0, ZP + 146.0, M["stone"])
    for i in range(3):                                  # three steps down the west side, toward the pier entry
        P.box("board_step", bx0 - (i + 1) * 40.0, bx0 - i * 40.0, by0 + 140.0 + i * 40.0, by1 - 140.0 - i * 40.0,
              ZP, ZP + 140.0 - i * 47.0, M["stone"])
    x = bx1 - 10.0                                      # glass rail on the east side; the west side is the gate
    P.box("board_rail_post", x - 5.0, x + 5.0, by0 + 10.0, by0 + 20.0, ZP + 146.0, ZP + 256.0, M["steel"])
    P.box("board_rail_post", x - 5.0, x + 5.0, by1 - 20.0, by1 - 10.0, ZP + 146.0, ZP + 256.0, M["steel"])
    P.box("board_glass", x - 1.5, x + 1.5, by0 + 20.0, by1 - 20.0, ZP + 160.0, ZP + 240.0, M["glass"])
    P.box("board_rail", x - 3.0, x + 3.0, by0 + 10.0, by1 - 10.0, ZP + 240.0, ZP + 246.0, M["steel"])
    P.box("board_rail_led", x - 1.0, x + 1.0, by0 + 10.0, by1 - 10.0, ZP + 232.0, ZP + 240.0, M["warm"],
          shadow=False)
    for yy in (by0 + 6.0, by1 - 6.0):                   # gate posts at the west corners
        P.box("board_gate", bx0 - 12.0, bx0 + 4.0, yy - 8.0, yy + 8.0, ZP + 146.0, ZP + 300.0, M["white"])
    LIGHTS.append((WX, WY, ZP + 300.0, 900.0, 800.0))
    rect_claim(bx0 - 120.0, bx1, by0, by1, ZP, ZP + 300.0)
    log(f"boarding deck: x {bx0:.0f}..{bx1:.0f}, y {by0:.0f}..{by1:.0f}, top {ZP + 146.0:.1f}, steps west, "
        f"glass rail east, gates west; lowest cabin floor {HZ - RIM_R - 300.0:.0f} ({HZ - RIM_R - 300.0 - ZP:.0f} "
        f"over the plaza, {HZ - RIM_R - 300.0 - ZP - 146.0:.0f} over the deck top)")
    return True


def boarding_sign(P):
    """A blade sign beside the boarding deck: two posts, a white panel, a warm LED line and the invented name."""
    sx, sy = WX + 900.0, WY + 1000.0
    what = "boarding sign"
    if not rect_ok(sx - 24.0, sx + 24.0, sy - 130.0, sy + 130.0, ZP, ZP + 330.0, what, margin=10.0):
        return False
    for py in (sy - 110.0, sy + 110.0):
        P.cyl("sign_post", sx, py, ZP, ZP + 320.0, 7.0, M["white"])
        P.cyl("sign_base", sx, py, ZP, ZP + 8.0, 14.0, M["dark"])
    P.box("sign_panel", sx - 10.0, sx + 10.0, sy - 125.0, sy + 125.0, ZP + 250.0, ZP + 316.0, M["white"])
    P.box("sign_led", sx - 11.0, sx - 10.0, sy - 115.0, sy + 115.0, ZP + 258.0, ZP + 264.0, M["warm"], shadow=False)
    TEXT_Q.append(("wheel_sign", "BAY VIEW WHEEL", sx - 12.0, sy, ZP + 286.0, 180.0, 11.0))
    rect_claim(sx - 24.0, sx + 24.0, sy - 130.0, sy + 130.0, ZP, ZP + 330.0)
    return True


# ------------------------------------------------------------------ plaza furniture
def planter(P, x0, x1, y0, y1, h=46.0, palms=0, shrubs=3):
    """A raised concrete planter with a stone coping, soil and planting. One clear check for the whole bed."""
    what = f"planter {x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}"
    if not rect_ok(x0, x1, y0, y1, ZP, ZP + h + (1100.0 if palms else 120.0), what, margin=10.0):
        return False
    t = 12.0
    P.box("planter_wall", x0, x1, y0, y0 + t, ZP, ZP + h, M["concrete"])
    P.box("planter_wall", x0, x1, y1 - t, y1, ZP, ZP + h, M["concrete"])
    P.box("planter_wall", x0, x0 + t, y0 + t, y1 - t, ZP, ZP + h, M["concrete"])
    P.box("planter_wall", x1 - t, x1, y0 + t, y1 - t, ZP, ZP + h, M["concrete"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y0 - 3.0, y0 + t + 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y1 - t - 3.0, y1 + 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x0 - 3.0, x0 + t + 3.0, y0 + t + 3.0, y1 - t - 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x1 - t - 3.0, x1 + 3.0, y0 + t + 3.0, y1 - t - 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_soil", x0 + t, x1 - t, y0 + t, y1 - t, ZP + h - 10.0, ZP + h - 3.0, M["soil"])
    rect_claim(x0, x1, y0, y1, ZP, ZP + h + (1100.0 if palms else 120.0))
    for k in range(palms):
        px = x0 + (x1 - x0) * (k + 1.0) / (palms + 1.0)
        py = (y0 + y1) / 2.0
        palm(P, px, py, ZP + h - 3.0, 0.95 + 0.15 * RNG.random())
    for k in range(shrubs):
        px = x0 + (x1 - x0) * (k + 0.5) / max(1, shrubs)
        py = y0 + (y1 - y0) * (0.35 + 0.3 * RNG.random())
        P.add("shrub", MESH["shrub"], [M["leaf"]], xform(px, py, ZP + h - 3.0, RNG.uniform(0, 360),
                                                       0.6 + 0.35 * RNG.random()))
    return True


def palm(P, x, y, z, s):
    P.add("palm", MESH["palm"], [], xform(x, y, z, RNG.uniform(0, 360), s))


def bench(P, x, y, yaw):
    """A modern bench: graphite seat and back slats on black steel frames, facing local +y. The clear box
    follows the yaw (a bench turned 90 degrees runs along y, not x)."""
    hx, hy = (70.0, 110.0) if abs(abs(yaw) % 180.0 - 90.0) < 1.0 else (110.0, 70.0)
    what = f"bench at {x:.0f}, {y:.0f}"
    if not rect_ok(x - hx, x + hx, y - hy, y + hy, ZP, ZP + 90.0, what, margin=10.0):
        return False
    for ly in (-16.0, 0.0, 16.0):
        lbox(P, "bench_slat", M["dark"], x, y, yaw, -90.0, 90.0, ly - 5.0, ly + 5.0, ZP + 44.0, ZP + 48.0)
    for k, lz in enumerate((66.0, 80.0)):
        lbox(P, "bench_back", M["dark"], x, y, yaw, -90.0, 90.0, -24.0 - k * 3.0, -18.0 - k * 3.0, ZP + lz, ZP + lz + 4.0)
    for lx in (-78.0, 78.0):
        lbox(P, "bench_frame", M["black"], x, y, yaw, lx - 3.0, lx + 3.0, -20.0, -14.0, ZP, ZP + 44.0)
        lbox(P, "bench_frame", M["black"], x, y, yaw, lx - 3.0, lx + 3.0, 14.0, 20.0, ZP, ZP + 44.0)
        lbox(P, "bench_frame", M["black"], x, y, yaw, lx - 3.0, lx + 3.0, -24.0, -20.0, ZP + 44.0, ZP + 84.0)
    rect_claim(x - hx, x + hx, y - hy, y + hy, ZP, ZP + 90.0)
    return True


def bollard(P, x, y):
    if not rect_ok(x - 12.0, x + 12.0, y - 12.0, y + 12.0, ZP, ZP + 76.0, f"bollard at {x:.0f}, {y:.0f}", margin=5.0):
        return False
    P.cyl("bollard_body", x, y, ZP, ZP + 64.0, 8.0, M["dark"])
    P.cyl("bollard_band", x, y, ZP + 64.0, ZP + 71.0, 7.4, M["warm"], shadow=False)
    P.cyl("bollard_cap", x, y, ZP + 71.0, ZP + 76.0, 9.0, M["dark"])
    return True


def bistro_set(P, x, y, yaw):
    what = f"bistro set at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 150.0, x + 150.0, y - 150.0, y + 150.0, ZP, ZP + 100.0, what, margin=10.0):
        return False
    lcyl(P, "table_top", M["stone"], x, y, yaw, 0.0, 0.0, ZP + 70.0, ZP + 75.0, 40.0)
    lcyl(P, "table_post", M["dark"], x, y, yaw, 0.0, 0.0, ZP, ZP + 70.0, 4.0)
    lcyl(P, "table_base", M["dark"], x, y, yaw, 0.0, 0.0, ZP, ZP + 3.0, 24.0)
    for sgn in (-1, 1):
        cx, cy = to_world(x, y, yaw, 0.0, sgn * 75.0)
        fyaw = yaw + (180.0 if sgn > 0 else 0.0)          # the chair faces the table
        lbox(P, "chair_seat", M["white"], cx, cy, fyaw,
             -22.0, 22.0, -22.0, 22.0, ZP + 42.0, ZP + 47.0)
        lbox(P, "chair_back", M["white"], cx, cy, fyaw,
             -22.0, 22.0, -26.0, -22.0, ZP + 47.0, ZP + 92.0)
        for lx in (-18.0, 18.0):
            for ly in (-18.0, 18.0):
                lbox(P, "chair_leg", M["dark"], cx, cy, fyaw, lx - 2.0, lx + 2.0, ly - 2.0, ly + 2.0, ZP, ZP + 42.0)
    rect_claim(x - 150.0, x + 150.0, y - 150.0, y + 150.0, ZP, ZP + 80.0)
    return True


def stool(P, ox, oy, yaw, lx, ly, zb=None):
    zb = ZP if zb is None else zb
    wx, wy = to_world(ox, oy, yaw, lx, ly)
    P.cyl("stool_seat", wx, wy, zb + 70.0, zb + 76.0, 19.0, M["white"])
    P.cyl("stool_post", wx, wy, zb + 4.0, zb + 70.0, 3.5, M["dark"])
    P.cyl("stool_base", wx, wy, zb, zb + 4.0, 22.0, M["dark"])


def bar(P, ox, oy, yaw, name, tag):
    """An 8 x 5 m open-air cafe bar: floor, back wall, counter with a stone top and foot rail, lit bottle
    shelves, stools, a pergola, a lit name sign and one warm shadowless light. The clear box follows the yaw
    (the bar runs 800 along local x and 500 along local y, plus margin)."""
    if abs(abs(yaw) % 180.0 - 90.0) < 1.0:
        hx, hy = 290.0, 430.0
    else:
        hx, hy = 430.0, 290.0
    what = f"cafe {name}"
    if not rect_ok(ox - hx, ox + hx, oy - hy, oy + hy, ZP, ZP + 360.0, what, margin=20.0):
        return False
    lbox(P, "bar_floor", M["stone"], ox, oy, yaw, -400.0, 400.0, -250.0, 250.0, ZP, ZP + 8.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -400.0, 400.0, -250.0, -220.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -400.0, -370.0, -220.0, 40.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, 370.0, 400.0, -220.0, 40.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_counter", M["concrete"], ox, oy, yaw, -320.0, 320.0, -40.0, 40.0, ZP + 8.0, ZP + 104.0)
    lbox(P, "bar_top", M["stone"], ox, oy, yaw, -330.0, 330.0, -50.0, 50.0, ZP + 104.0, ZP + 112.0)
    lbox(P, "bar_counter_led", M["warm"], ox, oy, yaw, -330.0, 330.0, 50.0, 52.0, ZP + 100.0, ZP + 104.0,
         shadow=False)
    lbox(P, "bar_rail", M["steel"], ox, oy, yaw, -300.0, 300.0, 62.0, 70.0, ZP + 18.0, ZP + 24.0)
    for lx in range(-300, 301, 60):                           # crafted battens on the counter face
        lbox(P, "bar_batten", M["dark"], ox, oy, yaw, lx - 3.0, lx + 3.0, 40.0, 43.0, ZP + 8.0, ZP + 104.0)
    for zz in (150.0, 200.0, 250.0):
        lbox(P, "bar_shelf", M["white"], ox, oy, yaw, -360.0, 360.0, -218.0, -190.0, ZP + zz, ZP + zz + 4.0)
        lbox(P, "bar_shelf_led", M["warm"], ox, oy, yaw, -360.0, 360.0, -192.0, -190.0, ZP + zz - 2.0, ZP + zz,
             shadow=False)
        lx = -330.0
        while lx < 320.0:
            h = 18.0 + 8.0 * RNG.random()
            lbox(P, "bar_bottle", M["warm"], ox, oy, yaw, lx, lx + 7.0, -214.0, -196.0, ZP + zz + 4.0,
                 ZP + zz + 4.0 + h, shadow=False)
            lx += 24.0
    for lx in (-200.0, -100.0, 0.0, 100.0, 200.0):
        stool(P, ox, oy, yaw, lx, 88.0, ZP + 8.0)
    for lx in (-360.0, 360.0):
        for ly in (-210.0, 210.0):
            lbox(P, "bar_post", M["steel"], ox, oy, yaw, lx - 4.0, lx + 4.0, ly - 4.0, ly + 4.0, ZP + 8.0, ZP + 300.0)
    for ly in (-210.0, 210.0):
        lbox(P, "bar_beam", M["steel"], ox, oy, yaw, -364.0, 364.0, ly - 5.0, ly + 5.0, ZP + 300.0, ZP + 320.0)
    ly = -200.0
    while ly < 220.0:
        lbox(P, "bar_slat", M["white"], ox, oy, yaw, -360.0, 360.0, ly - 3.0, ly + 3.0, ZP + 320.0, ZP + 326.0)
        ly += 40.0
    lbox(P, "bar_sign", M["dark"], ox, oy, yaw, -250.0, 250.0, 130.0, 146.0, ZP + 226.0, ZP + 292.0)
    lbox(P, "bar_sign_led", M["warm"], ox, oy, yaw, -240.0, 240.0, 128.0, 130.0, ZP + 236.0, ZP + 282.0,
         shadow=False)
    for lx in (-230.0, 230.0):                              # hanger rods up to the pergola beam
        lbox(P, "bar_sign_rod", M["steel"], ox, oy, yaw, lx - 2.0, lx + 2.0, 136.0, 140.0, ZP + 292.0, ZP + 320.0)
    tx, ty = to_world(ox, oy, yaw, 0.0, 152.0)
    TEXT_Q.append((f"{tag}_name", name, tx, ty, ZP + 258.0, yaw + 90.0, 10.0))
    lx, ly2 = to_world(ox, oy, yaw, 0.0, 0.0)
    LIGHTS.append((lx, ly2, ZP + 250.0, 1400.0, 800.0))
    rect_claim(ox - hx, ox + hx, oy - hy, oy + hy, ZP, ZP + 360.0)
    log(f"cafe {name}: at ({ox:.0f}, {oy:.0f}) yaw {yaw:.0f}, 8 x 5 m, counter and lit shelves, 5 stools, pergola, sign")
    return True


# ------------------------------------------------------------------ queue garden
def queue_runs():
    """Three switchback runs on the south wing (x offset from the wheel centre, y offset, x offset at the
    end): walked in order. Computed from WX/WY because the site is chosen at run time."""
    return ((-1400.0, -2400.0, 1400.0), (1400.0, -1950.0, -1400.0), (-1400.0, -1500.0, 0.0))


def queue(P):
    """The queue garden: three switchback runs between clipped hedge beds, rope posts on both sides, then the
    approach lane north from the last run to the boarding gate steps."""
    for k, (dx0, dy, dx1) in enumerate(queue_runs()):
        x0, x1 = WX + dx0, WX + dx1
        y = WY + dy
        what = f"queue run {k + 1}"
        if not rect_ok(min(x0, x1) - 10.0, max(x0, x1) + 10.0, y - 130.0, y + 130.0, ZP, ZP + 100.0, what, margin=5.0):
            continue
        n = max(1, int(abs(x1 - x0) // 250.0))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for ddy in (-115.0, 115.0):
                P.cyl("queue_post", x, y + ddy, ZP, ZP + 92.0, 3.5, M["steel"])
                P.cyl("queue_base", x, y + ddy, ZP, ZP + 3.0, 10.0, M["dark"])
                P.cyl("queue_cap", x, y + ddy, ZP + 92.0, ZP + 96.0, 4.5, M["warm"], shadow=False)
        for ddy in (-118.0, 112.0):
            P.box("queue_rope", min(x0, x1), max(x0, x1), y + ddy, y + ddy + 6.0, ZP + 78.0, ZP + 82.0, M["warm"],
                  shadow=False)
        rect_claim(min(x0, x1) - 10.0, max(x0, x1) + 10.0, y - 130.0, y + 130.0, ZP, ZP + 100.0)
    for y0, y1 in ((WY - 2260.0, WY - 2090.0), (WY - 1810.0, WY - 1640.0)):
        planter(P, WX - 1350.0, WX + 1350.0, y0, y1, 40.0, palms=0, shrubs=8)
    # the approach lane from the last switchback (which ends at x WX, y WY-1500) north to just south of the
    # boarding deck; its box starts 10 cm north of the last run's claim and stops south of the deck's claim,
    # so it never fights this job's own claims, and the open plaza west of it leads to the deck's west steps
    ly0, ly1 = WY - 1360.0, WY - 510.0
    what = "queue approach"
    if rect_ok(WX - 125.0, WX + 125.0, ly0, ly1, ZP, ZP + 100.0, what, margin=5.0):
        y = ly0
        while y <= ly1:
            for dx in (-115.0, 115.0):
                P.cyl("queue_post", WX + dx, y, ZP, ZP + 92.0, 3.5, M["steel"])
                P.cyl("queue_base", WX + dx, y, ZP, ZP + 3.0, 10.0, M["dark"])
                P.cyl("queue_cap", WX + dx, y, ZP + 92.0, ZP + 96.0, 4.5, M["warm"], shadow=False)
            y += 250.0
        for dx in (-118.0, 112.0):
            P.box("queue_rope", WX + dx, WX + dx + 6.0, ly0, ly1, ZP + 78.0, ZP + 82.0, M["warm"], shadow=False)
        rect_claim(WX - 125.0, WX + 125.0, ly0, ly1, ZP, ZP + 100.0)


def kiosk(P):
    """Ticket kiosk at the east end of the queue garden: white box, glass front, warm lit counter and sign."""
    ox, oy, yaw = WX + 1350.0, WY - 1000.0, 0.0
    what = "ticket kiosk"
    if not rect_ok(ox - 280.0, ox + 280.0, oy - 180.0, oy + 180.0, ZP, ZP + 330.0, what, margin=10.0):
        return False
    lbox(P, "kiosk_body", M["white"], ox, oy, yaw, -260.0, 260.0, -160.0, 160.0, ZP, ZP + 300.0)
    lbox(P, "kiosk_plinth", M["dark"], ox, oy, yaw, -264.0, 264.0, -164.0, 164.0, ZP, ZP + 14.0)
    lbox(P, "kiosk_cap", M["white"], ox, oy, yaw, -270.0, 270.0, -170.0, 170.0, ZP + 300.0, ZP + 312.0)
    lbox(P, "kiosk_cap_led", M["warm"], ox, oy, yaw, -260.0, 260.0, 168.0, 170.0, ZP + 296.0, ZP + 300.0,
         shadow=False)
    lbox(P, "kiosk_menu", M["dark"], ox, oy, yaw, 260.0, 262.0, -120.0, 120.0, ZP + 110.0, ZP + 250.0)
    for mz in (150.0, 180.0, 210.0):
        lbox(P, "kiosk_menu_line", M["warm"], ox, oy, yaw, 262.0, 263.0, -100.0, 100.0, ZP + mz, ZP + mz + 4.0,
             shadow=False)
    lbox(P, "kiosk_glass", M["glass"], ox, oy, yaw, -230.0, 230.0, 148.0, 156.0, ZP + 90.0, ZP + 270.0)
    lbox(P, "kiosk_counter", M["stone"], ox, oy, yaw, -230.0, 230.0, 120.0, 170.0, ZP + 90.0, ZP + 100.0)
    lbox(P, "kiosk_sign", M["dark"], ox, oy, yaw, -240.0, 240.0, 150.0, 162.0, ZP + 270.0, ZP + 314.0)
    lbox(P, "kiosk_led", M["warm"], ox, oy, yaw, -228.0, 228.0, 158.0, 160.0, ZP + 276.0, ZP + 306.0, shadow=False)
    TEXT_Q.append(("tickets", "TICKETS", ox, oy + 164.0, ZP + 291.0, 90.0, 8.5))
    LIGHTS.append((ox, oy + 200.0, ZP + 260.0, 900.0, 600.0))
    rect_claim(ox - 280.0, ox + 280.0, oy - 180.0, oy + 180.0, ZP, ZP + 330.0)
    log(f"ticket kiosk at ({ox:.0f}, {oy:.0f}): 5.2 x 3.2 m, glass front, lit counter and sign")
    return True


# ------------------------------------------------------------------ lights, text
LIGHTS = []        # (x, y, z, intensity, radius): warm point lights, never shadows
TEXT_Q = []        # (label, words, x, y, z, yaw, size)


def spawn_lights():
    n = 0
    for k, (x, y, z, inten, rad) in enumerate(LIGHTS):
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label(f"{PREFIX}light_{k:02d}")
            a.set_folder_path(FOLDER)
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=255, g=226, b=186, a=255))
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {k} failed: {ex}")
    log(f"lights: {n} warm point lights (no shadows)")


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size in TEXT_Q:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=235, g=240, b=248, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log(f"text alignment not set for {label}: {ex}")
            a.set_actor_label(PREFIX + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"text {label} not made: {ex}")
    log(f"texts: {n} TextRender actors")


# ------------------------------------------------------------------ site
# Pier-head candidates, tried in order: (wheel centre x, y). The platform always butts pier1's connector line
# (its west edge 2 cm east of the pier end via the connector deck), extends PLAT_HALF_X east-west about the
# centre, and the wheel disc and both footprints must be clear (boats included) before a candidate wins.
CANDIDATES = ((16200.0, 1700.0), (15800.0, 1700.0), (16600.0, 1700.0), (16200.0, 2100.0),
              (16200.0, 1300.0), (15400.0, 1700.0), (17000.0, 1700.0), (16200.0, 2500.0))


def find_site():
    """The first candidate whose connector, platform footprint (piles included, from the seabed to the slab
    top) and wheel disc are all clear, over open water. Returns (x, y) or None."""
    for (cx, cy) in CANDIDATES:
        g = CLEAR.ground(cx, cy, -3400.0)     # a few metres over the water surface, never from the sky
        if g is None:
            log(f"site ({cx:.0f}, {cy:.0f}): no ground traced under it, next")
            continue
        if g > -3720.0:                       # traced something at/above pier-deck level: not open water here
            log(f"site ({cx:.0f}, {cy:.0f}): traced top {g:.1f} is at deck level, not open water, next")
            continue
        px0, px1 = cx - PLAT_HALF_X, cx + PLAT_HALF_X
        py0, py1 = cy - PLAT_HALF_Y, cy + PLAT_HALF_Y
        why = CLEAR.blocked_by(PIER_END_X + 2.0, px0 + 200.0, cy - 200.0, cy + 200.0,
                               PILE_BOT, CONN_TOP + 108.0, margin=0.0)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): connector blocked by {why}, next")
            continue
        why = CLEAR.blocked_by(px0, px1, py0, py1, PILE_BOT, PLAT_TOP, margin=0.0)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): platform footprint blocked by {why}, next")
            continue
        why = CLEAR.blocked_by(cx - 900.0, cx + 900.0, cy - RIM_R - 100.0, cy + RIM_R + 100.0,
                               PLAT_TOP + 1600.0, PLAT_TOP + HUB_H + RIM_R + 200.0)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): wheel disc blocked by {why}, next")
            continue
        return cx, cy
    return None


def main():
    global WX, WY, PX0, PX1, PY0, PY1, ZP, HZ, CLEAR
    log("par_bay_view_ferris: start (prefix %s, folder %s)" % (PREFIX, FOLDER))

    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed for %s: %s" % (label, ex))
    log("par_bay_view_ferris: removed %d actors with prefix %s" % (removed, PREFIX))

    missing = [p for p in list(MAT.values()) + list(MESH.values())
               if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))
    M.update({k: unreal.load_asset(p) for k, p in MAT.items()})

    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True)
    site = find_site()
    if site is None:
        log("NO SITE: no pier-head candidate at the north pier was clear; nothing built")
        return False
    WX, WY = site
    PX0, PX1 = WX - PLAT_HALF_X, WX + PLAT_HALF_X
    PY0, PY1 = WY - PLAT_HALF_Y, WY + PLAT_HALF_Y
    ZP = PLAT_TOP + PAVE_T
    HZ = ZP + HUB_H
    log(f"site: wheel centre ({WX:.0f}, {WY:.0f}), platform x {PX0:.0f}..{PX1:.0f}, y {PY0:.0f}..{PY1:.0f}, "
        f"slab top {PLAT_TOP:.2f}, plaza top {ZP:.2f}, hub {HZ:.2f}, rim top {HZ + RIM_R:.2f} "
        f"({HZ + RIM_R - ZP:.0f} cm over the plaza)")

    P = Batch()
    del LIGHTS[:]
    del TEXT_Q[:]
    connector_and_platform(P)
    paving(P)
    rim_ring(P)
    rim_cross(P)
    spokes(P)
    hub(P)
    legs(P)
    n_cabins = cabins()
    boarding(P)
    boarding_sign(P)
    kiosk(P)
    queue(P)
    bar(P, WX, WY + 2900.0, 180.0, "PIERHEAD CAFE", "cafe_north")
    bar(P, WX + 1200.0, WY - 2950.0, 0.0, "LANTERN BAR", "cafe_south")
    for yy in (WY - 1850.0, WY + 900.0, WY + 1500.0, WY + 2800.0):   # benches along the east edge, facing the bay
        bench(P, WX + 1500.0, yy, -90.0)
    bench(P, WX - 1400.0, WY + 900.0, -90.0)                           # facing the wheel from the entry side
    bench(P, WX - 1400.0, WY - 900.0, -90.0)
    for (x, y) in ((WX - 1100.0, WY + 2750.0), (WX + 1100.0, WY + 2750.0)):
        bistro_set(P, x, y, 0.0)
    for (x0, x1, y0, y1, npalm) in ((WX + 1350.0, WX + 1620.0, WY + 1850.0, WY + 2550.0, 2),
                                    (PX0 + 120.0, PX0 + 390.0, PY0 + 120.0, PY0 + 920.0, 2),
                                    (PX0 + 120.0, PX0 + 390.0, PY1 - 920.0, PY1 - 120.0, 2)):
        planter(P, x0, x1, y0, y1, 46.0, palms=npalm, shrubs=5)
    for (x, y) in ((PX0 + 160.0, WY - 350.0), (PX0 + 160.0, WY + 350.0),
                   (PX1 - 160.0, WY - 350.0), (PX1 - 160.0, WY + 350.0)):
        bollard(P, x, y)
    counts = P.flush()
    tag_ride_parts()
    ride_markers()
    spawn_lights()
    spawn_texts()
    for key in sorted(counts):
        log(f"actor {PREFIX}{key}: {counts[key]} instances")
    log(f"par_bay_view_ferris: done: {len(counts)} part actors, {sum(counts.values())} instances, "
        f"{n_cabins} cabin actors, {CLEAR.skipped} spots skipped (blocked)")
    return True


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_bay_view_ferris")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[pbvfx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
