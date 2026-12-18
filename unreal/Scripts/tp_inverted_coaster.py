"""tp_inverted_coaster: theme-park plot `inverted` - an inverted coaster with a loop, a cobra
roll and two corkscrews threaded through rockwork and a waterfall (job 1173).

SWARM.md job table, row 1173, word for word:
"| 1173 | `tp_inverted_coaster` | Theme park plot `inverted`: an inverted coaster, cars under the
rail: a vertical loop, a cobra roll and two corkscrews threaded through rockwork and a waterfall.
A `track` ride. | `tpix_` | `City/Attractions/ThemePark/Inverted` | 1162 | open |"

What it builds and where: on theme-park plot `inverted` from the site plan
(unreal/Scripts/attractions_sites.json, written by sys_attraction_sites, job 1162), a complete
inverted coaster named SERPENT'S COIL - one continuous closed circuit about 1 km long whose rail
runs above the cars: station with a covered boarding platform, queue switchback and entrance
arch, a lift hill to a ~47 m crest, a first drop, a vertical loop (~24 m), a cobra roll (two
inversions), two corkscrews (one each way), a descending helix, and the brake run back to the
station. Rock spires and a waterfall pool are threaded through it: the track passes between the
rock towers and over the pool, and the waterfall falls from the tallest cliff beside the track.
The ride is wired to the SWARM.md ride contract ("Everything works", Dec 17): every actor of the
ride carries `ride:tpix_inverted`, one WurkRideStation box (type:track), a WurkRidePoint chain
of `tpix_trk_tpix_inverted_<0000...>` actors every 3 m with `i:<n>` and `lift` / `brake` where
those segments start, and the train's cars tagged WurkRideCar with `car:<n>` and `seat:<cm>`.
Real scale: the crest is 47 m over the plot, the loop 24 m, meant to beat the real inverted
giants. Local design units are cm in the plot: x +-7500 (150 m), y +-15000 (300 m), z above the pad.

Safety: this job is additions only. It never moves, hides, edits or deletes anything it did not
make: the ONLY actors destroyed are tpix_* from a previous run of this script (RULES.md).
Every material path reused exists under unreal/Content/ on main. Every big group (pad, track
corridor, station) is checked with city_clear.Clearance first and the result is logged; the
track's own non-overlap is checked in plain maths before anything is spawned (no two track
sections closer than 300 cm). Nothing is ever saved.

Run in the live editor (PC session only):
    py "Scripts/tp_inverted_coaster.py"
Log: tp_inverted_coaster.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up.
Model: SubQ Savant 1.4
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import city_plan as CP  # noqa: E402 -- import-safe, constants only

P = "tpix_"
FOLDER = "City/Attractions/ThemePark/Inverted"
RIDE = "tpix_inverted"                 # the ride id: starts with this row's prefix
RIDE_TAG = "ride:" + RIDE
SITES_JSON = os.path.join(HERE, "attractions_sites.json")
DESIGN_W, DESIGN_H = 15000.0, 30000.0  # the plot my local design was laid out for (150 x 300 m)
COASTER_NAME = "SERPENT'S COIL"
COASTER_SUB = "INVERTED COASTER"

STEP_VIS = 140.0                      # visual track piece length
STEP_PT = 300.0                       # ride point spacing (contract: 2-5 m)
MIN_GAP = 300.0                       # no two track sections closer than this (cm)
ROCKS = []                           # (cx, cy, z0, z1, rx, ry): placed rock pieces, for the supports
MAX_LIGHTS = 10

WATER_Z = CP.WATER_Z

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BY = "/Game/Bay/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on main.
MATS = {
    "track": [PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "accent": [LX + "M_Lifex_AwningTeal", PLZ + "M_PLZ_White"],
    "rail": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "support": [PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete", "/Game/City/Furniture/M_Furn_Concrete"],
    "paving": [PLZ + "M_PLZ_Concrete", PLZ + "M_PLZ_Stone"],
    "rock": [BY + "MI_Bay_Rock", PLZ + "M_PLZ_StoneDark"],
    "rock2": [BY + "MI_Bay_Stone", PLZ + "M_PLZ_Stone"],
    "water": [PLZ + "M_PLZ_Water", BY + "M_Bay_Water"],
    "foam": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "seat": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_AwningTeal"],
    "glass": [SF + "M_SF_Glass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials loaded, none created")


# ------------------------------------------------------------------ plain vector maths
def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vmul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vnorm(a):
    l = math.sqrt(vdot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def vrot(v, axis, ang):
    """v rotated around axis by ang radians (right-hand rule)."""
    k = vnorm(axis)
    c, s = math.cos(ang), math.sin(ang)
    return vadd(vadd(vmul(v, c), vmul(vcross(k, v), s)), vmul(k, vdot(k, v) * (1.0 - c)))


def lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def rot_from_frame(T, U):
    """(roll, pitch, yaw) for a piece whose local +x is T and local +z is U, matching Unreal's
    FRotator matrix (X = (CP*CY, CP*SY, SP), Z = (-CR*SP*CY-SR*SY, -CR*SP*SY+SR*CY, CR*CP))."""
    yaw = math.degrees(math.atan2(T[1], T[0]))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, T[2]))))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    Z0 = (-sp * cy, -sp * sy, cp)
    Y0 = (-sy, cy, 0.0)
    roll = math.degrees(math.atan2(vdot(U, Y0), vdot(U, Z0)))
    return (roll, pitch, yaw)


# ------------------------------------------------------------------ the track path
class Path:
    """A track frame integrated step by step: pos, tangent T, up U, arc length s, and a flag
    per point (lift / brake, read later by the ride points). Pure maths, no Unreal calls."""

    DS = 10.0

    def __init__(self, pos=(0.0, 0.0, 0.0), T=(1.0, 0.0, 0.0), U=(0.0, 0.0, 1.0)):
        self.pos, self.T, self.U = pos, T, U
        self.pts = []
        self.s = 0.0
        self.flag = ""
        self._emit()

    def _emit(self):
        self.pts.append((self.pos, self.T, self.U, self.s, self.flag))

    def _integrate(self, length, pitch_rate=0.0, yaw_rate=0.0, roll_rate=0.0):
        """length cm at constant curvature rates (rad/cm): pitch + curves toward U, yaw + turns
        toward the right of the heading, roll + banks toward it."""
        n = max(1, int(round(abs(length) / self.DS)))
        ds = length / n
        for _ in range(n):
            if pitch_rate:
                ax = vnorm(vcross(self.U, self.T))
                a = -pitch_rate * ds
                self.T = vrot(self.T, ax, a)
                self.U = vrot(self.U, ax, a)
            if yaw_rate:
                self.T = vrot(self.T, self.U, yaw_rate * ds)
            if roll_rate:
                self.U = vrot(self.U, self.T, roll_rate * ds)
            self.pos = vadd(self.pos, vmul(self.T, ds))
            self.s += ds
            self._emit()

    def straight(self, length):
        self._integrate(length)

    def pitch(self, deg, r):
        self._integrate(abs(math.radians(deg)) * r, pitch_rate=math.copysign(1.0, deg) / r)

    def yaw(self, deg, r):
        self._integrate(abs(math.radians(deg)) * r, yaw_rate=math.copysign(1.0, deg) / r)

    def roll(self, deg, length):
        self._integrate(length, roll_rate=math.radians(deg) / length)

    def yaw_roll(self, deg_yaw, r, deg_roll):
        length = abs(math.radians(deg_yaw)) * r
        self._integrate(length, yaw_rate=math.copysign(1.0, deg_yaw) / r,
                        roll_rate=math.radians(deg_roll) / length)


def loop_coil(p, rmid=1250.0, rvar=200.0, drift=480.0, steps=360):
    """The vertical loop: a near-circle in the vertical plane whose plane drifts sideways over
    the turn, so the entry and exit rails pass beside each other (never through each other) and
    the cars come out 480 cm to the side, upright, facing the same way."""
    T0, U0, R0 = p.T, p.U, vnorm(vcross(p.U, p.T))
    P0 = p.pos
    for i in range(1, steps + 1):
        phi = 2 * math.pi * i / steps
        r = rmid + rvar * math.cos(phi)
        dr = -rvar * math.sin(phi)
        pos = vadd(vadd(P0, vmul(T0, r * math.sin(phi))),
                   vadd(vmul(U0, r * (1.0 - math.cos(phi))), vmul(R0, drift * phi / (2 * math.pi))))
        dpos = vadd(vadd(vmul(T0, dr * math.sin(phi) + r * math.cos(phi)),
                         vmul(U0, dr * (1.0 - math.cos(phi)) + r * math.sin(phi))),
                    vmul(R0, drift / (2 * math.pi)))
        T = vnorm(dpos)
        centre = vadd(vadd(P0, vmul(U0, rmid)), vmul(R0, drift * phi / (2 * math.pi)))
        U = vnorm(vsub(centre, pos))
        U = vnorm(vsub(U, vmul(T, vdot(U, T))))
        p.pos, p.T, p.U = pos, T, U
        p.s += math.dist(p.pts[-1][0], pos)
        p._emit()


def corkscrew(p, r=350.0, advance=2800.0, step=15.0, hand=1.0):
    """A corkscrew: the rail spirals one full turn around a horizontal axis along the travel
    direction while advancing 28 m, so the rider rolls a full 360 (inverted at the top)."""
    A = vnorm((p.T[0], p.T[1], 0.0))
    n1 = p.U
    n2 = vcross(A, n1)
    P0 = p.pos
    theta0 = math.pi
    total = math.hypot(2 * math.pi * r, advance)
    n = max(1, int(total / step))
    dth = 2 * math.pi / n
    for i in range(1, n + 1):
        th = theta0 + hand * dth * i
        pos = vadd(vadd(P0, vmul(A, advance * (th - theta0) / (2 * math.pi * hand))),
                   vadd(vmul(n1, r * (math.cos(th) + 1.0)), vmul(n2, r * math.sin(th))))
        radial = vadd(vmul(n1, math.cos(th)), vmul(n2, math.sin(th)))
        T = vnorm(vadd(vmul(A, advance / (2 * math.pi)),
                       vmul(vadd(vmul(n1, -math.sin(th)), vmul(n2, math.cos(th))), r * hand)))
        U = vmul(radial, -1.0)
        p.pos, p.T, p.U = pos, T, U
        p.s += math.dist(p.pts[-1][0], pos)
        p._emit()


def helix(p, turns, r, slope_deg, bank_deg, step=15.0):
    """A banked, descending helical turn around the world vertical (the final spiral down)."""
    slope = math.radians(slope_deg)
    bank = math.radians(bank_deg)
    heading = math.atan2(p.T[1], p.T[0])
    right = (-math.sin(heading), math.cos(heading), 0.0)
    centre = (p.pos[0] + right[0] * r, p.pos[1] + right[1] * r, p.pos[2])
    phi0 = math.atan2(p.pos[1] - centre[1], p.pos[0] - centre[0])
    z0 = p.pos[2]
    total = 2 * math.pi * r * turns / math.cos(slope)
    n = max(1, int(total / step))
    ds = total / n
    dphi = -ds * math.cos(slope) / r
    for i in range(1, n + 1):
        phi = phi0 + dphi * i
        x = centre[0] + r * math.cos(phi)
        y = centre[1] + r * math.sin(phi)
        z = z0 - i * ds * math.sin(slope)
        outward = (math.cos(phi), math.sin(phi), 0.0)
        Tn = (math.sin(phi) * math.cos(slope), -math.cos(phi) * math.cos(slope), -math.sin(slope))
        Uperp = vnorm(vsub((0.0, 0.0, 1.0), vmul(Tn, Tn[2])))
        U = vnorm(vadd(vmul(Uperp, math.cos(bank)), vmul(outward, -math.sin(bank))))
        p.pos, p.T, p.U = (x, y, z), Tn, U
        p.s += ds
        p._emit()


def turn_to(p, heading_deg, r):
    cur = math.degrees(math.atan2(p.T[1], p.T[0]))
    delta = (heading_deg - cur + 180.0) % 360.0 - 180.0
    p.yaw(delta, r)


def blend_to(p, target_pos, target_T, target_U, length):
    """Hermite transition from the current frame to the target frame (closes the circuit)."""
    p0, T0, U0 = p.pos, p.T, p.U
    p1, T1, U1 = target_pos, target_T, target_U
    n = max(1, int(length / 10.0))
    for i in range(1, n + 1):
        t = i / n
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1
        h10 = t ** 3 - 2 * t ** 2 + t
        h01 = -2 * t ** 3 + 3 * t ** 2
        h11 = t ** 3 - t ** 2
        pos = vadd(vadd(vmul(p0, h00), vmul(T0, h10 * length)), vadd(vmul(p1, h01), vmul(T1, h11 * length)))
        d = vadd(vadd(vmul(vsub(p1, p0), 6 * t * t - 6 * t), vmul(T0, (3 * t * t - 4 * t + 1) * length)),
                 vmul(T1, (3 * t * t - 2 * t) * length))
        T = vnorm(d)
        U = vnorm(vadd(vmul(U0, 1 - t), vmul(U1, t)))
        U = vnorm(vsub(U, vmul(T, vdot(U, T))))
        p.pos, p.T, p.U = pos, T, U
        p.s += math.dist(p.pts[-1][0], pos)
        p._emit()


def build_circuit():
    """The whole coaster circuit in plot-local coordinates (z above the pad), closed back onto
    the station. Returns (path, marks) with marks = [(name, s)] for the ride segment tags."""
    p = Path(pos=(-1500.0, -12000.0, 600.0), T=(1, 0, 0), U=(0, 0, 1))
    E = []

    def mark(n):
        E.append((n, p.s))

    mark("station")
    p.straight(3000.0)                    # station straight
    p.yaw(90, 1500.0)                     # turn north, up the east side
    p.straight(5500.0)
    mark("lift")
    p.pitch(32, 2600.0)                   # lift hill up to the crest
    p.straight(6200.0)
    p.pitch(-32, 2600.0)
    mark("crest")
    p.yaw(90, 1700.0)                     # crest turn, heading west
    p.straight(500.0)
    mark("drop")
    p.pitch(-62, 1350.0)                  # first drop
    p.pitch(62, 1000.0)
    mark("loop")
    loop_coil(p)                         # the vertical loop
    mark("loop_end")
    p.pitch(-15, 1300.0)
    p.straight(600.0)
    p.pitch(15, 1300.0)
    p.straight(400.0)
    p.yaw(45, 1300.0)
    p.straight(400.0)
    mark("cobra")
    p.pitch(180, 800.0)                   # cobra roll: half loop up,
    p.roll(180, 500.0)                    #   half twist,
    p.yaw(180, 500.0)                     #   turn at the top,
    p.pitch(-180, 900.0)                  #   dive half loop,
    p.roll(180, 500.0)                    #   half twist back upright
    mark("cobra_end")
    p.straight(400.0)
    p.yaw(-35, 1100.0)
    mark("cork1")
    corkscrew(p)                         # corkscrew, one way
    p.straight(400.0)
    mark("cork2")
    corkscrew(p, hand=-1.0)               # corkscrew, the other way
    mark("cork_end")
    p.straight(400.0)
    p.yaw(-40, 1100.0)
    p.pitch(-5, 1400.0)
    mark("helix")
    helix(p, 2, 1400.0, 5.5, 22.0)        # descending helix
    p.roll(-22.0, 600.0)
    p.pitch(5.5, 1400.0)
    mark("helix_end")
    turn_to(p, 180.0, 1000.0)             # return run: west,
    p.straight(5000.0)
    turn_to(p, 270.0, 1000.0)             # south,
    p.straight(17000.0)
    turn_to(p, 0.0, 1000.0)               # east, onto the station line
    p.straight(1200.0)
    mark("approach")
    blend_to(p, p.pts[0][0], p.pts[0][1], p.pts[0][2], 2400.0)
    return p, E


def resample(pts, step):
    """The path at exact `step` intervals: [(pos, T, U, s)], frame orthonormalised."""
    out = []
    total = pts[-1][3]
    target = 0.0
    i = 0
    while target <= total + 1e-6:
        while i + 1 < len(pts) and pts[i + 1][3] < target:
            i += 1
        a = pts[i]
        b = pts[min(i + 1, len(pts) - 1)]
        t = 0.0 if b[3] <= a[3] else (target - a[3]) / (b[3] - a[3])
        pos = lerp3(a[0], b[0], t)
        T = vnorm(lerp3(a[1], b[1], t))
        U = vnorm(lerp3(a[2], b[2], t))
        U = vnorm(vsub(U, vmul(T, vdot(U, T))))
        out.append((pos, T, U, target))
        target += step
    if out and total - out[-1][3] > 1.0:      # the exact end, so the circuit closes on itself
        a = pts[-1]
        out.append((a[0], vnorm(a[1]), vnorm(a[2]), total))
    return out


def path_checks(samples):
    """Plain-maths self check on the final path: the closest two track sections more than 25 m
    apart along the track (near neighbours are the same section)."""
    total = samples[-1][3]
    worst = (1e9, None, None)
    for i in range(0, len(samples), 2):
        for j in range(i + 1, len(samples), 2):
            gap = samples[j][3] - samples[i][3]
            gap = min(gap, total - gap)
            if gap < 2500.0:
                continue
            d = math.dist(samples[i][0], samples[j][0])
            if d < worst[0]:
                worst = (d, samples[i], samples[j])
    return worst


def sample_at(samples, s):
    for q in samples:
        if q[3] >= s:
            return q
    return samples[-1]


# ------------------------------------------------------------------ Unreal side
def xform(x, y, z, rot, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flag_mats = set()


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    """One InstancedStaticMeshComponent (one mesh, one material) on actor a, filled."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: part skipped on {a.get_actor_label()}")
        return None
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m in comp.get_materials():
        if m is None:
            continue
        try:
            base = m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is None or base.get_path_name() in _flag_mats:
            continue
        _flag_mats.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True, tags=None):
    """One actor carrying every instance of one mesh and material."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    add_ism(a, mesh, mat, transforms, shadow)
    if tags:
        set_tags(a, tags)
    return a


def set_tags(a, tags):
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"  note: tags {tags} not set on {a.get_actor_label()}: {e}")


NO_SHADOW = ("glow", "bulb", "glass", "water", "foam")


def special_actor(label, parts, tags, x, y, z, rot=(0.0, 0.0, 0.0)):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, instances in its own
    space (a ride car, the ride station kiosk)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Ride")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (part, mesh, mk, ts) in parts:
        if not ts:
            continue
        shadow = not (mk and any(w in mk for w in NO_SHADOW))
        add_ism(a, mesh, M[mk] if mk else None, ts, shadow, world_space=False)
    set_tags(a, tags)
    return a


def point_actor(label, x, y, z, rot, tags):
    """A bare tagged actor: one ride path point (WurkRidePoint, i:<n>, ride:<id>)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Ride/Route")
    set_tags(a, tags)
    return a


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception:  # noqa: BLE001
        pass
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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


