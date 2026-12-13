"""night_r3_lights: night light for all of ring 3 (job 376 of the office swarm).

SWARM.md job table, row 376, word for word:
"| 376 | `night_r3_lights` | Night light for all of ring 3: path and street lamps along walks, warm glow on bar and
cafe fronts, string lights over patios, soft uplights on each district's landmark buildings | `nr3lx_` |
`City/Night/Ring3` | 191-198 (PC order) | open |"

SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13): add-only", the parts that bind this job, word for word:
"More of Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log
it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another
job's footprint; skip and log instead. 376-377 run after the PC has built 191-198 and stay inside
`outskirts_plan.DISTRICTS_RING3`; read each district's script first and match its look; 376 adds light only, never
re-lights or re-materials a built piece."

What this builds, and where (label prefix nr3lx_, folder City/Night/Ring3):
Ring 3 is the eight districts of `outskirts_plan.DISTRICTS_RING3` (lakeside, campus, estates, fashion, market,
music, cinema, resort), built by r3_<district>.py (191-198) and their life layers. This script adds light only, on
top of them, in four passes:
  1. Path and street lamps along the walks: for every ring 3 block, path lanterns and a street lamp with a down-lit
     head on the sidewalk just outside the block line, following the ground, never in a carriageway.
  2. Warm glow on bar and cafe fronts: at each venue found at run time (the district and life scripts' own sign and
     light actors), a framed warm-lit storefront window facing out from the frontage, with a soft warm spill.
  3. String lights over patios: a pair of slim dark posts with a sagging wire and warm emissive bulbs between them,
     over the patio in front of the venue.
  4. Soft uplights on each district's landmark buildings: the tallest ring 3 buildings per district (read from the
     clearance scan, never guessed), with in-ground cans and shadowless spotlights washing their lower facades.
Every piece passes `city_clear.Clearance.is_clear` before it is built and is claimed after; blocked, water and
no-ground spots are skipped and logged. Real light actors are capped (the rest is emissive): every one casts no
shadow. Existing materials only, no new assets, no people, no real brands.

Run in the live editor (PC session only, after jobs 191-198):
    py "Scripts/night_r3_lights.py"
Log: night_r3_lights.txt next to this script. Safe to re-run: it destroys only its own nr3lx_* actors first.

Photoreal pass (job 448, pass_night_r3_lights): edits this script in place, same prefix nr3lx_, same folder
City/Night/Ring3. Every piece stays at the spot the walk, venue and landmark passes already chose for it, and every
light actor keeps its position and aim: only the fixtures' detail and materials, the claim boxes and the lights'
intensity and colour change.
What changed:
  1. P1: the street lamp's arm and luminaire were never clearance-checked or claimed, only its pole, so a head
     could pass through a tree crown or another job's piece. The arm-and-head corridor is now checked and claimed.
  2. P1: the storefront panel's mullions sat inside the glass and its base, sill and header interpenetrated. The front
     is rebuilt as a real assembly - stone plinth, projecting steel sill, lit interior rebated behind glazing, dark
     jambs, mullions proud of the glass, a transom, a header, a lit sign band and a cornice - every piece butt-jointed.
  3. P2: the lantern head was one glass cylinder with cage bars and no bulb. It is now a turned cast base with a waist
     and a flange, a mid collar, a slim pole, a lit bulb inside the glass, a stepped drip cap and a finial.
     The street luminaire got a cast base with an access door, a tapered pole, a gusset, a bevelled top and a
     glass lens panel.
  4. P2: festoon bulbs were bare 7 cm spheres every 2.2 m on the wire; now a steel socket and a 5.6 cm bulb every
     0.9 m, so the strand reads as string lights.
  5. P2: materials that read at night - M_RB_LitWarm interior behind M_RB_Glass glazing for the shopfront,
     M_Lifex_LampGlow for the luminaire lens and the sign face, M_Lifex_PoleCollar for the collars. All existing
     assets on main; none created.
  6. P2: the in-ground uplight cans got a steel trim ring and a lit lens.
  7. P2: light levels now match the districts' own night lighting (path lamps 120 cd, street lamps 380 cd, festoon
     strands 70 cd, uplight spots 320 cd in a 30 degree cone, shopfront glow 90 cd), every one still shadowless and
     inside the 150 cap.
  8. Cleanup: the wire segment's pitch sign was inverted (harmless on a symmetric cylinder); it is now correct. The
     clearance and claim boxes are sized to the new bases (PATH_HALF, POST_HALF, CAN_HALF, STREET_HALF).
No new assets, no new level edits, no people, no brands.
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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "nr3lx_"
FOLDER = "City/Night/Ring3"
MAX_PLACES = 6           # lit venues per district
MAX_ANCHORS = 10         # venue anchors tried per district
LIGHT_BUDGET = 140       # real light actors for the whole job (the brief caps a night job at 150)
DIST_LIGHT_CAP = 16      # real light actors per district
WALK_OFF = 150.0         # walk lamps: cm outside the block line (the 5 m sidewalk starts there)
PATH_HALF = 13.0         # claim half-width of a path lamp (its 24 cm base flange + 1)
POST_HALF = 11.0         # claim half-width of a festoon post (its 20 cm base + 1)
CAN_HALF = 10.0          # claim half-width of an in-ground uplight can (its 17 cm trim ring + 1)
STREET_HALF = 15.0       # claim half-width of a street lamp (its 28 cm base flange + 1)
WARM = (255, 205, 152)    # lamp / window warm white
GLOW = (255, 190, 126)    # shopfront interior warm
AMBER = (255, 190, 130)   # uplight amber

# Ring 3 districts: district_plan key, and the label prefixes its district and life scripts use (SWARM 191-198 and
# 349-359). A district's anchors are the actors those scripts place at real locations (signs and lights; the ISM
# holders sit at the origin and are ignored).
DISTRICTS = [
    ("lakeside", ("lakx_", "lakl_")),
    ("campus", ("cmpx_", "cmpl_")),
    ("estates", ("estx_", "estl_")),
    ("fashion", ("fshx_", "fshl_")),
    ("market", ("mktx_", "mktl_")),
    ("music", ("musx_", "musl_")),
    ("cinema", ("cinx_", "cinl_")),
    ("resort", ("rsrx_", "rsrl_")),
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
    "glass": ["/Game/City/RealBuildings/M_RB_Glass"],
    "litwarm": ["/Game/City/RealBuildings/M_RB_LitWarm"],
    "lampglow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "lens": ["/Game/City/StreetLife/M_Lifex_UplightLens"],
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
    "glass": ("cyl", "lantern"),
    "cap": ("cyl", "dark"),
    "bulb": ("sph", "bulb"),
    "wire": ("cyl", "wire"),
    "fixture": ("cyl", "steel"),      # in-ground can, its trim ring, the festoon bulb sockets
    "pole": ("cyl", "dark"),
    "pole_top": ("cyl", "dark"),
    "arm": ("cube", "dark"),
    "head": ("cube", "dark"),
    "lens": ("cube", "lampglow"),
    "frame": ("cube", "dark"),
    "pane": ("cube", "litwarm"),
    "glasspane": ("cube", "glass"),
    "sill": ("cube", "steel"),
    "can_lens": ("cyl", "lens"),
}
NO_SHADOW = ("finial", "glass", "bulb", "wire", "lens", "pane", "glasspane", "can_lens")

LOG = []
COUNT = {}
PLACES = []
M = {}
_SEEN = set()    # distinct skip reasons already logged
WATERS = []      # (x0, x1, y0, y1, z0, z1) of water surfaces, read only
BLOCKS = []      # the current district's block rects


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def skip(msg):
    """Count every skip; log each distinct reason once (the same piece is retried at many radii)."""
    bump("skipped")
    if msg in _SEEN:
        return
    _SEEN.add(msg)
    log(f"  skip: {msg}")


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


# ------------------------------------------------------------------ instancing (the city districts' recipe)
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
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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


# ------------------------------------------------------------------ lights
def spawn_light(kind, label, p, target, cd, radius, rgb, cone=0.0):
    """A shadowless light actor. kind 'point' (spill / glow) or 'spot' (uplight, aimed at a building)."""
    if kind == "spot":
        rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*target))
        a = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*p), rot)
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.5)
    else:
        a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*p))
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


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

    def light(self, kind, label, p, target, cd, radius, rgb, cone=0.0):
        self.lights.append((kind, label, p, target, cd, radius, rgb, cone))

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


# ------------------------------------------------------------------ pieces
def cyl(b, key, x, y, z0, z1, r, ry=None, yaw=0.0):
    h = z1 - z0
    ry = r if ry is None else ry
    if h < 0.3 or r < 0.3 or ry < 0.3:
        return
    b.mesh(key, x, y, (z0 + z1) / 2.0, yaw=yaw, sx=r / 50.0, sy=ry / 50.0, sz=h / 100.0)


def box(b, key, x, y, zc, sx, sy, sz, yaw=0.0):
    if min(sx, sy, sz) < 0.5:
        return
    b.mesh(key, x, y, zc, yaw=yaw, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0)


def sph(b, key, x, y, zc, r):
    if r < 0.3:
        return
    b.mesh(key, x, y, zc, sx=r / 50.0, sy=r / 50.0, sz=r / 50.0)


def path_lamp(b, x, y, z):
    """A 3 m dark lantern post: a turned cast base with a flange and a waist, a slim pole with a mid collar, a
    caged warm glass head with a lit bulb inside, a stepped drip cap and a finial (path light)."""
    cyl(b, "post_base", x, y, z - 2.0, z + 5.0, 12.0)      # cast flange bedded on the paving
    cyl(b, "post_base", x, y, z + 5.0, z + 20.0, 9.5)      # base body
    cyl(b, "post_base", x, y, z + 20.0, z + 28.0, 7.2)     # waist
    cyl(b, "post_base", x, y, z + 28.0, z + 34.0, 8.4)     # base cap
    cyl(b, "post", x, y, z + 32.0, z + 234.0, 3.4)
    cyl(b, "collar", x, y, z + 122.0, z + 126.0, 4.3)      # mid collar
    cyl(b, "collar", x, y, z + 230.0, z + 238.0, 5.2)
    cyl(b, "cap", x, y, z + 236.0, z + 240.0, 9.6)         # bottom ring of the head
    cyl(b, "glass", x, y, z + 240.0, z + 288.0, 8.6)
    sph(b, "bulb", x, y, z + 264.0, 3.4)                   # the lit bulb inside the glass
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        box(b, "frame", x + math.cos(a) * 9.5, y + math.sin(a) * 9.5, z + 264.0, 1.6, 1.6, 48.0)
    cyl(b, "cap", x, y, z + 287.0, z + 292.0, 9.8)
    cyl(b, "cap", x, y, z + 292.0, z + 298.0, 10.6)        # drip cap
    cyl(b, "cap", x, y, z + 298.0, z + 301.0, 6.0)
    sph(b, "finial", x, y, z + 303.0, 2.6)
    bump("path lamps")


def street_lamp(b, x, y, z, yaw):
    """A 7 m street lamp: a cast base with an access door, a tapered pole, a bracketed arm over the walk and a
    warm down-lit luminaire with a bevelled top and a glass lens panel."""
    cyl(b, "post_base", x, y, z - 2.0, z + 8.0, 14.0)
    cyl(b, "post_base", x, y, z + 8.0, z + 30.0, 10.0)
    cyl(b, "post_base", x, y, z + 30.0, z + 34.0, 8.0)
    cyl(b, "collar", x, y, z + 34.0, z + 42.0, 6.0)
    dx, dy = rel(x, y, yaw + 90.0, 0.0, 9.6)
    box(b, "frame", dx, dy, z + 20.0, 5.0, 1.4, 12.0, yaw=yaw)      # access door on the base
    cyl(b, "pole", x, y, z + 40.0, z + 392.0, 4.6)
    cyl(b, "pole_top", x, y, z + 392.0, z + 700.0, 3.0)            # tapered upper pole
    cyl(b, "collar", x, y, z + 386.0, z + 396.0, 4.9)              # sleeve over the taper step
    cyl(b, "collar", x, y, z + 698.0, z + 708.0, 4.4)
    ax, ay = rel(x, y, yaw, 58.0, 0.0)
    box(b, "arm", ax, ay, z + 710.0, 120.0, 6.0, 6.0, yaw=yaw)
    gx, gy = rel(x, y, yaw, 18.0, 0.0)
    box(b, "frame", gx, gy, z + 700.0, 10.0, 6.0, 20.0, yaw=yaw)   # gusset under the arm
    hx, hy = rel(x, y, yaw, 122.0, 0.0)
    box(b, "head", hx, hy, z + 703.0, 58.0, 22.0, 12.0, yaw=yaw)
    box(b, "frame", hx, hy, z + 710.0, 46.0, 17.0, 3.0, yaw=yaw)   # bevelled top
    box(b, "lens", hx, hy, z + 696.0, 46.0, 14.0, 2.0, yaw=yaw)    # glass lens panel
    bump("street lamps")


def festoon_post(b, x, y, z):
    """A slim dark 4 m festoon post with a cast base, a collar and an eyelet the wire ties to."""
    cyl(b, "post_base", x, y, z - 2.0, z + 6.0, 10.0)
    cyl(b, "post_base", x, y, z + 6.0, z + 18.0, 7.0)
    cyl(b, "post", x, y, z + 16.0, z + 404.0, 2.8)
    cyl(b, "collar", x, y, z + 396.0, z + 406.0, 4.2)
    cyl(b, "cap", x, y, z + 406.0, z + 410.0, 3.2)
    sph(b, "finial", x, y, z + 411.5, 2.2)
    bump("festoon posts")


def festoon_span(b, p0, p1, sag=70.0, step=90.0):
    """A sagging wire between two attach points with a socket and a warm emissive bulb every ~0.9 m."""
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
    for p in pts[1:-1]:
        cyl(b, "fixture", p[0], p[1], p[2] - 8.0, p[2], 1.2)         # socket on the wire
        sph(b, "bulb", p[0], p[1], p[2] - 9.5, 2.8)
        bump("festoon bulbs")
    bump("festoon spans")


def front_glow(b, x, y, z, face):
    """A lit shopfront on the frontage (its width along the wall), `face` the outward normal: a stone plinth, a
    projecting steel sill, a warm lit interior rebated behind glazing, dark jambs, mullions proud of the glass,
    a transom, a header with a lit sign band and a cornice. Every piece is butt-jointed, no two faces coincide."""
    yaw = face + 90.0

    def at(u, lat):
        return rel(x, y, face, u, lat)

    box(b, "frame", x, y, z + 23.0, 276.0, 16.0, 50.0, yaw=yaw)                 # stone plinth
    box(b, "sill", x, y, z + 52.0, 288.0, 22.0, 8.0, yaw=yaw)                  # projecting sill
    px, py = at(2.0, 0.0)
    box(b, "pane", px, py, z + 151.0, 250.0, 2.0, 190.0, yaw=yaw)              # lit interior
    gx, gy = at(5.0, 0.0)
    box(b, "glasspane", gx, gy, z + 151.0, 258.0, 2.5, 190.0, yaw=yaw)         # glazing
    for lat in (-127.0, 127.0):                                               # jambs
        jx, jy = at(8.0, lat)
        box(b, "frame", jx, jy, z + 151.0, 3.5, 6.0, 190.0, yaw=yaw)
    for lat in (-86.0, 0.0, 86.0):                                            # mullions, proud of the glass
        mx, my = at(8.0, lat)
        box(b, "frame", mx, my, z + 151.0, 3.5, 3.5, 190.0, yaw=yaw)
    tx, ty = at(8.0, 0.0)
    box(b, "frame", tx, ty, z + 249.0, 3.5, 262.0, 6.0, yaw=yaw)               # transom
    box(b, "frame", x, y, z + 260.0, 272.0, 10.0, 16.0, yaw=yaw)               # header
    box(b, "frame", x, y, z + 279.0, 266.0, 7.0, 22.0, yaw=yaw)                # sign board
    sx, sy = at(4.1, 0.0)
    box(b, "lens", sx, sy, z + 279.0, 240.0, 1.2, 13.0, yaw=yaw)               # lit sign face
    box(b, "sill", x, y, z + 293.0, 274.0, 12.0, 6.0, yaw=yaw)                 # cornice
    bump("front glow windows")


def uplight_can(b, x, y, z):
    """A small steel in-ground can with a trim ring and a lit lens."""
    cyl(b, "fixture", x, y, z - 2.0, z + 12.0, 7.5)
    cyl(b, "fixture", x, y, z + 12.0, z + 13.5, 8.6)       # trim ring
    cyl(b, "can_lens", x, y, z + 13.5, z + 15.0, 6.0)
    bump("uplight cans")


# ------------------------------------------------------------------ areas and anchors
def inside(rect, x, y, m=0.0):
    return rect[0] + m <= x <= rect[1] - m and rect[2] + m <= y <= rect[3] - m


def near_block(x, y, keep=500.0):
    """True on a block or its sidewalk (5 m), False in a carriageway or junction: a post never stands in a
    traffic lane (roads are surfaces, so Clearance alone would not stop it)."""
    return any(b[0] - keep <= x <= b[1] + keep and b[2] - keep <= y <= b[3] + keep for b in BLOCKS)


def district_rect(key):
    blocks = [OP.block(bl) for bl in OP.district_blocks(key)]
    return (min(b[0] for b in blocks), max(b[1] for b in blocks),
            min(b[2] for b in blocks), max(b[3] for b in blocks))


def scan_anchors():
    """Real-location actors of the ring 3 district and life scripts, per prefix: (x, y, z, yaw or None).
    ISM holders sit at the origin (their instances hold the pieces) and are ignored."""
    prefixes = {p for _k, ps in DISTRICTS for p in ps}
    out = {}
    for a in eas.get_all_level_actors():
        try:
            lab = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        pre = next((p for p in prefixes if lab.startswith(p)), None)
        if pre is None or lab.startswith(P):
            continue
        try:
            loc = a.get_actor_location()
        except Exception:  # noqa: BLE001
            continue
        if abs(loc.x) < 200.0 and abs(loc.y) < 200.0:
            continue
        yaw = None
        try:
            if "TextRender" in a.get_class().get_name():
                yaw = a.get_actor_rotation().yaw
        except Exception:  # noqa: BLE001
            yaw = None
        out.setdefault(pre, []).append((loc.x, loc.y, loc.z, yaw))
    return out


def cluster(pts, radius):
    """Greedy clusters of 2D points; returns (centre x, centre y, first sign yaw) per cluster, deterministic."""
    out = []
    for x, y, _z, yaw in sorted(pts, key=lambda t: (round(t[1]), round(t[0]), round(t[2]))):
        for c in out:
            if math.hypot(x - c[0], y - c[1]) < radius:
                c[2] += 1
                c[0] += (x - c[0]) / c[2]
                c[1] += (y - c[1]) / c[2]
                if c[3] is None and yaw is not None:
                    c[3] = yaw
                break
        else:
            out.append([x, y, 1, yaw])
    return [(c[0], c[1], c[3]) for c in out]


def anchors_for(key, prefixes, hang, rect):
    """The district's venues, centre-out, with block centres as a fallback when nothing is built yet."""
    centre = DP.DISTRICTS[key]["centre"]
    pts = []
    for pre in prefixes:
        pts += hang.get(pre, [])
    cl = [a for a in cluster(pts, 3000.0) if inside(rect, a[0], a[1], 1500.0)]
    cl.sort(key=lambda t: (math.hypot(t[0] - centre[0], t[1] - centre[1]), round(t[0]), round(t[1])))
    if not cl:
        for bl in sorted(OP.district_blocks(key), key=OP.seed):
            x0, x1, y0, y1 = OP.block(bl)
            cl.append(((x0 + x1) / 2.0, (y0 + y1) / 2.0, None))
            if len(cl) >= 4:
                break
    return cl[:MAX_ANCHORS]


