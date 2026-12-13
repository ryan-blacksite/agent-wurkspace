"""rw_life: everything that makes the River Walk lively (job 58 of the office swarm). Label prefix rwx_, folder
City/RiverWalk/Life, new materials only in /Game/City/RiverWalk/Life.

SWARM.md, River Walk, Ryan's words: like San Antonio's River Walk, "but it has to make San Antonio look boring".
Super upscale, Dubai-level. "... lounges, pubs, coffee shops and shops on both banks down below with patios on the
water, and stairs down from the street." "A restaurant is set dressing, a lounge is where real virtual people actually
hang out and talk." Picture to match: blacksite-comms references/city/river-walk.png.

Job 58, word for word: "Everything that makes it lively: patio tables, chairs and umbrellas at every river-level front;
string lights zigzagging over the river between the banks; planters and climbing green on the walls; uplights on the
walls and trees; lights under the bridges reflecting on the water; three or four slow open river boats (tour barges with
bench seating and canopies) on the loop; buskers' spots (an empty small stage or a piano on a landing); benches on the
stair landings. Keep a 2.5 m walking lane clear on every walkway."

Where (all from district_plan, the plan jobs 54-57 build to; nothing here invents its own river):
- The loop (LOOP_C, LOOP_A, LOOP_B) and its rings (RING, ring(), at()): water to +-900 cm off the centreline, the 6 m
  walkways to +-1500 (the wall line: job 55's walls and job 56's / 57's shopfronts), RW_WATER_Z, RW_WALK_Z, the street.
- River-level fronts are the building plots: OUTER_PLOTS (job 56, outer bank) and ISLAND_PLOTS (job 57, island ring).
  The rest of the wall line (round the stairs, the bridges and the falls) is job 55's terraced wall.
- STAIRS_OUTER / STAIRS_ISLAND (job 55 sets each stair into the bank beside the wall, so its landings lie 0.3-4.3 m
  behind the wall line), BRIDGES and the two bridges over the inlet (FALLS_OVERLOOK_Y and road_bay_drive).
- Everything is placed on what is really there at run time: the walkway, each landing, each wall face and each bridge
  underside are found with traces, and a spot whose ground, wall or bridge isn't where it should be is skipped and
  logged, so nothing floats if a patio, a stair or a wall moved. It builds no walls, walkways, shops or bridges.

What it builds:
- Patio sets in front of every river-level front on both banks, about every 2.6 m: bistro tables for two and tables
  for four (white marble tops, black pedestals, black aluminium chairs with woven seats) under octagonal market
  umbrellas with warm bulbs under the ribs and a small lantern on every table, and pairs of low lounge chairs with a
  side table. Each front gets its own umbrella colour. A spot is skipped where no front of job 56 / 57 stands behind
  it (a trace at chest height must reach one of its pieces), where job 56 / 57 already put furniture, a
  planter or a pergola post, in front of an open doorway (the room behind the folded-back glass), under a pergola or an
  awning (the table goes in without its umbrella there), or where the walkway isn't at river level.
- Planters and climbing green on job 55's walls: a stone trough at the foot of the wall with a climbing fig spreading up
  the lower wall and the set-back upper wall (the faces are traced at each height), and palms in round stone planters,
  alternating along every stretch of wall between the fronts (starting 3.5 m clear of each front's patio).
- Uplights: an in-ground uplight grazing the wall at every climbing planter and at the foot of every palm, and at every
  tree the other River Walk jobs planted (the island garden, the roof decks); warm, shadowless spotlights.
- String lights zigzagging over the river: warm bulbs on black catenary wire strung across the water from bank to
  island, anchored on brackets on the wall faces 40 cm under the street (the anchors are traced on the faces), hung
  clear of every bridge, the falls and the stairs, and high enough for the boats underneath.
- Lights under the bridges: a row of warm downlights under each footbridge deck over the river and under the overlook
  and road bridges over the inlet (the undersides are traced), shining on the water so they reflect.
- Four slow open tour barges on the loop: a navy and white hull with a stainless rub rail and rails, a pale deck, seven
  rows of navy-cushioned benches either side of an aisle, a cream canopy on stainless posts with a warm LED edge and
  bulbs, a helm at the stern, navigation lights, fenders and an invented name on each bow (AURELIA, SERENE, LUMEN,
  MIRABEL). Each is checked to float in the carved channel, clear of bridges, walls and each other.
- Buskers' spots: three small round stages on the outer walkway beside stairs (black granite with a lit lip, a mic
  stand, a stool and a monitor, a lamp post with a spotlight on the performer), and an upright piano with its bench on the viewing
  balcony landing of two outer stairs.
- Benches on every other stair landing: a honed stone seat with a black steel back against the stair's back wall.
- The walking lane: every piece on a walkway stays within 3.2 m of the wall line, so at least 2.8 m stays clear to the
  water's edge (the job asks for 2.5 m); stages stay within 2.6 m. Landings keep at least 2.6 m of their 4 m clear.

Rules kept:
- Additions only: at the start it destroys only its own rwx_ actors; nothing else is moved, hidden or removed.
- Clearance: city_clear.Clearance (one scan, allow_water=True: the River Walk lies inside city_clear's coarse bay-water
  rectangle, so it keeps its own guard and places nothing outside RW_SITE and the inlet). Everything along the river is
  curved and rotated, so the bounding boxes of the other River Walk jobs' long pieces (walls, walkway courses, stairs,
  bridges, slabs) cover far more than the pieces do: for those (any River Walk box over 2.5 m across) the real geometry
  is tested with line traces through every footprint instead; small pieces (chairs, tables, planters, posts, plants)
  and everything of the other jobs block by their boxes. Its own pieces are checked against each other as rotated boxes.
- Every repeated part is instanced: one InstancedStaticMeshComponent actor per part and material. Lights cast no
  shadows. No real brand names.

Units cm, z up, +y north, +x toward the bay.

Photoreal pass (job 203 `pass_rw_life`, Dec 13; same prefix rwx_, same folder, edits this script in place):
everything keeps its job-58 position and footprint. The troughs become hollow stone walls with visible soil
under an open coping ring (the soil sat buried inside a solid block); the palm planters become the real
lathe-turned SM_Lifex_RoundPlanter mesh with visible soil (the old solid drum buried the soil and the trunk
base), falling back to drums with a rim ring only if that mesh is missing. Lounge chairs lose their solid
slab sides for legs, armrests and an open back; tables get an inset apron and a proud nosing edge; bistro
chairs get leg stretchers; umbrellas get a vent cap; the barges get a boot-top strake over the hull seam;
the canopy fabrics point at the real StreetLife umbrella cloths and the boat deck at the storefront deck
material. The bridge lenses sit 0.1 cm proud of their housings so no two faces are coplanar.

Run in the live editor (PC session only, in wave 4, after jobs 54-57 are in the level):
    py "Scripts/rw_life.py"
Log: rw_life.txt next to this script.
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
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rwx_"
FOLDER = "City/RiverWalk/Life"
ASSETS = "/Game/City/RiverWalk/Life"
RW_OTHERS = ("rwr_", "rwb_", "rwl_", "rwi_", "rws_")      # the other River Walk jobs (54-57, 59)
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LEAF_A = "/Game/City/StreetLife/SM_Lifex_LeafA"
LEAF_B = "/Game/City/StreetLife/SM_Lifex_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"

# ------------------------------------------------------------------ the plan (district_plan)
G = DP.G                                  # street, -3800
INLET_Z = DP.WATER_Z                      # bay and inlet water, -3750
RIVER_Z = DP.RW_WATER_Z                   # lower river, -4360
WALK_Z = DP.RW_WALK_Z                     # river walkways, -4260
FLOOR_Z = DP.RW_FLOOR_Z                   # river bed, -4560
HALF_CH = DP.CHANNEL_W / 2.0              # 900: water edge offset from the centreline
W_OFF = HALF_CH + DP.WALK_W               # 1500: the wall line (walls and shopfronts)
STAIR_IN = (30.0, 430.0)  # job 55: a stair's treads lie this far behind the wall line (cheek wall to back wall)
INLET_X = (DP.INLET[0], DP.INLET[1])
ROAD_Y = (-11900.0, -10300.0)             # road_bay_drive over the inlet (tower_city_bay.py)

# keep-outs along the wall line, as arc lengths each side of the plan point (cm)
STAIR_KEEP = 950.0        # a stair runs about 14 m along the wall; its foot opens onto the walkway
BRIDGE_KEEP = 650.0       # a footbridge (6 m deck, arches springing from the channel walls)
FALLS_KEEP = 1500.0       # the falls and the river-level bridge across the plunge pool (outer bank, 90 degrees)

PATIO_PITCH = 260.0       # patio sets along a front
PATIO_D = 150.0           # a set's centre from the wall line
WALL_PITCH = 800.0        # planters / palms along a wall stretch
STR_STEP = 3.0            # string lights: degrees between anchors (outer and island alternate)
STR_Z = G - 40.0          # anchor height on the wall faces
STR_CLEAR = RIVER_Z + 330.0   # the lowest bulb stays above this (the barges' canopies are 2.6 m over the water)
BOATS = ((38.0, 260.0, 1.0, "AURELIA"), (128.0, -260.0, -1.0, "SERENE"), (222.0, 260.0, 1.0, "LUMEN"),
         (318.0, -260.0, -1.0, "MIRABEL"))  # (theta, offset from the centreline, heading, name)
STAGE_NEAR = (65.0, 205.0, 335.0)         # a busker's stage beside each of these outer stairs
PIANO_STAIRS = (115.0, 240.0)             # an upright piano on these outer stairs' balcony landings
SMALL = 250.0             # River Walk boxes larger than this in plan are tested by traces, not by their box
MAX_SPOTS = 80            # spotlight budget (walls, trees, stages)

L = []
placed = {}
LIGHTS = {"spot": 0, "rect": 0, "point": 0}
TEXT_Q = []
OWN = []                  # this run's footprints: (cx, cy, yaw, hx, hy, z0, z1)
SKIPS = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def skip(why):
    SKIPS[why] = SKIPS.get(why, 0) + 1


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ ring geometry
def rp(th, off):
    x, y, _ = DP.at(th, off)
    return x, y


def nyaw(th, off=0.0):
    """Yaw of the outward normal at theta on the ring at this offset."""
    return DP.at(th, off)[2]


def cm_per_deg(th, off):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def deg_for(th, off, cm):
    return cm / max(cm_per_deg(th, off), 1.0)


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def keepouts(side):
    """[(theta, keep cm)] along this side's wall line: stairs, bridges and (outer) the falls."""
    ks = [(b, BRIDGE_KEEP) for b in DP.BRIDGES]
    stairs = DP.STAIRS_OUTER if side > 0 else DP.STAIRS_ISLAND
    ks += [(s, STAIR_KEEP) for s in stairs]
    if side > 0:
        ks.append((90.0, FALLS_KEEP))
    return ks


