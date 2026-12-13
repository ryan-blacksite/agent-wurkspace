"""461 pass_wonder_wheel: photoreal pass on wonder_wheel.py (job 328), prefix wwhx_, folder City/Wonders/Wheel.

SWARM.md table row 461, word for word:
    "Photoreal pass on wonder_wheel.py (job 328) by a different AI family from its author (SubQ Savant), edits that script"

SWARM.md section for passes 448-461 ("More photoreal passes on SubQ-built scripts", Dec 13):
    "Same rules as 434-447: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal
    bar, fix bugs, list what you changed at the top, keep it safe to re-run. All were written by SubQ Savant, so any
    non-SubQ worker can take them. Every RULES.md pass holds. No final pass."

Job 328's request, word for word (the thing this script builds):
    "A big observation wheel on the bay front by the marina, lit at night, with a plaza, bars and a queue garden
    round its base"
SWARM.md section 328:
    "about 110 m tall, 32 to 40 glass cabins, white steel rim and spokes, on the bay front near the marina on clear
    ground. Base plaza with seating, two bars, a lit queue garden. Rim lights in a soft white (no brands)."

WHAT THE PASS CHANGED (prefix wwhx_, folder City/Wonders/Wheel, the wheel's site, size, cabin count, plaza extent and
the bar / queue positions are kept; the two moves are the boarding deck, 1.46 m to 2.10 m so it boards at the cabin
floor, and the boarding blade sign, y WY+1000 to WY+1300, clear of the east planter):
- Rim: the square-section chords are now round steel tubes, two chords a side with the zigzag between them, a node
  collar at every joint, a cross member at every joint and X-bracing between the two rim planes, so the rim is a real
  space truss instead of two flat ladders. A continuous soft-white LED line runs along the outer face of both rims
  with a lamp at every fourth joint.
- Spokes: 144 true tension cables (72 a side) with a turnbuckle near the hub, landing on the inner chord.
- Hub: a real axle through the wheel, a ribbed drum, bolted flange discs, glow rings, bearing housings at the legs and
  white end caps.
- Legs: tapered tubular legs in four segments with collars, bolted plinths with anchor bolts, ring ties and X-bracing
  between the two heights, cross ties between the A-frames and ground beams.
- Cabins: the squashed glass spheres are gone. 36 upright cabins with a hanging axle and two hanger plates, a white
  roof with a steel band, ten faceted glass panels in real mullions, a floor with a skirt, a warm interior glow, a
  ceiling light, two benches and a door handle.
- Boarding deck: raised to 2.10 m (32 cm under the cabin floor; the old 1.46 m left a 96 cm step), steel edge
  trim, a tactile safety line, step nosings and handrails, a glass balustrade with a post every 1.5 m, three
  turnstile gates with lit card readers and an operator booth.
- Plaza: the 5 m slabs are now a 2.5 m cell grid with field / band / inlay / border paver materials (a ring round
  the wheel and a band on both axes), every cell standing on its own traced ground, and a capped granite kerb.
- Furniture: benches from the real ParkX slat and bar meshes, six plaza lamps from the real LampX pole / housing /
  lens meshes, four litter bins, round planters from SM_Lifex_RoundPlanter, hedge beds with a core and a rounded
  top, and stanchions with sagging ropes.
- Bars: bottle rows with body, neck and cap, glass shelves with an LED understrip, a mirror, taps, glassware,
  pendant lights, a brass foot rail and a festoon string.
- Bugs fixed: the idempotent cleanup now walks every level actor (a dict keyed by label left duplicates behind when
  two actors shared a label); the site search checks the actual rim ring and wheel base instead of demanding the whole
  21 x 88 m plaza empty (one bench anywhere in it made every candidate fail and the wheel build nothing); paving cells
  trace their own ground; the boarding gate posts are inside the box they are checked and claimed in; the queue rope
  was a warm glowing box and is now a black rope.
- No new assets: every mesh and material loaded here already exists under unreal/Content on main. There is no
  wheel, cabin or stanchion mesh in Content, so those keep assembled construction (now round tubes, real glass
  and the real prop meshes that do exist).

Every piece or group is checked with city_clear.Clearance(own_prefix="wwhx_") before it is placed and claimed after.
Additions only: it destroys only wwhx_* actors at the start, hides nothing and touches nothing else. No save step.

Run in the live editor (PC session only):
    py "Scripts/wonder_wheel.py"
Log: wonder_wheel.txt next to this script. Units are cm, z is up.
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

PREFIX = "wwhx_"
FOLDER = "City/Wonders/Wheel"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Every material and mesh path this script loads (checked at start, RULES.md checklist 8).
MAT = {
    # paving
    "pave": "/Game/City/StreetLife/M_Lifex_PaverField",
    "pave_band": "/Game/City/StreetLife/M_Lifex_PaverBand",
    "pave_inlay": "/Game/City/StreetLife/M_Lifex_PaverInlay",
    "pave_border": "/Game/City/StreetLife/M_Lifex_PaverBorder",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    # steel and stone
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "dark": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/City/Furniture/M_Furn_Black",
    "charcoal": "/Game/City/Signage/M_SGN_Charcoal",
    "concrete": "/Game/City/Furniture/M_Furn_Concrete",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    # glass and light
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "glass_big": "/Game/City/Enterable/M_Enterable_Glass",
    "warm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glow": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    # planting and props
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "hedge": "/Game/Bay/ParkDetail/M_ParkX_HedgeCore",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "planter_c": "/Game/City/StreetLife/M_Lifex_PlanterConcrete",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "brass": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "tactile": "/Game/City/Crossings/M_XAmber",
    "bench_slat": "/Game/City/Furniture/M_Furn_White",
    "bench_metal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "lamp_pole": "/Game/Bay/M_Bay_LampPole",
    "lamp_lens": "/Game/Bay/LampsDetail/M_LampX_Lens",
    "lamp_gasket": "/Game/Bay/LampsDetail/M_LampX_Gasket",
}
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "slat_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "slat_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
    "planter_round": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",
    "lamp_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",
    "lamp_cap": "/Game/Bay/LampsDetail/SM_LampX_Cap",
    "lamp_housing": "/Game/Bay/LampsDetail/SM_LampX_Housing",
    "lamp_gasket": "/Game/Bay/LampsDetail/SM_LampX_Gasket",
    "lamp_lens": "/Game/Bay/LampsDetail/SM_LampX_Lens",
    "lamp_door": "/Game/Bay/LampsDetail/SM_LampX_Door",
}

# ------------------------------------------------------------------ the wheel
WX, WY = 3740.0, 800.0      # wheel centre (the rim bottom point is directly under the hub)
HUB_H = 5600.0             # hub centre above the plaza top: 56 m
RIM_R = 5100.0             # rim radius: 51 m; top = 107 m above the plaza
RIM_DX = 400.0             # half the gap between the two rims (cabins hang between them)
N_SEG = 96                # rim truss segments per ring
N_CAB = 36                # glass cabins (32 to 40 asked)
N_SPOKE = 72              # spokes per side
LEG_SPREAD = 2600.0        # each A-frame leg lands this far from the centre along y
CAB_R = 195.0             # cabin glass drum radius
CAB_PANELS = 10           # glass facets round a cabin
CAB_CHORD = 2.0 * CAB_R * math.sin(math.pi / CAB_PANELS)

# ------------------------------------------------------------------ the plaza
PX0, PX1 = 2700.0, 4780.0   # paving field (inside the waterfront plaza: palms x 5300, park y -3900)
PY0, PY1 = -3600.0, 5100.0
KERB = 30.0
PAVE_T = 7.0               # paving slab thickness: top Z + 7
CELL = 250.0              # paving cell

Z = 0.0                    # traced ground top at the site, set in main()
ZP = 0.0                   # plaza top (Z + PAVE_T), set in main()
HZ = 0.0                   # hub centre z, set in main()

LOG = []
CLEAR = None
M = {}
RNG = random.Random(328)    # the original seed: the same planting layout as job 328

WARM = (255, 226, 186)      # light colours
WHITE = (235, 240, 248)


def log(msg):
    LOG.append(str(msg))
    print("[wwhx] " + str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(ox, oy, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return ox + c * lx - s * ly, oy + s * lx + c * ly


def lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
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

    def sphere(self, key, x, y, z, r, mat, shadow=True):
        if r <= 0.0:
            return
        self.add(key, SPHERE, [mat], xform(x, y, z, 0.0, r / 50.0), shadow)

    def tube(self, key, p0, p1, r, mat, shadow=True):
        """A round tube of radius r from p0 to p1 (the engine cylinder is 100 cm tall, 100 cm across)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.05 or r <= 0.0:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, CYL, [mat], xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch), shadow)

    def flush(self):
        counts = {}
        for key in sorted(self.q):
            sm, mat_list, ts, shadow = self.q[key]
            if ts:
                ism_actor(key, sm, mat_list, ts, shadow)
                counts[key] = len(ts)
        self.q = {}
        return counts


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
    return CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def rect_claim(x0, x1, y0, y1, z0, z1):
    return CLEAR.claim(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ the wheel
def rim_ring(P):
    """Both rim trusses: two round-tube chords a side with the zigzag between them, a node collar at every
    joint, cross members and X-bracing tying the two rims into a space truss, and a soft-white LED line."""
    r_out, r_in = RIM_R + 40.0, RIM_R - 90.0
    for side in (-1, 1):
        x = WX + side * RIM_DX
        for i in range(N_SEG):
            a0 = math.radians(360.0 * i / N_SEG)
            a1 = math.radians(360.0 * (i + 1) / N_SEG)
            o0 = (x, WY + r_out * math.cos(a0), HZ + r_out * math.sin(a0))
            o1 = (x, WY + r_out * math.cos(a1), HZ + r_out * math.sin(a1))
            i0 = (x, WY + r_in * math.cos(a0), HZ + r_in * math.sin(a0))
            i1 = (x, WY + r_in * math.cos(a1), HZ + r_in * math.sin(a1))
            P.tube("rim_out", o0, o1, 16.0, M["white"])
            P.tube("rim_in", i0, i1, 22.0, M["white"])
            if i % 2 == 0:
                P.tube("rim_brace", o0, i1, 8.0, M["steel"])
            else:
                P.tube("rim_brace", i0, o1, 8.0, M["steel"])
            P.sphere("rim_node_out", o0[0], o0[1], o0[2], 22.0, M["steel"])
            P.sphere("rim_node_in", i0[0], i0[1], i0[2], 28.0, M["steel"])
            # cross members between the two rim planes at every joint
            for key, p in (("rim_cross_out", o0), ("rim_cross_in", i0)):
                P.tube(key, (WX - RIM_DX, p[1], p[2]), (WX + RIM_DX, p[1], p[2]), 7.0, M["steel"])
            # X-bracing between the planes, bay by bay
            P.tube("rim_diag", (WX - RIM_DX, o0[1], o0[2]), (WX + RIM_DX, i1[1], i1[2]), 5.0, M["steel"])
            P.tube("rim_diag", (WX + RIM_DX, o0[1], o0[2]), (WX - RIM_DX, i1[1], i1[2]), 5.0, M["steel"])
            # continuous soft-white LED line on the outer face
            rl = RIM_R + 58.0
            l0 = (x, WY + rl * math.cos(a0), HZ + rl * math.sin(a0))
            l1 = (x, WY + rl * math.cos(a1), HZ + rl * math.sin(a1))
            P.tube("rim_led", l0, l1, 3.5, M["glow"], shadow=False)
            if i % 4 == 0:
                P.sphere("rim_lamp", l0[0], l0[1], l0[2], 7.0, M["glow"], shadow=False)
    log(f"wheel rim: 2 space-truss rims x {N_SEG} bays (2 tube chords + zigzag + cross members + X-bracing), "
        f"continuous soft-white LED")


def spokes(P):
    """144 tension cables (72 a side) from the hub flange to the inner chord, with a turnbuckle near the hub."""
    r0, r1 = 300.0, RIM_R - 90.0
    for side in (-1, 1):
        x = WX + side * 380.0
        for k in range(N_SPOKE):
            a = math.radians(360.0 * k / N_SPOKE)
            c, s = math.cos(a), math.sin(a)
            P.tube("spoke", (x, WY + r0 * c, HZ + r0 * s), (x, WY + r1 * c, HZ + r1 * s), 3.2, M["white"])
            P.tube("spoke_tb", (x, WY + 520.0 * c, HZ + 520.0 * s), (x, WY + 640.0 * c, HZ + 640.0 * s),
                   6.0, M["steel"])
    log(f"wheel spokes: {2 * N_SPOKE} tension cables (72 a side) with turnbuckles")


def hub(P):
    """The axle through the wheel, a ribbed drum, bolted flange discs, glow rings, bearings and end caps."""
    P.add("axle", CYL, [M["steel"]], xform(WX, WY, HZ, 0.0, 1.9, 1.9, 19.0, pitch=90.0))
    P.add("hub_drum", CYL, [M["white"]], xform(WX, WY, HZ, 0.0, 5.7, 5.7, 7.2, pitch=90.0))
    for xo in (-300.0, 0.0, 300.0):
        P.add("hub_rib", CYL, [M["dark"]], xform(WX + xo, WY, HZ, 0.0, 5.9, 5.9, 0.3, pitch=90.0))
    for side in (-1, 1):
        x = WX + side * 370.0
        P.add("hub_flange", CYL, [M["steel"]], xform(x, WY, HZ, 0.0, 6.2, 6.2, 0.24, pitch=90.0))
        P.add("hub_glow", CYL, [M["glow"]], xform(WX + side * 383.0, WY, HZ, 0.0, 5.1, 5.1, 0.04, pitch=90.0),
              shadow=False)
        for k in range(24):
            a = math.radians(360.0 * k / 24)
            P.add("hub_bolt", CYL, [M["dark"]],
                  xform(x + side * 14.0, WY + 250.0 * math.cos(a), HZ + 250.0 * math.sin(a),
                        0.0, 0.10, 0.10, 0.14, pitch=90.0))
        P.add("bearing", CYL, [M["charcoal"]], xform(WX + side * 700.0, WY, HZ, 0.0, 2.6, 2.6, 1.5, pitch=90.0))
        P.sphere("hub_cap", WX + side * 960.0, WY, HZ, 70.0, M["white"])
    log("hub: axle, ribbed drum, bolted flanges, glow rings, bearings, end caps")


def legs(P):
    """Four tapered tubular legs with collars and bolted plinths, ring and X-bracing, cross ties, ground beams."""
    for sx in (-1, 1):
        x = WX + sx * 700.0
        for sy in (-1, 1):
            fy = WY + sy * LEG_SPREAD
            pts = [(x, WY + (fy - WY) * k / 4.0, HZ + (ZP - HZ) * k / 4.0) for k in range(5)]
            radii = (34.0, 41.0, 48.0, 55.0)
            for k in range(4):
                p0, p1 = pts[k], pts[k + 1]
                q0, q1 = lerp3(p0, p1, -0.02), lerp3(p0, p1, 1.02)
                P.tube("leg", q0, q1, radii[k], M["white"])
                if k:
                    P.tube("leg_collar", lerp3(p0, p1, -0.012), lerp3(p0, p1, 0.012), radii[k] + 8.0, M["steel"])
            P.box("leg_plinth", x - 170.0, x + 170.0, fy - 170.0, fy + 170.0, ZP, ZP + 80.0, M["concrete"])
            P.box("leg_plate", x - 190.0, x + 190.0, fy - 190.0, fy + 190.0, ZP + 80.0, ZP + 88.0, M["steel"])
            for ax in (-150.0, 150.0):
                for ay in (-150.0, 150.0):
                    P.cyl("leg_anchor", x + ax, fy + ay, ZP + 88.0, ZP + 100.0, 5.0, M["dark"])
            rect_claim(x - 190.0, x + 190.0, fy - 190.0, fy + 190.0, ZP, ZP + 100.0)
        for h in (1700.0, 3300.0):
            half = LEG_SPREAD * (1.0 - h / HUB_H)
            P.tube("leg_tie", (x, WY - half, ZP + h), (x, WY + half, ZP + h), 11.0, M["steel"])
        h1, h2 = 1700.0, 3300.0
        yl1, yr1 = WY - LEG_SPREAD * (1 - h1 / HUB_H), WY + LEG_SPREAD * (1 - h1 / HUB_H)
        yl2, yr2 = WY - LEG_SPREAD * (1 - h2 / HUB_H), WY + LEG_SPREAD * (1 - h2 / HUB_H)
        P.tube("leg_x", (x, yl1, ZP + h1), (x, yr2, ZP + h2), 6.0, M["steel"])
        P.tube("leg_x", (x, yr1, ZP + h1), (x, yl2, ZP + h2), 6.0, M["steel"])
    for h in (1300.0, 2800.0):
        half = LEG_SPREAD * (1.0 - h / HUB_H)
        for sy in (-1, 1):
            P.tube("leg_tie_x", (WX - 700.0, WY + sy * half, ZP + h), (WX + 700.0, WY + sy * half, ZP + h),
                   9.0, M["steel"])
    for x in (WX - 700.0, WX + 700.0):
        P.tube("leg_beam", (x, WY - LEG_SPREAD, ZP + 58.0), (x, WY + LEG_SPREAD, ZP + 58.0), 13.0, M["steel"])
    for sy in (-1, 1):
        P.tube("leg_beam", (WX - 700.0, WY + sy * LEG_SPREAD, ZP + 58.0),
               (WX + 700.0, WY + sy * LEG_SPREAD, ZP + 58.0), 13.0, M["steel"])
    log("wheel legs: 4 tapered tubular legs, bolted plinths, ring + X bracing, cross ties, ground beams")


def cabins(P):
    """36 upright glass cabins: hanging axle and plates, white roof with a steel band, ten faceted glass
    panels in mullions, floor and skirt, warm interior glow, ceiling light, two benches, door handle."""
    for k in range(N_CAB):
        a = math.radians(360.0 * k / N_CAB)
        ca, sa = math.cos(a), math.sin(a)
        py = WY + RIM_R * ca
        pz = HZ + RIM_R * sa
        # the mount: a radial beam through both chords on each rim, the axle across the rim gap, then hanger plates
        for sx in (-1, 1):
            xr = WX + sx * RIM_DX
            P.tube("cab_mount", (xr, WY + (RIM_R - 90.0) * ca, HZ + (RIM_R - 90.0) * sa),
                   (xr, WY + (RIM_R + 40.0) * ca, HZ + (RIM_R + 40.0) * sa), 12.0, M["steel"])
        P.add("cab_axle", CYL, [M["steel"]], xform(WX, py, pz, 0.0, 0.16, 0.16, 7.8, pitch=90.0))
        for sx in (-1, 1):
            P.box("cab_hanger", WX + sx * 12.0 - 3.0, WX + sx * 12.0 + 3.0, py - 45.0, py + 45.0,
                  pz - 58.0, pz - 4.0, M["steel"])
        P.cyl("cab_roof", WX, py, pz - 58.0, pz - 46.0, 225.0, M["white"])
        P.cyl("cab_roof_band", WX, py, pz - 46.0, pz - 38.0, 232.0, M["dark"])
        P.cyl("cab_ring_top", WX, py, pz - 66.0, pz - 60.0, 200.0, M["dark"])
        P.cyl("cab_ring_bot", WX, py, pz - 258.0, pz - 252.0, 200.0, M["dark"])
        for j in range(CAB_PANELS):
            b = math.radians(360.0 * (j + 0.5) / CAB_PANELS)
            P.add("cab_glass", CUBE, [M["glass"]],
                  xform(WX + CAB_R * math.cos(b), py + CAB_R * math.sin(b), pz - 152.0,
                        math.degrees(b), 0.03, CAB_CHORD / 100.0, 2.0))
            bv = math.radians(360.0 * j / CAB_PANELS)
            P.add("cab_mullion", CUBE, [M["dark"]],
                  xform(WX + (CAB_R + 2.0) * math.cos(bv), py + (CAB_R + 2.0) * math.sin(bv), pz - 152.0,
                        math.degrees(bv), 0.05, 0.05, 2.0))
        P.cyl("cab_floor", WX, py, pz - 274.0, pz - 258.0, 205.0, M["white"])
        P.cyl("cab_skirt", WX, py, pz - 282.0, pz - 274.0, 198.0, M["dark"])
        P.cyl("cab_glow", WX, py, pz - 240.0, pz - 100.0, 110.0, M["warm"], shadow=False)
        P.cyl("cab_ceiling", WX, py, pz - 70.0, pz - 66.0, 120.0, M["glow"], shadow=False)
        for sy in (-1, 1):
            P.box("cab_bench", WX - 100.0, WX + 100.0, py + sy * 120.0, py + sy * 160.0,
                  pz - 258.0, pz - 230.0, M["white"])
            P.box("cab_bench_back", WX - 100.0, WX + 100.0, py + sy * 160.0, py + sy * 168.0,
                  pz - 230.0, pz - 196.0, M["white"])
        P.add("cab_handle", CUBE, [M["steel"]],
              xform(WX, py + CAB_R + 4.0, pz - 190.0, 90.0, 0.04, 0.04, 0.5))
    log(f"cabins: {N_CAB} glass cabins ({CAB_PANELS} faceted panels, mullions, roof band, warm interior, benches)")


# ------------------------------------------------------------------ boarding
def boarding(P):
    """Boarding deck: steel edge trim, tactile line, steps with nosing and handrails, glass balustrade,
    turnstile gates with lit readers, operator booth. The deck top is 2.10 m up, 32 cm under the cabin floor
    (job 328 had it at 1.46 m, a 96 cm step into the cabin)."""
    bx0, bx1 = WX - 800.0, WX + 800.0
    by0, by1 = WY - 400.0, WY + 500.0
    dt = ZP + 210.0
    what = "boarding deck"
    if not rect_ok(bx0, bx1, by0 - 220.0, by1 + 40.0, ZP, dt + 240.0, what, margin=10.0):
        return False
    P.box("board_deck", bx0, bx1, by0, by1, ZP, dt - 6.0, M["concrete"])
    P.box("board_top", bx0 + 8.0, bx1 - 8.0, by0 + 8.0, by1 - 8.0, dt - 6.0, dt, M["stone"])
    for (x0, x1, y0, y1) in ((bx0, bx1, by0, by0 + 8.0), (bx0, bx1, by1 - 8.0, by1),
                            (bx0, bx0 + 8.0, by0, by1), (bx1 - 8.0, bx1, by0, by1)):
        P.box("board_trim", x0, x1, y0, y1, dt - 6.0, dt + 3.0, M["steel"])
    for x in (bx0 + 40.0, bx1 - 52.0):
        P.box("board_tactile", x, x + 12.0, by0 + 20.0, by1 - 20.0, dt, dt + 1.0, M["tactile"], shadow=False)
    for i in range(4):                                  # four treads down the south side
        y_hi = by0 - i * 40.0
        y_lo = y_hi - 40.0
        z_top = dt - i * 52.0
        P.box("board_step", bx0 + 260.0 - i * 40.0, bx1 - 260.0 + i * 40.0, y_lo, y_hi, ZP, z_top, M["stone"])
        P.box("board_nose", bx0 + 260.0 - i * 40.0, bx1 - 260.0 + i * 40.0, y_lo, y_lo + 3.0,
              z_top - 2.0, z_top + 0.3, M["steel"])
    for x in (bx0 + 250.0, bx1 - 250.0):                # step handrails
        P.box("board_hr_post", x - 4.0, x + 4.0, by0 + 5.0, by0 + 13.0, dt, dt + 110.0, M["steel"])
        P.box("board_hr_post", x - 4.0, x + 4.0, by0 - 165.0, by0 - 157.0, ZP, ZP + 110.0, M["steel"])
        P.tube("board_hr", (x, by0 + 9.0, dt + 108.0), (x, by0 - 161.0, ZP + 108.0), 3.0, M["steel"])
    for x in (bx0 + 10.0, bx1 - 10.0):                  # glass balustrade on the two open sides
        yy = by0 + 20.0
        while yy <= by1 - 20.0:
            P.box("board_rail_post", x - 5.0, x + 5.0, yy - 5.0, yy + 5.0, dt, dt + 104.0, M["steel"])
            yy += 150.0
        P.box("board_glass", x - 1.5, x + 1.5, by0 + 20.0, by1 - 20.0, dt + 14.0, dt + 94.0, M["glass_big"])
        P.box("board_rail", x - 3.0, x + 3.0, by0 + 10.0, by1 - 10.0, dt + 94.0, dt + 100.0, M["steel"])
    for gx in (-450.0, -150.0, 150.0, 450.0):           # gate pedestals
        px = WX + gx
        P.box("gate_ped", px - 25.0, px + 25.0, by1 - 100.0, by1 - 40.0, dt, dt + 110.0, M["white"])
        P.box("gate_top", px - 27.0, px + 27.0, by1 - 102.0, by1 - 38.0, dt + 110.0, dt + 118.0, M["dark"])
        P.sphere("gate_reader", px, by1 - 105.0, dt + 84.0, 8.0, M["warm"], shadow=False)
    for gx in (-300.0, 0.0, 300.0):                     # tripod turnstile arms in each lane
        px = WX + gx
        P.cyl("gate_drum", px, by1 - 70.0, dt, dt + 84.0, 4.0, M["steel"])
        for k in range(3):
            ya = math.radians(120.0 * k)
            P.tube("gate_arm", (px, by1 - 70.0, dt + 72.0),
                   (px + 58.0 * math.cos(ya), by1 - 70.0 + 58.0 * math.sin(ya), dt + 72.0), 2.2, M["steel"])
    qx, qy = bx1 - 160.0, by1 - 170.0                    # operator booth
    if rect_ok(qx - 115.0, qx + 115.0, qy - 115.0, qy + 115.0, dt, dt + 240.0, "operator booth", margin=10.0):
        P.box("booth_base", qx - 110.0, qx + 110.0, qy - 110.0, qy + 110.0, dt, dt + 14.0, M["concrete"])
        P.box("booth_wall", qx - 104.0, qx + 104.0, qy - 104.0, qy + 104.0, dt + 14.0, dt + 210.0, M["white"])
        for (wx0, wx1, wy0, wy1) in ((qx - 96.0, qx + 96.0, qy - 110.0, qy - 102.0),
                                    (qx - 110.0, qx - 102.0, qy - 96.0, qy + 96.0),
                                    (qx + 102.0, qx + 110.0, qy - 96.0, qy + 96.0)):
            P.box("booth_glass", wx0, wx1, wy0, wy1, dt + 30.0, dt + 190.0, M["glass_big"])
        P.box("booth_roof", qx - 120.0, qx + 120.0, qy - 120.0, qy + 120.0, dt + 210.0, dt + 224.0, M["dark"])
        P.box("booth_desk", qx - 80.0, qx + 80.0, qy - 50.0, qy + 16.0, dt + 90.0, dt + 98.0, M["stone"])
        P.box("booth_glow", qx - 84.0, qx + 84.0, qy + 34.0, qy + 42.0, dt + 140.0, dt + 180.0, M["warm"], shadow=False)
        rect_claim(qx - 120.0, qx + 120.0, qy - 120.0, qy + 120.0, dt, dt + 240.0)
    rect_claim(bx0, bx1, by0, by1 + 40.0, ZP, dt + 120.0)
    log(f"boarding deck: x {bx0:.0f}..{bx1:.0f}, y {by0:.0f}..{by1:.0f}, top {dt:.1f}, "
        f"glass rails, 3 turnstiles, operator booth")
    return True


def boarding_sign(P):
    """A blade sign beside the boarding deck: two posts, a framed panel, a warm LED line and the invented name."""
    sx, sy = WX + 900.0, WY + 1300.0
    what = "boarding sign"
    if not rect_ok(sx - 24.0, sx + 24.0, sy - 130.0, sy + 130.0, ZP, ZP + 330.0, what, margin=10.0):
        return False
    for py in (sy - 110.0, sy + 110.0):
        P.cyl("sign_post", sx, py, ZP, ZP + 320.0, 7.0, M["white"])
        P.cyl("sign_base", sx, py, ZP, ZP + 8.0, 14.0, M["dark"])
    P.box("sign_frame", sx - 12.0, sx + 12.0, sy - 130.0, sy + 130.0, ZP + 244.0, ZP + 322.0, M["dark"])
    P.box("sign_panel", sx - 10.0, sx + 10.0, sy - 125.0, sy + 125.0, ZP + 250.0, ZP + 316.0, M["white"])
    P.box("sign_led", sx - 12.5, sx - 10.0, sy - 118.0, sy + 118.0, ZP + 256.0, ZP + 262.0, M["warm"], shadow=False)
    TEXT_Q.append(("wheel_sign", "THE BAY WHEEL", sx - 12.0, sy, ZP + 286.0, 180.0, 11.0))
    rect_claim(sx - 24.0, sx + 24.0, sy - 130.0, sy + 130.0, ZP, ZP + 330.0)
    return True


# ------------------------------------------------------------------ plaza
def pave_key(i, j, nx, ny, cx, cy):
    """Material key for one paving cell: border at the field edge, an inlay ring round the wheel, a band on
    both axes, the field elsewhere."""
    if i in (0, nx - 1) or j in (0, ny - 1):
        return "pave_border"
    r = math.hypot(cx - WX, cy - WY)
    if 1500.0 <= r < 1750.0:
        return "pave_inlay"
    if abs(cx - WX) < CELL or abs(cy - WY) < CELL:
        return "pave_band"
    return "pave"


def paving(P):
    """The plaza field: a 2.5 m cell grid 7 cm over the waterfront plaza, each cell on its own traced ground,
    checked and skipped when blocked, inside a capped granite kerb."""
    nx = int(math.ceil((PX1 - PX0) / CELL))
    ny = int(math.ceil((PY1 - PY0) / CELL))
    built = skipped = 0
    for i in range(nx):
        x0 = PX0 + i * CELL
        x1 = min(PX1, x0 + CELL)
        for j in range(ny):
            y0 = PY0 + j * CELL
            y1 = min(PY1, y0 + CELL)
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            g = CLEAR.ground(cx, cy, Z + 400.0)
            if g is None or g > ZP - 2.0 or g < Z - 80.0:
                log(f"skip paving cell {i},{j} at ({cx:.0f}, {cy:.0f}): ground {g}")
                skipped += 1
                continue
            if not CLEAR.is_clear(x0, x1, y0, y1, g, ZP, margin=0.0, what=f"paving cell {i},{j}"):
                skipped += 1
                continue
            key = pave_key(i, j, nx, ny, cx, cy)
            P.box(key, x0, x1, y0, y1, g, ZP, M[key])
            CLEAR.claim(x0, x1, y0, y1, g, ZP)
            built += 1
    for (x0, x1, y0, y1) in ((PX0 - KERB, WX - 250.0, PY0 - KERB, PY0), (WX + 250.0, PX1 + KERB, PY0 - KERB, PY0),
                            (PX0 - KERB, WX - 250.0, PY1, PY1 + KERB), (WX + 250.0, PX1 + KERB, PY1, PY1 + KERB),
                            (PX0 - KERB, PX0, PY0, PY1), (PX1, PX1 + KERB, PY0, PY1)):
        if not rect_ok(x0, x1, y0, y1, Z, Z + 16.0, "plaza kerb", margin=5.0):
            continue
        P.box("kerb", x0, x1, y0, y1, Z, Z + 10.0, M["granite"])
        P.box("kerb_cap", x0 + 3.0, x1 - 3.0, y0 + 3.0, y1 - 3.0, Z + 10.0, Z + 14.0, M["granite"])
        rect_claim(x0, x1, y0, y1, Z, Z + 14.0)
    log(f"plaza paving: {built} cells built, {skipped} skipped ({nx} x {ny} grid of {CELL:.0f} cm cells), "
        f"granite kerb with cap")


def palm(P, x, y, z, s):
    P.add("palm", MESH["palm"], [], xform(x, y, z, RNG.uniform(0, 360), s))


def shrub(P, x, y, z, s):
    P.add("shrub", MESH["shrub"], [M["leaf"]], xform(x, y, z, RNG.uniform(0, 360), s))


def planter(P, x0, x1, y0, y1, h=46.0, palms=0, shrubs=3):
    """A raised planter with a stone wall, a chamfered coping, soil and planting. One clear check for the bed."""
    what = f"planter {x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}"
    if not rect_ok(x0, x1, y0, y1, ZP, ZP + h + (1100.0 if palms else 120.0), what, margin=10.0):
        return False
    t = 12.0
    for (a, b, c, d) in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t),
                        (x1 - t, x1, y0 + t, y1 - t)):
        P.box("planter_wall", a, b, c, d, ZP, ZP + h, M["planter_c"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y0 - 3.0, y0 + t + 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x0 - 3.0, x1 + 3.0, y1 - t - 3.0, y1 + 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x0 - 3.0, x0 + t + 3.0, y0 + t + 3.0, y1 - t - 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_cope", x1 - t - 3.0, x1 + 3.0, y0 + t + 3.0, y1 - t - 3.0, ZP + h, ZP + h + 5.0, M["stone"])
    P.box("planter_soil", x0 + t, x1 - t, y0 + t, y1 - t, ZP + h - 10.0, ZP + h - 3.0, M["soil"])
    rect_claim(x0, x1, y0, y1, ZP, ZP + h + (1100.0 if palms else 120.0))
    for k in range(palms):
        px = x0 + (x1 - x0) * (k + 1.0) / (palms + 1.0)
        palm(P, px, (y0 + y1) / 2.0, ZP + h - 3.0, 0.95 + 0.15 * RNG.random())
    for k in range(shrubs):
        px = x0 + (x1 - x0) * (k + 0.5) / max(1, shrubs)
        py = y0 + (y1 - y0) * (0.35 + 0.3 * RNG.random())
        shrub(P, px, py, ZP + h - 3.0, 0.6 + 0.35 * RNG.random())
    return True


def round_planter(P, x, y):
    """A real lathe-turned round planter (SM_Lifex_RoundPlanter) with soil and a shrub."""
    what = f"round planter at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 70.0, x + 70.0, y - 70.0, y + 70.0, ZP, ZP + 260.0, what, margin=5.0):
        return False
    P.add("round_planter", MESH["planter_round"], [M["planter"]], xform(x, y, ZP))
    P.cyl("round_planter_soil", x, y, ZP + 38.0, ZP + 44.0, 55.0, M["soil"])
    shrub(P, x, y, ZP + 44.0, 0.55)
    rect_claim(x - 70.0, x + 70.0, y - 70.0, y + 70.0, ZP, ZP + 260.0)
    return True


def hedge_bed(P, x0, x1, y0, y1, h=62.0):
    """A clipped hedge bed: stone planter walls, a dark core, a rounded leaf top and shrub clumps."""
    what = f"hedge bed {x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}"
    if not rect_ok(x0, x1, y0, y1, ZP, ZP + h + 90.0, what, margin=10.0):
        return False
    t = 10.0
    for (a, b, c, d) in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t),
                        (x1 - t, x1, y0 + t, y1 - t)):
        P.box("hedge_wall", a, b, c, d, ZP, ZP + 34.0, M["planter"])
    P.box("hedge_cope", x0 - 2.0, x1 + 2.0, y0 - 2.0, y0 + t + 2.0, ZP + 34.0, ZP + 39.0, M["stone"])
    P.box("hedge_cope", x0 - 2.0, x1 + 2.0, y1 - t - 2.0, y1 + 2.0, ZP + 34.0, ZP + 39.0, M["stone"])
    P.box("hedge_cope", x0 - 2.0, x0 + t + 2.0, y0 + t + 2.0, y1 - t - 2.0, ZP + 34.0, ZP + 39.0, M["stone"])
    P.box("hedge_cope", x1 - t - 2.0, x1 + 2.0, y0 + t + 2.0, y1 - t - 2.0, ZP + 34.0, ZP + 39.0, M["stone"])
    P.box("hedge_soil", x0 + t, x1 - t, y0 + t, y1 - t, ZP + 30.0, ZP + 37.0, M["soil"])
    P.box("hedge_core", x0 + t, x1 - t, y0 + t, y1 - t, ZP + 37.0, ZP + 37.0 + h, M["hedge"])
    n = max(2, int((x1 - x0) / 130.0))
    for k in range(n):
        px = x0 + t + (x1 - x0 - 2.0 * t) * (k + 0.5) / n
        P.add("hedge_top", SPHERE, [M["leaf"]], xform(px, (y0 + y1) / 2.0, ZP + 37.0 + h, 0.0,
                                                     0.75, min(0.55, (y1 - y0) / 200.0), 0.32))
    for k in range(4):
        shrub(P, x0 + (x1 - x0) * (k + 0.5) / 4.0, y1 + 1.0, ZP + 30.0, 0.45 + 0.2 * RNG.random())
    rect_claim(x0, x1, y0, y1, ZP, ZP + h + 90.0)
    return True