# ------------------------------------------------------------------ what is already there (read only)
WATER_WORDS = ("water", "pool", "lagoon", "pond", "fountain", "river", "lake", "bath", "canal")


def _is_water(lab, comp):
    if "water" in lab:
        return True
    try:
        m = comp.get_material(0)
    except Exception:  # noqa: BLE001
        return False
    return m is not None and "water" in m.get_name().lower()


def water_boxes():
    """Thin boxes of water-material meshes across the level (pools, ponds, lagoons, lakes). Read only."""
    out = []
    for a in eas.get_all_level_actors():
        try:
            lab = a.get_actor_label().lower()
        except Exception:  # noqa: BLE001
            continue
        if not any(w in lab for w in WATER_WORDS):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None or not _is_water(lab, c):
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


def on_water(x, y, z):
    for w in WATERS:
        if w[0] - 50.0 <= x <= w[1] + 50.0 and w[2] - 50.0 <= y <= w[3] + 50.0 and w[4] - 50.0 <= z <= w[5] + 150.0:
            return True
    return False


def stand_ok(clear, x, y, z):
    """The label of a box whose top the ground trace found and that is not a place to stand a lamp (a building
    roof, a car, a bench, a planter), or None for a walk, plinth or low deck. A plinth under the pavement is fine;
    a tower roof is not."""
    ix, iy = int(math.floor(x / CC.CELL)), int(math.floor(y / CC.CELL))
    for i in clear.grid.get((ix, iy), ()):
        box, who = clear.boxes[i]
        if box is None or not (box[0] <= x <= box[1] and box[2] <= y <= box[3] and box[4] <= z):
            continue
        h = box[5] - box[4]
        if box[5] >= z - 300.0 and h > 1500.0:
            return who          # a building (or its parapet) under this point: the trace found a roof
        if box[5] >= z - 40.0 and 50.0 < h <= 400.0 and box[1] - box[0] < 800.0 and box[3] - box[2] < 800.0:
            return who          # a parked car, bench, planter or bollard top, not a walk
    return None


