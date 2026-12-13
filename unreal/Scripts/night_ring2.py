"""night_ring2: night lights for ring 2 (job 337 of the office swarm).

SWARM.md job table, row 337, word for word:
"| 337 | `night_ring2` | Night lights for ring 2: string lights over patios, uplit palms and trees, lit pool
edges, lanterns, warm window glow on hangout spots | `nl337x_` | `City/Night/Ring2` |  | open |"

SWARM.md, "Wonders and night lights (327-338, Dec 13): add-only", the parts that bind this job, word for word:
"Same rules as every city job: add only (never tear out, move or re-material a built piece), every spot checked with
`Scripts/city_clear.py`, real-looking pieces only, no real brands, the self-review passes and a cross-check from
another AI family. No final pass."
"- **332-338 `night_<area>`:** lights for the hangout spots in that area: festoon strings between posts or buildings
over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and water features, lanterns on
paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Area = the districts in
`district_plan.DISTRICTS` named in the row (downtown = `business`; ring 2 = arts, northwest, uptown, neighborhoods,
oldtown, sports, gardens, techpark, hillside, wellness; ...). Lights cast no shadows, and each job places at most 150
real light actors; the rest is emissive."

What this builds, and where (label prefix nl337x_, folder City/Night/Ring2):
- In each of the ten districts the row names (arts, northwest, uptown, neighborhoods, oldtown, sports, gardens,
  techpark, hillside, wellness), up to MAX_PLACES places of night light, on top of what is already built:
  * festoon strings: a pair of slim dark posts with glowing finial bulbs, a sagging wire between them and warm
    emissive bulbs every ~0.9 m (no light actor of its own);
  * lanterns: slim dark posts with a warm glass lantern head;
  * a warm spill light over each place (the "warm window glow", a shadowless point light);
  * uplights at the foot of palms and trees (a small steel can with a lit lens, plus a shadowless spot light);
  * lit pool edges: short emissive strips on the coping beside nearby pool / water actors.
- Hangout spots are found at run time: the hangout layer's own actors (ring 1: hartx_, hnwx_, hupx_, hnbx_; ring 2:
  hotx_, hspx_, hgdx_, htpx_, hhlx_, hwlx_, from rows 272-281) give the places (their point lights and name signs
  carry real locations); the district centre and then block centres are fallbacks so a district with no hangout build
  yet still gets its plaza lit. Everything is checked with city_clear.Clearance before it is placed, skipped and
  logged when blocked, and every piece stays inside its district (on a block or its sidewalk, never in a traffic
  lane).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with nl337x_, and nothing else. It hides
  nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales or re-materials another job's
  actor. It never loads, opens or saves the level.
- Engine shapes and existing materials only (RULES: "build from engine shapes and the existing materials"), placed
  by instancing: one InstancedStaticMeshComponent actor per part across the whole job, plus the light actors.
- Materials are existing assets, loaded before anything is destroyed, so a missing one stops the run with the old
  build intact. No people, no real brands.
- Every real light casts no shadows; at most LIGHT_BUDGET (140, under the brief's 150) are placed. Bulbs, lantern
  glass, lenses and strips are emissive materials, not lights.

Run in the live editor (PC session only):
    py "Scripts/night_ring2.py"
Log: night_ring2.txt next to this script.

Photoreal pass (job 449, pass_night_ring2_r): edits this script in place, same prefix nl337x_, same folder
City/Night/Ring2. Every piece stays at the spot the district pass chose for it, and every light actor keeps its
position and aim: only the fixtures' detail and materials, the claim boxes and the lights' intensity and cone
change.
What changed:
  1. P1: the in-ground uplight cans and the pool-edge strips were clearance-checked but never claimed, so a later
     piece of this same run could land on them. Both are claimed now, and the claim boxes are sized to the fixtures
     (POST_HALF, LANT_HALF, CAN_HALF, STRIP_HALF).
  2. P1: the festoon wire's pitch sign was inverted, so each segment tilted the wrong way across the span instead of
     following the sag; it is now correct.
  3. P1: the post and lantern bases floated 0.5 cm over the paving; every base is now bedded 2 cm into it.
  4. P2: the festoon post is a turned cast base (flange, body, waist, cap), a tapered pole with a mid collar, a top
     collar, a hook stub, an eyelet the wire ties through and a finial bulb.
  5. P2: the lantern is a turned cast base, a slim pole with collars, a warm glass head with a lit bulb inside and
     four cage bars, a bottom ring, a stepped drip cap and a finial.
  6. P2: festoon bulbs were bare 9 cm spheres every 2.2 m; now a steel socket and a 5.6 cm bulb every 0.9 m, so the
     strand reads as string lights.
  7. P2: the in-ground uplight can got a steel trim ring; the pool-edge strip is now a recessed linear fixture (a
     dark housing under an emissive lens).
  8. P2: materials that read at night - M_Lifex_PoleCollar for the collars, M_Lifex_BulbWarm for the bulbs inside
     the glass. All existing assets on main; none created.
  9. P2: light levels now match the districts' own night lighting (patio spill 140 cd, uplight spots 260 cd in a 28
     degree cone), every one still shadowless and inside the 150 cap.
No new assets, no new level edits, no people, no brands. The Content kit has no lantern, festoon or uplight mesh
(the LampX set is one street lamp), so the fixtures are turned assemblies of the engine primitives, as the 448 pass
on night_r3_lights did.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "nl337x_"
FOLDER = "City/Night/Ring2"
MAX_PLACES = 6           # lit places per district
MAX_ANCHORS = 10         # anchors tried per district
LIGHT_BUDGET = 140       # real light actors for the whole job (the brief caps it at 150)
DIST_LIGHT_CAP = 14      # real light actors per district
POST_HALF = 12.0         # claim half-width of a festoon post (its 20 cm base flange + 2)
LANT_HALF = 11.0         # claim half-width of a lantern (its 18 cm base flange + 2)
CAN_HALF = 10.0          # claim half-width of an in-ground uplight can (its 17 cm trim ring + 1)
STRIP_HALF = 92.0        # claim half-length of a pool-edge strip (its 180 cm lens + 2)

# district_plan key, the hangout layer's label prefix (SWARM rows 272-281), outskirts_plan district key
DISTRICTS = [
    ("arts", "hartx_", "west"),
    ("northwest", "hnwx_", "northwest"),
    ("uptown", "hupx_", "north"),
    ("neighborhoods", "hnbx_", "southwest"),
    ("oldtown", "hotx_", "oldtown"),
    ("sports", "hspx_", "sports"),
    ("gardens", "hgdx_", "gardens"),
    ("techpark", "htpx_", "techpark"),
    ("hillside", "hhlx_", "hillside"),
    ("wellness", "hwlx_", "wellness"),
]

# Existing materials only. Every path was checked against unreal/Content on this branch; a missing one stops the
# run before anything is destroyed (RULES checklist item 8).
MATS = {
    "dark": ["/Game/City/StreetLife/M_Lifex_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "collar": ["/Game/City/StreetLife/M_Lifex_PoleCollar", "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "lens": ["/Game/City/StreetLife/M_Lifex_UplightLens"],
    "glow": ["/Game/City/Plazas/M_PLZ_Glow"],
}

SHAPES = {
    "cyl": "/Engine/BasicShapes/Cylinder",
    "sph": "/Engine/BasicShapes/Sphere",
    "cube": "/Engine/BasicShapes/Cube",
}

# part key -> (engine shape, material key). One ISM actor per part across the whole job.
PARTS = {
    "post": ("cyl", "dark"),
    "post_base": ("cyl", "dark"),
    "collar": ("cyl", "collar"),
    "finial": ("sph", "bulb"),
    "bulb": ("sph", "bulb"),
    "socket": ("cyl", "steel"),
    "wire": ("cyl", "wire"),
    "lantern_post": ("cyl", "dark"),
    "lantern_glass": ("cyl", "lantern"),
    "lantern_cap": ("cyl", "dark"),
    "lantern_bulb": ("sph", "bulb"),
    "uplight": ("cyl", "steel"),
    "uplight_lens": ("cyl", "lens"),
    "strip": ("cube", "glow"),
    "strip_base": ("cube", "dark"),
}
NO_SHADOW = ("finial", "bulb", "socket", "wire", "lantern_glass", "lantern_bulb", "uplight_lens", "strip")

LOG = []
COUNT = {}
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        for path in paths:
            mat = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
            if mat is not None:
                M[key] = mat
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ instancing (the hangout layer's recipe)
_SDS = [None]
_FLAGGED = set()
_SHAPE_MESH = {}


def shape_mesh(path):
    if path not in _SHAPE_MESH:
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"engine shape missing: {path}")
        _SHAPE_MESH[path] = sm
    return _SHAPE_MESH[path]


def _flag_ism(mat):
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is None or base.get_path_name() in _FLAGGED:
        return
    _FLAGGED.add(base.get_path_name())
    try:
        unreal.MaterialEditingLibrary.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one engine shape and material (an InstancedStaticMeshComponent)."""
    sm = shape_mesh(mesh_path)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _SDS[0] is None:
        _SDS[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _SDS[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                           new_class=unreal.InstancedStaticMeshComponent,
                                                           blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    _flag_ism(mat)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def spawn_light(kind, label, x, y, z, cd, radius, rgb, yaw=0.0, cone=0.0):
    """A shadowless light actor. kind 'point' (spill / window glow) or 'spot' (uplight, aimed up a trunk)."""
    if kind == "spot":
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=76.0, yaw=yaw))
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.5)
    else:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


