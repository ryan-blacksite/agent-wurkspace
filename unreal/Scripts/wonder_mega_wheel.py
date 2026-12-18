"""1168 wonder_mega_wheel (prefix wmwx_, folder City/Attractions/MegaWheel).

SWARM.md table row 1168, word for word:
    "The world's biggest Ferris wheel on the `wheel` site: measure the tallest tower other than the 600 m landmark
    supertall and make the wheel at least that tall (the core towers reach 450 m), never above 560 m. Steel rim
    trusses, cable spokes, a lit hub, splayed legs, 64 big glass cabins, each its own actor (hub tagged WurkRideHub,
    cabins WurkFerrisCabin, all `ride:wmwx_mega`), a boarding deck level with the lowest cabin and a WurkRideStation,
    a plaza with bars, a queue garden and LED rim lights. A `wheel` ride."

What it builds and where (runtime-checked, nothing guessed in advance): the world's biggest Ferris wheel on the
`wheel` site from job 1162 (a 300 x 300 m bay platform in view of downtown, the first clear of the three WHEEL_CANDS
rects in sys_attraction_sites.py). At run time it measures the tallest built tower from the clearance scan (boxes at
least 200 m tall, the 600 m landmark supertall excluded) and sizes the wheel rim top that tall above its platform deck
(at least 450 m for the core towers, never above 560 m). Steel twin rim trusses with zigzag bracing, cable spokes from
a drum hub, a lit hub ring on each face, four splayed legs on concrete feet, 64 big glass cabins each its own actor
(origin at its rim hang point, tagged WurkFerrisCabin, WurkRideCar, car:<n>, seat:<cm>), a WurkRideHub marker at the
axle centre, every actor tagged ride:wmwx_mega, a raised boarding deck level with the lowest cabin floor carrying a
WurkRideStation pad (type:wheel), and round the base a plaza deck on piles with two bars, a ticket kiosk, a waiting
canopy, a queue garden with rope lanes and hedge beds, planters with palms, benches, bistro sets, bollards, alternating
warm/cool LED rim lights and warm shadowless point lights. A `wheel` ride per the "Everything works" contract.

Additions only: destroys only wmwx_* actors at the start, hides/moves nothing else. Own materials only, made in
/Game/City/Attractions/MegaWheel. Engine shapes only, no outside meshes.

Run in the live editor (PC session only):
    py "Scripts/wonder_mega_wheel.py"
Log: wonder_mega_wheel.txt next to this script. Units are cm, z is up. Bay water z -3750.
Model: Muse Spark 1.3
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

PREFIX = "wmwx_"
FOLDER = "City/Attractions/MegaWheel"
GAME = "/Game/City/Attractions/MegaWheel"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0
DECK_LIFT = 800.0            # platform deck top above the water surface
N_CAB = 64                   # big glass cabins, each its own actor
N_SEG = 144                  # rim truss segments per ring
N_SPOKE = 64                 # cable spokes per side
EXCLUDE_H = 59000.0          # boxes this tall or taller are the 600 m landmark, not a tower to beat
MIN_H = 45000.0              # core towers reach 450 m: the wheel is at least this tall
MAX_H = 56000.0              # never above 560 m

# `wheel` site candidates from sys_attraction_sites.py (300 x 300 m bay platforms, in view of downtown).
WHEEL_CANDS = [
    (18000.0, 48000.0, 13000.0, 43000.0),
    (21000.0, 51000.0, -70000.0, -40000.0),
    (18000.0, 48000.0, 44000.0, 74000.0),
]

RIDE_ID = "ride:wmwx_mega"
SEAT_CM = -380.0             # bench top in a cabin, below its rim hang point
RIDE_PARTS = (
    "rim_out", "rim_in", "rim_brace", "rim_light_w", "rim_light_c", "rim_cross", "spoke",
    "hub", "hub_disc", "hub_light",
    "leg", "leg_foot", "leg_bolt", "leg_collar", "leg_brace", "leg_beam", "leg_tie",
    "board_deck", "board_pier", "board_top", "board_step", "board_rail_post", "board_glass",
    "board_rail", "board_rail_led", "board_gate",
    "plat_slab", "plat_fascia", "plat_pile", "plat_beam", "plat_ring",
)

WX = WY = 0.0                # wheel centre, set in main()
DP = 0.0                     # platform deck top, set in main()
DT = 0.0                     # boarding deck top (level with the lowest cabin floor), set in main()
HZ = 0.0                     # hub centre z, set in main()
RIM_R = 20000.0              # rim radius, set in main()
RIM_DX = 600.0               # half the gap between the two rim planes
TARGET = MIN_H               # wheel height above the platform deck, set in main()

LOG = []
CLEAR = None
M = {}
RNG = random.Random(1168)
LIGHTS = []                  # (x, y, z, intensity, radius): warm/cool point lights, never shadows
TEXT_Q = []                  # (label, words, x, y, z, yaw, size)


def log(msg):
    LOG.append(str(msg))
    print("[wmwx] " + str(msg))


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


def add_ism_component(a, sm, mat_list, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent to an actor and fill it. world_space=False for the parts of a
    placed actor (a cabin), whose instances are in the actor's own space."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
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


# ------------------------------------------------------------------ materials (all made in this job's folder)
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
    """A flat material in this job's folder, loaded if a previous run made it."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    M["steel"] = make_mat("M_Wmwx_Steel", (0.88, 0.90, 0.92), rough=0.35, metal=0.9)
    M["truss"] = make_mat("M_Wmwx_Truss", (0.72, 0.74, 0.76), rough=0.45, metal=0.85)
    M["cable"] = make_mat("M_Wmwx_Cable", (0.16, 0.17, 0.19), rough=0.5, metal=0.9)
    M["glass"] = make_mat("M_Wmwx_Glass", (0.62, 0.80, 0.88), rough=0.12, metal=0.1)
    M["deck"] = make_mat("M_Wmwx_Deck", (0.52, 0.53, 0.55), rough=0.85)
    M["concrete"] = make_mat("M_Wmwx_Concrete", (0.60, 0.60, 0.59), rough=0.9)
    M["stone"] = make_mat("M_Wmwx_Stone", (0.78, 0.77, 0.74), rough=0.7)
    M["dark"] = make_mat("M_Wmwx_Dark", (0.08, 0.08, 0.09), rough=0.6, metal=0.4)
    M["white"] = make_mat("M_Wmwx_White", (0.93, 0.93, 0.94), rough=0.6)
    M["leaf"] = make_mat("M_Wmwx_Leaf", (0.16, 0.38, 0.18), rough=0.9)
    M["trunk"] = make_mat("M_Wmwx_Trunk", (0.32, 0.28, 0.24), rough=0.95)
    M["soil"] = make_mat("M_Wmwx_Soil", (0.12, 0.10, 0.09), rough=1.0)
    M["warm"] = make_mat("M_Wmwx_Warm", (1.0, 0.82, 0.55), rough=0.5, emit=2.2)
    M["cool"] = make_mat("M_Wmwx_Cool", (0.65, 0.85, 1.0), rough=0.5, emit=2.2)
    log("materials: 14 made in %s" % GAME)