def street_z(clear, x, y, what):
    """The z of the walk at x, y: ground traced, water skipped, and a tower roof rejected. None when unusable."""
    z = clear.ground(x, y)
    if z is None:
        skip(f"{what}: no ground")
        return None
    if on_water(x, y, z):
        skip(f"{what}: water")
        return None
    tall = stand_ok(clear, x, y, z)
    if tall is not None:
        skip(f"{what}: standing on {tall} (a roof), not a walk")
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
def try_festoon(b, clear, rect, ax, ay, base_yaw, slug, budget, taken):
    """String lights over the patio: two posts with a sagging bulb strand between them."""
    for radius in (700.0, 900.0):
        for k in range(8):
            ang = base_yaw + k * 45.0
            x1, y1 = rel(ax, ay, ang, radius, 0.0)
            x2, y2 = rel(ax, ay, ang + 90.0, radius, 0.0)
            if not (inside(rect, x1, y1, 100.0) and inside(rect, x2, y2, 100.0)):
                continue
            if not (near_block(x1, y1) and near_block(x2, y2)):
                continue
            if any(math.hypot(x - tx, y - ty) < 250.0 for x, y in ((x1, y1), (x2, y2)) for tx, ty in taken):
                continue
            z1 = street_z(clear, x1, y1, f"festoon post at {slug}")
            if z1 is None:
                continue
            z2 = street_z(clear, x2, y2, f"festoon post at {slug}")
            if z2 is None or abs(z1 - z2) > 150.0:
                continue
            p0, p1 = (x1, y1, z1 + 405.0), (x2, y2, z2 + 405.0)
            if not span_ok(clear, p0, p1, 70.0):
                continue
            if not clear.is_clear(x1 - POST_HALF, x1 + POST_HALF, y1 - POST_HALF, y1 + POST_HALF,
                                  z1 + 2.0, z1 + 425.0, margin=20.0, what=f"festoon post at {slug}"):
                continue
            if not clear.is_clear(x2 - POST_HALF, x2 + POST_HALF, y2 - POST_HALF, y2 + POST_HALF,
                                  z2 + 2.0, z2 + 425.0, margin=20.0, what=f"festoon post at {slug}"):
                continue
            festoon_post(b, x1, y1, z1)
            festoon_post(b, x2, y2, z2)
            festoon_span(b, p0, p1)
            clear.claim(x1 - POST_HALF, x1 + POST_HALF, y1 - POST_HALF, y1 + POST_HALF, z1, z1 + 425.0)
            clear.claim(x2 - POST_HALF, x2 + POST_HALF, y2 - POST_HALF, y2 + POST_HALF, z2, z2 + 425.0)
            taken += [(x1, y1), (x2, y2)]
            if budget.take():
                b.light("point", f"festoon_{slug}_{budget.used}", ((x1 + x2) / 2.0, (y1 + y2) / 2.0,
                                                                   (z1 + z2) / 2.0 + 360.0),
                        None, 70.0, 950.0, WARM)
            log(f"  festoon at {slug}: span {math.hypot(x2 - x1, y2 - y1):.0f} cm")
            return 1
    return 0