def near_keepout(th, side, off, extra=0.0, kinds=None):
    for k, keep in (kinds if kinds is not None else keepouts(side)):
        if abs(angdiff(th, k)) * cm_per_deg(th, off) < keep + extra:
            return True
    return False


def in_site(x, y):
    s = DP.RW_SITE
    if s[0] <= x <= s[1] and s[2] <= y <= s[3]:
        return True
    return INLET_X[0] - 300.0 <= x <= INLET_X[1] + 300.0 and DP.INLET[2] <= y <= DP.INLET[3]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern")


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        self._add(key, mesh, mat, xform(x, y, z, yaw, pitch, s, sy, sz, roll))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the frame's heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s, sy, sz, pitch)

    def text(self, label, text, lx, ly, lz, yaw, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, text, x, y, self.oz + lz, self.yaw + yaw, size, color))

    def obb(self, x0, x1, y0, y1):
        """(cx, cy, yaw, hx, hy) of a local rectangle, for the own-piece check."""
        cx, cy = self.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        return cx, cy, self.yaw, abs(x1 - x0) / 2.0, abs(y1 - y0) / 2.0

    def aabb(self, x0, x1, y0, y1):
        pts = [self.w(a, b) for a in (x0, x1) for b in (y0, y1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


def spawn_texts():
    n = 0
    for label, text, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("text", n)


def _light_common(a, c, label, intensity, radius, temp):
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", float(temp))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


def spot(label, p, target, cd, cone, radius=900.0, temp=2800.0):
    """A shadowless spotlight at p aimed at target (world points)."""
    if LIGHTS["spot"] >= MAX_SPOTS:
        skip("spotlight budget used up")
        return False
    try:
        rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*target))
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*p), rot)
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.55)
        _light_common(a, c, label, cd, radius, temp)
        LIGHTS["spot"] += 1
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


def rect_down(label, x, y, z, yaw, w, h, cd, radius, temp=2700.0):
    """A shadowless rect light facing straight down; its width runs along yaw."""
    try:
        a = ea.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=-90.0, yaw=yaw))
        c = a.get_component_by_class(unreal.RectLightComponent)
        c.set_editor_property("source_width", float(w))
        c.set_editor_property("source_height", float(h))
        _light_common(a, c, label, cd, radius, temp)
        LIGHTS["rect"] += 1
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def point_light(label, x, y, z, cd, radius, temp=2700.0):
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        _light_common(a, a.point_light_component, label, cd, radius, temp)
        LIGHTS["point"] += 1
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