def bench(P, x, y, yaw):
    """A modern bench from the real ParkX slat and bar meshes, facing local +y (the sitter looks that way)."""
    what = f"bench at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 110.0, x + 110.0, y - 70.0, y + 70.0, ZP, ZP + 90.0, what, margin=10.0):
        return False
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(lx, ly):
        return x + c * lx - s * ly, y + s * lx + c * ly

    for k in range(5):                                   # seat slats, 9 cm wide, 1.5 cm gaps
        bx, by = at(-20.0 + k * 10.5, 0.0)
        P.add("bench_slat", MESH["slat_seat"], [M["bench_slat"]], xform(bx, by, ZP + 46.0, yaw))
    for k in range(2):                                   # back slats
        bx, by = at(-26.0, 0.0)
        P.add("bench_slat_back", MESH["slat_back"], [M["bench_slat"]], xform(bx, by, ZP + 64.0 + k * 11.0, yaw))
    for sg in (-1, 1):
        bx, by = at(22.0, sg * 80.0)
        P.add("bench_frame", MESH["bar"], [M["bench_metal"]], xform(bx, by, ZP + 22.0, yaw, 0.04, 0.05, 0.44))
        bx, by = at(-26.0, sg * 80.0)
        P.add("bench_frame", MESH["bar"], [M["bench_metal"]], xform(bx, by, ZP + 39.0, yaw, 0.04, 0.05, 0.78))
        bx, by = at(-2.0, sg * 80.0)
        P.add("bench_frame", MESH["bar"], [M["bench_metal"]], xform(bx, by, ZP + 42.0, yaw, 0.52, 0.04, 0.04))
    bx, by = at(-26.0, 0.0)
    P.add("bench_frame", MESH["bar"], [M["bench_metal"]], xform(bx, by, ZP + 76.0, yaw, 0.035, 1.68, 0.04))
    rect_claim(x - 110.0, x + 110.0, y - 70.0, y + 70.0, ZP, ZP + 90.0)
    return True