def try_front_glow(b, clear, rect, ax, ay, base_yaw, slug, budget, taken):
    """A warm-lit storefront window on the frontage, facing out from the venue."""
    for k in range(8):
        ang = base_yaw + k * 45.0
        for radius in (380.0, 620.0, 900.0, 1150.0):
            x, y = rel(ax, ay, ang, radius, 0.0)
            if not inside(rect, x, y, 80.0) or not near_block(x, y):
                continue
            if any(math.hypot(x - tx, y - ty) < 300.0 for tx, ty in taken):
                continue
            what = f"glow panel at {slug}"
            zs = []
            bad = False
            for lx in (-130.0, 0.0, 130.0):
                px, py = rel(x, y, ang, 0.0, lx)
                z = street_z(clear, px, py, what)
                if z is None:
                    bad = True
                    break
                zs.append(z)
            if bad:
                continue
            if max(zs) - min(zs) > 40.0:
                skip(f"{what}: ground varies {max(zs) - min(zs):.0f} cm along the front")
                continue
            z = min(zs)          # the plinth sinks a little into the higher end rather than floating
            x0, x1, y0, y1 = rect_bounds(x, y, 300.0, 30.0, ang + 90.0)
            if not clear.is_clear(x0, x1, y0, y1, z + 0.5, z + 300.0, margin=10.0, what=what):
                continue
            front_glow(b, x, y, z, ang)
            clear.claim(x0, x1, y0, y1, z, z + 300.0)
            taken.append((x, y))
            if budget.take():
                fx, fy = rel(x, y, ang, 35.0, 0.0)
                b.light("point", f"glow_{slug}_{budget.used}", (fx, fy, z + 235.0), None,
                        90.0, 700.0, GLOW)
            return 1
    return 0