# ------------------------------------------------------------------ materials
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
BD = "/Game/Bay/BoatsDetail/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "stone": (SF + "MI_SF_StoneLight", "M_Rwx_Stone", (0.70, 0.69, 0.66), 0.60, 0.0, 0.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Rwx_Planter", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "stone_pale": (SF + "MI_SF_PaleStone", "M_Rwx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Rwx_Granite", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "bmetal": (SF + "MI_SF_BlackMetal", "M_Rwx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Rwx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Rwx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_Rwx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_Rwx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Rwx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Rwx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "leaf3": (LX + "MI_Lifex_Leaf_s3", "M_Rwx_Leaf3", (0.05, 0.10, 0.04), 0.6, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Rwx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (LX + "M_Lifex_Wire", "M_Rwx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Rwx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Rwx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SF + "MI_SF_Amber", "M_Rwx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 2.5),
    "cloth_navy": (SF + "MI_SF_ClothB", "M_Rwx_ClothNavy", (0.07, 0.09, 0.15), 0.80, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Rwx_CanvasCream", (0.6, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_green": (LX + "M_Lifex_UmbSage", "M_Rwx_CanvasGreen", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "hull_white": (BD + "M_Boatd_GelWhite", "M_Rwx_GelWhite", (0.86, 0.87, 0.88), 0.20, 0.0, 0.0),
    "hull_navy": (BD + "M_Boatd_GelNavy", "M_Rwx_GelNavy", (0.02, 0.035, 0.08), 0.18, 0.0, 0.0),
    "boat_steel": (BD + "M_Boatd_Stainless", "M_Rwx_Stainless", (0.70, 0.71, 0.72), 0.18, 1.0, 0.0),
    # new materials (nothing on main fits)
    "marble": (None, "M_Rwx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "weave_cream": (None, "M_Rwx_WeaveCream", (0.66, 0.63, 0.56), 0.85, 0.0, 0.0),
    "weave_char": (None, "M_Rwx_WeaveCharcoal", (0.06, 0.065, 0.07), 0.85, 0.0, 0.0),
    "cushion_white": (None, "M_Rwx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Rwx_CushionCharcoal", (0.08, 0.085, 0.09), 0.92, 0.0, 0.0),
    "canvas_white": (None, "M_Rwx_CanvasWhite", (0.80, 0.80, 0.78), 0.85, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Rwx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_char": (None, "M_Rwx_CanvasCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "deck": (SF + "MI_SF_Deck", "M_Rwx_DeckGrey", (0.38, 0.38, 0.37), 0.70, 0.0, 0.0),
    "rubber": (None, "M_Rwx_Rubber", (0.015, 0.015, 0.016), 0.75, 0.0, 0.0),
    "lacquer": (None, "M_Rwx_Lacquer", (0.008, 0.008, 0.009), 0.08, 0.0, 0.0),
    "ivory": (None, "M_Rwx_Ivory", (0.83, 0.82, 0.78), 0.30, 0.0, 0.0),
    "stem": (None, "M_Rwx_VineStem", (0.06, 0.07, 0.05), 0.85, 0.0, 0.0),
    "nav_red": (None, "M_Rwx_NavRed", (1.0, 0.05, 0.03), 0.4, 0.0, 8.0),
    "nav_green": (None, "M_Rwx_NavGreen", (0.05, 1.0, 0.25), 0.4, 0.0, 8.0),
    "nav_white": (None, "M_Rwx_NavWhite", (1.0, 0.97, 0.92), 0.4, 0.0, 10.0),
    "screen": (None, "M_Rwx_HelmScreen", (0.10, 0.22, 0.35), 0.2, 0.0, 1.5),
}
UMBRELLAS = ("canvas_cream", "canvas_white", "canvas_navy", "canvas_green", "canvas_char")


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from the street-life, storefront and boat kits, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ traces and checks
class World:
    """Line traces through the level that skip this job's own pieces and HLOD stand-ins."""

    def __init__(self, clear):
        self.clear = clear
        self.world = clear.world
        self.n = 0

    def hit(self, p, q, skip_veg=False):
        """First hit on the segment p -> q: (x, y, z, label) or None."""
        ignore = []
        for _ in range(10):
            self.n += 1
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(*p), unreal.Vector(*q),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            pt = t[5]
            a = t[9] if len(t) > 9 else None
            label = a.get_actor_label() if a is not None else ""
            # HLOD stand-ins are not ground (city_clear, Dec 11); the landscape is: the river bed and the island
            # plaza are carved landscape
            if a is not None and (a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in label
                                  or label.startswith(P) or (skip_veg and CC.is_vegetation(label))):
                ignore.append(a)
                continue
            return pt.x, pt.y, pt.z, label
        return None

    def down(self, x, y, z_top, z_bot, skip_veg=True):
        h = self.hit((x, y, z_top), (x, y, z_bot), skip_veg)
        return None if h is None else (h[2], h[3])


def blockers(clear, box, margin):
    """Labels of the obstacle boxes that count against box (see the docstring: large River Walk boxes are left to
    the traces, everything else blocks by its box)."""
    out = []
    for i in clear._hits(box, margin):
        b, lb = clear.boxes[i]
        if lb.startswith(RW_OTHERS) and max(b[1] - b[0], b[3] - b[2]) > SMALL:
            continue
        out.append(lb)
    return out


def _obb_overlap(a, b):
    """Rotated rectangles (cx, cy, yaw, hx, hy, z0, z1) overlap? (separating axis test, plus the height range)."""
    if a[5] >= b[6] or b[5] >= a[6]:
        return False

    def axes(o):
        r = math.radians(o[2])
        return ((math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r)))

    def corners(o):
        (ux, uy), (vx, vy) = axes(o)
        return [(o[0] + sx * o[3] * ux + sy * o[4] * vx, o[1] + sx * o[3] * uy + sy * o[4] * vy)
                for sx in (-1, 1) for sy in (-1, 1)]

    ca, cb = corners(a), corners(b)
    for ax, ay in axes(a) + axes(b):
        pa = [ax * x + ay * y for x, y in ca]
        pb = [ax * x + ay * y for x, y in cb]
        if max(pa) <= min(pb) or max(pb) <= min(pa):
            return False
    return True


def own_clash(o):
    return any(_obb_overlap(o, q) for q in OWN)


def probe(W, f, x0, x1, y0, y1, z0, z1):
    """Line traces through a local box of frame f: anything solid inside it (a wall, a step, a post) is a label.
    The traces run 3 cm inside the box, so a face the box only touches (a wall behind a bench) doesn't count."""
    x0, x1, y0, y1 = x0 + 3.0, x1 - 3.0, y0 + 3.0, y1 - 3.0
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    lines = (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)), ((x0, ym), (x1, ym)), ((xm, y0), (xm, y1)),
             ((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))
    for z in (z0 + min(25.0, (z1 - z0) / 3.0), z0 + 0.8 * (z1 - z0)):
        for (ax, ay), (bx, by) in lines:
            pa, pb = f.w(ax, ay), f.w(bx, by)
            h = W.hit((pa[0], pa[1], f.oz + z), (pb[0], pb[1], f.oz + z))
            if h is not None:
                return h[3] or "something solid"
    for lx, ly in ((xm, ym), (x0 + 4, y0 + 4), (x0 + 4, y1 - 4), (x1 - 4, y0 + 4), (x1 - 4, y1 - 4)):
        px, py = f.w(lx, ly)
        h = W.hit((px, py, f.oz + z1), (px, py, f.oz + z0 + 4.0))
        if h is not None:
            return h[3] or "something overhead"
    return None


def spot_ok(clear, W, f, x0, x1, y0, y1, z0, z1, margin=8.0):
    """None when the local box of frame f (z0..z1 relative to f.oz) is free, else why not."""
    ax0, ax1, ay0, ay1 = f.aabb(x0, x1, y0, y1)
    if not (in_site(ax0, ay0) and in_site(ax1, ay1)):
        return "outside the River Walk site"
    o = f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1)
    if own_clash(o):
        return "one of this run's own pieces"
    b = blockers(clear, (ax0, ax1, ay0, ay1, f.oz + z0, f.oz + z1), margin)
    if b:
        return b[0]
    return probe(W, f, x0, x1, y0, y1, z0, z1)


JOBS = (("rwr_", "job 54"), ("rwb_", "job 55"), ("rwl_", "job 56"), ("rwi_", "job 57"), ("rws_", "job 59"))


def reason(why):
    """A spot_ok answer in plain words for the log: a blocking actor's label becomes whose piece it is."""
    if " " in why:
        return why
    for p, job in JOBS:
        if why.startswith(p):
            return f"{job}'s {why[len(p):].split('_')[0] or 'piece'} in the way"
    return f"{why} in the way"


def take(f, x0, x1, y0, y1, z0, z1):
    OWN.append(f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1))


def flat_ground(W, f, pts, lo, hi, tol):
    """Trace each local point down; all must land between lo and hi (world z) within tol of each other. The
    highest is returned, or None."""
    zs = []
    for lx, ly in pts:
        x, y = f.w(lx, ly)
        h = W.down(x, y, hi + 120.0, lo - 150.0)
        if h is None or not (lo <= h[0] <= hi):
            return None
        zs.append(h[0])
    if max(zs) - min(zs) > tol:
        return None
    return max(zs)


def wall_frame(B, th, side, d, z):
    """Frame d cm off the wall line on the walkway side, +x toward the wall (out of the river), +y along it."""
    o = side * (W_OFF - d)
    x, y = rp(th, o)
    yaw = nyaw(th, o) if side > 0 else nyaw(th, o) + 180.0
    return Frame(B, x, y, z, yaw)


def face_hit(W, f, ly, lz, reach):
    """(distance, label) along the frame's +x from (0, ly, lz) to the first solid face, or None within reach."""
    pa, pb = f.w(0.0, ly), f.w(reach, ly)
    h = W.hit((pa[0], pa[1], f.oz + lz), (pb[0], pb[1], f.oz + lz))
    if h is None:
        return None
    return math.hypot(h[0] - pa[0], h[1] - pa[1]), h[3]


def face_dist(W, f, ly, lz, reach):
    """Distance along the frame's +x from (0, ly, lz) to the first solid face, or None within reach."""
    h = face_hit(W, f, ly, lz, reach)
    return None if h is None else h[0]


# ------------------------------------------------------------------ furniture
def bistro_chair(f, M, lx, ly, face, weave):
    """A black aluminium bistro chair with a woven seat and back; it faces `face` (frame degrees)."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["bmetal"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):                                      # leg stretchers, front and back
        g.rod("chair_frame", M["bmetal"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):                                      # ... and along both sides
        g.rod("chair_frame", M["bmetal"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M[weave], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    g.slab("chair_frame", M["bmetal"], -22.0, 22.0, -22.0, -20.0, 43.0, 47.0)
    g.slab("chair_frame", M["bmetal"], -22.0, 22.0, 20.0, 22.0, 43.0, 47.0)
    for sy in (-19.0, 19.0):                                    # back posts rake back a little
        g.rod("chair_frame", M["bmetal"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M[weave], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=0.0)
    g.box("chair_frame", M["bmetal"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=32.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.8, r + 0.8)
    g.cyl("table_apron", M["bmetal"], 0.0, 0.0, 64.0, 69.0, r * 0.52)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 69.0, 72.0, r * 0.6)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 69.0, 3.2)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def table_square(f, M, lx, ly, s=78.0):
    g = f.sub(lx, ly)
    g.slab("table_top", M["marble"], -s / 2, s / 2, -s / 2, s / 2, 72.0, 75.0)
    g.slab("table_nosing", M["marble"], -s / 2 - 0.8, s / 2 + 0.8, -s / 2 - 0.8, s / 2 + 0.8, 73.8, 74.8)
    g.slab("table_apron", M["bmetal"], -s / 2 + 8.0, s / 2 - 8.0, -s / 2 + 8.0, s / 2 - 8.0, 64.0, 69.0)
    g.slab("table_frame", M["bmetal"], -s / 2 + 4, s / 2 - 4, -s / 2 + 4, s / 2 - 4, 68.0, 72.0)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 68.0, 3.6)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 62.0, 6.0, 2.4)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 6.0, 62.0, 2.4)


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table: glass chimney, black base and cap, a warm candle inside."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def umbrella(f, M, lx, ly, fabric, r=118.0, h=228.0):
    """An octagonal market umbrella: aluminium pole through the table, eight pitched canvas panels, ribs, a finial,
    a valance and warm bulbs under the ribs."""
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 2.0, h + 22.0, 2.4)
    g.cyl("umbrella_base", M["granite"], 0.0, 0.0, 0.0, 6.0, 24.0)
    slope = 15.0
    for k in range(8):
        a = k * 45.0
        apo = r * math.cos(math.radians(22.5))
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(slope))
        x, y = mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a))
        width = 2.0 * r * math.sin(math.radians(22.5)) + 1.0
        g.box("umbrella_canopy", M[fabric], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8, yaw=a,
              pitch=-slope)
        # valance flap under the outer edge
        ex, ey = apo * math.cos(math.radians(a)), apo * math.sin(math.radians(a))
        g.box("umbrella_valance", M[fabric], ex, ey, h - 4.0, 1.2, width, 14.0, yaw=a)
        # rib under the seam and a bulb on it
        ra = a + 22.5
        rx, ry = r * math.cos(math.radians(ra)), r * math.sin(math.radians(ra))
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h + 16.0), (rx * 0.97, ry * 0.97, h + 3.0), 1.2)
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h - 30.0), (rx * 0.5, ry * 0.5, h + 9.0), 1.0)
        g.ell("bulb", M["bulb"], rx * 0.62, ry * 0.62, h + 2.0, 2.6, 2.6, 3.4)
    g.cyl("umbrella_finial", M["steel"], 0.0, 0.0, h + 4.0 + apo * math.tan(math.radians(slope)),
          h + 12.0 + apo * math.tan(math.radians(slope)), 7.0)
    _apex = h + 4.0 + apo * math.tan(math.radians(slope))          # the cone's apex at the pole
    g.cyl("umbrella_vent", M[fabric], 0.0, 0.0, _apex + 0.3, _apex + 3.9, 20.0)
    g.cyl("umbrella_vent_cap", M["steel"], 0.0, 0.0, _apex + 3.9, _apex + 4.9, 8.0)


def lounge_chair(f, M, lx, ly, face, cushion):
    """A low outdoor lounge chair: black aluminium frame, deep cushions."""
    g = f.sub(lx, ly, face)
    for _sx in (-33.0, 33.0):                                    # legs, not solid sides
        for _sy in (-32.0, 32.0):
            g.box("lounge_frame", M["bmetal"], _sx, _sy, 12.0, 5.0, 5.0, 20.0)
    g.slab("lounge_frame", M["bmetal"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for _s in (-1.0, 1.0):                                       # armrests on posts, open underneath
        g.slab("lounge_frame", M["bmetal"], -36.0, 36.0, _s * 31.5, _s * 38.0, 50.0, 56.0)
        for _sx in (-33.0, 33.0):
            g.box("lounge_frame", M["bmetal"], _sx, _s * 34.75, 36.0, 5.0, 5.0, 28.0)
    for _s in (-1.0, 1.0):                                       # an open back: two posts and a low rail
        g.slab("lounge_frame", M["bmetal"], -38.0, -34.0, _s * 28.0, _s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["bmetal"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M[cushion], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M[cushion], -27.0, 0.0, 54.0, 12.0, 66.0, 34.0, pitch=0.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 45.8, 46.8, 26.6)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 44.0, 2.8)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)


# ------------------------------------------------------------------ 1. patio sets at the river-level fronts
def patio_sets(clear, W, B, M, rng):
    made = umb = 0
    for side, plots, owner, prefix in ((1.0, DP.OUTER_PLOTS, "job 56", "rwl_"), (-1.0, DP.ISLAND_PLOTS, "job 57", "rwi_")):
        o = side * (W_OFF - PATIO_D)
        n_side = 0
        for pi, (a0, a1) in enumerate(plots):
            fabric = UMBRELLAS[(pi + (0 if side > 0 else 2)) % len(UMBRELLAS)]
            th = a0 + deg_for(a0, o, PATIO_PITCH * 0.6)
            k = 0
            while (a1 - th) > deg_for(th, o, PATIO_PITCH * 0.5):
                kind = ("bistro", "four", "bistro", "lounge")[(k + pi) % 4]
                res = patio_set(clear, W, B, M, th, side, kind, fabric, prefix)
                if res:
                    made += 1
                    n_side += 1
                    umb += res == 2
                k += 1
                th += deg_for(th, o, PATIO_PITCH)
        log(f"patio sets in front of {owner}'s fronts ({'outer bank' if side > 0 else 'island'}): {n_side}")
    count("patio_sets", made)
    count("umbrellas", umb)


def patio_set(clear, W, B, M, th, side, kind, fabric, owner):
    """One table set at theta, PATIO_D off the wall line. 0: skipped, 1: built, 2: built with an umbrella."""
    f0 = wall_frame(B, th, side, PATIO_D, WALK_Z)
    hx, hy = (60.0, 86.0) if kind != "lounge" else (58.0, 92.0)
    z = flat_ground(W, f0, ((0, 0), (hx - 5, hy - 5), (hx - 5, 5 - hy), (5 - hx, hy - 5), (5 - hx, 5 - hy)),
                    WALK_Z - 15.0, WALK_Z + 25.0, 3.0)
    if z is None:
        skip("patio spot: walkway not at river level, or something stands on it")
        return 0
    f = Frame(B, f0.ox, f0.oy, z, f0.yaw)
    # the front behind the spot must be there (job 56's / 57's pieces), and an open bay (folded-back glass, a doorway)
    # behind it keeps its way in clear
    long_ = 0
    front = False
    for ly in (-hy + 8.0, 0.0, hy - 8.0):
        h = face_hit(W, f, ly, 115.0, 420.0)
        if h is None or h[0] > PATIO_D + 110.0:
            long_ += 1
        if h is not None and h[1].startswith(owner):
            front = True
    if not front:
        skip("patio spot: no front of job 56 / 57 behind it (not built yet, or a wide opening)")
        return 0
    if long_ >= 2:
        skip("patio spot: in front of an open doorway")
        return 0
    why = spot_ok(clear, W, f, -hx, hx, -hy, hy, 1.0, 120.0, margin=12.0)
    if why:
        skip(f"patio spot: {reason(why)}")
        return 0
    take(f, -hx, hx, -hy, hy, 1.0, 120.0)
    weave = "weave_cream" if fabric in ("canvas_navy", "canvas_char", "canvas_green") else "weave_char"
    if kind == "bistro":
        table_round(f, M, 0.0, 0.0)
        for s in (-1.0, 1.0):
            bistro_chair(f, M, 0.0, s * 54.0, -90.0 * s, weave)
        lantern(f, M, 12.0, 8.0, 75.0)
    elif kind == "four":
        table_square(f, M, 0.0, 0.0)
        for s in (-1.0, 1.0):
            bistro_chair(f, M, 0.0, s * 56.0, -90.0 * s, weave)
            bistro_chair(f, M, s * 52.0, 0.0, 90.0 + 90.0 * s, weave)
        lantern(f, M, 14.0, 14.0, 75.0)
    else:
        cushion = "cushion_white" if fabric != "canvas_white" else "cushion_char"
        for s in (-1.0, 1.0):                     # side by side, looking out over the water
            lounge_chair(f, M, 6.0, s * 50.0, 180.0, cushion)
        side_table(f, M, -4.0, 0.0)
        lantern(f, M, -4.0, 0.0, 47.0)
        count("lounge_pairs")
        return 1
    # the umbrella goes in where nothing (a pergola, an awning, a balcony) hangs over the spot
    why = spot_ok(clear, W, f, -120.0, 120.0, -120.0, 120.0, 195.0, 262.0, margin=5.0)
    if why:
        skip("umbrella left out: something overhead (pergola, awning)")
        return 1
    take(f, -120.0, 120.0, -120.0, 120.0, 195.0, 262.0)
    umbrella(f, M, 0.0, 0.0, fabric)
    return 2


# ------------------------------------------------------------------ 2. the walls: climbing green, planters, palms
def wall_stretches(side):
    """Arcs of this side's wall line that are not building plots (job 55's terraced wall)."""
    plots = sorted(DP.OUTER_PLOTS if side > 0 else DP.ISLAND_PLOTS)
    out = []
    for i, (a0, a1) in enumerate(plots):
        b0 = a1
        b1 = plots[(i + 1) % len(plots)][0] + (360.0 if i == len(plots) - 1 else 0.0)
        if b1 - b0 > 0.5:
            out.append((b0, b1))
    return out


def faces(W, f, heights, reach=420.0):
    """{height: distance to the wall face} along the frame's +x, at each height (local z)."""
    out = {}
    for h in heights:
        d = face_dist(W, f, 0.0, h, reach)
        if d is not None:
            out[h] = d
    return out