def bollard(P, x, y):
    what = f"bollard at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 14.0, x + 14.0, y - 14.0, y + 14.0, ZP, ZP + 80.0, what, margin=5.0):
        return False
    P.cyl("bollard_base", x, y, ZP, ZP + 4.0, 12.0, M["dark"])
    P.cyl("bollard_body", x, y, ZP + 4.0, ZP + 68.0, 8.0, M["dark"])
    P.cyl("bollard_band", x, y, ZP + 68.0, ZP + 74.0, 7.2, M["warm"], shadow=False)
    P.cyl("bollard_cap", x, y, ZP + 74.0, ZP + 80.0, 9.0, M["dark"])
    rect_claim(x - 14.0, x + 14.0, y - 14.0, y + 14.0, ZP, ZP + 80.0)
    return True


def bistro_set(P, x, y, yaw):
    """A bistro table with a chamfered stone top and two chairs facing it."""
    what = f"bistro set at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 150.0, x + 150.0, y - 150.0, y + 150.0, ZP, ZP + 100.0, what, margin=10.0):
        return False
    lcyl(P, "table_top", M["stone"], x, y, yaw, 0.0, 0.0, ZP + 70.0, ZP + 74.0, 40.0)
    lcyl(P, "table_edge", M["stone_dark"], x, y, yaw, 0.0, 0.0, ZP + 74.0, ZP + 76.0, 38.0)
    lcyl(P, "table_post", M["dark"], x, y, yaw, 0.0, 0.0, ZP + 4.0, ZP + 70.0, 4.0)
    lcyl(P, "table_base", M["dark"], x, y, yaw, 0.0, 0.0, ZP, ZP + 4.0, 24.0)
    for sgn in (-1, 1):
        cx, cy = to_world(x, y, yaw, 0.0, sgn * 75.0)
        fyaw = yaw + (180.0 if sgn > 0 else 0.0)          # the chair faces the table
        lbox(P, "chair_seat", M["white"], cx, cy, fyaw, -22.0, 22.0, -22.0, 22.0, ZP + 42.0, ZP + 47.0)
        lbox(P, "chair_back", M["white"], cx, cy, fyaw, -22.0, 22.0, -26.0, -22.0, ZP + 47.0, ZP + 92.0)
        for lx in (-18.0, 18.0):
            for ly in (-18.0, 18.0):
                lbox(P, "chair_leg", M["dark"], cx, cy, fyaw, lx - 2.0, lx + 2.0, ly - 2.0, ly + 2.0, ZP, ZP + 42.0)
    rect_claim(x - 150.0, x + 150.0, y - 150.0, y + 150.0, ZP, ZP + 100.0)
    return True