def try_anchor_uplight(b, clear, rect, ax, ay, base_yaw, slug, budget, taken):
    """An in-ground can aimed up at the venue building."""
    for k in range(8):
        ang = base_yaw + 180.0 + k * 45.0
        for radius in (520.0, 760.0, 1000.0):
            x, y = rel(ax, ay, ang, radius, 0.0)
            if not inside(rect, x, y, 80.0) or not near_block(x, y):
                continue
            if any(math.hypot(x - tx, y - ty) < 220.0 for tx, ty in taken):
                continue
            what = f"uplight at {slug}"
            z = street_z(clear, x, y, what)
            if z is None:
                continue
            if not clear.is_clear(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z + 1.0, z + 30.0,
                                 margin=20.0, what=what):
                continue
            uplight_can(b, x, y, z)
            clear.claim(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z, z + 30.0)
            taken.append((x, y))
            if budget.take():
                b.light("spot", f"up_{slug}_{budget.used}", (x, y, z + 20.0), (ax, ay, z + 1400.0),
                        320.0, 1600.0, AMBER, 30.0)
            return 1
    return 0


def try_walk_run(b, clear, rect, ax, ay, base_yaw, slug, budget, taken):
    """A short lit path from the venue toward the walk: two or three path lanterns in a line."""
    for k in range(4):
        ang = base_yaw + k * 90.0
        pts = []
        for d in (850.0, 1250.0, 1650.0):
            x, y = rel(ax, ay, ang, d, 0.0)
            if not inside(rect, x, y, 80.0) or not near_block(x, y):
                break
            if any(math.hypot(x - tx, y - ty) < 200.0 for tx, ty in taken):
                break
            what = f"path lamp at {slug}"
            z = street_z(clear, x, y, what)
            if z is None:
                break
            if not clear.is_clear(x - PATH_HALF, x + PATH_HALF, y - PATH_HALF, y + PATH_HALF, z + 2.0, z + 310.0,
                                 margin=20.0, what=what):
                break
            pts.append((x, y, z))
        if len(pts) >= 2:
            for i, (x, y, z) in enumerate(pts):
                path_lamp(b, x, y, z)
                clear.claim(x - PATH_HALF, x + PATH_HALF, y - PATH_HALF, y + PATH_HALF, z, z + 310.0)
                taken.append((x, y))
                if i % 2 == 0 and budget.take():
                    b.light("point", f"path_{slug}_{budget.used}", (x, y, z + 280.0), None,
                            120.0, 900.0, WARM)
            return len(pts)
    return 0