def foot_face(W, f, half, lo=150.0, hi=300.0):
    """The wall face at the foot of the wall (35 cm up) straight ahead, if it is there across the spot's whole width
    (+-half) and where the plan puts it: an opening beside the spot (a stair's foot, a doorway) leaves it None."""
    ds = [face_dist(W, f, ly, 35.0, 420.0) for ly in (-half, 0.0, half)]
    if any(d is None or not (lo <= d <= hi) for d in ds) or max(ds) - min(ds) > 40.0:
        return None
    return ds[1]


def climbing_unit(clear, W, B, M, th, side, rng, tag):
    """A stone trough at the foot of the wall with a climbing fig up the lower and upper wall faces, and an uplight."""
    f0 = wall_frame(B, th, side, 220.0, WALK_Z)
    z = flat_ground(W, f0, ((0, 0), (150, 0), (150, -80), (150, 80)), WALK_Z - 15.0, WALK_Z + 25.0, 3.0)
    if z is None:
        skip("wall spot: walkway not at river level")
        return False
    f = Frame(B, f0.ox, f0.oy, z, f0.yaw)
    x_face = foot_face(W, f, 160.0)
    if x_face is None:
        skip("wall spot: no wall face across it (an opening, a stair's foot)")
        return False
    fc = faces(W, f, (90.0, 180.0, 250.0, 320.0, 400.0))
    fc[35.0] = x_face
    x0 = x_face - 48.0
    why = spot_ok(clear, W, f, x0, x_face - 1.5, -100.0, 100.0, 1.0, 62.0, margin=6.0)
    if why:
        skip(f"wall spot: {reason(why)}")
        return False
    take(f, x0, x_face - 1.5, -100.0, 100.0, 1.0, 62.0)
    # the trough: hollow stone walls on a floor slab, the soil left visible under an open coping ring
    f.slab("trough", M["planter"], x0, x_face - 1.5, -98.0, 98.0, 0.0, 8.0)
    f.slab("trough", M["planter"], x0, x0 + 4.0, -98.0, 98.0, 8.0, 56.0)
    f.slab("trough", M["planter"], x_face - 5.5, x_face - 1.5, -98.0, 98.0, 8.0, 56.0)
    f.slab("trough", M["planter"], x0 + 4.0, x_face - 5.5, -98.0, -94.0, 8.0, 56.0)
    f.slab("trough", M["planter"], x0 + 4.0, x_face - 5.5, 94.0, 98.0, 8.0, 56.0)
    f.slab("trough_soil", M["soil"], x0 + 4.5, x_face - 6.0, -93.5, 93.5, 50.0, 52.0)
    f.slab("trough_coping", M["granite"], x0 - 2.0, x0 + 6.0, -100.0, 100.0, 56.0, 60.0)
    f.slab("trough_coping", M["granite"], x_face - 7.5, x_face - 0.5, -100.0, 100.0, 56.0, 60.0)
    f.slab("trough_coping", M["granite"], x0 + 6.0, x_face - 7.5, -100.0, -92.0, 56.0, 60.0)
    f.slab("trough_coping", M["granite"], x0 + 6.0, x_face - 7.5, 92.0, 100.0, 56.0, 60.0)
    for i in range(5):
        s = rng.uniform(0.42, 0.55)
        f.mesh("leaf_trough", LEAF_A if i % 2 else LEAF_B, M["leaf2"], (x0 + x_face) / 2.0, -76.0 + i * 38.0,
               60.0 + rng.uniform(4, 12), yaw=rng.uniform(0, 360), s=s, sz=s * 0.75)
    # climbing fig: stems fanning up from the trough, leaf clusters on every face found, thinning with height
    hs = sorted(h for h in fc if h > 60.0 and abs(fc[h] - x_face) < 140.0)
    top = max(hs) if hs else 60.0
    for j in range(5):
        y0 = -70.0 + j * 35.0 + rng.uniform(-8, 8)
        prev = (x_face - 3.0, y0, 58.0)
        for h in hs:
            nx = fc[h] - 3.0
            ny = prev[1] + rng.uniform(-22, 22) + (y0 * 0.25)
            f.rod("vine_stem", M["stem"], prev, (nx, ny, h), 1.4)
            prev = (nx, ny, h)
    for h in [60.0] + hs:
        xf = (fc[h] if h in fc else x_face) - 4.0
        width = 105.0 - (h - 60.0) * 0.12
        n = int(14 - (h - 60.0) / 40.0)
        for _ in range(max(n, 5)):
            ly = rng.uniform(-width, width)
            lz = h + rng.uniform(-40.0, 40.0)
            if lz < 62.0 or lz > top + 30.0:
                continue
            s = rng.uniform(0.20, 0.30)
            f.mesh("vine_leaf", LEAF_A if rng.random() < 0.5 else LEAF_B, M[rng.choice(("leaf", "leaf3"))],
                   xf, ly, lz, yaw=rng.uniform(-30, 30), s=s * 0.45, sy=s, sz=s)
    # uplight: an in-ground fitting in front of the trough, grazing the wall
    lx = x0 - 22.0
    f.cyl("uplight_body", M["black"], lx, 0.0, -0.5, 1.2, 7.0)
    f.cyl("lens_uplight", M["lens"], lx, 0.0, 1.2, 1.5, 4.5)
    px, py = f.w(lx, 0.0)
    tx, ty = f.w(x_face + 30.0, 0.0)
    spot(f"wall_uplight_{tag}", (px, py, z + 4.0), (tx, ty, z + 420.0), 160.0, 28.0, 900.0)
    count("climbing_planters")
    return True