def lamp_post(P, x, y, h=430.0):
    """A plaza lamp from the real LampX meshes: base plate, foot, tapered pole, collar, housing, lens and cap."""
    what = f"lamp post at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 70.0, x + 70.0, y - 70.0, y + 70.0, ZP, ZP + h + 80.0, what, margin=10.0):
        return False
    top = ZP + h
    P.add("lamp_base", MESH["lamp_base"], [M["lamp_pole"]], xform(x, y, ZP - 2.0))
    P.add("lamp_foot", MESH["lamp_foot"], [M["lamp_pole"]], xform(x, y, ZP + 8.0))
    P.add("lamp_pole", MESH["lamp_pole"], [M["lamp_pole"]], xform(x, y, ZP + 10.0, 0.0, 1.0, 1.0, (h - 10.0 + 25.0) / 800.0))
    P.add("lamp_collar", MESH["lamp_collar"], [M["lamp_pole"]], xform(x, y, top - 82.0))
    P.add("lamp_housing", MESH["lamp_housing"], [M["lamp_pole"]], xform(x, y, top + 8.0))
    P.add("lamp_gasket", MESH["lamp_gasket"], [M["lamp_gasket"]], xform(x, y, top + 0.5))
    P.add("lamp_lens", MESH["lamp_lens"], [M["lamp_lens"]], xform(x, y, top - 1.5), False)
    P.add("lamp_cap", MESH["lamp_cap"], [M["lamp_pole"]], xform(x, y, top + 20.0))
    P.add("lamp_door", MESH["lamp_door"], [M["lamp_pole"]], xform(x + 8.5, y, ZP + 120.0))
    rect_claim(x - 70.0, x + 70.0, y - 70.0, y + 70.0, ZP, ZP + h + 80.0)
    LIGHTS.append((x, y, top - 20.0, 500.0, 900.0, WARM))
    return True