def kit_at(main, clear, rect, ax, ay, base_yaw, slug, budget, taken):
    """Every kind of night light at one venue; each sub-kit is atomic (merged only when it placed something)."""
    if clear.ground(ax, ay) is None:
        log(f"  skip {slug}: no ground at the anchor")
        return False
    n = 0
    subs = (("festoon", try_festoon), ("glow", try_front_glow), ("uplight", try_anchor_uplight),
            ("walk run", try_walk_run))
    for name, fn in subs:
        lb = Batch()
        try:
            got = fn(lb, clear, rect, ax, ay, base_yaw, slug, budget, taken)
        except Exception as e:  # noqa: BLE001
            log(f"  FAILED {name} at {slug}: {e}\n{traceback.format_exc()[-600:]}")
            got = 0
        if got:
            main.merge(lb)
            n += got
    if n:
        PLACES.append(f"{slug} at ({ax:.0f}, {ay:.0f}): {n}")
    else:
        log(f"  nothing clear at {slug}")
    return n > 0


# ------------------------------------------------------------------ landmarks
def landmark_groups(clear, rect, prefixes):
    """Ring 3 buildings grouped by place, tallest first: each group keeps its tallest box and its centre."""
    groups = []
    for box, who in clear.boxes:
        if box is None or not isinstance(who, str) or not who.startswith(prefixes):
            continue
        h = box[5] - box[4]
        if h < 600.0:
            continue
        if box[1] - box[0] < 250.0 or box[3] - box[2] < 250.0:
            continue
        cx, cy = (box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0
        if not inside(rect, cx, cy):
            continue
        for g in groups:
            if math.hypot(cx - g["cx"], cy - g["cy"]) < 3500.0:
                g["n"] += 1
                g["cx"] += (cx - g["cx"]) / g["n"]
                g["cy"] += (cy - g["cy"]) / g["n"]
                if box[5] > g["top"]:
                    g["top"] = box[5]
                    g["box"] = box
                break
        else:
            groups.append({"cx": cx, "cy": cy, "n": 1, "top": box[5], "box": box})
    groups.sort(key=lambda g: (-g["top"], round(g["cx"]), round(g["cy"])))
    return groups


def landmark_uplights(b, clear, rect, prefixes, key, budget, taken):
    """Soft uplights round the district's two tallest buildings, aimed up their lower facades."""
    made = 0
    for gi, g in enumerate(landmark_groups(clear, rect, prefixes)[:2]):
        bb = g["box"]
        cx, cy = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
        hw, hd = (bb[1] - bb[0]) / 2.0, (bb[3] - bb[2]) / 2.0
        got = 0
        for k in range(8):
            if got >= 2:
                break
            ang = k * 45.0
            r = math.radians(ang)
            c, s = math.cos(r), math.sin(r)
            t = min(hw / abs(c) if abs(c) > 1e-6 else 1e9, hd / abs(s) if abs(s) > 1e-6 else 1e9)
            for off in (90.0, 260.0, 520.0):
                x, y = cx + c * (t + off), cy + s * (t + off)
                if not inside(rect, x, y, 200.0) or not near_block(x, y, 600.0):
                    continue
                if any(math.hypot(x - tx, y - ty) < 250.0 for tx, ty in taken):
                    continue
                what = f"landmark uplight {key}_{gi}_{k}"
                z = street_z(clear, x, y, what)
                if z is None:
                    continue
                if not clear.is_clear(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z + 1.0, z + 28.0,
                                     margin=20.0, what=what):
                    continue
                uplight_can(b, x, y, z)
                clear.claim(x - CAN_HALF, x + CAN_HALF, y - CAN_HALF, y + CAN_HALF, z, z + 30.0)
                taken.append((x, y))
                if budget.take():
                    b.light("spot", f"lm_{key}_{gi}_{k}", (x, y, z + 18.0),
                            (cx, cy, min(g["top"], z + 2600.0)), 320.0, 1800.0, AMBER, 30.0)
                got += 1
                made += 1
                break
    bump(f"landmark uplights {key}", made)
    return made


# ------------------------------------------------------------------ the walk pass
def walk_lamps(b, clear, rect, key, budget):
    """Path lanterns and street lamps along each block's sidewalks, following the ground."""
    made = 0
    for bl in sorted(OP.district_blocks(key), key=OP.seed):
        x0, x1, y0, y1 = OP.block(bl)
        sides = (
            ("s", x0, y0 - WALK_OFF, x1, y0 - WALK_OFF, -90.0),
            ("n", x0, y1 + WALK_OFF, x1, y1 + WALK_OFF, 90.0),
            ("w", x0 - WALK_OFF, y0, x0 - WALK_OFF, y1, 180.0),
            ("e", x1 + WALK_OFF, y0, x1 + WALK_OFF, y1, 0.0),
        )
        for tag, sx, sy, ex, ey, arm in sides:
            for frac, kind in ((0.25, "path"), (0.5, "street"), (0.75, "path")):
                x = sx + (ex - sx) * frac
                y = sy + (ey - sy) * frac
                if not inside(rect, x, y) or not near_block(x, y, 600.0):
                    continue
                what = f"{kind} lamp {bl} {tag} {frac:.2f}"
                z = street_z(clear, x, y, what)
                if z is None:
                    continue
                if kind == "street":
                    if not clear.is_clear(x - STREET_HALF, x + STREET_HALF, y - STREET_HALF, y + STREET_HALF,
                                          z + 2.0, z + 730.0, margin=25.0, what=what):
                        continue
                    hx, hy = rel(x, y, arm, 122.0, 0.0)
                    bx0, bx1 = min(x, hx) - 30.0, max(x, hx) + 30.0
                    by0, by1 = min(y, hy) - 30.0, max(y, hy) + 30.0
                    if not clear.is_clear(bx0, bx1, by0, by1, z + 690.0, z + 720.0, margin=15.0,
                                          what=what + " head"):
                        continue
                    street_lamp(b, x, y, z, arm)
                    clear.claim(x - STREET_HALF, x + STREET_HALF, y - STREET_HALF, y + STREET_HALF, z, z + 730.0)
                    clear.claim(bx0, bx1, by0, by1, z + 690.0, z + 720.0)
                    if budget.take():
                        lx, ly = rel(x, y, arm, 128.0, 0.0)
                        b.light("point", f"street_{bl}_{tag}_{budget.used}", (lx, ly, z + 690.0), None,
                                380.0, 1500.0, WARM)
                else:
                    if not clear.is_clear(x - PATH_HALF, x + PATH_HALF, y - PATH_HALF, y + PATH_HALF,
                                          z + 2.0, z + 310.0, margin=20.0, what=what):
                        continue
                    path_lamp(b, x, y, z)
                    clear.claim(x - PATH_HALF, x + PATH_HALF, y - PATH_HALF, y + PATH_HALF, z, z + 310.0)
                    if budget.take():
                        b.light("point", f"path_{bl}_{tag}_{budget.used}", (x, y, z + 280.0), None,
                                120.0, 900.0, WARM)
                made += 1
    bump(f"walk lamps {key}", made)
    return made


# ------------------------------------------------------------------ run
def run():
    LOG[:] = []
    COUNT.clear()
    PLACES[:] = []
    _SEEN.clear()
    load_materials()
    log(f"prefix {P}, folder {FOLDER}; ring 3 districts: {', '.join(k for k, _ in DISTRICTS)}")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    WATERS[:] = water_boxes()
    hang = scan_anchors()
    log("venue anchors found: " + (", ".join(f"{k} {len(v)}" for k, v in sorted(hang.items())) or "none"))
    log(f"water boxes: {len(WATERS)}")

    b = Batch()
    budget = Budget()
    for key, prefixes in DISTRICTS:
        rect = district_rect(key)
        BLOCKS[:] = [OP.block(bl) for bl in OP.district_blocks(key)]
        budget.new_district()
        taken = []
        n_lm = landmark_uplights(b, clear, rect, prefixes, key, budget, taken)
        anchors = anchors_for(key, prefixes, hang, rect)
        placed = 0
        for i, (ax, ay, syaw) in enumerate(anchors):
            if placed >= MAX_PLACES:
                break
            if kit_at(b, clear, rect, ax, ay, syaw or 0.0, f"{key}_{i}", budget, taken):
                placed += 1
        n_walk = walk_lamps(b, clear, rect, key, budget)
        log(f"{key}: {n_lm} landmark uplights, {placed} lit venues of {len(anchors)} anchors, {n_walk} walk lamps; "
            f"lights so far {budget.used}")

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