_ROUND = [None, False]           # the real lathe-turned planter mesh (or False: fall back to drums)


def round_planter():
    """SM_Lifex_RoundPlanter when it loads, else None (the palm planters fall back to stone drums)."""
    if _ROUND[1]:
        return _ROUND[0]
    _ROUND[1] = True
    _ROUND[0] = unreal.load_asset(ROUND_PLANTER) if unreal.EditorAssetLibrary.does_asset_exist(ROUND_PLANTER) else None
    if _ROUND[0] is None:
        log("round planter mesh missing: palm planters fall back to stone drums")
    return _ROUND[0]


def palm_unit(clear, W, B, M, th, side, rng, tag, palm):
    """A palm in a round stone planter against the wall, with an uplight on its trunk."""
    f0 = wall_frame(B, th, side, 220.0, WALK_Z)
    z = flat_ground(W, f0, ((0, 0), (130, 0), (100, -60), (100, 60)), WALK_Z - 15.0, WALK_Z + 25.0, 3.0)
    if z is None:
        skip("wall spot: walkway not at river level")
        return False
    f = Frame(B, f0.ox, f0.oy, z, f0.yaw)
    x_face = foot_face(W, f, 110.0)
    if x_face is None:
        skip("wall spot: no wall face across it (an opening, a stair's foot)")
        return False
    r = 62.0
    cx = x_face - r - 12.0
    why = spot_ok(clear, W, f, cx - r, cx + r, -r, r, 1.0, 70.0, margin=6.0)
    if why:
        skip(f"wall spot: {reason(why)}")
        return False
    # the crown spreads above the walkway; it must not run into the wall above, a balcony or a bridge
    why = spot_ok(clear, W, f, cx - 40.0, cx + 40.0, -40.0, 40.0, 75.0, palm["h"] * 0.8, margin=0.0)
    if why:
        skip("palm: no headroom (balcony, bridge or wall above)")
        return False
    take(f, cx - r, cx + r, -r, r, 1.0, 70.0)
    rm = round_planter()
    if rm is not None:                                        # the real lathe-turned planter, foot at z 0, lip at z 50
        rs = r / 61.0
        f.mesh("palm_planter", rm, M["planter"], cx, 0.0, 0.0, s=rs)
        f.cyl("palm_soil", M["soil"], cx, 0.0, 50.0 * rs, 52.0, r - 6.0)
        trunk_z, bed_z = 51.0, 56.0
    else:                                                     # fallback drums with a rim ring, so the soil still shows
        f.cyl("palm_planter", M["planter"], cx, 0.0, 0.0, 60.0, r)
        for k in range(12):
            am = math.radians(k * 30.0 + 15.0)
            wx, wy = f.w(cx + (r - 1.0) * math.cos(am), (r - 1.0) * math.sin(am))
            B.box("palm_planter_rim", M["granite"], wx, wy, f.oz + 64.0, 34.0, 7.0, 8.0,
                  yaw=f.yaw + k * 30.0 + 15.0 + 90.0)
        f.cyl("palm_soil", M["soil"], cx, 0.0, 60.2, 61.5, r - 4.0)
        trunk_z, bed_z = 61.0, 66.0
    f.mesh("palm", PALM, None, cx, 0.0, trunk_z, yaw=rng.uniform(0, 360), s=palm["s"])
    for k in range(3):
        s = rng.uniform(0.38, 0.5)
        a = k * 120.0 + rng.uniform(-20, 20)
        f.mesh("leaf_palm_bed", LEAF_A if k % 2 else LEAF_B, M["leaf2"], cx + 34.0 * math.cos(math.radians(a)),
               34.0 * math.sin(math.radians(a)), bed_z, yaw=rng.uniform(0, 360), s=s, sz=s * 0.7)
    lx = cx - r - 18.0
    f.cyl("uplight_body", M["black"], lx, 0.0, -0.5, 1.2, 7.0)
    f.cyl("lens_uplight", M["lens"], lx, 0.0, 1.2, 1.5, 4.5)
    px, py = f.w(lx, 0.0)
    tx, ty = f.w(cx, 0.0)
    spot(f"palm_uplight_{tag}", (px, py, z + 4.0), (tx, ty, z + palm["h"] * 0.75), 220.0, 18.0, palm["h"] + 200.0)
    count("palms")
    return True


def stage_unit(clear, W, B, M, th, side, tag):
    """A busker's spot: a small round stage against the wall, a mic stand, a stool, a monitor, a lamp post."""
    r = 115.0
    f0 = wall_frame(B, th, side, r + 30.0, WALK_Z)
    z = flat_ground(W, f0, ((0, 0), (r - 10, 0), (10 - r, 0), (0, r - 10), (0, 10 - r)),
                    WALK_Z - 15.0, WALK_Z + 25.0, 3.0)
    if z is None:
        skip("stage spot: walkway not at river level")
        return False
    f = Frame(B, f0.ox, f0.oy, z, f0.yaw)
    x_face = foot_face(W, f, r + 40.0, r + 10.0, r + 110.0)    # the frame stands r + 30 off the planned wall line
    if x_face is None:
        skip("stage spot: no wall face across it (an opening, a stair's foot)")
        return False
    why = spot_ok(clear, W, f, -r, r, -r, r, 1.0, 310.0, margin=6.0)
    if why:
        skip(f"stage spot: {reason(why)}")
        return False
    take(f, -r, r, -r, r, 1.0, 310.0)
    f.cyl("stage_body", M["granite"], 0.0, 0.0, 0.0, 16.0, r - 6.0)
    f.cyl("led_stage", M["led"], 0.0, 0.0, 12.0, 14.0, r - 5.0)
    f.cyl("stage_top", M["granite"], 0.0, 0.0, 16.2, 22.0, r)
    # mic stand: weighted base, pole, boom, microphone
    f.cyl("mic_stand", M["black"], -10.0, 0.0, 22.0, 24.0, 14.0)
    f.cyl("mic_stand", M["black"], -10.0, 0.0, 24.0, 150.0, 1.2)
    f.rod("mic_stand", M["black"], (-10.0, 0.0, 148.0), (-38.0, 0.0, 158.0), 1.2)
    f.cyl("mic_stand", M["black"], -40.0, 0.0, 155.0, 163.0, 2.2)
    # stool behind it, monitor wedge in front at the lip
    f.cyl("stage_stool", M["black"], 30.0, 10.0, 22.0, 92.0, 1.6)
    f.cyl("stage_stool", M["black"], 30.0, 10.0, 22.0, 24.0, 18.0)
    f.cyl("stage_stool", M["cushion_char"], 30.0, 10.0, 92.0, 98.0, 18.0)
    f.box("stage_monitor", M["black"], -r + 30.0, 30.0, 34.0, 32.0, 50.0, 24.0, pitch=25.0)
    f.box("stage_monitor_grille", M["bmetal"], -r + 18.0, 30.0, 34.0, 1.0, 44.0, 18.0, pitch=25.0)
    # a slim lamp post at the back of the stage with a spotlight head aimed at the performer's spot
    lx, ly = r - 22.0, r * 0.55
    f.cyl("stage_lamp_post", M["black"], lx, ly, 22.0, 24.0, 12.0)
    f.cyl("stage_lamp_post", M["black"], lx, ly, 24.0, 300.0, 2.6)
    f.rod("stage_lamp_post", M["black"], (lx, ly, 296.0), (lx - 22.0, ly - 12.0, 300.0), 2.2)
    f.cyl("stage_lamp", M["black"], lx - 26.0, ly - 14.0, 284.0, 304.0, 7.5)
    f.cyl("lens_stage", M["lens"], lx - 26.0, ly - 14.0, 283.5, 284.0, 6.0)
    px, py = f.w(lx - 26.0, ly - 14.0)
    tx, ty = f.w(-20.0, 0.0)
    spot(f"stage_spot_{tag}", (px, py, z + 282.0), (tx, ty, z + 22.0), 700.0, 30.0, 700.0)
    count("busker_stages")
    return True