def litter_bin(P, x, y):
    what = f"bin at {x:.0f}, {y:.0f}"
    if not rect_ok(x - 30.0, x + 30.0, y - 30.0, y + 30.0, ZP, ZP + 110.0, what, margin=5.0):
        return False
    P.cyl("bin_body", x, y, ZP, ZP + 88.0, 23.0, M["dark"])
    P.cyl("bin_band", x, y, ZP + 88.0, ZP + 94.0, 24.5, M["steel"])
    P.cyl("bin_lid", x, y, ZP + 94.0, ZP + 102.0, 25.5, M["steel"])
    P.box("bin_slot", x - 14.0, x + 14.0, y - 4.0, y + 4.0, ZP + 100.0, ZP + 103.0, M["black"])
    rect_claim(x - 30.0, x + 30.0, y - 30.0, y + 30.0, ZP, ZP + 110.0)
    return True


def stool(P, ox, oy, yaw, lx, ly, zb=None):
    zb = ZP if zb is None else zb
    wx, wy = to_world(ox, oy, yaw, lx, ly)
    P.cyl("stool_seat", wx, wy, zb + 70.0, zb + 76.0, 19.0, M["white"])
    P.cyl("stool_post", wx, wy, zb + 4.0, zb + 70.0, 3.5, M["dark"])
    P.cyl("stool_ring", wx, wy, zb + 22.0, zb + 24.5, 10.0, M["brass"])
    P.cyl("stool_base", wx, wy, zb, zb + 4.0, 22.0, M["dark"])