# ------------------------------------------------------------------ clearance
def rect_ok(x0, x1, y0, y1, z0, z1, what, margin=50.0):
    return CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def rect_claim(x0, x1, y0, y1, z0, z1):
    return CLEAR.claim(x0, x1, y0, y1, z0, z1)


def measure_tallest():
    """Tallest built tower from the clearance scan, excluding the 600 m landmark supertall: boxes at least
    200 m tall whose height is under EXCLUDE_H and whose footprint is tower-like (under 300 m across).
    Falls back to the core tower height of 450 m when the scan finds nothing measurable."""
    best, n = 0.0, 0
    for box, _who in CLEAR.boxes:
        h = box[5] - box[4]
        if h < 20000.0 or h >= EXCLUDE_H:
            continue
        if max(box[1] - box[0], box[3] - box[2]) > 30000.0:
            continue
        n += 1
        if h > best:
            best = h
    if best <= 0.0:
        log("measure: no tower-like box in the scan, falling back to the core tower height 450 m")
        best = MIN_H
    else:
        log("measure: %d tower-like boxes, tallest %.1f m (600 m landmark excluded)" % (n, best / 100.0))
    return min(max(best, MIN_H), MAX_H)


def find_site():
    """First `wheel` candidate whose platform footprint and wheel disc volume are clear. Returns the rect."""
    for (x0, x1, y0, y1) in WHEEL_CANDS:
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        why = CLEAR.blocked_by(x0, x1, y0, y1, WATER_Z - 1500.0, DP + 300.0,
                               margin=200.0)
        if why:
            log("site (%.0f, %.0f): platform blocked by %s, next" % (cx, cy, why))
            continue
        why = CLEAR.blocked_by(cx - RIM_DX - 2500.0, cx + RIM_DX + 2500.0,
                               cy - RIM_R - 800.0, cy + RIM_R + 800.0,
                               DP, DP + TARGET + 2000.0, margin=200.0)
        if why:
            log("site (%.0f, %.0f): wheel disc blocked by %s, next" % (cx, cy, why))
            continue
        return (x0, x1, y0, y1)
    return None