def build_walls(clear, W, B, M, rng):
    palm = None
    if unreal.EditorAssetLibrary.does_asset_exist(PALM):
        sm = unreal.load_asset(PALM)
        try:
            bb = sm.get_bounding_box()
            h = max(bb.max.z - bb.min.z, 1.0)
        except Exception:  # noqa: BLE001
            h = 900.0
        s = 620.0 / h
        palm = {"s": s, "h": 620.0}
        log(f"palm mesh {PALM}: {h:.0f} cm tall, scaled {s:.2f} to 6.2 m")
    else:
        log(f"palm mesh {PALM} missing: every wall spot gets climbing green instead")
    stages = list(STAGE_NEAR)
    for side in (1.0, -1.0):
        o = side * (W_OFF - 220.0)
        # bridges and the falls stay clear; along a stair the wall line is its cheek wall, and its foot (the way out
        # onto the walkway) is found by the face traces
        walls_keep = [(b, BRIDGE_KEEP) for b in DP.BRIDGES] + ([(90.0, FALLS_KEEP)] if side > 0 else [])
        k = 0
        for a0, a1 in wall_stretches(side):
            th = a0 + deg_for(a0, o, 350.0)               # clear of the fronts' patios at either end
            while th <= a1 - deg_for(a1, o, 350.0):
                tag = f"{'o' if side > 0 else 'i'}{th % 360.0:05.1f}"
                if near_keepout(th % 360.0, side, o, kinds=walls_keep):
                    th += deg_for(th, o, 100.0)
                    continue
                # a busker stage against the wall (the stair's cheek wall) beside a chosen outer stair
                st = None
                if side > 0:
                    st = next((s for s in stages if abs(angdiff(th, s)) * cm_per_deg(th, o) < STAIR_KEEP + 450.0), None)
                if st is not None and stage_unit(clear, W, B, M, th % 360.0, side, tag):
                    stages.remove(st)
                elif k % 2 == 1 and palm is not None:
                    if not palm_unit(clear, W, B, M, th % 360.0, side, rng, tag, palm):
                        climbing_unit(clear, W, B, M, th % 360.0, side, rng, tag)
                else:
                    climbing_unit(clear, W, B, M, th % 360.0, side, rng, tag)
                k += 1
                th += deg_for(th, o, WALL_PITCH)
    if stages:
        log(f"busker stages: no clear wall spot beside the stairs at {', '.join(f'{s:.0f}' for s in stages)} degrees")


# ------------------------------------------------------------------ 3. stair landings: benches and pianos
def find_landings(W, side, th):
    """Landings of the stair at theta: [(theta_mid, length cm, z)], traced down its middle line."""
    o = side * (W_OFF + (STAIR_IN[0] + STAIR_IN[1]) / 2.0)
    step = deg_for(th, o, 8.0)
    n = int(1000.0 / 8.0)
    zs = []
    for i in range(-n, n + 1):
        t = th + i * step
        x, y = rp(t, o)
        h = W.down(x, y, G + 150.0, WALK_Z - 100.0)
        zs.append((t, h[0] if h else None))
    out = []
    run = []
    for t, z in zs + [(None, None)]:
        if z is not None and run and abs(z - run[0][1]) <= 1.5:
            run.append((t, z))
            continue
        if len(run) >= 15:
            z0 = run[0][1]
            if WALK_Z + 60.0 < z0 < G - 60.0:
                ta, tb = run[0][0], run[-1][0]
                out.append(((ta + tb) / 2.0, abs(tb - ta) * cm_per_deg(th, o), z0))
        run = [(t, z)] if z is not None else []
    return out


def landing_frame(B, side, th, z):
    """Frame on a landing's middle line, +x toward the stair's back wall (into the bank), +y along the stair."""
    o = side * (W_OFF + (STAIR_IN[0] + STAIR_IN[1]) / 2.0)
    x, y = rp(th, o)
    yaw = nyaw(th, o) if side > 0 else nyaw(th, o) + 180.0
    return Frame(B, x, y, z, yaw)


def bench_on(clear, W, B, M, f, xb, length):
    """A honed stone bench with a black steel back, its back 1.5 cm off the back wall face at local x = xb."""
    d = 50.0
    hl = length / 2.0
    why = spot_ok(clear, W, f, xb - d - 1.5, xb - 1.5, -hl, hl, 1.5, 92.0, margin=0.0)
    if why:
        return why
    take(f, xb - d - 1.5, xb - 1.5, -hl, hl, 1.5, 92.0)
    x0, x1 = xb - d - 1.5, xb - 1.5
    for s in (-1.0, 1.0):
        f.slab("bench_leg", M["stone"], x0 + 6.0, x1 - 8.0, s * (hl - 22.0) - 9.0, s * (hl - 22.0) + 9.0, 0.0, 38.0)
    f.slab("bench_seat", M["stone_pale"], x0, x1 - 4.0, -hl, hl, 38.0, 46.0)
    f.slab("led_bench", M["led"], x0 + 4.0, x0 + 8.0, -hl + 25.0, hl - 25.0, 36.5, 37.5)
    for s in (-1.0, 1.0):
        f.slab("bench_back", M["bmetal"], x1 - 4.0, x1 - 1.0, s * (hl - 12.0) - 2.0, s * (hl - 12.0) + 2.0, 46.0, 90.0)
    for zz in (62.0, 76.0, 88.0):
        f.slab("bench_back", M["bmetal"], x1 - 5.0, x1 - 2.0, -hl + 8.0, hl - 8.0, zz - 2.0, zz + 2.0)
    count("landing_benches")
    return None


def piano_on(clear, W, B, M, f, xb, length):
    """An upright piano against the back wall with its bench, keys toward the stair."""
    w = min(150.0, length - 6.0)
    hw = w / 2.0
    why = spot_ok(clear, W, f, xb - 150.0, xb - 1.5, -hw, hw, 1.5, 130.0, margin=0.0)
    if why:
        return why
    take(f, xb - 150.0, xb - 1.5, -hw, hw, 1.5, 130.0)
    x1 = xb - 1.5
    x0 = x1 - 60.0
    f.slab("piano", M["lacquer"], x0, x1, -hw, hw, 6.0, 128.0)
    f.slab("piano", M["lacquer"], x0 - 4.0, x1, -hw - 1.0, hw + 1.0, 128.0, 131.0)              # lid
    f.slab("piano", M["lacquer"], x0 - 26.0, x0, -hw + 6.0, hw - 6.0, 68.0, 76.0)             # key bed
    f.slab("piano_keys", M["ivory"], x0 - 24.0, x0 - 4.0, -hw + 10.0, hw - 10.0, 76.0, 78.0)
    f.slab("piano", M["lacquer"], x0 - 4.0, x0, -hw + 6.0, hw - 6.0, 78.0, 96.0)              # fallboard
    nk = int((w - 20.0) / 6.0)
    for i in range(nk):
        if i % 7 in (2, 6):
            continue
        ky = -hw + 13.0 + i * 6.0
        f.slab("piano_sharps", M["lacquer"], x0 - 14.0, x0 - 4.0, ky - 0.8, ky + 0.8, 78.0, 79.2)
    for s in (-1.0, 1.0):                                                                     # cheeks and toes
        f.slab("piano", M["lacquer"], x0 - 26.0, x0, s * (hw - 3.0) - 3.0, s * (hw - 3.0) + 3.0, 6.0, 78.0)
        f.slab("piano", M["lacquer"], x0 - 22.0, x0, s * (hw - 3.0) - 3.0, s * (hw - 3.0) + 3.0, 0.0, 6.0)
    f.slab("piano", M["lacquer"], x0, x1, -hw, hw, 0.0, 6.0)
    for k in (-8.0, 0.0, 8.0):
        f.box("piano_pedal", M["steel"], x0 - 5.0, k, 4.0, 10.0, 2.5, 1.2)
    # the bench
    bx0, bx1 = x0 - 80.0, x0 - 45.0
    f.slab("piano_bench", M["lacquer"], bx0, bx1, -38.0, 38.0, 44.0, 50.0)
    f.slab("piano_bench", M["cushion_char"], bx0 + 1.0, bx1 - 1.0, -37.0, 37.0, 50.0, 53.0)
    for sx in (bx0 + 3.0, bx1 - 3.0):
        for sy in (-34.0, 34.0):
            f.box("piano_bench", M["lacquer"], sx, sy, 22.0, 4.0, 4.0, 44.0)
    count("pianos")
    return None


def build_landings(clear, W, B, M):
    pianos = list(PIANO_STAIRS)
    for side, stairs in ((1.0, DP.STAIRS_OUTER), (-1.0, DP.STAIRS_ISLAND)):
        for th in stairs:
            lands = find_landings(W, side, th)
            tag = f"{'outer' if side > 0 else 'island'} stair at {th:.0f}"
            if not lands:
                log(f"{tag}: no landing found (stair not built, or not where job 55 plans it)")
                skip("stair landing not found")
                continue
            top = max(lands, key=lambda q: q[2])       # the first landing down: the outer stairs' viewing balcony
            for i, (tm, length, z) in enumerate(lands):
                f = landing_frame(B, side, tm, z)
                xb = face_dist(W, f, 0.0, 60.0, 400.0)
                if xb is None or not (100.0 <= xb <= 330.0):
                    log(f"{tag}: landing at z {z:.0f} has no back wall where it should; left empty")
                    continue
                if side > 0 and th in pianos and (tm, length, z) == top:
                    why = piano_on(clear, W, B, M, f, xb, length)
                    if why is None:
                        pianos.remove(th)
                        log(f"{tag}: an upright piano on the balcony landing (z {z:.0f}, {length:.0f} cm long)")
                        continue
                    log(f"{tag}: no piano on the balcony landing ({why}); a bench instead")
                if length < 120.0:
                    continue
                why = bench_on(clear, W, B, M, f, xb, min(140.0, length - 24.0))
                if why:
                    log(f"{tag}: no bench on the landing at z {z:.0f} ({why})")
                    skip(f"landing bench: {reason(why)}")
    if pianos:
        log(f"pianos: none placed on the stairs at {', '.join(f'{s:.0f}' for s in pianos)} degrees")