# ------------------------------------------------------------------ transforms
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ piece helpers (cm, the engine primitives' sizes)
def cyl(b, key, x, y, z0, z1, r, ry=None, yaw=0.0):
    """A vertical cylinder from z0 to z1 with radius r cm (the engine cylinder is 100 tall, centred)."""
    h = z1 - z0
    ry = r if ry is None else ry
    if h < 0.3 or r < 0.3 or ry < 0.3:
        return
    b.mesh(key, x, y, (z0 + z1) / 2.0, yaw=yaw, sx=r / 50.0, sy=ry / 50.0, sz=h / 100.0)


def box(b, key, x, y, zc, sx, sy, sz, yaw=0.0):
    """A box sx by sy by sz cm centred at zc (the engine cube is 100 cm across, centred)."""
    if min(sx, sy, sz) < 0.5:
        return
    b.mesh(key, x, y, zc, yaw=yaw, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0)


def sph(b, key, x, y, zc, r):
    """A sphere of radius r cm centred at zc (the engine sphere is 100 cm across, centred)."""
    if r < 0.3:
        return
    b.mesh(key, x, y, zc, sx=r / 50.0, sy=r / 50.0, sz=r / 50.0)


class Batch:
    """Queues instances of the parts (key -> transforms) and the light actors; flush() makes one ISM actor per
    part across the whole job and spawns the lights."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in PARTS:
            raise KeyError(f"part {key!r} is not in PARTS")
        self.q.setdefault(key, []).append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def seg(self, p0, p1, r):
        """A thin cylinder stretched between two world points (the festoon wire)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r <= 0.0:
            return
        # the engine cylinder's long axis is +z: pitch it by acos(dz/ln) so +z turns onto the segment's direction
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.mesh("wire", (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                  yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0)

    def light(self, kind, label, x, y, z, cd, radius, rgb, yaw=0.0, cone=0.0):
        self.lights.append((kind, label, x, y, z, cd, radius, rgb, yaw, cone))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights += other.lights

    def flush(self):
        n = 0
        for key in sorted(self.q):
            shape, mk = PARTS[key]
            ts = self.q[key]
            ism_actor(key, SHAPES[shape], M[mk], ts, key not in NO_SHADOW)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} ISM actors")
        for light in self.lights:
            spawn_light(*light)
        log(f"spawned {len(self.lights)} light actors")
        self.q, self.lights = {}, []


class Budget:
    """Real light actors: the job's cap and a per-district cap."""

    def __init__(self):
        self.used = 0
        self.dist = 0

    def new_district(self):
        self.dist = 0

    def take(self):
        if self.used >= LIGHT_BUDGET or self.dist >= DIST_LIGHT_CAP:
            return False
        self.used += 1
        self.dist += 1
        return True


# ------------------------------------------------------------------ areas and anchors
BLOCKS = []      # the current district's block rects, set in run()


def inside(rect, x, y, m=0.0):
    return rect[0] + m <= x <= rect[1] - m and rect[2] + m <= y <= rect[3] - m


def near_block(x, y, keep=500.0):
    """True on a block or its sidewalk (5 m), False in the street's carriageway or a junction: a post never
    stands in a traffic lane (roads are surfaces, so Clearance alone would not stop it)."""
    return any(b[0] - keep <= x <= b[1] + keep and b[2] - keep <= y <= b[3] + keep for b in BLOCKS)


OP_KEY = {"arts": "west", "northwest": "northwest", "uptown": "north", "neighborhoods": "southwest",
          "oldtown": "oldtown", "sports": "sports", "gardens": "gardens", "techpark": "techpark",
          "hillside": "hillside", "wellness": "wellness"}


def district_rect(opkey):
    blocks = [OP.block(bl) for bl in OP.district_blocks(opkey)]
    return (min(b[0] for b in blocks), max(b[1] for b in blocks),
            min(b[2] for b in blocks), max(b[3] for b in blocks))


def cluster(pts, radius):
    """Greedy clusters of 2D points; returns their centres, sorted for a deterministic run."""
    out = []
    for x, y in sorted(pts):
        for c in out:
            if math.hypot(x - c[0], y - c[1]) < radius:
                c[2] += 1
                c[0] += (x - c[0]) / c[2]
                c[1] += (y - c[1]) / c[2]
                break
        else:
            out.append([x, y, 1])
    out.sort(key=lambda c: (round(c[1]), round(c[0])))
    return [(c[0], c[1]) for c in out]


def hang_points():
    """Where the hangout layer's actors really stand, per prefix: point lights and name signs carry real
    locations; ISM holders sit at the origin (their instances hold the pieces) and are ignored."""
    out = {}
    prefixes = {prefix for _k, prefix, _o in DISTRICTS}
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        pre = next((p for p in prefixes if lab.startswith(p)), None)
        if pre is None:
            continue
        loc = a.get_actor_location()
        if abs(loc.x) < 200.0 and abs(loc.y) < 200.0 and abs(loc.z) < 200.0:
            continue
        out.setdefault(pre, []).append((loc.x, loc.y))
    return out


def anchors_for(key, prefix, hang):
    """Hangout places first, then the district centre; block centres only when a district has no hangout build
    yet, so a lit post never lands in a random empty lot."""
    centre = DP.DISTRICTS[key]["centre"]
    out = cluster(hang.get(prefix, []), 2500.0)
    has_hang = bool(out)
    if all(math.hypot(x - centre[0], y - centre[1]) > 3000.0 for x, y in out):
        out.append(centre)
    if has_hang:
        return out[:MAX_ANCHORS]
    for bl in sorted(OP.district_blocks(OP_KEY[key]), key=OP.seed):
        if len(out) >= MAX_ANCHORS:
            break
        x0, x1, y0, y1 = OP.block(bl)
        bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if all(math.hypot(bx - x, by - y) > 4500.0 for x, y in out):
            out.append((bx, by))
    return out[:MAX_ANCHORS]


# ------------------------------------------------------------------ what is already there (read only)
def vegetation(clear):
    """Every vegetation instance box the clearance scan collected, as (cx, cy, bottom z), clustered ~2 m so one
    plant is one point. Read only: nothing is touched."""
    pts = []
    for i, ref in enumerate(clear.refs):
        if ref is None or len(ref) < 4 or not ref[3]:
            continue
        box = clear.boxes[i][0]
        if box is None:
            continue
        pts.append(((box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0, box[4]))
    out = []
    for x, y, z in sorted(pts):
        for c in out:
            if math.hypot(x - c[0], y - c[1]) < 220.0:
                c[2] = min(c[2], z)
                break
        else:
            out.append([x, y, z])
    return out


WATER_WORDS = ("water", "pool", "lagoon", "pond", "fountain", "river", "lake", "bath", "canal")


def water_boxes():
    """Thin boxes of water-material meshes across the level (pools, ponds, lagoons, fountains). Read only."""
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label().lower()
        if not any(w in lab for w in WATER_WORDS):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            if not _is_water(lab, c):
                continue
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                           max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                    if box[5] - box[4] <= 150.0:
                        out.append(box)
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                if box[5] - box[4] <= 150.0:
                    out.append(box)
    return out


def _is_water(lab, comp):
    if "water" in lab:
        return True
    try:
        m = comp.get_material(0)
    except Exception:  # noqa: BLE001
        return False
    return m is not None and "water" in m.get_name().lower()


# ------------------------------------------------------------------ the light pieces
def add_post(b, x, y, z):
    """A slim dark festoon post: a turned cast base (flange, body, waist, cap), a tapered pole with a mid collar,
    a top collar, a hook stub, an eyelet the wire ties through and a warm finial bulb."""
    cyl(b, "post_base", x, y, z - 2.0, z + 4.0, 10.0)       # cast flange, bedded into the paving
    cyl(b, "post_base", x, y, z + 4.0, z + 16.0, 7.0)       # base body
    cyl(b, "post_base", x, y, z + 16.0, z + 22.0, 5.0)      # waist
    cyl(b, "post_base", x, y, z + 22.0, z + 28.0, 6.6)      # base cap
    cyl(b, "post", x, y, z + 26.0, z + 218.0, 3.0)          # lower pole
    cyl(b, "post", x, y, z + 218.0, z + 408.0, 2.6)         # upper pole, slimmer
    cyl(b, "collar", x, y, z + 216.0, z + 220.0, 3.6)       # mid collar covers the taper step
    cyl(b, "collar", x, y, z + 400.0, z + 408.0, 4.4)       # top collar
    cyl(b, "post_base", x, y, z + 408.0, z + 414.0, 1.8)    # hook stub
    cyl(b, "collar", x, y, z + 412.0, z + 416.0, 3.6)       # eyelet ring (the wire ties through it)
    sph(b, "finial", x, y, z + 418.0, 2.2)
    bump("festoon posts")


def add_lantern(b, x, y, z):
    """A slim dark lantern post: a turned cast base, a slim pole with collars, a warm glass head with a lit bulb
    inside and four cage bars, a bottom ring, a stepped drip cap and a finial."""
    cyl(b, "post_base", x, y, z - 2.0, z + 4.0, 9.0)        # cast flange, bedded into the paving
    cyl(b, "post_base", x, y, z + 4.0, z + 14.0, 6.4)       # base body
    cyl(b, "post_base", x, y, z + 14.0, z + 20.0, 4.6)      # waist
    cyl(b, "post_base", x, y, z + 20.0, z + 26.0, 6.0)      # base cap
    cyl(b, "lantern_post", x, y, z + 24.0, z + 132.0, 2.6)  # lower pole
    cyl(b, "lantern_post", x, y, z + 132.0, z + 250.0, 2.2)  # upper pole, slimmer
    cyl(b, "collar", x, y, z + 128.0, z + 132.0, 3.2)       # mid collar covers the taper step
    cyl(b, "collar", x, y, z + 244.0, z + 252.0, 4.0)
    cyl(b, "lantern_cap", x, y, z + 250.0, z + 254.0, 8.6)  # bottom ring of the head
    cyl(b, "lantern_glass", x, y, z + 253.5, z + 286.0, 7.4)
    sph(b, "lantern_bulb", x, y, z + 270.0, 2.9)            # the lit bulb inside the glass
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        box(b, "lantern_cap", x + math.cos(a) * 7.6, y + math.sin(a) * 7.6, z + 270.0, 1.4, 1.4, 34.0)
    cyl(b, "lantern_cap", x, y, z + 285.5, z + 290.0, 9.0)  # drip cap
    cyl(b, "lantern_cap", x, y, z + 290.0, z + 294.0, 7.4)
    cyl(b, "lantern_cap", x, y, z + 294.0, z + 297.0, 5.2)
    sph(b, "finial", x, y, z + 298.8, 2.2)
    bump("lanterns")


def add_uplight(b, x, y, z):
    """A small steel in-ground can with a trim ring and a lit lens, aimed at a plant."""
    cyl(b, "uplight", x, y, z - 2.0, z + 10.0, 7.2)
    cyl(b, "uplight", x, y, z + 9.5, z + 11.5, 8.4)         # trim ring
    cyl(b, "uplight_lens", x, y, z + 11.0, z + 13.5, 5.8)
    bump("uplights")


def add_strip(b, x, y, z, yaw, length=180.0):
    """A recessed linear fixture on the coping (pool edge, water feature): a slim dark housing under an emissive
    lens, sitting on the surface."""
    box(b, "strip_base", x, y, z + 0.6, length, 6.0, 1.2, yaw=yaw)
    box(b, "strip", x, y, z + 1.75, length, 4.0, 1.3, yaw=yaw)
    bump("glow strips")


def add_festoon(b, p0, p1, sag=70.0, step=90.0):
    """A sagging wire between two attach points with a steel socket and a warm emissive bulb every ~0.9 m."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t,
                    p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.seg(a, c, 0.45)
    yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    for p in pts[1:-1]:
        b.mesh("socket", p[0], p[1], p[2] - 4.0, yaw=yaw, sx=0.024, sy=0.024, sz=0.07)
        b.mesh("bulb", p[0], p[1], p[2] - 10.0, yaw=yaw, sx=0.056, sy=0.056, sz=0.07)
    bump("festoon bulbs", max(0, len(pts) - 2))
    bump("festoon spans")


# ------------------------------------------------------------------ placement checks
def post_spot(clear, x, y, what):
    if not near_block(x, y):
        return None
    z = clear.ground(x, y)
    if z is None:
        return None
    if not clear.is_clear(x - POST_HALF, x + POST_HALF, y - POST_HALF, y + POST_HALF, z + 2.0, z + 425.0,
                          what=what):
        return None
    return z


def span_ok(clear, p0, p1, sag):
    """The hanging wire's corridor (bulbs under it) is clear along the whole span."""
    n = 8
    for i in range(1, n):
        t = i / float(n)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)
        if not clear.is_clear(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z - 95.0, z + 15.0, margin=25.0):
            return False
    return True


# ------------------------------------------------------------------ sub-kits (each fills a local Batch or nothing)
def try_festoon(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    for radius in (650.0, 850.0):
        for k in range(8):
            ang = k * 45.0
            x1, y1 = rel(ax, ay, ang, radius, 0.0)
            x2, y2 = rel(ax, ay, ang + 90.0, radius, 0.0)
            if not (inside(rect, x1, y1, 100.0) and inside(rect, x2, y2, 100.0)):
                continue
            z1 = post_spot(clear, x1, y1, f"festoon post at {slug}")
            if z1 is None:
                continue
            z2 = post_spot(clear, x2, y2, f"festoon post at {slug}")
            if z2 is None or abs(z1 - z2) > 150.0:
                continue
            p0, p1 = (x1, y1, z1 + 415.0), (x2, y2, z2 + 415.0)
            if not span_ok(clear, p0, p1, 70.0):
                continue
            add_post(b, x1, y1, z1)
            add_post(b, x2, y2, z2)
            add_festoon(b, p0, p1)
            clear.claim(x1 - POST_HALF, x1 + POST_HALF, y1 - POST_HALF, y1 + POST_HALF, z1, z1 + 425.0)
            clear.claim(x2 - POST_HALF, x2 + POST_HALF, y2 - POST_HALF, y2 + POST_HALF, z2, z2 + 425.0)
            log(f"  festoon string at {slug}: 2 posts, span {math.hypot(x2 - x1, y2 - y1):.0f} cm")
            return 1
    return 0


def try_lanterns(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    placed = 0
    for k in range(8):
        if placed >= 2:
            break
        ang = k * 45.0
        for radius in (350.0, 550.0, 800.0):
            x, y = rel(ax, ay, ang, radius, 0.0)
            if not inside(rect, x, y, 100.0) or not near_block(x, y):
                continue
            z = clear.ground(x, y)
            if z is None:
                continue
            if not clear.is_clear(x - LANT_HALF, x + LANT_HALF, y - LANT_HALF, y + LANT_HALF, z + 2.0, z + 310.0,
                                 margin=30.0, what=f"lantern at {slug}"):
                continue
            add_lantern(b, x, y, z)
            clear.claim(x - LANT_HALF, x + LANT_HALF, y - LANT_HALF, y + LANT_HALF, z, z + 310.0)
            placed += 1
            break
    return placed


def try_spill(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """The warm window-glow over the place: one shadowless point light at 3.3 m."""
    spots = [(ax, ay)]
    for radius in (350.0, 650.0):
        for k in range(8):
            spots.append(rel(ax, ay, k * 45.0, radius, 0.0))
    for x, y in spots:
        if not inside(rect, x, y, 100.0) or not near_block(x, y):
            continue
        z = clear.ground(x, y)
        if z is None:
            continue
        if not clear.is_clear(x - 25.0, x + 25.0, y - 25.0, y + 25.0, z + 280.0, z + 380.0,
                             margin=30.0, what=f"spill light at {slug}"):
            continue
        if not budget.take():
            return 0
        b.light("point", f"spill_{slug}_{budget.used}", x, y, z + 330.0, 140.0, 1100.0, (255, 205, 152))
        return 1
    return 0


def try_uplight(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    near = sorted((math.hypot(vx - ax, vy - ay), vx, vy) for vx, vy, _vz in veg if inside(rect, vx, vy))
    for dist, tx, ty in near[:3]:
        if dist > 1600.0:
            break
        for k in range(8):
            ang = k * 45.0
            for radius in (130.0, 220.0, 340.0):
                x, y = rel(tx, ty, ang, radius, 0.0)
                if not inside(rect, x, y, 100.0) or not near_block(x, y):
                    continue
                if any(math.hypot(x - dx, y - dy) < 200.0 for dx, dy in taken):
                    continue
                z = clear.ground(x, y)
                if z is None:
                    continue
                if not clear.is_clear(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z + 2.0, z + 35.0,
                                     margin=25.0, what=f"uplight at {slug}"):
                    continue
                add_uplight(b, x, y, z)
                clear.claim(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z, z + 20.0)
                if budget.take():
                    b.light("spot", f"up_{slug}_{budget.used}", x, y, z + 18.0, 260.0, 1200.0,
                            (255, 196, 130), yaw=math.degrees(math.atan2(ty - y, tx - x)), cone=28.0)
                taken.append((x, y))
                return 1
    return 0


def try_pool_edges(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """Short emissive strips on the coping beside a pool / water feature near the place."""
    placed = 0
    for w in waters:
        if placed >= 4:
            break
        cx, cy = (w[0] + w[1]) / 2.0, (w[2] + w[3]) / 2.0
        if not inside(rect, cx, cy) or math.hypot(cx - ax, cy - ay) > 4000.0:
            continue
        top = w[5]
        along_x = (w[1] - w[0]) >= (w[3] - w[2])
        for side in (-1.0, 1.0):
            for f in (0.25, 0.5, 0.75):
                if placed >= 4:
                    break
                if along_x:
                    x, y = w[0] + (w[1] - w[0]) * f, (w[3] + 45.0) if side > 0 else (w[2] - 45.0)
                else:
                    x, y = (w[1] + 45.0) if side > 0 else (w[0] - 45.0), w[2] + (w[3] - w[2]) * f
                if not inside(rect, x, y, 100.0) or not near_block(x, y, 800.0):
                    continue
                if any(math.hypot(x - dx, y - dy) < 200.0 for dx, dy in taken):
                    continue
                z = clear.ground(x, y)
                if z is None or z < top - 120.0 or z > top + 120.0:
                    continue
                if along_x:
                    ok = clear.is_clear(x - STRIP_HALF, x + STRIP_HALF, y - 3.0, y + 3.0, z + 0.2, z + 4.2,
                                        margin=10.0, what=f"pool edge at {slug}")
                else:
                    ok = clear.is_clear(x - 3.0, x + 3.0, y - STRIP_HALF, y + STRIP_HALF, z + 0.2, z + 4.2,
                                        margin=10.0, what=f"pool edge at {slug}")
                if not ok:
                    continue
                add_strip(b, x, y, z, 0.0 if along_x else 90.0)
                if along_x:
                    clear.claim(x - STRIP_HALF, x + STRIP_HALF, y - 3.0, y + 3.0, z, z + 4.0)
                else:
                    clear.claim(x - 3.0, x + 3.0, y - STRIP_HALF, y + STRIP_HALF, z, z + 4.0)
                taken.append((x, y))
                placed += 1
    return placed


# ------------------------------------------------------------------ one place
def kit_at(main, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """Every kind of night light at one place; each sub-kit is atomic (merged only when it placed something)."""
    if clear.ground(ax, ay) is None:
        log(f"  skip {slug}: no ground at the anchor")
        return False
    n = 0
    subs = (("festoon", try_festoon), ("lanterns", try_lanterns), ("spill", try_spill),
            ("uplight", try_uplight), ("pool edge", try_pool_edges))
    for name, fn in subs:
        lb = Batch()
        try:
            got = fn(lb, clear, rect, ax, ay, slug, veg, waters, budget, taken)
        except Exception as e:  # noqa: BLE001
            log(f"  FAILED {name} at {slug}: {e}\n{traceback.format_exc()[-600:]}")
            got = 0
        if got:
            main.merge(lb)
            n += got
    if n:
        PLACES.append(f"{slug} at ({ax:.0f}, {ay:.0f}): {n} pieces")
    else:
        log(f"  nothing clear at {slug}")
    return n > 0


# ------------------------------------------------------------------ run
def run():
    load_materials()
    log(f"prefix {P}, folder {FOLDER}; districts: {', '.join(d[0] for d in DISTRICTS)}")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    hang = hang_points()
    waters = sorted(water_boxes())
    veg_all = vegetation(clear)
    log("hangout anchors found: " + (", ".join(f"{k} {len(v)}" for k, v in sorted(hang.items())) or "none"))
    log(f"water boxes: {len(waters)}; plant clusters: {len(veg_all)}")

    b = Batch()
    budget = Budget()
    for key, prefix, opkey in DISTRICTS:
        rect = district_rect(opkey)
        BLOCKS[:] = [OP.block(bl) for bl in OP.district_blocks(opkey)]
        budget.new_district()
        anchors = anchors_for(key, prefix, hang)
        veg = [v for v in veg_all if inside(rect, v[0], v[1])]
        taken = []
        placed = 0
        for i, (ax, ay) in enumerate(anchors):
            if placed >= MAX_PLACES:
                break
            if kit_at(b, clear, rect, ax, ay, f"{key}_{i}", veg, waters, budget, taken):
                placed += 1
        log(f"{key}: {placed} lit places of {len(anchors)} anchors tried; lights so far {budget.used}")
    b.flush()
    log("places: " + ("; ".join(PLACES) or "none"))
    log("pieces: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"real light actors: {budget.used} (cap {LIGHT_BUDGET}); clearance skips: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