# ------------------------------------------------------------------ platform (new ground over the bay water)
def platform(P, x0, x1, y0, y1):
    """The 300 x 300 m platform: 25 m deck slabs, an edge fascia, a pile grid down into the water and an
    inlay ring round the wheel base. Pile bottoms sit below the water surface, out of sight."""
    step = 2500.0
    nx, ny = int(round((x1 - x0) / step)), int(round((y1 - y0) / step))
    for i in range(nx):
        for j in range(ny):
            P.box("plat_slab", x0 + i * step, x0 + (i + 1) * step, y0 + j * step, y0 + (j + 1) * step,
                  DP - 120.0, DP, M["deck"])
    for (ax0, ax1, ay0, ay1) in ((x0, x1, y0, y0 + 60.0), (x0, x1, y1 - 60.0, y1),
                                 (x0, x0 + 60.0, y0, y1), (x1 - 60.0, x1, y0, y1)):
        P.box("plat_fascia", ax0, ax1, ay0, ay1, DP - 160.0, DP, M["dark"])
    gx = int((x1 - x0) // 3000.0)
    gy = int((y1 - y0) // 3000.0)
    for i in range(gx + 1):
        for j in range(gy + 1):
            P.cyl("plat_pile", x0 + i * 3000.0, y0 + j * 3000.0, WATER_Z - 1200.0, DP - 120.0, 90.0, M["concrete"])
    for i in range(gx + 1):
        P.box("plat_beam", x0 + i * 3000.0 - 60.0, x0 + i * 3000.0 + 60.0, y0, y1, DP - 320.0, DP - 120.0,
              M["concrete"])
    n = 72
    r = RIM_R * 0.42 + 2500.0
    chord = 2.0 * r * math.sin(math.pi / n)
    for i in range(n):
        am = math.radians(360.0 * (i + 0.5) / n)
        P.add("plat_ring", CUBE, [M["stone"]],
              xform(WX + r * math.cos(am), WY + r * math.sin(am), DP + 0.4,
                    math.degrees(am) + 90.0, chord / 100.0, 0.6, 0.008))
    rect_claim(x0, x1, y0, y1, WATER_Z - 1200.0, DP + 300.0)
    log("platform: %.0f x %.0f m deck top %.1f, %d slabs, %d piles, inlay ring r %.0f"
        % ((x1 - x0) / 100.0, (y1 - y0) / 100.0, DP, nx * ny, (gx + 1) * (gy + 1), r))


# ------------------------------------------------------------------ the wheel
def rim_ring(P):
    """Two steel rim trusses (one per side): outer + inner chord on N_SEG segments, a zigzag diagonal in each
    bay, alternating warm/cool LED beads on the outer face."""
    r_out, r_in = RIM_R + 60.0, RIM_R - 180.0
    for side in (-1, 1):
        x = WX + side * RIM_DX
        for i in range(N_SEG):
            t0 = 360.0 * i / N_SEG
            t1 = 360.0 * (i + 1) / N_SEG
            a0, a1 = math.radians(t0), math.radians(t1)
            plane_piece(P, "rim_out", M["steel"], x,
                        WY + r_out * math.cos(a0), HZ + r_out * math.sin(a0),
                        WY + r_out * math.cos(a1), HZ + r_out * math.sin(a1), 70.0, 84.0)
            plane_piece(P, "rim_in", M["truss"], x,
                        WY + r_in * math.cos(a0), HZ + r_in * math.sin(a0),
                        WY + r_in * math.cos(a1), HZ + r_in * math.sin(a1), 60.0, 72.0)
            if i % 2 == 0:
                a, b = (r_out, a0), (r_in, a1)
            else:
                a, b = (r_in, a0), (r_out, a1)
            plane_piece(P, "rim_brace", M["truss"], x,
                        WY + a[0] * math.cos(a[1]), HZ + a[0] * math.sin(a[1]),
                        WY + b[0] * math.cos(b[1]), HZ + b[0] * math.sin(b[1]), 36.0, 36.0)
            if i % 3 == 0:
                key = "rim_light_w" if (i // 3) % 2 == 0 else "rim_light_c"
                mat = M["warm"] if (i // 3) % 2 == 0 else M["cool"]
                rm = RIM_R + 110.0
                h0, h1 = math.radians(t0 - 0.15), math.radians(t0 + 0.15)
                plane_piece(P, key, mat, x,
                            WY + rm * math.cos(h0), HZ + rm * math.sin(h0),
                            WY + rm * math.cos(h1), HZ + rm * math.sin(h1), 30.0, 26.0, shadow=False)
    log("wheel rim: 2 trusses x %d segments, zigzag bracing, alternating warm/cool LED beads" % N_SEG)


def rim_cross(P):
    """Axle-wise connectors tying the two rim trusses together at every cabin station."""
    for k in range(N_CAB):
        a = math.radians(360.0 * k / N_CAB)
        y, z = WY + RIM_R * math.cos(a), HZ + RIM_R * math.sin(a)
        P.box("rim_cross", WX - RIM_DX, WX + RIM_DX, y - 30.0, y + 30.0, z - 30.0, z + 30.0, M["truss"])


def spokes(P):
    """Cable spokes from the hub drum to the inner chord, N_SPOKE per side, in the wheel plane."""
    r0, r1 = 500.0, RIM_R - 180.0
    for side in (-1, 1):
        x = WX + side * (RIM_DX - 60.0)
        for k in range(N_SPOKE):
            a = math.radians(360.0 * k / N_SPOKE)
            plane_piece(P, "spoke", M["cable"], x,
                        WY + r0 * math.cos(a), HZ + r0 * math.sin(a),
                        WY + r1 * math.cos(a), HZ + r1 * math.sin(a), 20.0, 20.0)
    log("wheel spokes: %d cable spokes (%d a side) from the hub drum to the rim" % (2 * N_SPOKE, N_SPOKE))


def hub(P):
    """The axle drum between the rims, with an end disc and a lit ring on each outer face."""
    P.add("hub", CYL, [M["steel"]], xform(WX, WY, HZ, 0.0, 10.0, 10.0, (2 * RIM_DX + 800.0) / 100.0, pitch=90.0))
    for side in (-1, 1):
        P.add("hub_disc", CYL, [M["truss"]],
              xform(WX + side * (RIM_DX + 120.0), WY, HZ, 0.0, 15.0, 15.0, 2.4, pitch=90.0))
        P.add("hub_light", CYL, [M["warm"]],
              xform(WX + side * (RIM_DX + 260.0), WY, HZ, 0.0, 13.0, 13.0, 0.6, pitch=90.0), shadow=False)


def legs(P):
    """Four splayed legs (an A-frame each side), cross braces, feet on concrete pads, ground beams and ties."""
    spread = RIM_R * 0.30
    for sx in (-1, 1):
        x = WX + sx * 1100.0
        for sy in (-1, 1):
            fy = WY + sy * spread
            plane_piece(P, "leg", M["steel"], x, WY, HZ - 400.0, fy, DP, 150.0, 150.0)
            P.box("leg_foot", x - 350.0, x + 350.0, fy - 350.0, fy + 350.0, DP, DP + 180.0, M["concrete"])
            P.box("leg_bolt", x - 380.0, x + 380.0, fy - 380.0, fy + 380.0, DP + 180.0, DP + 192.0, M["cable"])
            yA = fy + (WY - fy) * 200.0 / (HZ - DP)
            yB = fy + (WY - fy) * 900.0 / (HZ - DP)
            plane_piece(P, "leg_collar", M["dark"], x, yA, DP + 180.0, yB, DP + 900.0, 260.0, 260.0)
            LIGHTS.append((x + sx * 700.0, fy, DP + 160.0, 900.0, 1400.0))
            rect_claim(x - 380.0, x + 380.0, fy - 380.0, fy + 380.0, DP, DP + 192.0)
        for hfrac in (0.35, 0.65):
            h = DP + (HZ - DP) * hfrac
            half = spread * (1.0 - hfrac)
            P.box("leg_brace", x - 40.0, x + 40.0, WY - half, WY + half, h - 40.0, h + 40.0, M["truss"])
    for sy in (-1, 1):
        P.box("leg_beam", WX - 1100.0, WX + 1100.0, WY + sy * spread - 40.0, WY + sy * spread + 40.0,
              DP + 80.0, DP + 160.0, M["truss"])
    for hfrac in (0.3, 0.6):
        h = DP + (HZ - DP) * hfrac
        half = spread * (1.0 - hfrac)
        for sy in (-1, 1):
            P.box("leg_tie", WX - 1100.0, WX + 1100.0, WY + sy * half - 30.0, WY + sy * half + 30.0,
                  h - 30.0, h + 30.0, M["truss"])
    log("wheel legs: 4 splayed legs on concrete feet, 2 cross braces a side, ground beams, cross ties")


def rel(t, origin):
    """A world transform expressed in the space of an actor standing at `origin` (no rotation)."""
    tr = t.translation
    return unreal.Transform(unreal.Vector(tr.x - origin[0], tr.y - origin[1], tr.z - origin[2]),
                            t.rotation.rotator(), t.scale3d)


def cabin_parts(P, py, pz):
    """One big glass cabin's pieces queued in P, hung upright from the rim point (WX, py, pz): steel bracket,
    white roof and floor rings, a glass body with a warm interior, a bench and a framed door facing outward."""
    P.box("cab_bracket", WX - 70.0, WX + 70.0, py - 70.0, py + 70.0, pz - 120.0, pz - 12.0, M["cable"])
    P.cyl("cab_roof", WX, py, pz - 100.0, pz - 48.0, 330.0, M["white"])
    P.cyl("cab_band", WX, py, pz - 300.0, pz - 282.0, 318.0, M["white"])
    P.cyl("cab_ring", WX, py, pz - 188.0, pz - 176.0, 272.0, M["steel"])
    P.cyl("cab_ring", WX, py, pz - 392.0, pz - 380.0, 272.0, M["steel"])
    P.cyl("cab_sill", WX, py, pz - 470.0, pz - 458.0, 305.0, M["steel"])
    P.cyl("cab_rub", WX, py, pz - 468.0, pz - 460.0, 310.0, M["dark"])
    P.cyl("cab_ceiling", WX, py, pz - 120.0, pz - 116.0, 190.0, M["warm"], shadow=False)
    P.add("cab_glass", SPHERE, [M["glass"]], xform(WX, py, pz - 280.0, 0.0, 6.3, 6.3, 3.5))
    P.cyl("cab_glow", WX, py, pz - 420.0, pz - 120.0, 230.0, M["warm"], shadow=False)
    P.cyl("cab_floor", WX, py, pz - 500.0, pz - 458.0, 308.0, M["stone"])
    P.cyl("cab_light", WX, py, pz - 47.0, pz - 43.0, 315.0, M["cool"], shadow=False)
    P.box("cab_bench", WX - 200.0, WX + 200.0, py - 90.0, py - 40.0, pz - 458.0, pz - 380.0, M["dark"])
    P.box("cab_door", WX - 318.0, WX - 310.0, py - 90.0, py + 90.0, pz - 450.0, pz - 190.0, M["steel"])


def cabin_actor(n, hang, parts):
    """One cabin as its own actor, origin at its rim hang point, its parts in the actor's own space, tagged
    WurkFerrisCabin (+ ride id, WurkRideCar, car and seat) so the ride system can turn the wheel and keep it upright."""
    try:
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(hang[0], hang[1], hang[2]),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (sm, mats, ts, shadow) in parts.q.items():
            add_ism_component(a, sm, mats, [rel(t, hang) for t in ts], shadow=shadow, world_space=False)
        a.set_actor_label("%scabin_%02d" % (PREFIX, n))
        a.set_folder_path(FOLDER)
        set_ride_tags(a, ("WurkFerrisCabin", "WurkRideCar", "car:%d" % n, "seat:%.0f" % SEAT_CM))
        return True
    except Exception as ex:  # noqa: BLE001
        log("cabin %d not made: %s" % (n, ex))
        return False


def cabins():
    """64 big upright glass cabins hung from the rim, each its own actor at its hang point (rideable)."""
    made = 0
    for k in range(N_CAB):
        a = math.radians(360.0 * k / N_CAB)
        py = WY + RIM_R * math.cos(a)
        pz = HZ + RIM_R * math.sin(a)
        sub = Batch()
        cabin_parts(sub, py, pz)
        if cabin_actor(k, (WX, py, pz), sub):
            made += 1
    log("cabins: %d of %d glass cabins as their own actors %scabin_<n> tagged WurkFerrisCabin, %s"
        % (made, N_CAB, PREFIX, RIDE_ID))


def ride_markers():
    """The hub and station tag actors: a WurkRideHub at the axle centre and a WurkRideStation pad on the
    boarding deck (0.5 cm over the deck top so no faces are coplanar)."""
    try:
        h = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(WX, WY, HZ))
        h.set_actor_label(PREFIX + "ride_hub")
        h.set_folder_path(FOLDER)
        set_ride_tags(h, ("WurkRideHub",))
    except Exception as ex:  # noqa: BLE001
        log("ride hub not made: %s" % ex)
    try:
        s = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(WX + 700.0, WY, DT + 5.0),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        s.set_actor_label(PREFIX + "ride_station")
        s.set_actor_scale3d(unreal.Vector(5.0, 4.0, 0.1))
        s.set_folder_path(FOLDER)
        s.static_mesh_component.set_material(0, M["warm"])
        set_ride_tags(s, ("WurkRideStation", "type:wheel"))
    except Exception as ex:  # noqa: BLE001
        log("ride station not made: %s" % ex)
    log("ride markers: WurkRideHub at the axle, WurkRideStation on the boarding deck (type:wheel)")


# ------------------------------------------------------------------ boarding deck (level with the lowest cabin)
def boarding(P):
    """Raised boarding deck under the wheel, its top level with the lowest cabin floor: a slab on piers with
    steps down the south side, glass rails with LED caps and a gate post each side."""
    bx0, bx1 = WX - 1100.0, WX + 1100.0
    by0, by1 = WY - 700.0, WY + 700.0
    what = "boarding deck"
    if not rect_ok(bx0, bx1, by0, by1, DP, DT + 320.0, what, margin=10.0):
        return False
    for px in (bx0 + 200.0, WX, bx1 - 200.0):
        for py in (by0 + 150.0, by1 - 150.0):
            P.box("board_pier", px - 60.0, px + 60.0, py - 60.0, py + 60.0, DP, DT - 60.0, M["concrete"])
    P.box("board_deck", bx0, bx1, by0, by1, DT - 60.0, DT, M["concrete"])
    P.box("board_top", bx0 + 8.0, bx1 - 8.0, by0 + 8.0, by1 - 8.0, DT, DT + 6.0, M["stone"])
    nstep = 28
    rise, run = (DT - DP) / nstep, 45.0
    for i in range(nstep):                                # steps down the south side
        P.box("board_step", bx0 + 700.0, bx1 - 700.0, by0 - (i + 1) * run, by0 - i * run,
              DT - (i + 1) * rise, DT - i * rise, M["stone"])
    for x in (bx0 + 10.0, bx1 - 10.0):                    # glass rails on the two open sides
        P.box("board_rail_post", x - 6.0, x + 6.0, by0 + 10.0, by0 + 22.0, DT + 6.0, DT + 116.0, M["steel"])
        P.box("board_rail_post", x - 6.0, x + 6.0, by1 - 22.0, by1 - 10.0, DT + 6.0, DT + 116.0, M["steel"])
        P.box("board_glass", x - 2.0, x + 2.0, by0 + 22.0, by1 - 22.0, DT + 20.0, DT + 100.0, M["glass"])
        P.box("board_rail", x - 4.0, x + 4.0, by0 + 10.0, by1 - 10.0, DT + 100.0, DT + 106.0, M["steel"])
        P.box("board_rail_led", x - 1.5, x + 1.5, by0 + 10.0, by1 - 10.0, DT + 92.0, DT + 100.0, M["warm"],
              shadow=False)
    for x in (bx0 + 6.0, bx1 - 6.0):                      # gate posts at the north end
        P.box("board_gate", x - 9.0, x + 9.0, by1 - 4.0, by1 + 12.0, DT + 6.0, DT + 160.0, M["white"])
    rect_claim(bx0, bx1, by0 - nstep * run, by1, DP, DT + 320.0)
    log("boarding deck: x %.0f..%.0f, y %.0f..%.0f, top %.1f (lowest cabin floor), %d steps south, glass rails"
        % (bx0, bx1, by0, by1, DT + 6.0, nstep))
    return True


def boarding_sign(P):
    """A blade sign beside the boarding deck: two posts, a white panel, a warm LED line, the invented name."""
    sx, sy = WX + 1300.0, WY + 1100.0
    what = "boarding sign"
    if not rect_ok(sx - 30.0, sx + 30.0, sy - 160.0, sy + 160.0, DP, DP + 400.0, what, margin=10.0):
        return False
    for py in (sy - 140.0, sy + 140.0):
        P.cyl("sign_post", sx, py, DP, DP + 390.0, 9.0, M["steel"])
        P.cyl("sign_base", sx, py, DP, DP + 10.0, 18.0, M["dark"])
    P.box("sign_panel", sx - 12.0, sx + 12.0, sy - 155.0, sy + 155.0, DP + 300.0, DP + 382.0, M["white"])
    P.box("sign_led", sx - 13.0, sx - 12.0, sy - 145.0, sy + 145.0, DP + 310.0, DP + 318.0, M["warm"], shadow=False)
    TEXT_Q.append(("wheel_sign", "TITAN RIM", sx - 14.0, sy, DP + 344.0, 180.0, 13.0))
    rect_claim(sx - 30.0, sx + 30.0, sy - 160.0, sy + 160.0, DP, DP + 400.0)
    return True


# ------------------------------------------------------------------ plaza dressing
def palm(P, x, y, z, s):
    """A simple palm from engine shapes: trunk, five fronds and a crown, all in this job's materials."""
    P.cyl("palm_trunk", x, y, z, z + 520.0 * s, 26.0 * s, M["trunk"])
    for k in range(5):
        a = math.radians(72.0 * k + 20.0)
        ex, ey = x + 190.0 * s * math.cos(a), y + 190.0 * s * math.sin(a)
        P.add("palm_frond", CUBE, [M["leaf"]],
              xform((x + ex) / 2.0, (y + ey) / 2.0, z + 560.0 * s, math.degrees(a),
                    3.6 * s, 0.5 * s, 0.12 * s, pitch=18.0))
    P.add("palm_crown", SPHERE, [M["leaf"]], xform(x, y, z + 520.0 * s, 0.0, 1.1 * s, 1.1 * s, 0.9 * s))


def planter(P, x0, x1, y0, y1, h=46.0, palms=0, shrubs=3):
    """A raised concrete planter with a stone coping, soil and planting. One clear check for the whole bed."""
    what = "planter %.0f..%.0f, %.0f..%.0f" % (x0, x1, y0, y1)
    if not rect_ok(x0, x1, y0, y1, DP, DP + h + (700.0 if palms else 120.0), what, margin=10.0):
        return False
    t = 14.0
    P.box("planter_wall", x0, x1, y0, y0 + t, DP, DP + h, M["concrete"])
    P.box("planter_wall", x0, x1, y1 - t, y1, DP, DP + h, M["concrete"])
    P.box("planter_wall", x0, x0 + t, y0 + t, y1 - t, DP, DP + h, M["concrete"])
    P.box("planter_wall", x1 - t, x1, y0 + t, y1 - t, DP, DP + h, M["concrete"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y0 - 3.0, y0 + t + 3.0, DP + h, DP + h + 5.0, M["stone"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y1 - t - 3.0, y1 + 3.0, DP + h, DP + h + 5.0, M["stone"])
    P.box("planter_soil", x0 + t, x1 - t, y0 + t, y1 - t, DP + h - 10.0, DP + h - 3.0, M["soil"])
    rect_claim(x0, x1, y0, y1, DP, DP + h + (700.0 if palms else 120.0))
    for k in range(palms):
        px = x0 + (x1 - x0) * (k + 1.0) / (palms + 1.0)
        palm(P, px, (y0 + y1) / 2.0, DP + h - 3.0, 0.95 + 0.15 * RNG.random())
    for k in range(shrubs):
        px = x0 + (x1 - x0) * (k + 0.5) / max(1, shrubs)
        py = y0 + (y1 - y0) * (0.35 + 0.3 * RNG.random())
        P.add("shrub", SPHERE, [M["leaf"]], xform(px, py, DP + h + 20.0, RNG.uniform(0, 360),
                                                  0.7 + 0.3 * RNG.random(), 0.7, 0.55))
    return True


def bench(P, x, y, yaw):
    """A modern bench: graphite slats on black frames, facing local +y."""
    what = "bench at %.0f, %.0f" % (x, y)
    if not rect_ok(x - 120.0, x + 120.0, y - 80.0, y + 80.0, DP, DP + 100.0, what, margin=10.0):
        return False
    for ly in (-18.0, 0.0, 18.0):
        lbox(P, "bench_slat", M["dark"], x, y, yaw, -100.0, 100.0, ly - 5.0, ly + 5.0, DP + 46.0, DP + 50.0)
    for lz in (68.0, 82.0):
        lbox(P, "bench_back", M["dark"], x, y, yaw, -100.0, 100.0, -26.0, -20.0, DP + lz, DP + lz + 4.0)
    for lx in (-84.0, 84.0):
        lbox(P, "bench_frame", M["dark"], x, y, yaw, lx - 3.0, lx + 3.0, -22.0, -16.0, DP, DP + 46.0)
        lbox(P, "bench_frame", M["dark"], x, y, yaw, lx - 3.0, lx + 3.0, 16.0, 22.0, DP, DP + 46.0)
    rect_claim(x - 120.0, x + 120.0, y - 80.0, y + 80.0, DP, DP + 100.0)
    return True


def bollard(P, x, y):
    if not rect_ok(x - 14.0, x + 14.0, y - 14.0, y + 14.0, DP, DP + 82.0, "bollard", margin=5.0):
        return False
    P.cyl("bollard_body", x, y, DP, DP + 68.0, 9.0, M["dark"])
    P.cyl("bollard_band", x, y, DP + 68.0, DP + 75.0, 8.2, M["warm"], shadow=False)
    P.cyl("bollard_cap", x, y, DP + 75.0, DP + 82.0, 10.0, M["dark"])
    return True


def bistro_set(P, x, y, yaw):
    what = "bistro set at %.0f, %.0f" % (x, y)
    if not rect_ok(x - 160.0, x + 160.0, y - 160.0, y + 160.0, DP, DP + 110.0, what, margin=10.0):
        return False
    lcyl(P, "table_top", M["stone"], x, y, yaw, 0.0, 0.0, DP + 74.0, DP + 79.0, 44.0)
    lcyl(P, "table_post", M["dark"], x, y, yaw, 0.0, 0.0, DP, DP + 74.0, 4.5)
    lcyl(P, "table_base", M["dark"], x, y, yaw, 0.0, 0.0, DP, DP + 4.0, 26.0)
    for sgn in (-1, 1):
        cx, cy = to_world(x, y, yaw, 0.0, sgn * 82.0)
        fyaw = yaw + (180.0 if sgn > 0 else 0.0)
        lbox(P, "chair_seat", M["white"], cx, cy, fyaw, -24.0, 24.0, -24.0, 24.0, DP + 44.0, DP + 49.0)
        lbox(P, "chair_back", M["white"], cx, cy, fyaw, -24.0, 24.0, -28.0, -24.0, DP + 49.0, DP + 96.0)
    rect_claim(x - 160.0, x + 160.0, y - 160.0, y + 160.0, DP, DP + 100.0)
    return True


def stool(P, ox, oy, yaw, lx, ly, zb=None):
    zb = DP if zb is None else zb
    wx, wy = to_world(ox, oy, yaw, lx, ly)
    P.cyl("stool_seat", wx, wy, zb + 74.0, zb + 80.0, 20.0, M["white"])
    P.cyl("stool_post", wx, wy, zb + 4.0, zb + 74.0, 4.0, M["dark"])
    P.cyl("stool_base", wx, wy, zb, zb + 4.0, 23.0, M["dark"])


def bar(P, ox, oy, yaw, name, tag):
    """An 8 x 5 m open-air bar: floor, back wall, counter with a stone top, lit bottle shelves, stools,
    a pergola, a lit name sign and one warm shadowless light."""
    what = "bar " + name
    if not rect_ok(ox - 500.0, ox + 500.0, oy - 500.0, oy + 500.0, DP, DP + 380.0, what, margin=20.0):
        return False
    lbox(P, "bar_floor", M["stone"], ox, oy, yaw, -420.0, 420.0, -260.0, 260.0, DP, DP + 8.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -420.0, 420.0, -260.0, -230.0, DP + 8.0, DP + 300.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -420.0, -390.0, -230.0, 40.0, DP + 8.0, DP + 300.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, 390.0, 420.0, -230.0, 40.0, DP + 8.0, DP + 300.0)
    lbox(P, "bar_counter", M["concrete"], ox, oy, yaw, -340.0, 340.0, -40.0, 40.0, DP + 8.0, DP + 108.0)
    lbox(P, "bar_top", M["stone"], ox, oy, yaw, -350.0, 350.0, -50.0, 50.0, DP + 108.0, DP + 116.0)
    lbox(P, "bar_counter_led", M["warm"], ox, oy, yaw, -350.0, 350.0, 50.0, 52.0, DP + 104.0, DP + 108.0,
         shadow=False)
    lbox(P, "bar_rail", M["steel"], ox, oy, yaw, -320.0, 320.0, 64.0, 72.0, DP + 20.0, DP + 26.0)
    for lx in range(-320, 321, 64):
        lbox(P, "bar_batten", M["dark"], ox, oy, yaw, lx - 3.0, lx + 3.0, 40.0, 43.0, DP + 8.0, DP + 108.0)
    for zz in (156.0, 208.0, 260.0):
        lbox(P, "bar_shelf", M["white"], ox, oy, yaw, -380.0, 380.0, -228.0, -200.0, DP + zz, DP + zz + 4.0)
        lbox(P, "bar_shelf_led", M["warm"], ox, oy, yaw, -380.0, 380.0, -202.0, -200.0, DP + zz - 2.0, DP + zz,
             shadow=False)
        lx = -350.0
        while lx < 340.0:
            h = 20.0 + 9.0 * RNG.random()
            lbox(P, "bar_bottle", M["warm"], ox, oy, yaw, lx, lx + 8.0, -224.0, -206.0, DP + zz + 4.0,
                 DP + zz + 4.0 + h, shadow=False)
            lx += 26.0
    for lx in (-220.0, -110.0, 0.0, 110.0, 220.0):
        stool(P, ox, oy, yaw, lx, 92.0, DP + 8.0)
    for lx in (-380.0, 380.0):
        for ly in (-220.0, 220.0):
            lbox(P, "bar_post", M["steel"], ox, oy, yaw, lx - 4.0, lx + 4.0, ly - 4.0, ly + 4.0, DP + 8.0, DP + 310.0)
    for ly in (-220.0, 220.0):
        lbox(P, "bar_beam", M["steel"], ox, oy, yaw, -384.0, 384.0, ly - 5.0, ly + 5.0, DP + 310.0, DP + 330.0)
    ly = -210.0
    while ly < 230.0:
        lbox(P, "bar_slat", M["white"], ox, oy, yaw, -380.0, 380.0, ly - 3.0, ly + 3.0, DP + 330.0, DP + 336.0)
        ly += 42.0
    lbox(P, "bar_sign", M["dark"], ox, oy, yaw, -260.0, 260.0, 136.0, 152.0, DP + 234.0, DP + 300.0)
    lbox(P, "bar_sign_led", M["warm"], ox, oy, yaw, -250.0, 250.0, 134.0, 136.0, DP + 244.0, DP + 290.0,
         shadow=False)
    tx, ty = to_world(ox, oy, yaw, 0.0, 158.0)
    TEXT_Q.append(("%s_name" % tag, name, tx, ty, DP + 266.0, yaw + 90.0, 10.0))
    lx, ly2 = to_world(ox, oy, yaw, 0.0, 0.0)
    LIGHTS.append((lx, ly2, DP + 260.0, 1500.0, 900.0))
    rect_claim(ox - 500.0, ox + 500.0, oy - 500.0, oy + 500.0, DP, DP + 380.0)
    log("bar %s: at (%.0f, %.0f) yaw %.0f, 8 x 5 m, counter and lit shelves, 5 stools, pergola, sign"
        % (name, ox, oy, yaw))
    return True


# ------------------------------------------------------------------ queue garden
def queue(P):
    """The queue garden south of the boarding steps: three switchback rope lanes between clipped hedge beds,
    bollard lights, then the approach lane to the waiting canopy."""
    qy = WY - 2600.0
    for k, dx in enumerate((0.0, 1400.0, -1400.0)):
        x0, x1 = WX + dx - 700.0, WX + dx + 700.0
        y = qy - k * 700.0
        what = "queue run %d" % (k + 1)
        if not rect_ok(x0 - 10.0, x1 + 10.0, y - 140.0, y + 140.0, DP, DP + 110.0, what, margin=5.0):
            continue
        n = max(1, int(abs(x1 - x0) // 280.0))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for dy in (-125.0, 125.0):
                P.cyl("queue_post", x, y + dy, DP, DP + 96.0, 4.0, M["steel"])
                P.cyl("queue_base", x, y + dy, DP, DP + 4.0, 11.0, M["dark"])
                P.cyl("queue_cap", x, y + dy, DP + 96.0, DP + 100.0, 5.0, M["warm"], shadow=False)
        for dy in (-128.0, 122.0):
            P.box("queue_rope", min(x0, x1), max(x0, x1), y + dy, y + dy + 6.0, DP + 82.0, DP + 86.0, M["warm"],
                  shadow=False)
        rect_claim(x0 - 10.0, x1 + 10.0, y - 140.0, y + 140.0, DP, DP + 110.0)
    for (x0, x1, y0, y1) in ((WX - 2400.0, WX + 2400.0, qy - 1850.0, qy - 1730.0),
                             (WX - 2400.0, WX + 2400.0, qy - 350.0, qy - 230.0)):
        planter(P, x0, x1, y0, y1, 42.0, palms=0, shrubs=8)
    for (x, y) in ((WX + 900.0, qy - 900.0), (WX - 900.0, qy - 1600.0), (WX, qy - 2300.0)):
        bollard(P, x, y)


def kiosk(P):
    """Ticket kiosk at the queue entrance: white box, glass front, warm lit counter and a lit sign."""
    ox, oy, yaw = WX, WY - 5600.0, 0.0
    what = "ticket kiosk"
    if not rect_ok(ox - 300.0, ox + 300.0, oy - 200.0, oy + 200.0, DP, DP + 350.0, what, margin=10.0):
        return False
    lbox(P, "kiosk_body", M["white"], ox, oy, yaw, -280.0, 280.0, -170.0, 170.0, DP, DP + 310.0)
    lbox(P, "kiosk_plinth", M["dark"], ox, oy, yaw, -284.0, 284.0, -174.0, 174.0, DP, DP + 14.0)
    lbox(P, "kiosk_cap", M["white"], ox, oy, yaw, -290.0, 290.0, -180.0, 180.0, DP + 310.0, DP + 322.0)
    lbox(P, "kiosk_cap_led", M["warm"], ox, oy, yaw, -280.0, 280.0, 178.0, 180.0, DP + 306.0, DP + 310.0,
         shadow=False)
    lbox(P, "kiosk_menu", M["dark"], ox, oy, yaw, 280.0, 282.0, -130.0, 130.0, DP + 120.0, DP + 260.0)
    for mz in (160.0, 190.0, 220.0):
        lbox(P, "kiosk_menu_line", M["warm"], ox, oy, yaw, 282.0, 283.0, -110.0, 110.0, DP + mz, DP + mz + 4.0,
             shadow=False)
    lbox(P, "kiosk_glass", M["glass"], ox, oy, yaw, -250.0, 250.0, 158.0, 166.0, DP + 100.0, DP + 280.0)
    lbox(P, "kiosk_counter", M["stone"], ox, oy, yaw, -250.0, 250.0, 130.0, 180.0, DP + 100.0, DP + 110.0)
    lbox(P, "kiosk_sign", M["dark"], ox, oy, yaw, -260.0, 260.0, 160.0, 172.0, DP + 280.0, DP + 324.0)
    lbox(P, "kiosk_led", M["warm"], ox, oy, yaw, -248.0, 248.0, 168.0, 170.0, DP + 286.0, DP + 316.0, shadow=False)
    TEXT_Q.append(("tickets", "TICKETS", ox, oy + 174.0, DP + 301.0, 90.0, 9.0))
    LIGHTS.append((ox, oy + 220.0, DP + 270.0, 1000.0, 700.0))
    rect_claim(ox - 300.0, ox + 300.0, oy - 200.0, oy + 200.0, DP, DP + 350.0)
    log("ticket kiosk at (%.0f, %.0f)" % (ox, oy))
    return True


def canopy(P):
    """Waiting canopy between the queue and the boarding steps: 6 x 4 m on four posts, white roof with a
    warm LED line underneath, and two benches."""
    ox, oy = WX, WY - 2220.0
    what = "waiting canopy"
    if not rect_ok(ox - 350.0, ox + 350.0, oy - 220.0, oy + 220.0, DP, DP + 360.0, what, margin=10.0):
        return False
    for lx in (-310.0, 310.0):
        for ly in (-170.0, 170.0):
            P.box("canopy_post", ox + lx - 5.0, ox + lx + 5.0, oy + ly - 5.0, oy + ly + 5.0, DP, DP + 330.0,
                  M["steel"])
    P.box("canopy_roof", ox - 340.0, ox + 340.0, oy - 200.0, oy + 200.0, DP + 330.0, DP + 346.0, M["white"])
    P.box("canopy_fascia", ox - 346.0, ox + 346.0, oy - 206.0, oy - 200.0, DP + 322.0, DP + 346.0, M["dark"])
    P.box("canopy_fascia", ox - 346.0, ox + 346.0, oy + 200.0, oy + 206.0, DP + 322.0, DP + 346.0, M["dark"])
    P.cyl("canopy_down", ox, oy, DP + 322.0, DP + 325.0, 64.0, M["warm"], shadow=False)
    P.box("canopy_led", ox - 320.0, ox + 320.0, oy - 180.0, oy - 170.0, DP + 326.0, DP + 330.0, M["warm"],
          shadow=False)
    P.box("canopy_led", ox - 320.0, ox + 320.0, oy + 170.0, oy + 180.0, DP + 326.0, DP + 330.0, M["warm"],
          shadow=False)
    bench(P, ox - 130.0, oy, 0.0)
    bench(P, ox + 130.0, oy + 30.0, 180.0)
    LIGHTS.append((ox, oy, DP + 310.0, 1000.0, 700.0))
    rect_claim(ox - 350.0, ox + 350.0, oy - 220.0, oy + 220.0, DP, DP + 360.0)
    log("waiting canopy at (%.0f, %.0f): 6.8 x 4.6 m, 4 posts, lit underside, 2 benches" % (ox, oy))
    return True


# ------------------------------------------------------------------ lights, text
def spawn_lights():
    n = 0
    for k, (x, y, z, inten, rad) in enumerate(LIGHTS):
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label("%slight_%02d" % (PREFIX, k))
            a.set_folder_path(FOLDER)
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=255, g=226, b=186, a=255))
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %d failed: %s" % (k, ex))
    log("lights: %d point lights (no shadows)" % n)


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
                log("text alignment not set for %s: %s" % (label, ex))
            a.set_actor_label(PREFIX + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d TextRender actors" % n)


# ------------------------------------------------------------------ main
def main():
    global WX, WY, DP, DT, HZ, RIM_R, TARGET, CLEAR
    log("wonder_mega_wheel: start (prefix %s, folder %s)" % (PREFIX, FOLDER))

    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed for %s: %s" % (label, ex))
    log("wonder_mega_wheel: removed %d actors with prefix %s" % (removed, PREFIX))

    build_materials()

    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True)
    DP = WATER_Z + DECK_LIFT
    TARGET = measure_tallest()
    RIM_R = (TARGET - 900.0) / 2.0
    HZ = DP + 900.0 + RIM_R
    DT = DP + 430.0
    log("wheel size: target height %.1f m above the deck, rim radius %.1f m, hub %.1f, rim top %.1f "
        "(never above 560 m)" % (TARGET / 100.0, RIM_R / 100.0, HZ, HZ + RIM_R))

    rect = find_site()
    if rect is None:
        log("NO SITE: no `wheel` candidate was clear; nothing built")
        return False
    x0, x1, y0, y1 = rect
    WX, WY = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    log("site: wheel centre (%.0f, %.0f) on platform x %.0f..%.0f, y %.0f..%.0f, deck top %.1f"
        % (WX, WY, x0, x1, y0, y1, DP))

    P = Batch()
    del LIGHTS[:]
    del TEXT_Q[:]
    platform(P, x0, x1, y0, y1)
    rim_ring(P)
    rim_cross(P)
    spokes(P)
    hub(P)
    legs(P)
    cabins()
    boarding(P)
    boarding_sign(P)
    kiosk(P)
    canopy(P)
    queue(P)
    bar(P, WX - 6500.0, WY + 9500.0, 180.0, "RIM AND TIDE", "bar_west")
    bar(P, WX + 6500.0, WY + 9500.0, 180.0, "GONDOLA BAR", "bar_east")
    for yy in (WY + 4500.0, WY + 13500.0):
        bench(P, WX - 4500.0, yy, -90.0)
        bench(P, WX + 4500.0, yy, 90.0)
    for (bx, by) in ((WX - 3500.0, WY + 13500.0), (WX + 3500.0, WY + 13500.0)):
        bistro_set(P, bx, by, 0.0)
    for (px0, px1, py0, py1, npalm) in ((x0 + 1500.0, x0 + 4500.0, y0 + 1500.0, y0 + 3500.0, 3),
                                       (x1 - 4500.0, x1 - 1500.0, y0 + 1500.0, y0 + 3500.0, 3),
                                       (x0 + 1500.0, x1 - 1500.0, y1 - 3500.0, y1 - 1500.0, 4),
                                       (x0 + 1500.0, x0 + 3500.0, WY - 8500.0, WY + 3000.0, 4),
                                       (x1 - 3500.0, x1 - 1500.0, WY - 8500.0, WY + 3000.0, 4)):
        planter(P, px0, px1, py0, py1, 48.0, palms=npalm, shrubs=6)
    for (qx, qy) in ((x0 + 1500.0, y0 + 1500.0), (x1 - 1500.0, y0 + 1500.0),
                     (x0 + 1500.0, y1 - 1500.0), (x1 - 1500.0, y1 - 1500.0)):
        bollard(P, qx, qy)
    counts = P.flush()
    tag_ride_parts()
    ride_markers()
    spawn_lights()
    spawn_texts()
    for key in sorted(counts):
        log("actor %s%s: %d instances" % (PREFIX, key, counts[key]))
    log("wonder_mega_wheel: done: %d part actors, %d instances, %d cabin actors, %d spots skipped (blocked)"
        % (len(counts), sum(counts.values()), N_CAB, CLEAR.skipped))
    return True


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "wonder_mega_wheel")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[wmwx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