# ------------------------------------------------------------------ 4. string lights over the river
def anchor(W, th, side):
    """Where a string-light wire meets the wall face at theta (traced at STR_Z), or None."""
    pa = rp(th, side * (W_OFF - 250.0))
    pb = rp(th, side * (W_OFF + 260.0))
    h = W.hit((pa[0], pa[1], STR_Z), (pb[0], pb[1], STR_Z))
    if h is None:
        return None
    d = math.hypot(h[0] - pa[0], h[1] - pa[1])
    if not (100.0 <= d <= 450.0):          # the face is 2.5 m from the start (the shopfronts) to 3.3 m (the walls)
        return None
    return h[0], h[1], h[2], nyaw(th, side * W_OFF) + (0.0 if side > 0 else 180.0)


def build_strings(clear, W, B, M):
    anchors = []
    th = 0.25
    k = 0
    while th < 360.0:
        side = 1.0 if k % 2 == 0 else -1.0
        o = side * W_OFF
        kinds = [(b, BRIDGE_KEEP + 300.0) for b in DP.BRIDGES] + ([(90.0, FALLS_KEEP + 400.0)] if side > 0 else [])
        stairs = DP.STAIRS_OUTER if side > 0 else DP.STAIRS_ISLAND
        kinds += [(s, STAIR_KEEP - 200.0) for s in stairs]
        if near_keepout(th, side, o, kinds=kinds):
            anchors.append(None)
        else:
            a = anchor(W, th, side)
            if a is None:
                skip("string-light anchor: no wall face at the anchor height")
            anchors.append(a)
        th += STR_STEP / 2.0
        k += 1
    n_ok = n_skip = bulbs = 0
    for i in range(len(anchors)):
        a, b = anchors[i], anchors[(i + 1) % len(anchors)]
        if a is None or b is None:
            continue
        why = strand(W, B, M, a, b)
        if why:
            n_skip += 1
            skip(f"string-light strand: {why}")
            continue
        n_ok += 1
    for a in anchors:
        if a is not None:
            x, y, z, yaw = a
            fr = Frame(B, x, y, z, yaw)
            fr.slab("string_bracket", M["bmetal"], -1.0, 0.0, -6.0, 6.0, -8.0, 8.0)
            fr.rod("string_bracket", M["bmetal"], (0.0, 0.0, 0.0), (-9.0, 0.0, 0.0), 1.6)
            fr.cyl("string_bracket", M["bmetal"], -10.0, 0.0, -2.0, 2.0, 2.4)
    bulbs = placed.get("string_bulbs", 0)
    log(f"string lights: {n_ok} strands across the river ({bulbs} bulbs), {n_skip} left out "
        f"({sum(1 for a in anchors if a is not None)} anchors on the walls)")
    count("string_strands", n_ok)


