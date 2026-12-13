"""795. par_garden_bridges (prefix pgfbx_, folder City/Paradise/GardenBridges).

Job (unreal/Jobs/SWARM.md table row 795, word for word): "Garden footbridges over the river walk:
planted bridges with benches and lights, walkable end to end | pgfbx_ | City/Paradise/GardenBridges |
| open".

Governing text read in full: RULES.md (incl. the City build-out rules), the "City build-out" and
"Outside cleanup" sections of SWARM.md (additions only, every spot checked with city_clear.Clearance,
real proportions, whites/greys/glass/dark metal, no browns, invented names, no people), the Wave 2
intro (additions only, destroy only your own prefix) and the paradise layer 7 rules for jobs 777-796
(own prefix and folder, Clearance before every piece, stand on clear.ground(x, y), skip and log where
that finds nothing, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces). The Dec 13 utopia rule applies: this job only ADDS places to hang out
(planted bridges with benches facing the water, lantern light) on top of what is built.

Why raised moon bridges, not flat river-level decks: the River Walk loop carries rw_life's tour
barges (canopy 2.6 m over the water, rw_life.py). A flat deck at walkway level would dam the loop.
Each garden bridge therefore steps up from both walkways to a flat crown 420 cm over the walkway:
the crown underside (stringers/cross beams) stays about 461 cm over the lower-river water
(RW_WATER_Z), so a barge passes under the crown with its canopy clear, and the bridge reads as a
classic arched garden (moon) bridge, walkable end to end on real treads (about 36 cm deep,
15-20 cm rises).

Where (nothing here invents its own water; every coordinate comes from district_plan.py):
- The River Walk loop (LOOP_C, LOOP_A/B, CHANNEL_W, WALK_W, RW_WALK_Z, RW_WATER_Z). A bridge runs
  radially at one ring angle theta: its feet land on the two river-level walkways at ring offset
  +-1100 cm (the walkway strip is offsets 900..1500, so a 400 cm walking lane stays clear behind
  each foot, on top of the 2.5 m lane rule in rw_life), and it crosses the 18 m channel between
  them. Walkway paving top is RW_WALK_Z + 2 (rw_banks.py, WALK_TOP here).
- Candidate angles, tried in this order until 4 bridges are built: 35, 145, 215, 285 (one per
  quadrant-ish), then 325, 255, 55, 125. Every candidate is at least about 10 degrees (over 1000 cm
  along the ring) from the existing street-level footbridges (BRIDGES 0/180/270), the island stairs
  (STAIRS_ISLAND 45/135/225/315), the outer stairs (STAIRS_OUTER) and the falls at 90 degrees, so no
  landing sits on a stair, a bridge foot or the plunge pool. A candidate that fails any ground trace
  or clearance check is skipped and logged, and the next one is tried; at most 4 bridges are built.

What each bridge builds (all pieces instanced, one actor per part/material/mesh):
- Stone abutments at both water edges, from below the river bed up to the underside of the first
  treads, with a honed stone cap; steel stringer tubes under both deck edges; cross beams under the
  flat crown.
- Stepped treads end to end: honed paving slabs butted edge to edge (no shared top heights), a dark
  granite nosing strip on every tread's rising edge with a warm LED line under it, and a stepped
  white-concrete edge beam on both sides of every tread.
- Steel railings both sides following the steps and flat over the crown: shoe-base posts every
  third tread, a top rail and a mid rail as segments between post tops.
- Planting: a stone planter trough along both rails of the crown (soil, layered leaf-cluster
  shrubs in two greens with occasional white bloom clusters, trailing clusters spilling over the
  trough front), hanging baskets outside both rails up the slopes, and leaf clusters along the
  trellis arches.
- Two benches on the crown, backs against the troughs (stone seats on steel blade legs, steel
  armrests), staggered so the walking lane between their fronts stays over 250 cm.
- A garden trellis over the crown: two steel arches across the deck joined by longitudinal purlins,
  leaf clusters on the arches, and two paper lanterns hanging from the apex purlin (over 200 cm
  clear over the deck). Lamp posts with warm globes flank both feet. One shadowless warm point
  light per bridge at the crown; everything else that glows is emissive material only.
- Abutments, stringers and the crown underside are logged against the boat canopy (461 cm over the
  water at the crown, vs the barges' 260 cm canopy in rw_life.py).

Clearance, and how the two checks divide the work: every bridge passes ground traces first
(clear.ground at both feet and at both walkway lanes must trace at walkway level, and traces over
the channel at +-450 cm from the centre must find water/bed well below the walkway, i.e. the
channel is really carved). Then, before anything is queued for that bridge:
- each landing (feet + lamp posts, from just above the walkway up) is checked with the main
  Clearance(own_prefix="pgfbx_") against everything else in the level, margin 15 cm;
- the whole over-water span (deck, rails, baskets, trellis, from just under the water surface to
  the arch apex) is checked with a second Clearance(own_prefix="rw", allow_water=True), margin
  10 cm. That second scan leaves the River Walk jobs (55-59, 201) out, exactly as rw_banks.py does
  for its own bridges, because the abutments and deck ends abut the channel walls and walkways by
  plan (those pieces are thin surfaces or the channel wall the bridge bears on, and a whole-span
  box against them would fail every bridge). Everything that is not a River Walk job (other
  paradise/hangout pieces, trees, lamps) still blocks the span check, and the landing checks use
  the full scan, so a rw_ bench, planter or post standing at a foot still blocks that bridge.
All checks for a bridge run before any of its boxes are claimed or any piece is queued; a bridge
is built into a throwaway batch and only merged into the main batch once complete, so a failure
mid-bridge leaves nothing behind. Nothing is hidden, moved or edited that is not pgfbx_*; the only
actors destroyed are pgfbx_* at the start (existing materials and leaf meshes are loaded and
verified first, so a missing asset stops the run before anything is destroyed); vegetation
clearing is never used. Existing materials only, no new assets, no signs/text (nothing to face the
wrong way), no people, no real brands, no browns (pale stone, white concrete, granite, black and
brushed steel, brass only as small collars, green planting, warm light).

Run in the live editor (PC session only, after jobs 54-59 and 201 are in the level):
    py "Scripts/par_garden_bridges.py"
Log: par_garden_bridges.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "pgfbx_"
FOLDER = "City/Paradise/GardenBridges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LEAF_MESHES = ("/Game/Bay/ParkDetail/SM_ParkX_LeafA", "/Game/Bay/ParkDetail/SM_ParkX_LeafB")

# Existing materials only (RULES.md item 8). Every path was checked under unreal/Content/ on this branch.
MATS = {
    "paving": "/Game/City/RiverWalk/Banks/M_RWB_Paving",
    "honed": "/Game/City/RiverWalk/Banks/M_RWB_LimestoneHoned",
    "white": "/Game/City/RiverWalk/Banks/M_RWB_WhiteConcrete",
    "granite": "/Game/City/RiverWalk/Banks/M_RWB_Granite",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "dark_metal": "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "bulb_warm": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "leaf_a": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
    "leaf_c": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_c",
    "leaf_w": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_bloomw",
}
NO_SHADOW = ("bulb", "glass", "led")

# River Walk plan levels (district_plan / rw_banks).
WALK_TOP = DP.RW_WALK_Z + 2.0            # -4258: river-level walkway paving top
RIVER_Z = DP.RW_WATER_Z                  # -4360: lower river surface
FLOOR_Z = DP.RW_FLOOR_Z                  # -4560: channel bed

# Bridge geometry (frame origin = bridge centre at walkway level; lx runs radially outward, the
# frame yaw is the outward normal at theta, so +lx is the outer bank, -lx the island).
CANDIDATES = [35.0, 145.0, 215.0, 285.0, 325.0, 255.0, 55.0, 125.0]
MAX_BRIDGES = 4
FOOT_OFF = 1100.0        # landing centreline ring offset: walkway strip is 900..1500, lane behind = 400
HALF_W = 250.0           # deck half width (500 cm deck)
RAIL_LY = 238.0          # railing line, on the edge beam
EDGE_LY = 235.0          # edge beam centre line (30 cm wide: 220..250)
CROWN_HALF = 300.0       # flat crown spans lx -300..300
CROWN_RISE = 420.0       # crown deck top over the walkway
TREAD_TARGET = 36.0      # nominal tread depth along lx
SLAB_T = 26.0            # tread slab thickness
ARCH_LX = 210.0          # trellis arch stations on the crown
ARCH_RISE = 255.0        # arch apex over the crown deck (feet on the edge beams, crown + 8)
MAX_LIGHTS = 8

L = []
CNT = {}
SEQ = {"light": 0}
M = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one (or leaf mesh) stops the run BEFORE anything is destroyed."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material path missing on main: {path} (key {key})")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material did not load: {path} (key {key})")
        M[key] = mat
    for path in LEAF_MESHES:
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"leaf mesh missing on main: {path}")
    log(f"materials: {len(M)} existing assets loaded, leaf meshes {len(LEAF_MESHES)} verified, none created")


# ------------------------------------------------------------------ instancing
def _xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus point lights. flush() makes one
    ISM actor per queue, then the lights. Pieces are queued only after their bridge's clearance
    checks passed, and each bridge is queued into a throwaway Batch merged only when complete."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def add(self, label, mesh, mk, t):
        self._put(label, mesh, mk, t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._put(label, CUBE, mk, _xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder by centre height z and length."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f},{z:.0f}) len {length:.1f} r {r:.1f}")
            return
        self._put(label, CYL, mk, _xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cylb(self, label, mk, x, y, z0, z1, r, ry=None):
        """A vertical cylinder from height z0 to z1 (world), for posts, rods and caps."""
        self.cyl(label, mk, x, y, (z0 + z1) / 2.0, abs(z1 - z0), r, 0.0, 0.0, 0.0, ry)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            log(f"WARNING: degenerate ellipsoid {label} at ({x:.0f},{y:.0f},{z:.0f})")
            return
        self._put(label, SPHERE, mk, _xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, name, mk, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (rails, stringers, arch tubes).
        Symmetric, so the axis direction from acos is fine either way round."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(name, CYL, mk, _xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} lights queued")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.lights = {}, []
        return n


B = Batch()


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along, ly across, z up from oz (the walkway top at the frame origin).
    Parts take z0..z1 heights above the frame unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, a, b, r, shadow=False):
        """A cylinder between two frame-local points ((lx, ly, z) each, z above the frame)."""
        pa = self.world(a[0], a[1]) + (self.oz + a[2],)
        pb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(label, mk, pa, pb, r, shadow)

    def leaf(self, label, mk, lx, ly, zc, s, yaw, mesh_i):
        """One real leaf-cluster mesh (SM_ParkX_LeafA/B, about 100 cm across, centred) at centre
        height zc above the frame, scaled by s. Caller sinks it so its base sits in the soil
        (centre = soil top + 25*s, as rw_banks.plant_bed does)."""
        x, y = self.world(lx, ly)
        self.b.add(label, LEAF_MESHES[mesh_i % 2], mk,
                   _xform(x, y, self.oz + zc, yaw, 0.0, 0.0, s, s * 0.95, s))
        bump("leaf_clusters")

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


def rot_aabb(cx, cy, yaw, hx, hy):
    """Axis-aligned box (x0, x1, y0, y1) covering a hx-by-hy half-size rect at (cx, cy) turned yaw."""
    xs, ys = [], []
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ bridge plan
class BridgePlan:
    """Geometry of one candidate bridge at ring angle th, from district_plan alone."""

    def __init__(self, th):
        self.th = th
        a_out = DP.at(th, FOOT_OFF)          # outer foot centreline point (x, y, outward normal yaw)
        a_in = DP.at(th, -FOOT_OFF)
        self.centre = ((a_out[0] + a_in[0]) / 2.0, (a_out[1] + a_in[1]) / 2.0)
        axis = (a_out[0] - a_in[0], a_out[1] - a_in[1])
        self.axis_len = math.hypot(axis[0], axis[1])
        self.foot = self.axis_len / 2.0      # |lx| of each foot centreline point
        self.yaw = math.degrees(math.atan2(axis[1], axis[0]))
        self.frame = Frame(B, self.centre[0], self.centre[1], WALK_TOP, yaw=self.yaw)

        def along(off):
            """lx of the ring point at this offset (signed, + toward the outer bank)."""
            x, y, _ = DP.at(th, off)
            d = (x - self.centre[0], y - self.centre[1])
            return (d[0] * axis[0] + d[1] * axis[1]) / self.axis_len

        self.water_lx = abs(along(DP.CHANNEL_W / 2.0))     # water edge |lx| each side (900 by plan)
        run = self.foot - CROWN_HALF                       # stepped run, crown edge to foot
        self.n_steps = max(8, int(round(run / TREAD_TARGET)))
        self.tread = run / self.n_steps
        self.rise = CROWN_RISE / (self.n_steps + 1)        # per-step rise; lowest tread top = +rise
        self.crown_under_water = (WALK_TOP + CROWN_RISE - SLAB_T - 35.0) - RIVER_Z

    def step_top(self, k):
        """Top height (over the walkway) of step k, k=0 next to the crown."""
        return CROWN_RISE - (k + 1) * self.rise

    def top_at_abs(self, a):
        """Deck top height (over the walkway) at |lx| = a, on the discrete treads."""
        if a <= CROWN_HALF:
            return CROWN_RISE
        k = int((a - CROWN_HALF) // self.tread)
        return self.step_top(min(k, self.n_steps - 1))

    def tread_centres(self):
        """[(lx, top_rel, width, is_crown)] for every tread, in ascending lx order (island foot
        to outer foot): island steps, the three crown slabs, outer steps."""
        out = []
        for k in range(self.n_steps - 1, -1, -1):
            a = CROWN_HALF + self.tread * (k + 0.5)
            out.append((-a, self.step_top(k), self.tread, False))
        for clx in (-200.0, 0.0, 200.0):
            out.append((clx, CROWN_RISE, 200.0, True))
        for k in range(self.n_steps):
            a = CROWN_HALF + self.tread * (k + 0.5)
            out.append((a, self.step_top(k), self.tread, False))
        return out


# ------------------------------------------------------------------ one bridge's pieces
def _shrub_row(f, rng, lx0, lx1, ly, soil_top, step=46.0):
    """Leaf clusters along a planter trough at soil_top (frame heights): two greens, every sixth
    cluster white bloom, sizes and yaws jittered deterministically."""
    n = max(1, int((lx1 - lx0) / step))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n + rng.uniform(-7.0, 7.0)
        lyj = ly + rng.uniform(-8.0, 8.0)
        s = rng.uniform(0.42, 0.62)
        r = rng.random()
        mk = "leaf_w" if i % 6 == 5 else ("leaf_a" if r < 0.62 else "leaf_c")
        if mk == "leaf_w":
            s *= 0.8
        f.leaf("shrub", mk, lx, lyj, soil_top + 25.0 * s - 3.0, s, rng.uniform(0.0, 360.0), i + rng.randint(0, 1))


def build_bridge_pieces(bp, tb, rng):
    """Queue every piece of one bridge into tb (a throwaway Batch). Heights are over WALK_TOP."""
    f = Frame(tb, bp.centre[0], bp.centre[1], WALK_TOP, yaw=bp.yaw)
    treads = bp.tread_centres()

    # ---- abutments at the water edges: three stepped granite blocks following the tread slope
    # (each cap top set from the lowest tread over its block, so caps never poke through a tread),
    # bodies from under the bed, honed caps.
    zbed = FLOOR_Z - 40.0 - WALK_TOP
    for sgn in (1, -1):
        for dc in (-64.0, 0.0, 64.0):
            c_abs = bp.water_lx + dc
            cap_top = bp.top_at_abs(c_abs + 32.0) - SLAB_T - 4.0
            f.box("abutment", "granite", sgn * c_abs, 0.0, zbed, cap_top - 14.0, 62.0, 560.0)
            f.box("abutment_cap", "honed", sgn * c_abs, 0.0, cap_top - 14.0, cap_top, 70.0, 600.0)

    # ---- treads, edge beams, nosings and their LED lines
    for (lx, top, w, is_crown) in treads:
        f.box("tread", "paving", lx, 0.0, top - SLAB_T, top, w, 2.0 * HALF_W)
        bump("treads")
        for sgn in (1, -1):
            f.box("edge_beam", "white", lx, sgn * EDGE_LY, top - 58.0, top + 8.0, w, 30.0)
        if not is_crown:
            sgn = 1 if lx > 0 else -1
            inner_abs = abs(lx) - w / 2.0                      # rising edge, toward the crown
            f.box("nosing", "granite", sgn * (inner_abs + 4.0), 0.0, top - 10.0, top + 0.6, 8.0, 2.0 * HALF_W)
            f.box("nosing_led", "bulb_warm", sgn * (inner_abs + 1.0), 0.0, top - 7.0, top - 4.0, 2.0, 470.0)
    for sgn in (1, -1):                                        # LED under each crown edge, over step 0
        f.box("crown_led", "bulb_warm", sgn * (CROWN_HALF + 1.0), 0.0, CROWN_RISE - 7.0, CROWN_RISE - 4.0, 2.0, 470.0)

    # ---- steel stringers under both edges and cross beams under the crown
    z_foot = bp.rise - SLAB_T - 7.0
    z_crown = CROWN_RISE - SLAB_T - 7.0
    for sgn in (1, -1):
        pts = [(-bp.foot + 10.0, sgn * 215.0, z_foot), (-CROWN_HALF, sgn * 215.0, z_crown),
               (CROWN_HALF, sgn * 215.0, z_crown), (bp.foot - 10.0, sgn * 215.0, z_foot)]
        for a, b in zip(pts, pts[1:]):
            f.seg("stringer", "steel", a, b, 7.0, shadow=True)
    for clx in (-200.0, 0.0, 200.0):
        f.box("cross_beam", "white", clx, 0.0, CROWN_RISE - SLAB_T - 35.0, CROWN_RISE - SLAB_T, 36.0, 440.0)

    # ---- railings: posts every third tread, top and mid rails along the tread centres
    for sgn in (1, -1):
        for i, (lx, top, _w, _c) in enumerate(treads):
            if i % 3 and i != len(treads) - 1:
                continue
            f.cyl("rail_post", "steel", lx, sgn * RAIL_LY, top + 8.0, top + 113.0, 3.0)
            f.cyl("rail_shoe", "black", lx, sgn * RAIL_LY, top + 8.0, top + 16.0, 5.0)
            bump("rail_posts")
        for dz, lab, r in ((113.0, "rail_top", 3.5), (55.0, "rail_mid", 2.0)):
            pts = [(lx, sgn * RAIL_LY, top + dz) for (lx, top, _w, _c) in treads]
            for a, b in zip(pts, pts[1:]):
                f.seg(lab, "steel", a, b, r, shadow=True)
            bump("rail_spans", len(pts) - 1)

    # ---- hanging baskets outside both rails up the slopes
    for i, (lx, top, _w, is_crown) in enumerate(treads):
        if is_crown or i % 5 != 2:
            continue
        for sgn in (1, -1):
            f.cyl("basket_pot", "dark_metal", lx, sgn * 268.0, top + 36.0, top + 54.0, 14.0)
            f.cyl("basket_soil", "soil", lx, sgn * 268.0, top + 52.0, top + 56.0, 12.0)
            f.leaf("basket_leaf", "leaf_a" if (i + (sgn > 0)) % 2 else "leaf_c",
                   lx, sgn * 268.0, top + 68.0, 0.48, rng.uniform(0.0, 360.0), i)
            for dlx in (-13.0, 13.0):
                f.seg("basket_rod", "black", (lx, sgn * RAIL_LY, top + 110.0),
                      (lx + dlx, sgn * 263.0, top + 54.0), 1.2)
            bump("baskets")

    # ---- crown troughs, soil, trim and shrubs
    # south trough (ly -238..-196) spans lx -250..290; north trough spans lx -290..250 centre -20.
    for sgn, clx in ((-1, 20.0), (1, -20.0)):
        ly = sgn * 217.0
        f.box("trough", "planter", clx, ly, CROWN_RISE, CROWN_RISE + 74.0, 540.0, 42.0)
        # soil mounded 0.6 cm proud of its rim/top line: no two top faces share a height over the same ground
        f.box("trough_soil", "soil", clx, ly, CROWN_RISE + 74.0, CROWN_RISE + 80.6, 520.0, 32.0)
        f.box("trough_rim", "steel", clx, sgn * 193.0, CROWN_RISE + 56.0, CROWN_RISE + 80.0, 540.0, 6.0)
        bump("troughs")
        lo, hi = (clx - 260.0, clx + 260.0)
        _shrub_row(f, rng, lo, hi, ly, CROWN_RISE + 80.0)
        # trailing clusters spilling over the trough front
        lx = lo + 20.0
        while lx < hi - 10.0:
            f.leaf("trail_leaf", "leaf_a", lx, sgn * 202.0, CROWN_RISE + 58.0, 0.34, rng.uniform(0.0, 360.0), int(lx) % 2)
            lx += 92.0

    # ---- crown benches, backs against the troughs, staggered (south bench lx -240..-40, north 40..240)
    for sgn, clx in ((-1, -140.0), (1, 140.0)):
        ly = sgn * 172.0
        deck = CROWN_RISE
        f.box("bench_seat", "honed", clx, ly, deck + 38.0, deck + 46.0, 200.0, 48.0)
        for dlx in (-80.0, 80.0):
            f.box("bench_leg", "black", clx + dlx, ly, deck, deck + 38.0, 6.0, 40.0)
        for dlx in (-97.0, 97.0):
            f.box("bench_arm", "steel", clx + dlx, ly, deck + 62.0, deck + 68.0, 6.0, 48.0)
            f.box("bench_arm_post", "black", clx + dlx, sgn * 154.0, deck + 46.0, deck + 62.0, 5.0, 5.0)
        bump("benches")

    # ---- trellis arches and purlins over the crown, vines, hanging lanterns
    for ax in (-ARCH_LX, ARCH_LX):
        pts = []
        for deg in range(0, 181, 15):
            phi = math.radians(deg)
            ly = 245.0 * math.cos(phi)
            z = CROWN_RISE + 8.0 + ARCH_RISE * math.sin(phi)
            pts.append((ax, ly, z))
        for a, b in zip(pts, pts[1:]):
            f.seg("arch", "steel", a, b, 4.0, shadow=True)
        for (lx_, ly_, z_) in pts[1:-1]:
            f.leaf("arch_leaf", "leaf_a" if rng.random() < 0.6 else "leaf_c",
                   lx_, ly_ * 1.03, z_ + 6.0, rng.uniform(0.30, 0.42), rng.uniform(0.0, 360.0), rng.randint(0, 3))
        bump("arches")
    for deg in (20.0, 50.0, 90.0, 130.0, 160.0):
        phi = math.radians(deg)
        ly = 245.0 * math.cos(phi)
        z = CROWN_RISE + 8.0 + ARCH_RISE * math.sin(phi)
        f.seg("arch_purlin", "steel", (-ARCH_LX, ly, z), (ARCH_LX, ly, z), 3.0, shadow=True)
    for i, lx in enumerate((-110.0, 110.0)):
        apex = CROWN_RISE + 8.0 + ARCH_RISE
        f.cyl("lant_rod", "black", lx, 0.0, apex - 28.0, apex, 1.2)
        f.cyl("lant_cap", "black", lx, 0.0, apex - 35.0, apex - 27.0, 5.5)
        f.ell("lant_globe", "bulb_warm" if i == 0 else "bulb_amber", lx, 0.0, apex - 45.0, 15.0, 15.0, 17.0)
        bump("lanterns")
    f.light("bridge_light", 0.0, 0.0, CROWN_RISE + 200.0, 20.0, 950.0)

    # ---- lamp posts flanking both feet, standing on the first treads
    for sgn in (1, -1):
        lx = sgn * (bp.foot - 30.0)
        top = bp.top_at_abs(abs(lx))
        for s2 in (1, -1):
            ly = s2 * 212.0
            f.cyl("footlamp_base", "dark_metal", lx, ly, top, top + 10.0, 7.0)
            f.cyl("footlamp_post", "black", lx, ly, top + 8.0, top + 205.0, 3.5)
            f.cyl("footlamp_collar", "brass", lx, ly, top + 140.0, top + 148.0, 5.0)
            f.cyl("footlamp_cap", "black", lx, ly, top + 205.0, top + 211.0, 6.0)
            f.ell("footlamp_globe", "bulb_warm", lx, ly, top + 222.0, 13.0, 13.0, 15.0)
            bump("foot_lamps")


def merge_batch(tb):
    for k, v in tb.q.items():
        B.q.setdefault(k, []).extend(v)
    B.lights.extend(tb.lights)


# ------------------------------------------------------------------ candidates
def _ground_ok(clear, x, y, ref, tol, what):
    z = clear.ground(x, y)
    if z is None or abs(z - ref) > tol:
        log(f"skip {what}: ground at ({x:.0f},{y:.0f}) traced {z if z is None else round(z)}"
            f" (expected {ref:.0f} +- {tol:.0f})")
        return False
    return True


def build_candidate(clear, clear_rw, th, rng):
    """Try one bridge at ring angle th. Returns True when built (pieces merged, boxes claimed)."""
    bp = BridgePlan(th)
    name = f"garden bridge theta {th:.0f}"
    if not (DP.RW_SITE[0] + 400.0 <= bp.centre[0] <= DP.RW_SITE[1] - 400.0
            and DP.RW_SITE[2] + 400.0 <= bp.centre[1] <= DP.RW_SITE[3] - 400.0):
        log(f"skip {name}: centre {bp.centre} outside RW_SITE (guarded)")
        return False
    if bp.crown_under_water < 330.0:
        log(f"skip {name}: crown underside only {bp.crown_under_water:.0f} cm over the water; barges would not pass")
        return False
    # ground gates: feet and walkway lanes at walkway level; channel carved under both quarters
    ok = True
    for off in (FOOT_OFF, -FOOT_OFF, 1350.0, -1350.0):
        x, y, _ = DP.at(th, off)
        ok = _ground_ok(clear, x, y, WALK_TOP, 70.0, name) and ok
    for lx in (-450.0, 450.0):
        x, y = bp.frame.world(lx, 0.0)
        z = clear.ground(x, y)
        if z is None or z > WALK_TOP - 80.0 or z < FLOOR_Z - 120.0:
            log(f"skip {name}: channel not carved at lx {lx:.0f} (ground {z if z is None else round(z)})")
            ok = False
    if not ok:
        return False
    # clearance: both landings against everything, the whole span against the rw-exempt scan
    landings = []
    for sgn in (1, -1):
        cx, cy = bp.frame.world(sgn * (bp.foot + 30.0), 0.0)
        box = rot_aabb(cx, cy, bp.yaw, 190.0, 305.0)
        landings.append((box, WALK_TOP + 2.0, WALK_TOP + 330.0,
                         f"{name} {'outer' if sgn > 0 else 'island'} landing"))
    span_box = rot_aabb(bp.centre[0], bp.centre[1], bp.yaw, bp.foot + 25.0, 300.0)
    span_z = (RIVER_Z - 30.0, WALK_TOP + CROWN_RISE + 8.0 + ARCH_RISE + 20.0)
    for (box, z0, z1, what) in landings:
        if not clear.is_clear(box[0], box[1], box[2], box[3], z0, z1, margin=15.0, what=what):
            return False
    if not clear_rw.is_clear(span_box[0], span_box[1], span_box[2], span_box[3], span_z[0], span_z[1],
                             margin=10.0, what=f"{name} span"):
        return False
    for (box, z0, z1, _what) in landings:
        clear.claim(box[0], box[1], box[2], box[3], z0, z1)
    clear_rw.claim(span_box[0], span_box[1], span_box[2], span_box[3], span_z[0], span_z[1])
    tb = Batch()
    build_bridge_pieces(bp, tb, rng)
    merge_batch(tb)
    bump("bridges")
    log(f"{name}: built at centre ({bp.centre[0]:.0f},{bp.centre[1]:.0f}), foot |lx| {bp.foot:.0f} cm, "
        f"{bp.n_steps} steps a side (treads {bp.tread:.1f} cm, rises {bp.rise:.1f} cm), "
        f"crown underside {bp.crown_under_water:.0f} cm over the water")
    return True


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    bump("destroyed", n)


def run():
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    clear_rw = CC.Clearance(own_prefix="rw", log=log, allow_water=True)
    built = 0
    for th in CANDIDATES:
        if built >= MAX_BRIDGES:
            break
        rng = random.Random(79500 + int(th))
        try:
            if build_candidate(clear, clear_rw, th, rng):
                built += 1
        except Exception:  # noqa: BLE001
            log(f"garden bridge theta {th:.0f}: build failed, pieces discarded:\n{traceback.format_exc()}")
    B.flush()
    log(f"done: {CNT.get('bridges', 0)} garden bridges (of {MAX_BRIDGES} wanted, {len(CANDIDATES)} candidates tried), "
        f"{CNT.get('treads', 0)} treads, {CNT.get('benches', 0)} benches, {CNT.get('troughs', 0)} troughs, "
        f"{CNT.get('baskets', 0)} hanging baskets, {CNT.get('lanterns', 0)} hanging lanterns, "
        f"{CNT.get('foot_lamps', 0)} foot lamps, {CNT.get('leaf_clusters', 0)} leaf clusters, "
        f"{CNT.get('lights', 0)} point lights, {CNT.get('instances', 0)} instanced pieces "
        f"in {CNT.get('ism_actors', 0)} actors; clearance skipped {clear.skipped + clear_rw.skipped} spot(s)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q or B.lights:
            try:
                B.flush()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