# ------------------------------------------------------------------ bar
def bar(P, ox, oy, yaw, name, tag):
    """An 8 x 5 m open-air bar: stone floor, back wall, counter with a stone top and foot rail, lit bottle
    shelves, mirror, taps, glassware, pendants, stools, a pergola with a festoon, a lit name sign and a light."""
    what = f"bar {name}"
    if not rect_ok(ox - 470.0, ox + 470.0, oy - 470.0, oy + 470.0, ZP, ZP + 360.0, what, margin=20.0):
        return False
    lbox(P, "bar_floor", M["stone"], ox, oy, yaw, -420.0, 420.0, -270.0, 270.0, ZP, ZP + 8.0)
    lbox(P, "bar_floor_edge", M["granite"], ox, oy, yaw, -420.0, 420.0, -270.0, -262.0, ZP + 8.0, ZP + 9.0)
    lbox(P, "bar_floor_edge", M["granite"], ox, oy, yaw, -420.0, 420.0, 262.0, 270.0, ZP + 8.0, ZP + 9.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -400.0, 400.0, -250.0, -220.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, -400.0, -370.0, -220.0, 40.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_wall", M["white"], ox, oy, yaw, 370.0, 400.0, -220.0, 40.0, ZP + 8.0, ZP + 290.0)
    lbox(P, "bar_mirror", M["glass"], ox, oy, yaw, -350.0, 350.0, -219.0, -217.0, ZP + 120.0, ZP + 270.0)
    lbox(P, "bar_counter", M["concrete"], ox, oy, yaw, -320.0, 320.0, -40.0, 40.0, ZP + 8.0, ZP + 104.0)
    lbox(P, "bar_top", M["stone"], ox, oy, yaw, -330.0, 330.0, -50.0, 50.0, ZP + 104.0, ZP + 112.0)
    lbox(P, "bar_top_edge", M["stone_dark"], ox, oy, yaw, -330.0, 330.0, 44.0, 50.0, ZP + 112.0, ZP + 114.0)
    for lx in range(-300, 300, 60):                      # counter front grooves
        lbox(P, "bar_groove", M["dark"], ox, oy, yaw, float(lx), lx + 2.0, 39.0, 41.0, ZP + 16.0, ZP + 96.0)
    lbox(P, "bar_rail", M["brass"], ox, oy, yaw, -300.0, 300.0, 60.0, 66.0, ZP + 18.0, ZP + 22.0)
    for lx in (-240.0, 0.0, 240.0):
        lbox(P, "bar_rail_br", M["dark"], ox, oy, yaw, lx - 3.0, lx + 3.0, 50.0, 62.0, ZP + 16.0, ZP + 20.0)
    for zz in (150.0, 200.0, 250.0):
        lbox(P, "bar_shelf", M["glass"], ox, oy, yaw, -360.0, 360.0, -216.0, -190.0, ZP + zz, ZP + zz + 3.0)
        lbox(P, "bar_shelf_led", M["warm"], ox, oy, yaw, -355.0, 355.0, -192.0, -190.0, ZP + zz - 2.0, ZP + zz,
             shadow=False)
        lx = -340.0
        while lx < 320.0:
            if RNG.random() > 0.18:
                h = 18.0 + 8.0 * RNG.random()
                lcyl(P, "bar_bottle", M["bottle"], ox, oy, yaw, lx, -203.0, ZP + zz + 3.0, ZP + zz + 3.0 + h, 4.0)
                lcyl(P, "bar_bottle_neck", M["bottle"], ox, oy, yaw, lx, -203.0, ZP + zz + 3.0 + h,
                     ZP + zz + 3.0 + h + 6.0, 1.5)
                lcyl(P, "bar_bottle_cap", M["dark"], ox, oy, yaw, lx, -203.0, ZP + zz + 3.0 + h + 6.0,
                     ZP + zz + 3.0 + h + 8.0, 1.9)
            lx += 24.0
    for lx in (-60.0, 0.0, 60.0):                        # beer taps on the counter
        lcyl(P, "bar_tap", M["brass"], ox, oy, yaw, lx, -10.0, ZP + 112.0, ZP + 126.0, 2.0)
        lbox(P, "bar_tap_handle", M["dark"], ox, oy, yaw, lx - 2.0, lx + 2.0, -22.0, -10.0, ZP + 126.0, ZP + 130.0)
    for lx in (-220.0, -160.0, -100.0, 140.0, 200.0, 260.0):
        lcyl(P, "bar_glass", M["glass"], ox, oy, yaw, lx, 10.0, ZP + 112.0, ZP + 124.0, 3.2)
    for lx in (-150.0, 150.0):
        lbox(P, "bar_mat", M["black"], ox, oy, yaw, lx - 60.0, lx + 60.0, -15.0, 20.0, ZP + 112.0, ZP + 113.0)
    for lx in (-180.0, 0.0, 180.0):                      # pendant lights over the counter
        lcyl(P, "bar_pendant_rod", M["steel"], ox, oy, yaw, lx, 0.0, ZP + 250.0, ZP + 320.0, 0.8)
        lcyl(P, "bar_pendant_shade", M["dark"], ox, oy, yaw, lx, 0.0, ZP + 240.0, ZP + 250.0, 16.0)
        P.sphere("bar_pendant_bulb", *to_world(ox, oy, yaw, lx, 0.0), ZP + 238.0, 4.0, M["bulb"], shadow=False)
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
    # festoon string on the front beam: a sagging wire with warm bulbs
    n_f = 8
    for k in range(n_f):
        t0, t1 = k / n_f, (k + 1) / n_f
        p0 = to_world(ox, oy, yaw, -360.0 + 720.0 * t0, 210.0)
        p1 = to_world(ox, oy, yaw, -360.0 + 720.0 * t1, 210.0)
        z0 = ZP + 296.0 - 14.0 * 4.0 * t0 * (1.0 - t0)
        z1 = ZP + 296.0 - 14.0 * 4.0 * t1 * (1.0 - t1)
        P.tube("bar_wire", (p0[0], p0[1], z0), (p1[0], p1[1], z1), 0.7, M["dark"])
        bx, by = to_world(ox, oy, yaw, -360.0 + 720.0 * (t0 + t1) / 2.0, 210.0)
        P.sphere("bar_festoon", bx, by, (z0 + z1) / 2.0 - 4.0, 3.0, M["bulb"], shadow=False)
    lbox(P, "bar_sign_frame", M["dark"], ox, oy, yaw, -250.0, 250.0, 130.0, 148.0, ZP + 222.0, ZP + 292.0)
    lbox(P, "bar_sign", M["white"], ox, oy, yaw, -244.0, 244.0, 146.0, 148.0, ZP + 228.0, ZP + 286.0)
    lbox(P, "bar_sign_led", M["warm"], ox, oy, yaw, -240.0, 240.0, 148.0, 150.0, ZP + 232.0, ZP + 282.0,
         shadow=False)
    for lx in (-230.0, 230.0):                           # hanger rods up to the pergola
        lbox(P, "bar_sign_rod", M["steel"], ox, oy, yaw, lx - 2.0, lx + 2.0, 136.0, 140.0, ZP + 292.0, ZP + 320.0)
    tx, ty = to_world(ox, oy, yaw, 0.0, 152.0)
    TEXT_Q.append((f"{tag}_name", name, tx, ty, ZP + 258.0, yaw + 90.0, 10.0))
    lx, ly2 = to_world(ox, oy, yaw, 0.0, 0.0)
    LIGHTS.append((lx, ly2, ZP + 250.0, 1400.0, 800.0, WARM))
    rect_claim(ox - 470.0, ox + 470.0, oy - 470.0, oy + 470.0, ZP, ZP + 360.0)
    log(f"bar {name}: at ({ox:.0f}, {oy:.0f}) yaw {yaw:.0f}, 8 x 5 m, counter, lit shelves, mirror, taps, "
        f"5 stools, pergola, festoon, sign")
    return True


# ------------------------------------------------------------------ queue garden
QUEUE_RUNS = ((0.0, -3050.0, 900.0), (900.0, -2600.0, -900.0), (-900.0, -2150.0, 0.0))
# (x offset from the wheel centre, y, x offset at the end): walked in order, switchbacks


def stanchion(P, x, y):
    P.cyl("q_base", x, y, ZP, ZP + 2.5, 13.0, M["dark"])
    P.cyl("q_post", x, y, ZP + 2.5, ZP + 94.0, 3.6, M["steel"])
    P.cyl("q_clip", x, y, ZP + 72.0, ZP + 76.0, 5.2, M["dark"])
    P.sphere("q_cap", x, y, ZP + 97.0, 5.0, M["steel"])


def rope_line(P, a, b, sag=9.0, n=5):
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        p0, p1 = lerp3(a, b, t0), lerp3(a, b, t1)
        P.tube("q_rope", (p0[0], p0[1], p0[2] - sag * 4.0 * t0 * (1.0 - t0)),
               (p1[0], p1[1], p1[2] - sag * 4.0 * t1 * (1.0 - t1)), 2.0, M["black"])


def queue(P):
    """The queue garden: switchback runs between clipped hedge beds, stanchions with sagging ropes,
    bollard lights, then the approach lane to the waiting canopy and the boarding gate."""
    for k, (dx0, y, dx1) in enumerate(QUEUE_RUNS):
        x0, x1 = WX + dx0, WX + dx1
        what = f"queue run {k + 1}"
        if not rect_ok(min(x0, x1) - 10.0, max(x0, x1) + 10.0, y - 130.0, y + 130.0, ZP, ZP + 110.0,
                       what, margin=5.0):
            continue
        n = max(1, int(abs(x1 - x0) // 250.0))
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for i, x in enumerate(xs):
            for dy in (-115.0, 115.0):
                stanchion(P, x, y + dy)
            if i:
                for dy in (-115.0, 115.0):
                    rope_line(P, (xs[i - 1], y + dy, ZP + 74.0), (x, y + dy, ZP + 74.0))
        rect_claim(min(x0, x1) - 10.0, max(x0, x1) + 10.0, y - 130.0, y + 130.0, ZP, ZP + 110.0)
    for (x0, x1, y0, y1) in ((PX0 + 50.0, PX1 - 50.0, WY - 3675.0, WY - 3575.0),
                            (PX0 + 50.0, PX1 - 50.0, WY - 3225.0, WY - 3125.0)):
        hedge_bed(P, x0, x1, y0, y1)
    # the approach lane from the last switchback to the canopy and the boarding gate
    ly0, ly1 = WY - 2800.0, WY - 2050.0
    what = "queue approach"
    if rect_ok(WX - 125.0, WX + 125.0, ly0, ly1, ZP, ZP + 110.0, what, margin=5.0):
        y = ly0
        while y <= ly1:
            for dx in (-115.0, 115.0):
                stanchion(P, WX + dx, y)
            if y > ly0:
                for dx in (-115.0, 115.0):
                    rope_line(P, (WX + dx, y - 250.0, ZP + 74.0), (WX + dx, y, ZP + 74.0))
            y += 250.0
        rect_claim(WX - 125.0, WX + 125.0, ly0, ly1, ZP, ZP + 110.0)
    for (x, y) in ((WX + 1010.0, WY - 2825.0), (WX - 1010.0, WY - 2375.0),
                   (WX - 200.0, WY - 1700.0), (WX + 200.0, WY - 1450.0)):
        bollard(P, x, y)


def kiosk(P):
    """Ticket kiosk at the queue entrance: white box, glass front with mullions, lit counter, screen and sign."""
    ox, oy, yaw = WX, WY - 4220.0, 0.0
    what = "ticket kiosk"
    if not rect_ok(ox - 280.0, ox + 280.0, oy - 180.0, oy + 190.0, ZP, ZP + 340.0, what, margin=10.0):
        return False
    lbox(P, "kiosk_plinth", M["dark"], ox, oy, yaw, -270.0, 270.0, -170.0, 170.0, ZP, ZP + 12.0)
    lbox(P, "kiosk_body", M["white"], ox, oy, yaw, -260.0, 260.0, -160.0, 160.0, ZP + 12.0, ZP + 300.0)
    lbox(P, "kiosk_glass", M["glass_big"], ox, oy, yaw, -230.0, 230.0, 148.0, 156.0, ZP + 90.0, ZP + 270.0)
    for lx in (-230.0, -115.0, 0.0, 115.0, 230.0):
        lbox(P, "kiosk_mullion", M["dark"], ox, oy, yaw, lx - 2.0, lx + 2.0, 146.0, 158.0, ZP + 90.0, ZP + 270.0)
    lbox(P, "kiosk_glow", M["warm"], ox, oy, yaw, -220.0, 220.0, 120.0, 124.0, ZP + 120.0, ZP + 250.0, shadow=False)
    lbox(P, "kiosk_counter", M["stone"], ox, oy, yaw, -240.0, 240.0, 110.0, 175.0, ZP + 90.0, ZP + 100.0)
    lbox(P, "kiosk_screen", M["dark"], ox, oy, yaw, 60.0, 180.0, 156.0, 162.0, ZP + 180.0, ZP + 240.0)
    lbox(P, "kiosk_screen_glow", M["glow"], ox, oy, yaw, 66.0, 174.0, 162.0, 163.0, ZP + 186.0, ZP + 234.0,
         shadow=False)
    lbox(P, "kiosk_reader", M["dark"], ox, oy, yaw, -160.0, -120.0, 150.0, 166.0, ZP + 100.0, ZP + 118.0)
    lbox(P, "kiosk_sign", M["dark"], ox, oy, yaw, -240.0, 240.0, 150.0, 162.0, ZP + 270.0, ZP + 314.0)
    lbox(P, "kiosk_led", M["warm"], ox, oy, yaw, -228.0, 228.0, 162.0, 164.0, ZP + 276.0, ZP + 306.0, shadow=False)
    lbox(P, "kiosk_roof", M["white"], ox, oy, yaw, -280.0, 280.0, -180.0, 190.0, ZP + 314.0, ZP + 322.0)
    TEXT_Q.append(("tickets", "TICKETS", ox, oy + 166.0, ZP + 291.0, 90.0, 8.5))
    LIGHTS.append((ox, oy + 200.0, ZP + 260.0, 900.0, 600.0, WARM))
    rect_claim(ox - 280.0, ox + 280.0, oy - 180.0, oy + 190.0, ZP, ZP + 340.0)
    log(f"ticket kiosk at ({ox:.0f}, {oy:.0f}): 5.2 x 3.2 m, glass front, lit counter, screen and sign")
    return True


def canopy(P):
    """Waiting canopy on the way from the queue to the boarding gate: 6 x 4 m on four posts, white roof and a
    warm LED line underneath, with two benches."""
    ox, oy = WX, WY - 1800.0
    what = "waiting canopy"
    if not rect_ok(ox - 320.0, ox + 320.0, oy - 220.0, oy + 220.0, ZP, ZP + 340.0, what, margin=10.0):
        return False
    for lx in (-290.0, 290.0):
        for ly in (-190.0, 190.0):
            P.box("canopy_post", ox + lx - 5.0, ox + lx + 5.0, oy + ly - 5.0, oy + ly + 5.0,
                  ZP, ZP + 320.0, M["steel"])
            P.box("canopy_foot", ox + lx - 9.0, ox + lx + 9.0, oy + ly - 9.0, oy + ly + 9.0,
                  ZP, ZP + 4.0, M["dark"])
    P.box("canopy_roof", ox - 320.0, ox + 320.0, oy - 220.0, oy + 220.0, ZP + 320.0, ZP + 336.0, M["white"])
    P.box("canopy_fascia", ox - 322.0, ox + 322.0, oy - 222.0, oy + 222.0, ZP + 300.0, ZP + 320.0, M["dark"])
    P.box("canopy_led", ox - 300.0, ox + 300.0, oy - 200.0, oy - 190.0, ZP + 316.0, ZP + 320.0, M["warm"],
          shadow=False)
    P.box("canopy_led", ox - 300.0, ox + 300.0, oy + 190.0, oy + 200.0, ZP + 316.0, ZP + 320.0, M["warm"],
          shadow=False)
    bench(P, ox - 120.0, oy, 0.0)
    bench(P, ox + 120.0, oy + 30.0, 180.0)
    LIGHTS.append((ox, oy, ZP + 300.0, 900.0, 600.0, WARM))
    rect_claim(ox - 320.0, ox + 320.0, oy - 220.0, oy + 220.0, ZP, ZP + 340.0)
    log(f"waiting canopy at ({ox:.0f}, {oy:.0f}): 6.4 x 4.4 m, 4 posts, lit underside, 2 benches")
    return True


# ------------------------------------------------------------------ lights, text
LIGHTS = []        # (x, y, z, intensity, radius, (r, g, b)): point lights, never shadows
TEXT_Q = []        # (label, words, x, y, z, yaw, size)


def spawn_lights():
    n = 0
    for k, (x, y, z, inten, rad, col) in enumerate(LIGHTS):
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label(f"{PREFIX}light_{k:02d}")
            a.set_folder_path(FOLDER)
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {k} failed: {ex}")
    log(f"lights: {n} point lights (no shadows)")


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
CANDIDATES = ((3740.0, 800.0), (3740.0, 0.0), (3740.0, 1600.0), (3740.0, -800.0), (3740.0, 2400.0),
              (3640.0, 800.0), (3840.0, 800.0))


def ring_clear(cx, cy, g, n=36, half=260.0):
    """None when the whole rim ring (and the cabins hanging under it) has room, else (angle, what)."""
    for k in range(n):
        a = math.radians(360.0 * k / n)
        y = cy + RIM_R * math.cos(a)
        z = g + PAVE_T + HUB_H + RIM_R * math.sin(a)
        why = CLEAR.blocked_by(cx - RIM_DX - 300.0, cx + RIM_DX + 300.0, y - half, y + half, z - half, z + half,
                               margin=20.0)
        if why:
            return 360.0 * k / n, why
    return None


def legs_clear(cx, cy, g):
    """None when all four leg lines and the hub have room, else what blocks the first one. Samples the leg
    line (a 320 cm box at nine heights) instead of rejecting the whole rectangle round it."""
    hz = g + PAVE_T + HUB_H
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx, fy = cx + sx * 700.0, cy + sy * LEG_SPREAD
            for k in range(9):
                t = k / 8.0
                y = cy + (fy - cy) * t
                z = hz + (g - hz) * t
                why = CLEAR.blocked_by(fx - 160.0, fx + 160.0, y - 160.0, y + 160.0, z - 160.0, z + 160.0,
                                       margin=20.0)
                if why:
                    return f"leg at ({fx:.0f}, {y:.0f}, {z:.0f}) blocked by {why}"
    return None


def find_site():
    """The first candidate whose four legs, hub, boarding core and whole rim ring are clear. (x, y, ground)."""
    for (cx, cy) in CANDIDATES:
        g = CLEAR.ground(cx, cy, -3700.0)     # just over the plaza floor, never from the sky
        if g is None:
            log(f"site ({cx:.0f}, {cy:.0f}): no ground under it, next")
            continue
        why = legs_clear(cx, cy, g)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): {why}, next")
            continue
        why = CLEAR.blocked_by(cx - 1000.0, cx + 1000.0, cy - 400.0, cy + 400.0,
                               g + PAVE_T + HUB_H - 400.0, g + PAVE_T + HUB_H + 400.0)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): hub blocked by {why}, next")
            continue
        why = CLEAR.blocked_by(cx - 900.0, cx + 900.0, cy - 500.0, cy + 600.0, g, g + 350.0)
        if why:
            log(f"site ({cx:.0f}, {cy:.0f}): boarding core blocked by {why}, next")
            continue
        bad = ring_clear(cx, cy, g)
        if bad:
            log(f"site ({cx:.0f}, {cy:.0f}): rim blocked at {bad[0]:.0f} deg by {bad[1]}, next")
            continue
        return cx, cy, g
    return None


def main():
    global Z, ZP, HZ, WX, WY, CLEAR
    log("wonder_wheel: start (prefix %s, folder %s)" % (PREFIX, FOLDER))

    removed = 0
    for a in eas.get_all_level_actors():                 # every actor, not a label-keyed dict: duplicates all go
        try:
            if a.get_actor_label().startswith(PREFIX):
                eas.destroy_actor(a)
                removed += 1
        except Exception as ex:  # noqa: BLE001
            log("destroy failed: %s" % ex)
    log("wonder_wheel: removed %d actors with prefix %s" % (removed, PREFIX))

    missing = [p for p in list(MAT.values()) + list(MESH.values())
               if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))
    M.update({k: unreal.load_asset(p) for k, p in MAT.items()})

    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log)
    site = find_site()
    if site is None:
        log("NO SITE: no candidate on the bay-front plaza was clear; nothing built")
        return False
    WX, WY, Z = site
    ZP = Z + PAVE_T
    HZ = ZP + HUB_H
    log(f"site: wheel centre ({WX:.0f}, {WY:.0f}), ground top {Z:.2f}, plaza top {ZP:.2f}, hub {HZ:.2f}, "
        f"rim top {HZ + RIM_R:.2f} ({HZ + RIM_R - ZP:.0f} cm above the plaza)")

    P = Batch()
    del LIGHTS[:]
    del TEXT_Q[:]

    paving(P)
    rim_ring(P)
    spokes(P)
    hub(P)
    cabins(P)
    legs(P)
    boarding(P)
    boarding_sign(P)
    queue(P)
    kiosk(P)
    canopy(P)
    bar(P, WX - 600.0, WY + 3300.0, 180.0, "RIM AND TIDE", "bar_west")
    bar(P, WX + 600.0, WY + 3300.0, 180.0, "GONDOLA BAR", "bar_east")
    for yy in (WY - 1600.0, WY - 960.0, WY + 800.0, WY + 1440.0):   # seating along both long edges
        bench(P, WX - 620.0, yy, -90.0)
        bench(P, WX + 620.0, yy, 90.0)
    for (x, y) in ((WX - 440.0, WY + 1200.0), (WX + 440.0, WY + 1200.0)):
        bistro_set(P, x, y, 0.0)
    for (x0, x1, y0, y1, npalm) in ((PX0 + 20.0, PX0 + 600.0, PY0 + 20.0, PY0 + 180.0, 2),
                                   (PX1 - 600.0, PX1 - 20.0, PY0 + 20.0, PY0 + 180.0, 2),
                                   (PX0 + 20.0, PX1 - 20.0, PY1 - 200.0, PY1 - 20.0, 3),
                                   (PX0 + 20.0, PX0 + 200.0, -1200.0, 1400.0, 4),
                                   (PX1 - 200.0, PX1 - 20.0, -1200.0, 1400.0, 4)):
        planter(P, x0, x1, y0, y1, 46.0, palms=npalm, shrubs=6)
    for (x, y) in ((PX0 + 150.0, -2000.0), (PX0 + 150.0, 2000.0), (PX1 - 150.0, -2000.0), (PX1 - 150.0, 2000.0)):
        round_planter(P, x, y)
    for (x, y) in ((PX0 + 150.0, 1600.0), (PX0 + 150.0, 3800.0), (PX1 - 150.0, 1600.0), (PX1 - 150.0, 3800.0),
                   (WX - 450.0, WY - 2000.0), (WX + 450.0, WY - 2000.0)):
        lamp_post(P, x, y)
    for (x, y) in ((PX0 + 90.0, -3300.0), (PX1 - 90.0, -3300.0), (PX0 + 90.0, 4700.0), (PX1 - 90.0, 4700.0)):
        litter_bin(P, x, y)
    for y in (PY0 + 250.0, PY1 - 240.0):
        bollard(P, PX0 + 60.0, y)
        bollard(P, PX1 - 60.0, y)
    LIGHTS.append((WX, WY, ZP + 320.0, 2200.0, 1800.0, WHITE))
    LIGHTS.append((WX, WY - 1600.0, ZP + 320.0, 1200.0, 1000.0, WHITE))

    counts = P.flush()
    spawn_lights()
    spawn_texts()
    for key in sorted(counts):
        log(f"actor {PREFIX}{key}: {counts[key]} instances")
    log(f"wonder_wheel: done: {len(counts)} part actors, {sum(counts.values())} instances, "
        f"{CLEAR.skipped} spots skipped (blocked)")
    return True


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "wonder_wheel")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[wwhx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