def strand(W, B, M, a, b):
    """One catenary of bulbs from anchor a to anchor b (world), or why not."""
    ax, ay, az = a[0], a[1], a[2]
    bx, by, bz = b[0], b[1], b[2]
    span = math.hypot(bx - ax, by - ay)
    if span < 1500.0 or span > 5000.0:
        return "span out of range"
    sag = min(0.045 * span, (min(az, bz) - STR_CLEAR))
    if sag < 40.0:
        return "too low over the water"
    n = max(8, int(span / 52.0))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)))
    # the wire's path must be open (bridges, balconies, another job's pieces): traces between sample points,
    # leaving the 40 cm next to each wall face out
    m = 8
    for j in range(m):
        p = pts[int(j * n / m)]
        q = pts[int((j + 1) * n / m)]
        if j == 0:
            p = _toward(p, q, 40.0)
        if j == m - 1:
            q = _toward(q, p, 40.0)
        h = W.hit(p, q)
        if h is not None:
            return "crosses " + reason(h[3] or 'something solid').replace(' in the way', '')
    for j in range(n):
        world_rod(B, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j:
            x, y, z = pts[j]
            B.ell("bulb", M["bulb"], x, y, z - 4.0, 3.0, 3.0, 4.0)
            B.cyl("bulb_socket", M["black"], x, y, z - 1.5, z, 1.2)
            count("string_bulbs")
    return None


def _toward(p, q, d):
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    t = min(d / max(ln, 1.0), 0.5)
    return p[0] + dx * t, p[1] + dy * t, p[2] + dz * t


# ------------------------------------------------------------------ 5. lights under the bridges
def under_bridges(W, B, M):
    rows = []
    for th in DP.BRIDGES:                          # footbridges over the river
        pts = [rp(th, o) for o in (-660.0, -220.0, 220.0, 660.0)]
        rows.append((f"footbridge at {th:.0f} degrees", pts, RIVER_Z + 60.0, nyaw(th) + 90.0))
    xs = (INLET_X[0] + 300.0, (INLET_X[0] + INLET_X[1]) / 2.0, INLET_X[1] - 300.0)
    rows.append(("overlook bridge over the inlet", [(x, DP.FALLS_OVERLOOK_Y) for x in xs], INLET_Z + 60.0, 0.0))
    ry = (ROAD_Y[0] + ROAD_Y[1]) / 2.0
    rows.append(("road bridge over the inlet", [(x, ry) for x in xs], INLET_Z + 60.0, 0.0))
    for name, pts, z_from, yaw in rows:
        made = 0
        for i, (x, y) in enumerate(pts):
            h = W.hit((x, y, z_from), (x, y, G + 400.0))
            if h is None or not h[3].startswith(RW_OTHERS) or not (G - 250.0 <= h[2] <= G + 300.0):
                continue
            zu = h[2]
            fr = Frame(B, x, y, zu, yaw)
            fr.slab("bridge_lamp", M["black"], -40.0, 40.0, -9.0, 9.0, -6.0, -0.5)
            fr.slab("lens_bridge", M["lens"], -36.0, 36.0, -6.0, 6.0, -6.7, -6.1)
            rect_down(f"under_{name.split()[0]}_{int(x)}_{int(y)}", x, y, zu - 8.0, yaw, 80.0, 14.0, 900.0, 1400.0)
            made += 1
        if made:
            count("bridge_downlights", made)
            log(f"under the {name}: {made} warm downlights over the water")
        else:
            log(f"under the {name}: no underside found where the plan puts it (not built yet?); no lights")


# ------------------------------------------------------------------ 6. the river boats
def build_boats(clear, W, B, M):
    for th, off, heading, name in BOATS:
        done = False
        for shift in (0.0, 6.0, -6.0, 12.0, -12.0):
            t = (th + shift) % 360.0
            if any(abs(angdiff(t, b)) * cm_per_deg(t, 0.0) < 1400.0 for b in DP.BRIDGES) or \
                    abs(angdiff(t, 90.0)) * cm_per_deg(t, 0.0) < 2200.0:
                continue
            why = boat(clear, W, B, M, t, off, heading, name)
            if why is None:
                log(f"boat {name}: on the loop at {t:.0f} degrees, {off:+.0f} cm off the centreline")
                done = True
                break
            skip(f"boat spot: {why}")
        if not done:
            log(f"boat {name}: no clear water for it on the loop near {th:.0f} degrees")


def boat(clear, W, B, M, th, off, heading, name):
    x, y = rp(th, off)
    yaw = nyaw(th, off) + 90.0 * heading
    f = Frame(B, x, y, RIVER_Z, yaw)
    ln, bm = 1000.0, 280.0
    hl, hb = ln / 2.0, bm / 2.0
    # it must float: every trace over the hull reaches the water or the bed, nothing at walkway height
    for lx, ly in ((0, 0), (hl - 60, 0), (60 - hl, 0), (0, hb - 20), (0, 20 - hb)):
        px, py = f.w(lx, ly)
        h = W.down(px, py, RIVER_Z + 280.0, FLOOR_Z - 100.0)
        if h is None:
            return "no channel under it"
        if h[0] > RIVER_Z + 15.0:
            return "not open water (the channel isn't carved there, or something is in it)"
    why = spot_ok(clear, W, f, -hl - 10.0, hl + 10.0, -hb - 10.0, hb + 10.0, -40.0, 300.0, margin=30.0)
    if why:
        return reason(why)
    take(f, -hl - 10.0, hl + 10.0, -hb - 10.0, hb + 10.0, -40.0, 300.0)
    build_barge(f, M, name)
    count("boats")
    return None


def _hull(f, key, mat, hl, hb, z0, z1):
    """A rounded hull plan: a box with a half round at each end."""
    f.slab(key, mat, -(hl - hb), hl - hb, -hb, hb, z0, z1)
    f.cyl(key, mat, hl - hb, 0.0, z0, z1, hb)
    f.cyl(key, mat, -(hl - hb), 0.0, z0, z1, hb)


def _hull_rail(f, key, mat, hl, hb, z, w):
    """A rail following the hull outline: the straight sides and polygon arcs round both ends."""
    for s in (-1.0, 1.0):
        f.rod(key, mat, (-(hl - hb), s * hb, z), (hl - hb, s * hb, z), w)
    for end in (-1.0, 1.0):
        cx = end * (hl - hb)
        for k in range(8):
            a0 = -90.0 + k * 22.5
            a1 = a0 + 22.5
            p0 = (cx + end * hb * math.cos(math.radians(a0)), hb * math.sin(math.radians(a0)), z)
            p1 = (cx + end * hb * math.cos(math.radians(a1)), hb * math.sin(math.radians(a1)), z)
            f.rod(key, mat, p0, p1, w)


def build_barge(f, M, name):
    """An open tour barge, 10 m x 2.8 m, its bow at +x. z is from the water line."""
    hl, hb = 500.0, 140.0
    dk = 63.0                                                      # deck top over the water
    _hull(f, "boat_hull_low", M["hull_navy"], hl, hb, -32.0, 22.0)
    _hull(f, "boat_hull_top", M["hull_white"], hl + 1.5, hb + 1.5, 22.0, 58.0)
    _hull(f, "boat_rubrail", M["rubber"], hl + 4.0, hb + 4.0, 54.0, 60.0)
    _hull(f, "boat_stripe", M["hull_white"], hl + 2.0, hb + 2.0, 16.0, 26.0)
    _hull(f, "boat_deck", M["deck"], hl - 10.0, hb - 10.0, 58.0, dk)
    _hull_rail(f, "boat_rail", M["boat_steel"], hl - 6.0, hb - 6.0, dk + 48.0, 3.0)
    for k in range(-4, 5):                                         # rail stanchions along both sides
        for s in (-1.0, 1.0):
            f.cyl("boat_stanchion", M["boat_steel"], k * 85.0, s * (hb - 6.0), dk, dk + 48.0, 1.4)
    for end in (-1.0, 1.0):
        for a in (-45.0, 0.0, 45.0):
            ex = end * (hl - hb) + end * (hb - 6.0) * math.cos(math.radians(a))
            f.cyl("boat_stanchion", M["boat_steel"], ex, (hb - 6.0) * math.sin(math.radians(a)), dk, dk + 48.0, 1.4)
    # benches: seven rows either side of a 60 cm aisle, all facing the bow
    for r in range(7):
        bx = -300.0 + r * 92.0
        for s in (-1.0, 1.0):
            y0, y1 = s * 30.0, s * (hb - 12.0)
            ya, yb = min(y0, y1), max(y0, y1)
            f.slab("boat_bench_frame", M["boat_steel"], bx - 22.0, bx + 22.0, ya, yb, dk + 38.0, dk + 41.0)
            for ly in (ya + 4.0, yb - 4.0):
                f.box("boat_bench_frame", M["boat_steel"], bx, ly, dk + 19.0, 3.0, 3.0, 38.0)
            f.slab("boat_bench_seat", M["cloth_navy"], bx - 21.0, bx + 21.0, ya + 1.0, yb - 1.0, dk + 41.0, dk + 48.0)
            f.box("boat_bench_back", M["cloth_navy"], bx - 24.0, (ya + yb) / 2.0, dk + 66.0, 5.0, yb - ya - 2.0, 34.0,
                  pitch=-8.0)
    # helm at the stern, the pilot's seat behind it
    hx = -390.0
    f.slab("boat_helm", M["hull_white"], hx - 28.0, hx + 28.0, -35.0, 35.0, dk, dk + 92.0)
    f.box("boat_helm_screen", M["screen"], hx + 22.0, 0.0, dk + 96.0, 2.0, 46.0, 24.0, pitch=-30.0)
    f.box("boat_wheel", M["black"], hx + 34.0, -18.0, dk + 98.0, 3.0, 38.0, 38.0, pitch=-35.0)
    f.cyl("boat_pilot_seat", M["cloth_navy"], hx - 62.0, 0.0, dk + 50.0, dk + 58.0, 20.0)
    f.cyl("boat_pilot_seat", M["boat_steel"], hx - 62.0, 0.0, dk, dk + 50.0, 3.0)
    # canopy on six posts, following the hull's plan, with a warm LED edge and a run of bulbs
    ch = dk + 215.0
    for px in (-330.0, 0.0, 330.0):
        for s in (-1.0, 1.0):
            f.cyl("boat_canopy_post", M["boat_steel"], px, s * (hb - 14.0), dk, ch, 2.4)
    _hull(f, "boat_canopy", M["canvas_cream"], 445.0, hb + 4.0, ch, ch + 6.0)
    _hull(f, "boat_canopy_frame", M["boat_steel"], 440.0, hb, ch - 4.0, ch)
    for s in (-1.0, 1.0):
        f.slab("led_boat", M["led"], -300.0, 300.0, s * (hb - 2.0) - 1.5, s * (hb - 2.0) + 1.5, ch - 6.0, ch - 4.0)
        f.slab("boat_valance", M["canvas_cream"], -305.0, 305.0, s * (hb + 4.0) - 0.8, s * (hb + 4.0) + 0.8,
               ch - 16.0, ch)
        for k in range(16):
            f.ell("bulb", M["bulb"], -300.0 + k * 40.0, s * (hb - 8.0), ch - 12.0, 2.6, 2.6, 3.4)
    # navigation lights, fenders
    f.ell("nav_light", M["nav_red"], hl - 70.0, hb - 2.0, dk + 54.0, 3.0, 3.0, 3.0)        # port (left of the bow)
    f.ell("nav_light", M["nav_green"], hl - 70.0, -hb + 2.0, dk + 54.0, 3.0, 3.0, 3.0)     # starboard
    f.cyl("nav_mast", M["boat_steel"], -hl + 30.0, 0.0, dk, dk + 120.0, 1.6)
    f.ell("nav_light", M["nav_white"], -hl + 30.0, 0.0, dk + 124.0, 3.2, 3.2, 3.2)
    for k in (-250.0, 0.0, 250.0):
        for s in (-1.0, 1.0):
            f.cyl("boat_fender", M["hull_white"], k, s * (hb + 10.0), 14.0, 50.0, 9.0)
    for s in (-1.0, 1.0):                                       # the name on each bow, facing out
        f.text(f"boat_{name.lower()}_{'p' if s > 0 else 's'}", name, hl - 150.0, s * (hb + 2.0), 40.0, 90.0 * s,
               20.0, WHITE_TEXT)
    px, py = f.w(0.0, 0.0)
    point_light(f"boat_{name.lower()}", px, py, f.oz + ch - 30.0, 60.0, 700.0)


# ------------------------------------------------------------------ 7. uplights on the other jobs' trees
def tree_uplights(clear, W, B, M):
    """The other River Walk jobs' trees: their plant boxes grouped into trees, an uplight at the foot of each."""
    cells = {}
    for i, (b, lb) in enumerate(clear.boxes):
        if b is None or not lb.startswith(RW_OTHERS) or not clear._is_veg(i):
            continue
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        if not in_site(cx, cy):
            continue
        cells.setdefault((int(cx // 200.0), int(cy // 200.0)), []).append(b)
    trees = []
    for key, bs in cells.items():
        z0, z1 = min(b[4] for b in bs), max(b[5] for b in bs)
        if z1 - z0 < 300.0:
            continue                                            # shrubs and planters, not trees
        low = min(bs, key=lambda b: b[4])
        trees.append(((low[0] + low[1]) / 2.0, (low[2] + low[3]) / 2.0, z0, z1))
    # one tree can spill over two cells: keep the tallest of any group closer than 2.5 m
    trees.sort(key=lambda t: -(t[3] - t[2]))
    kept = []
    for t in trees:
        if all(math.hypot(t[0] - q[0], t[1] - q[1]) >= 250.0 for q in kept):
            kept.append(t)
    trees = kept
    made = 0
    for x, y, z0, z1 in trees:
        # the fitting goes 60 cm from the trunk, on the side toward the loop's centre line (the walk or the plaza)
        a = math.atan2(DP.LOOP_C[1] - y, DP.LOOP_C[0] - x)
        px, py = x + 60.0 * math.cos(a), y + 60.0 * math.sin(a)
        h = W.down(px, py, z0 + 120.0, z0 - 120.0)
        if h is None or abs(h[0] - z0) > 80.0:
            skip("tree uplight: no ground at the tree's foot")
            continue
        fr = Frame(B, px, py, h[0], 0.0)
        o = (px, py, 0.0, 9.0, 9.0, h[0], h[0] + 3.0)
        if own_clash(o):
            skip("tree uplight: one of this run's own pieces is there")
            continue
        OWN.append(o)
        fr.cyl("uplight_body", M["black"], 0.0, 0.0, -0.5, 1.2, 7.0)
        fr.cyl("lens_uplight", M["lens"], 0.0, 0.0, 1.2, 1.5, 4.5)
        if spot(f"tree_uplight_{made}", (px, py, h[0] + 4.0), (x, y, z0 + (z1 - z0) * 0.7), 200.0, 20.0,
                z1 - z0 + 300.0):
            made += 1
    count("tree_uplights", made)
    log(f"trees: {len(trees)} trees of the other River Walk jobs found, {made} uplit")


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    others = {}
    for a in ea.get_all_level_actors():
        lb = a.get_actor_label()
        for p in RW_OTHERS:
            if lb.startswith(p):
                others[p] = others.get(p, 0) + 1
    log("the River Walk jobs in the level: " + (", ".join(f"{p}* {n}" for p, n in sorted(others.items())) or "none"))
    for p, job in (("rwb_", "55 rw_banks"), ("rwl_", "56 rw_lounges"), ("rwi_", "57 rw_island")):
        if p not in others:
            log(f"note: nothing of job {job} in the level yet; its part of the River Walk gets nothing from this run")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    W = World(clear)
    M = build_materials()
    B = Batch()
    rng = random.Random(58)
    for name, fn in (("patio sets", lambda: patio_sets(clear, W, B, M, rng)),
                     ("stair landings", lambda: build_landings(clear, W, B, M)),
                     ("walls", lambda: build_walls(clear, W, B, M, rng)),
                     ("boats", lambda: build_boats(clear, W, B, M)),
                     ("string lights", lambda: build_strings(clear, W, B, M)),
                     ("bridge lights", lambda: under_bridges(W, B, M)),
                     ("tree uplights", lambda: tree_uplights(clear, W, B, M))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the {name}: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    spawn_texts()
    log(f"lights: {LIGHTS['spot']} spotlights, {LIGHTS['rect']} rect lights, {LIGHTS['point']} point lights, "
        f"no shadows; {W.n} traces")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(placed.items())))
    if SKIPS:
        log("left out (and why): " + "; ".join(f"{k} x{v}" for k, v in sorted(SKIPS.items(), key=lambda kv: -kv[1])))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("RWLIFE " + " | ".join(L)[-1500:])