# ------------------------------------------------------------------ batching
class Batch:
    """Queues instances by (label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, centre, size, rot=(0.0, 0.0, 0.0), mesh=CUBE):
        if min(size) < 0.5:
            return
        self._put(label, mesh, mk, xform(centre[0], centre[1], centre[2], rot,
                                        size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))

    def cyl(self, label, mk, centre, length, r, rot=(0.0, 0.0, 0.0), ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(centre[0], centre[1], centre[2], rot,
                                       r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, centre, rx, ry, rz, rot=(0.0, 0.0, 0.0)):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(centre[0], centre[1], centre[2], rot,
                                          rx / 50.0, ry / 50.0, rz / 50.0))

    def rod(self, label, mk, a, b, r):
        """A thin cylinder from world point a to world point b."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), ln, r,
                 (0.0, pitch, yaw))

    def flush(self, tags=None):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk] if mk else None,
                      ts, shadow, tags=tags)
            n += len(ts)
            bump(label, len(ts))
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}


# ------------------------------------------------------------------ site
def load_plot():
    """The `inverted` plot rect from the site plan: ((x0, x1, y0, y1, z), source)."""
    try:
        with open(SITES_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        pl = data["sites"]["theme_park"]["plots"]["inverted"]
        rect = (float(pl["x0"]), float(pl["x1"]), float(pl["y0"]), float(pl["y1"]), float(pl["z"]))
        if rect[1] - rect[0] < 1000.0 or rect[3] - rect[2] < 1000.0:
            raise ValueError(f"plot too small: {rect}")
        return rect, "attractions_sites.json"
    except Exception as e:  # noqa: BLE001
        log(f"site plan not usable ({e}); falling back to the first theme-park candidate rect")
        x0, x1, y0, y1 = -230000.0, -170000.0, 20000.0, 80000.0
        w = (x1 - x0) / 4.0
        ym = (y0 + y1) / 2.0
        return (x0 + w, x0 + 2 * w, ym, y1, WATER_Z), "fallback"


# ------------------------------------------------------------------ the build
def build_pad(b, ox, oy, pad_top, foot):
    """The plot base: a continuous platform under the whole plot (new ground over water on the
    ocean site), a paved plaza along the station edge and a darker service apron under the ride."""
    x0, x1 = -DESIGN_W / 2 + 400.0, DESIGN_W / 2 - 400.0
    y0, y1 = -DESIGN_H / 2 + 400.0, DESIGN_H / 2 - 400.0
    b.box("pad_base", "concrete", (ox, oy, (foot + pad_top) / 2), (x1 - x0, y1 - y0, pad_top - foot))
    b.box("plaza", "paving", (ox, oy - 10000.0, pad_top + 2.0), (x1 - x0 - 600.0, 9600.0, 4.0))
    b.box("apron", "stonedark", (ox + 400.0, oy + 3200.0, pad_top + 2.0), (x1 - x0 - 5200.0, 16600.0, 4.0))
    b.box("grass_bed", "grass", (ox - 3800.0, oy + 1450.0, pad_top + 2.0), (4600.0, 4200.0, 4.0))
    bump("pad pieces", 4)


def build_track(b, samples, ox, oy, pad_top):
    """Spine, running rails, cross ties and the accent fin, one short piece per segment."""
    for i in range(len(samples) - 1):
        p0, T0, U0, s0 = samples[i]
        p1 = samples[i + 1][0]
        T = vnorm(vsub(p1, p0))
        U = vnorm(vsub(U0, vmul(T, vdot(U0, T))))
        R = vnorm(vcross(U, T))
        seglen = math.dist(p0, p1)
        mid = vmul(vadd(p0, p1), 0.5)
        rot = rot_from_frame(T, U)

        def w(q):
            return (ox + q[0], oy + q[1], pad_top + q[2])

        b.box("spine", "track", w(vadd(mid, vmul(U, 32.0))), (seglen + 34.0, 58.0, 44.0), rot)
        b.box("fin", "accent", w(vadd(mid, vmul(U, 58.0))), (seglen + 34.0, 16.0, 12.0), rot)
        b.box("rail_l", "rail", w(vadd(vadd(mid, vmul(U, -18.0)), vmul(R, 38.0))), (seglen + 34.0, 11.0, 11.0), rot)
        b.box("rail_r", "rail", w(vadd(vadd(mid, vmul(U, -18.0)), vmul(R, -38.0))), (seglen + 34.0, 11.0, 11.0), rot)
        if i % 4 == 0:
            b.box("tie", "steel", w(vadd(mid, vmul(U, -18.0))), (14.0, 92.0, 9.0), rot)


def build_supports(b, samples, ox, oy, pad_top, pool):
    """A support bent every ~9 m where the track is upright and nothing of the coaster passes
    under it (never through the loop, the cobra roll or the corkscrews)."""
    total = samples[-1][3]
    s = 900.0
    made = 0
    while s < total - 600.0:
        q = sample_at(samples, s)
        pos, T, U = q[0], q[1], q[2]
        s += 900.0
        if U[2] < 0.35:
            continue                                   # inverted track has no column
        h = pos[2]
        if h < 250.0:
            continue
        hit = False
        for q2 in samples:
            if abs(q2[3] - s) < 1800.0:
                continue
            if math.hypot(q2[0][0] - pos[0], q2[0][1] - pos[1]) < 190.0 and q2[0][2] < pos[2] + 200.0:
                hit = True
                break
        if hit:
            continue
        if pool[0] - 150.0 < pos[0] < pool[1] + 150.0 and pool[2] - 150.0 < pos[1] < pool[3] + 150.0:
            continue
        in_rock = False
        for (rcx, rcy, rz0, rz1, rrx, rry) in ROCKS:
            if rz0 < pos[2] < rz1 and ((pos[0] - rcx) / (rrx + 120.0)) ** 2 + ((pos[1] - rcy) / (rry + 120.0)) ** 2 < 1.0:
                in_rock = True
                break
        if in_rock:
            continue
        top = pad_top + pos[2] + 4.0
        base = pad_top + 2.0
        b.box("support_foot", "concrete", (ox + pos[0], oy + pos[1], base + 12.0), (170.0, 170.0, 24.0))
        b.cyl("support_col", "support", (ox + pos[0], oy + pos[1], (base + top) / 2), top - base, 34.0)
        if top - base > 1500.0:
            R = vnorm(vcross(U, T))
            for sgn in (-1.0, 1.0):
                fx = ox + pos[0] + R[0] * sgn * 330.0
                fy = oy + pos[1] + R[1] * sgn * 330.0
                b.cyl("support_leg", "support", (fx, fy, (base + top - 400.0) / 2), top - 400.0 - base, 20.0)
                b.rod("support_brace", "steel", (fx, fy, base + (top - base) * 0.45),
                      (ox + pos[0], oy + pos[1], base + (top - base) * 0.75), 9.0)
                b.box("support_foot2", "concrete", (fx, fy, base + 10.0), (110.0, 110.0, 20.0))
        made += 1
    log(f"supports: {made} bents")


def dist_to_track(samples, centre):
    best = 1e9
    for q in samples:
        d = math.dist(q[0], centre)
        if d < best:
            best = d
    return best


def build_rocks(b, samples, ox, oy, pad_top):
    """Rock spires threaded along the coaster plus the waterfall cliff and its pool. Each rock
    piece is kept a real 3 m clear of the track centreline. Returns the pool rect."""
    def w(q):
        return (ox + q[0], oy + q[1], pad_top + q[2])

    def tower(base_x, base_y, height, radius, seed_i, mat="rock"):
        placed = 0
        levels = max(3, int(height / 260.0))
        for k in range(levels):
            t = k / float(levels)
            cz = max(-40.0, height * t - 40.0)
            rx = radius * (1.0 - 0.72 * t) * (0.85 + 0.3 * ((seed_i * 7 + k * 13) % 7) / 7.0)
            ry = rx * (0.8 + 0.4 * ((seed_i * 5 + k * 11) % 5) / 5.0)
            rz = max(140.0, height / levels * 0.85)
            cx = base_x
            cy = base_y
            if dist_to_track(samples, (cx, cy, cz)) < max(rx, ry) + 300.0:
                continue
            if abs(cx) + rx > DESIGN_W / 2 - 500.0 or abs(cy) + ry > DESIGN_H / 2 - 500.0:
                continue
            b.ell(f"rock_{mat}", mat, w((cx, cy, cz)), rx, ry, rz,
                  (0.0, 0.0, (seed_i * 37 + k * 53) % 360))
            ROCKS.append((cx, cy, cz - rz, cz + rz, rx, ry))
            placed += 1
            if k % 3 == 0:
                b.ell("rock_ledge", "rock2", w((cx + rx * 0.6, cy - ry * 0.5, cz + rz * 0.3)),
                      rx * 0.5, ry * 0.4, rz * 0.3, (0.0, 0.0, (seed_i * 61 + k) % 360))
        return placed

    towers = [
        (-2600.0, 3400.0, 1500.0, 650.0),
        (-5200.0, 2200.0, 1150.0, 560.0),
        (500.0, 7200.0, 1650.0, 700.0),
        (2600.0, 6600.0, 1350.0, 620.0),
        (4300.0, 9800.0, 1050.0, 520.0),
        (-4300.0, -2600.0, 900.0, 480.0),
        (-2600.0, -8400.0, 700.0, 420.0),
        (3400.0, -5200.0, 850.0, 460.0),
    ]
    made = 0
    for i, (tx, ty, h, r) in enumerate(towers):
        made += tower(tx, ty, h, r, i)
    fx, fy = 500.0, 7200.0
    made += tower(fx, fy, 2100.0, 760.0, 21, mat="rock2")
    fall_top = 1900.0
    for k in range(5):
        b.box("water_fall", "water", w((fx - 200.0, fy - 620.0, fall_top - k * 380.0)), (900.0, 220.0, 420.0))
    b.box("water_fall_lip", "foam", w((fx - 200.0, fy - 640.0, fall_top + 60.0)), (960.0, 260.0, 90.0))
    pool = (-1300.0, 2300.0, 5900.0, 8500.0)
    b.cyl("pool_rim", "stonedark", w((600.0, 7250.0, 40.0)), 80.0, 1450.0)
    b.cyl("pool_water", "water", w((600.0, 7250.0, 60.0)), 20.0, 1250.0)
    for k in range(8):
        ang = 2 * math.pi * k / 8.0
        b.ell("pool_foam", "foam", w((600.0 + 1150.0 * math.cos(ang), 7250.0 + 1150.0 * math.sin(ang), 110.0)),
              160.0, 160.0, 34.0)
    made += 11
    log(f"rockwork: {made} rock pieces, waterfall 19 m, pool r 12.5 m")
    return pool


def build_station(b, ox, oy, pad_top):
    """Covered boarding platform under the station straight, with steps, canopy and sign."""
    def w(q):
        return (ox + q[0], oy + q[1], pad_top + q[2])

    plat_top = 320.0
    b.box("station_plat", "stone", w((-50.0, -11525.0, (plat_top + 2.0) / 2)), (2700.0, 650.0, plat_top - 2.0))
    b.box("station_edge", "black", w((-50.0, -11862.0, plat_top - 4.0)), (2700.0, 24.0, 12.0))
    for k in range(3):
        b.box("station_step", "stone", w((1430.0 + k * 70.0, -11525.0, (plat_top - 2.0 - k * 100.0) / 2)),
              (140.0, 650.0, plat_top - 2.0 - k * 100.0))
    for px in (-1300.0, 1100.0):
        for py in (-11700.0, -11350.0):
            b.cyl("station_post", "steel", w((px, py, (plat_top + 840.0) / 2)), 840.0 - plat_top, 9.0)
    b.box("station_roof", "white", w((-100.0, -11525.0, 875.0)), (2900.0, 800.0, 22.0))
    b.box("station_fascia", "black", w((-100.0, -11140.0, 790.0)), (1600.0, 16.0, 130.0))
    b.box("station_rail", "steel", w((-1350.0, -11525.0, 700.0)), (16.0, 650.0, 220.0))
    text_now("train_sign", COASTER_NAME, ox - 100.0, oy - 11122.0, pad_top + 790.0, 270.0, 40.0,
             (255, 236, 205))
    # the WurkRideStation box (one per ride, tagged)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(ox, oy - 11525.0, pad_top + plat_top))
    a.set_actor_label(P + "ride_station")
    a.set_folder_path(FOLDER + "/Ride")
    set_tags(a, ("WurkRideStation", "type:track", RIDE_TAG))
    bump("ride station")


def build_queue(b, ox, oy, pad_top):
    """Queue switchback between the entrance arch and the platform, plus the entrance pylon."""
    def w(q):
        return (ox + q[0], oy + q[1], pad_top + q[2])

    lanes = [(-1250.0, -10000.0, 1250.0, -10000.0),
             (1250.0, -10000.0, 1250.0, -8800.0),
             (1250.0, -8800.0, -1250.0, -8800.0),
             (-1250.0, -8800.0, -1250.0, -7600.0)]
    for (ax, ay, bx, by) in lanes:
        n = max(1, int(math.hypot(bx - ax, by - ay) / 220.0))
        for i in range(n + 1):
            t = i / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            b.cyl("queue_post", "darkmetal", w((x, y, 50.0)), 100.0, 5.0)
        b.rod("queue_rail", "steel", w((ax, ay, 96.0)), w((bx, by, 96.0)), 3.5)
    b.box("queue_end", "steel", w((-1300.0, -10700.0, 60.0)), (16.0, 900.0, 10.0))
    for px in (-500.0, 500.0):
        b.box("entry_pylon", "stone", w((px, -7300.0, 250.0)), (70.0, 70.0, 500.0))
        b.box("entry_cap", "black", w((px, -7300.0, 520.0)), (90.0, 90.0, 40.0))
        b.ell("entry_lamp", "bulb", w((px, -7260.0, 440.0)), 22.0, 14.0, 22.0)
    b.box("entry_beam", "black", w((0.0, -7300.0, 510.0)), (1100.0, 26.0, 22.0))
    text_now("entry_sign", COASTER_NAME, ox, oy - 7325.0, pad_top + 450.0, 270.0, 38.0, (255, 226, 170))
    text_now("entry_sub", COASTER_SUB, ox, oy - 7325.0, pad_top + 410.0, 270.0, 20.0, (230, 225, 210))


def build_train(samples, ox, oy, pad_top):
    """The train at the station: 4 hanging cars, each ONE tagged WurkRideCar actor (cars under
    the rail, as an inverted coaster has them)."""
    n_cars = 4
    for c in range(n_cars):
        s = 700.0 + c * 560.0
        q = sample_at(samples, s)
        pos, T, U = q[0], q[1], q[2]
        rot = rot_from_frame(T, U)
        origin = vsub(pos, vmul(U, 250.0))
        parts = [
            ("chassis", CUBE, "darkmetal", [xform(0.0, 0.0, 175.0, (0.0, 0.0, 0.0), 0.42, 1.30, 0.34)]),
            ("bogie", CUBE, "rail", [xform(0.0, 0.0, 243.0, (0.0, 0.0, 0.0), 0.80, 0.42, 0.22)]),
        ]
        for wx in (-55.0, 55.0):
            for wy in (-44.0, 44.0):
                parts.append(("wheel", CYL, "steel", [xform(wx, wy, 258.0, (90.0, 0.0, 0.0), 0.30, 0.30, 0.10)]))
        for row in (-105.0, 105.0):
            parts.append(("seat_pan", CUBE, "seat",
                          [xform(row, -32.0, 45.0, (0.0, 0.0, 0.0), 0.50, 0.52, 0.10),
                           xform(row, 32.0, 45.0, (0.0, 0.0, 0.0), 0.50, 0.52, 0.10)]))
            parts.append(("seat_back", CUBE, "seat",
                          [xform(row - 28.0, -32.0, 100.0, (0.0, -12.0, 0.0), 0.10, 0.52, 0.62),
                           xform(row - 28.0, 32.0, 100.0, (0.0, -12.0, 0.0), 0.10, 0.52, 0.62)]))
            parts.append(("restraint", CUBE, "accent",
                          [xform(row + 6.0, -32.0, 128.0, (0.0, 30.0, 0.0), 0.08, 0.50, 0.08),
                           xform(row + 6.0, 32.0, 128.0, (0.0, 30.0, 0.0), 0.08, 0.50, 0.08)]))
        for ly in (-58.0, 58.0):
            parts.append(("hanger", CUBE, "rail", [xform(0.0, ly, 205.0, (0.0, 0.0, 0.0), 0.16, 0.10, 0.85)]))
        special_actor(f"train_car{c}", parts,
                      ("WurkRideCar", RIDE_TAG, f"car:{c}", "seat:120"),
                      ox + origin[0], oy + origin[1], pad_top + origin[2], rot)
        bump("train cars")
    log(f"train: {n_cars} hanging cars tagged WurkRideCar ({RIDE_TAG}) at the station")


def build_ride_points(samples, marks, ox, oy, pad_top):
    """The WurkRidePoint chain: one tagged actor every 3 m, roll = the track bank, lift/brake
    on the point where those segments start."""
    total = samples[-1][3]
    md = dict(marks)
    lift_s = md.get("lift", total)
    crest_s = md.get("crest", total)
    brake_s = total - 2400.0
    n = 0
    lift_tagged = brake_station = brake_final = False
    for q in samples:
        if q[3] >= total - 1.0:
            break
        pos, T, U = q[0], q[1], q[2]
        tags = ["WurkRidePoint", f"i:{n}", RIDE_TAG]
        if not lift_tagged and lift_s <= q[3] < crest_s:
            tags.append("lift")          # on the point where the lift segment starts
            lift_tagged = True
        if not brake_station and q[3] < 3000.0:
            tags.append("brake")         # the station is a brake segment
            brake_station = True
        if not brake_final and q[3] >= brake_s:
            tags.append("brake")         # the brake run before the station
            brake_final = True
        point_actor(f"trk_{RIDE}_{n:04d}", ox + pos[0], oy + pos[1], pad_top + pos[2],
                    rot_from_frame(T, U), tags)
        n += 1
    bump("ride points", n)
    log(f"ride points: {n} WurkRidePoint actors every {STEP_PT:.0f} cm ({RIDE_TAG}), lift on s "
        f"{lift_s:.0f}-{crest_s:.0f}, brake on the station and s {brake_s:.0f}-{total:.0f}")


def build_lamps(b, ox, oy, pad_top):
    """Park lamps along the plaza and queue, lit warm."""
    spots = [(-2200.0, -10400.0), (2200.0, -10400.0), (-2200.0, -7800.0), (2200.0, -7800.0),
             (-600.0, -10600.0), (600.0, -10600.0)]
    for (lx, ly) in spots:
        x, y, z = ox + lx, oy + ly, pad_top + 2.0
        b.cyl("lamp_post", "black", (x, y, z + 200.0), 400.0, 6.0)
        b.cyl("lamp_arm", "black", (x, y, z + 410.0), 30.0, 4.0)
        b.ell("lamp_globe", "bulb", (x, y, z + 440.0), 16.0, 16.0, 20.0)
        light_now("lamp", x, y, z + 430.0, 30.0, 800.0)
    bump("lamps", len(spots))


# ------------------------------------------------------------------ run
def run():
    log(f"tp_inverted_coaster run: {COASTER_NAME} on theme-park plot `inverted` ({RIDE_TAG})")
    load_materials()          # before anything is destroyed: a missing asset stops the run

    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)

    (px0, px1, py0, py1, plot_z), source = load_plot()
    ox, oy = (px0 + px1) / 2.0, (py0 + py1) / 2.0
    log(f"plot `inverted` from {source}: ({px0:.0f}..{px1:.0f}, {py0:.0f}..{py1:.0f}) z {plot_z:.0f}, "
        f"centre ({ox:.0f}, {oy:.0f})")

    g = clear.ground(ox, oy)
    on_land = g is not None and abs(g - plot_z) <= 4000.0
    datum = max(g, plot_z) if on_land else plot_z
    pad_top = datum + 20.0
    foot = (g - 200.0) if on_land else datum - 800.0
    log(f"ground at plot centre: {g}; pad top {pad_top:.0f}, pad foot {foot:.0f}")

    # the circuit, in plain maths, checked before anything is spawned
    path, marks = build_circuit()
    samples = resample(path.pts, STEP_VIS)
    ride_pts = resample(path.pts, STEP_PT)
    total = samples[-1][3]
    gap, qa, qb = path_checks(samples)
    log(f"circuit: {total / 100.0:.0f} m closed, {len(samples)} track samples, closest sections "
        f"{gap:.0f} cm apart at s {qa[3]:.0f} / {qb[3]:.0f}")
    if gap < MIN_GAP:
        raise RuntimeError(f"the circuit crosses itself: {gap:.0f} cm < {MIN_GAP:.0f} cm")
    xs = [q[0][0] for q in samples]
    ys = [q[0][1] for q in samples]
    zs = [q[0][2] for q in samples]
    log(f"circuit bounds x {min(xs):.0f}..{max(xs):.0f} y {min(ys):.0f}..{max(ys):.0f} "
        f"z {min(zs):.0f}..{max(zs):.0f} (plot allows +-{DESIGN_W / 2:.0f} x +-{DESIGN_H / 2:.0f})")
    if max(abs(min(xs)), abs(max(xs))) > DESIGN_W / 2 or max(abs(min(ys)), abs(max(ys))) > DESIGN_H / 2:
        raise RuntimeError("the circuit leaves the plot")

    # spot checks against everything already in the level (additions only)
    half_w, half_h = DESIGN_W / 2 - 300.0, DESIGN_H / 2 - 300.0
    clear.is_clear(ox - half_w, ox + half_w, oy - half_h, oy + half_h, foot, pad_top + 100.0,
                   what="the plot base")
    clear.is_clear(ox + min(xs) - 200.0, ox + max(xs) + 200.0, oy + min(ys) - 200.0,
                   oy + max(ys) + 200.0, pad_top + min(zs) - 200.0, pad_top + max(zs) + 800.0,
                   what="the track envelope")
    clear.is_clear(ox - 2000.0, ox + 2500.0, oy - 12200.0, oy - 7100.0, pad_top - 100.0,
                   pad_top + 1200.0, what="the station and queue")

    b = Batch()
    build_pad(b, ox, oy, pad_top, foot)
    pool = build_rocks(b, samples, ox, oy, pad_top)
    build_station(b, ox, oy, pad_top)
    build_queue(b, ox, oy, pad_top)
    build_lamps(b, ox, oy, pad_top)
    b.flush()
    rb = Batch()                          # the ride's own structure carries the ride tag
    build_track(rb, samples, ox, oy, pad_top)
    build_supports(rb, samples, ox, oy, pad_top, pool)
    rb.flush(tags=(RIDE_TAG,))
    build_train(samples, ox, oy, pad_top)
    build_ride_points(ride_pts, marks, ox, oy, pad_top)

    log(f"done: {COASTER_NAME} built on plot `inverted`: {total / 100.0:.0f} m of track, loop + "
        f"cobra roll + 2 corkscrews, {COUNT.get('ride points', 0)} ride points, "
        f"{COUNT.get('train cars', 0)} cars, rockwork and waterfall. Counts: {COUNT}")
    log(f"spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
    try:
        write_log()
    except Exception:  # noqa: BLE001
        pass
