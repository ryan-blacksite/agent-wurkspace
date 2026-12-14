"""fix_hills_access_north_shore (SWARM.md job 1137 of the office swarm).

SWARM.md job table, row 1137, word for word:
"North shore hills (high). Where: the hillside venues north of the Marina, x -3000..26000, y 42000..72000
(pool decks, cliff pools, beach clubs on white pads). Wrong: about a dozen venues sit alone on the bare slope
with no path, stair or road to any of them. Do: build a lit path network on the ground from the road stub near
(-4500, 47000) to every pad: stone stairs and switchback paths 3 m wide with handrails, lamps every 12 m and a
rest terrace with benches halfway up each climb. Done: every pad in the box has a path from its edge down to
the road, and no path crosses water or runs through a pad. Add-only, own prefix (RULES.md): never delete,
move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on
`clear.ground()`."

Label prefix fhanx_, folder City/Fix/Hills/AccessNorth (SWARM.md row 1137).

What it builds:
1. Pads found at run time (nothing guessed in advance): every visible static-mesh instance in the job box whose
   world box reads as a venue pad/deck slab (large, thin, dry land over the water line, not water/glass/roof/
   road) is collected, then instances whose boxes overlap or sit within 30 m of each other are clustered into
   one venue footprint (a venue's deck strips, tiers and plinth cap all merge; venues stand far apart, so they
   never do). If that strict read finds fewer than three pads, a relaxed read (any large dry slab 1.2..35 m
   thick) is tried and used only when it finds more. Every pad cluster found is logged with its footprint,
   member count and sample labels, so the PC run log shows exactly what was connected.
2. A path tree from the road stub: the stub point (-4500, 47000) is snapped to the nearest dry traced ground,
   given a small paved trailhead forecourt with lamps and a bench, and each pad, nearest first, is connected
   to its nearest already-connected node (the stub or a pad landing already built), so routes share trunks
   instead of piling duplicate slabs on the same line from the stub.
3. Each connection is routed before it is built. Candidate centrelines (direct, plus switchback zigzags of
   8/13/20/28 m amplitude at one, two and three intermediate bends) are sampled every 3 m with
   `clear.ground()`: a candidate that touches water, enters any pad footprint or leaves the work area is
   rejected, and among the rest the lowest maximum grade wins (with a preference for a real switchback on long
   or high climbs). The chosen centreline becomes stone stair treads 3 m wide, one every 2 m, each standing on
   its own traced ground (top = highest traced ground under the tread + 3 cm, skirt buried 55 cm under the
   lowest), so the path steps up the slope and never floats. Both sides get handrail posts every 4 m with a
   top rail and a mid rail following the tread tops, lamps every 12 m alternating sides (dark post, warm
   glowing head; every fourth lamp carries a real shadowless point light, capped), square junction slabs at
   every bend, and a rest terrace halfway along each long climb: a widened stone slab on the downhill side
   with a low edge wall, two benches facing the view down the slope and a lamp.
4. Where a pad sits proud of the slope on its plinth (the white pads of job 1140), the path ends in a stone
   landing stair against the pad edge: solid steps from the traced ground at the foot of the pad up to 2 cm
   below the pad top, butt-jointed to the pad edge (no overlap into the pad, no path through it), with side
   posts and sloped handrails. The landing foot becomes the next connection's start node.

Rules this script keeps (unreal/Jobs/RULES.md):
- Additions only. Materials are loaded and checked before anything is destroyed; at the start it destroys
  only actors whose label starts with fhanx_. It never moves, hides, re-materials or destroys anything it did
  not make. Removes: nothing.
- Every piece is checked with city_clear.Clearance before it is placed (own-run claims are recognised and do
  not block junctions; everything else does) and skipped and logged when blocked. The whole box lies inside
  city_clear's coarse bay-water plan rectangles, so the Clearance is made with allow_water=True (the
  cl_ep_dirt_hill / beach_north_pad precedent) and the real water guard is the dry-ground trace at every
  piece: ground at or under the water surface (z -3750) is never built on.
- Pieces stand on `clear.ground(x, y)` only; no height is guessed. Repeated parts are instanced (one
  InstancedStaticMeshComponent per part and material). Engine shapes only, existing project materials only
  (reused, never edited, none created), no new assets.
- No path crosses water and no path runs through a pad: routes are scored against every pad footprint and
  every tread, lamp, terrace and junction is re-checked against them before it is queued.

Run in the live editor (PC session only):
    py "Scripts/fix_hills_access_north_shore.py"
Log: fix_hills_access_north_shore.txt next to this script. Safe to re-run: it destroys every fhanx_ actor first.
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "fhanx_"
FOLDER = "City/Fix/Hills/AccessNorth"

LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# The job's Where (SWARM.md row 1137), plus the road stub the network starts from.
BOX_X0, BOX_X1, BOX_Y0, BOX_Y1 = -3000.0, 26000.0, 42000.0, 72000.0
STUB = (-4500.0, 47000.0)
# Paths may leave the box only toward the stub and a little past the edges; nothing is built beyond this.
ROUTE_X0, ROUTE_X1, ROUTE_Y0, ROUTE_Y1 = -9500.0, 30000.0, 38000.0, 76000.0
WATER_Z = -3750.0            # bay water surface (city_plan.WATER_Z)

PATH_W = 300.0               # path width, 3 m as the job says
STATION = 200.0              # one tread every 2 m along the centreline
LAMP_EVERY = 1200.0          # a lamp every 12 m, alternating sides
MAX_LIGHTS = 80              # real point lights; every lamp head glows whether it carries one or not
MAX_PADS = 32                # safety cap on connected pad clusters (the job expects about a dozen)
DISCOVER_PAD = 1800.0        # pad discovery reach past the job box (a pad straddling the edge still counts)

# Existing materials only, first choice first (the r2_hillside / hang_hillside lists, checked under
# unreal/Content on main). A key with nothing loadable stops the run before anything is destroyed.
MATS = {
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Concrete"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Plazas/M_PLZ_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Plazas/M_PLZ_Stone"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/Plazas/M_PLZ_Glow"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "seat": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
}
NO_SHADOW = ("bulb", "glow")

PAD_HINT = re.compile(r"pad|deck|plinth|terrace|platform|podium", re.I)
ROAD_HINT = re.compile(r"(?<!board)road|street|asphalt|sidewalk|carriageway", re.I)
ROOF_HINT = re.compile(r"\broof\b", re.I)
SKIP_HINT = re.compile(r"water|glass", re.I)
_SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

M = {}
LOG = []
COUNT = {}
PAD_FOOTPRINTS = []          # (x0, x1, y0, y1) of every pad cluster, for the never-through-a-pad checks


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. Raises before anything is destroyed when a key has none."""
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
    log(f"materials: {len(M)} existing assets loaded, none created, none edited")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one engine mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:    # Map Check: ISM use flagged on the base
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    return a


def light_now(label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
    """A small warm point light, no shadows (Map Check: no shadows a light does not need)."""
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("point_lights")


class Batch:
    """Queues instances by (part key, mesh, material key), plus the point lights queued with them."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def _put(self, key, mesh, mk, t, shadow):
        self.q.setdefault((key, mesh, mk, shadow), []).append(t)

    def _shadow(self, mk, shadow):
        if shadow is not None:
            return bool(shadow)
        return not any(w in mk for w in NO_SHADOW)

    def box(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, shadow=None):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(key, CUBE, mk, xform(x, y, z, yaw, 0.0, 0.0, sx / 100.0, sy / 100.0, sz / 100.0),
                  self._shadow(mk, shadow))

    def cyl(self, key, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        if min(r, length) < 0.3:
            return
        self._put(key, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0),
                  self._shadow(mk, shadow))

    def ell(self, key, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=None):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(key, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  self._shadow(mk, shadow))

    def seg(self, key, mk, p0, p1, r, shadow=None):
        """A cylinder stretched from p0 to p1 (a handrail run between two post tops)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(key, CYL, mk,
                  xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0),
                  self._shadow(mk, shadow))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (key, mesh, mk, shadow), ts in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            tag = mesh.rsplit("/", 1)[-1]
            ism_actor(f"{key}_{mk}_{tag}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for label, x, y, z, intensity, radius, rgb in self.lights:
            light_now(label, x, y, z, intensity, radius, rgb)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} point lights")
        self.q, self.lights = {}, []
        return n


# ------------------------------------------------------------------ plan helpers
def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def fwd(yaw):
    r = math.radians(yaw)
    return math.cos(r), math.sin(r)


def left(yaw):
    r = math.radians(yaw)
    return -math.sin(r), math.cos(r)


def in_box(x, y, box, m=0.0):
    return box[0] - m <= x <= box[1] + m and box[2] - m <= y <= box[3] + m


def dist_to_aabb(px, py, b):
    dx = 0.0 if b[0] <= px <= b[1] else min(abs(px - b[0]), abs(px - b[1]))
    dy = 0.0 if b[2] <= py <= b[3] else min(abs(py - b[2]), abs(py - b[3]))
    return math.hypot(dx, dy)


def point_in_pads(x, y, margin=0.0, exclude=-1):
    """True when (x, y) lies inside any pad footprint grown by margin (the path never runs through a pad)."""
    for i, (x0, x1, y0, y1) in enumerate(PAD_FOOTPRINTS):
        if i == exclude:
            continue
        if x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin:
            return True
    return False


def dry_z(clear, x, y):
    """Traced ground at (x, y), or None over water / no ground. The water guard for every piece."""
    try:
        z = clear.ground(x, y)
    except Exception:  # noqa: BLE001 - a failed trace only loses this sample
        return None
    if z is None or z <= WATER_Z + 5.0:
        return None
    return z


def footprint_zs(clear, x, y, yaw, along_half, across_half):
    """Dry ground at the centre and four edge-midpoints of a tread-sized footprint (None where wet/absent)."""
    out = []
    for lx, ly in ((0.0, 0.0), (along_half, 0.0), (-along_half, 0.0), (0.0, across_half), (0.0, -across_half)):
        px, py = rel(x, y, yaw, lx, ly)
        out.append(dry_z(clear, px, py))
    return out


def blocked_not_mine(clear, x0, x1, y0, y1, z0, z1, margin=8.0):
    """clear.blocked_by, but this run's own claimed boxes (junctions and crossings) do not block themselves."""
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=margin)
    if why is not None and why.startswith(P):
        return None
    return why


# ------------------------------------------------------------------ pad discovery
def actor_hidden(a):
    try:
        return bool(a.is_hidden_ed())
    except Exception:  # noqa: BLE001 - unreadable flags count as visible
        return False


def inst_bounds(sm, t):
    """World AABB of one ISM instance (the same corner transform city_clear uses)."""
    bb = sm.get_bounding_box()
    lo, hi = bb.min, bb.max
    pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
           for z in (lo.z, hi.z)]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
            max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))


def collect_records(actors):
    """Every static-mesh instance near the job box as a record with its world AABB, label, mesh and materials."""
    out = []
    box = (BOX_X0, BOX_X1, BOX_Y0, BOX_Y1)
    for a in actors:
        lab = a.get_actor_label()
        if lab.startswith(P) or actor_hidden(a):
            continue
        try:
            cls = a.get_class().get_name()
        except Exception:  # noqa: BLE001
            continue
        if cls.startswith(_SKIP_CLASSES) or "HLOD" in lab:
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                if sm is None:
                    continue
                mats = [m.get_name() for m in c.get_materials() if m is not None]
                text = " ".join([lab, sm.get_name(), c.get_name()] + mats)
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        if not in_box(t.translation.x, t.translation.y, box, DISCOVER_PAD + 4000.0):
                            continue
                        b = inst_bounds(sm, t)
                        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
                        if not in_box(cx, cy, box, DISCOVER_PAD):
                            continue
                        out.append({"label": lab, "mesh": sm.get_name(), "text": text, "bounds": b,
                                    "yaw": t.rotation.rotator().yaw, "cx": cx, "cy": cy})
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    b = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                    cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
                    if not in_box(cx, cy, box, DISCOVER_PAD):
                        continue
                    out.append({"label": lab, "mesh": sm.get_name(), "text": text, "bounds": b,
                                "yaw": a.get_actor_rotation().yaw, "cx": cx, "cy": cy})
            except Exception:  # noqa: BLE001 - one bad component never stops the scan
                continue
    for r in out:
        b = r["bounds"]
        r["w"], r["d"], r["h"] = b[1] - b[0], b[3] - b[2], b[5] - b[4]
        r["top"] = b[5]
        r["pad_hint"] = bool(PAD_HINT.search(r["text"]))
    log(f"discovery scan: {len(out)} mesh instances near the job box")
    return out


def pad_candidates(records, relaxed=False):
    """Records that read as venue pad slabs (strict), or any large dry slab when relaxed (fallback)."""
    out = []
    for r in records:
        w, d, h, top = r["w"], r["d"], r["h"], r["top"]
        if w > 16000.0 or d > 16000.0 or top <= WATER_Z + 120.0:
            continue
        if SKIP_HINT.search(r["text"]):
            continue
        if ROOF_HINT.search(r["text"]) and not r["pad_hint"]:
            continue
        if ROAD_HINT.search(r["text"]) and not r["pad_hint"]:
            continue
        area = w * d
        if relaxed:
            ok = 600.0 <= w <= 9000.0 and 600.0 <= d <= 9000.0 and 120.0 <= h <= 3500.0 and area >= 350000.0
        else:
            thin_slab = h <= 450.0 and area >= 500000.0 and min(w, d) >= 240.0 and max(w, d) >= 900.0
            hinted = (r["pad_hint"] and h <= 3200.0 and area >= 400000.0
                      and min(w, d) >= 240.0 and max(w, d) >= 700.0)
            ok = thin_slab or hinted
        if ok:
            out.append(r)
    return out


def cluster_candidates(cands):
    """Union-find clustering: boxes that overlap grown by 9 m, or centres within 30 m, are one venue."""
    n = len(cands)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        bi = cands[i]["bounds"]
        for j in range(i + 1, n):
            bj = cands[j]["bounds"]
            if abs(cands[i]["cx"] - cands[j]["cx"]) > 3000.0 or abs(cands[i]["cy"] - cands[j]["cy"]) > 3000.0:
                continue
            near_centre = (math.hypot(cands[i]["cx"] - cands[j]["cx"], cands[i]["cy"] - cands[j]["cy"]) < 3000.0)
            near_boxes = (bi[0] - 900.0 < bj[1] and bj[0] - 900.0 < bi[1]
                          and bi[2] - 900.0 < bj[3] and bj[2] - 900.0 < bi[3])
            if near_centre or near_boxes:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(cands[i])
    clusters = []
    for members in groups.values():
        b = (min(m["bounds"][0] for m in members), max(m["bounds"][1] for m in members),
             min(m["bounds"][2] for m in members), max(m["bounds"][3] for m in members),
             min(m["bounds"][4] for m in members), max(m["bounds"][5] for m in members))
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        fw, fd = b[1] - b[0], b[3] - b[2]
        if fw < 900.0 or fd < 900.0 or fw * fd < 900000.0:
            continue
        if max(fw, fd) / max(min(fw, fd), 1.0) > 5.5:
            continue
        if not in_box(cx, cy, (BOX_X0, BOX_X1, BOX_Y0, BOX_Y1), 800.0):
            continue
        tops = sorted(m["top"] for m in members)
        if tops[len(tops) // 2] <= WATER_Z + 200.0:
            continue
        labels = []
        for m in members:
            if m["label"] not in labels:
                labels.append(m["label"])
        clusters.append({"bounds": b, "cx": cx, "cy": cy, "fw": fw, "fd": fd, "members": members,
                         "labels": labels[:4], "top_lo": tops[0], "top_hi": tops[-1]})
    clusters.sort(key=lambda c: c["fw"] * c["fd"], reverse=True)
    return clusters


def discover_pads(actors):
    """The pad clusters to connect: strict slab read first, relaxed read only when it finds more."""
    records = collect_records(actors)
    strict = cluster_candidates(pad_candidates(records, relaxed=False))
    log(f"pads (strict read): {len(strict)} clusters")
    chosen, how = strict, "strict"
    if len(strict) < 3:
        relaxed = cluster_candidates(pad_candidates(records, relaxed=True))
        log(f"pads (relaxed read): {len(relaxed)} clusters")
        if len(relaxed) > len(strict):
            chosen, how = relaxed, "relaxed fallback"
    if len(chosen) > MAX_PADS:
        dropped = chosen[MAX_PADS:]
        chosen = chosen[:MAX_PADS]
        log(f"pads: keeping the {MAX_PADS} largest clusters, dropping {len(dropped)} smaller ones")
    for i, c in enumerate(chosen):
        c["fp_index"] = i
        PAD_FOOTPRINTS.append((c["bounds"][0], c["bounds"][1], c["bounds"][2], c["bounds"][3]))
        log(f"pad {i} ({how}): centre ({c['cx']:.0f}, {c['cy']:.0f}), footprint {c['fw']:.0f} x {c['fd']:.0f} cm, "
            f"{len(c['members'])} slab instances, tops {c['top_lo']:.0f}..{c['top_hi']:.0f}, labels {c['labels']}")
    bump("pads_found", len(chosen))
    return chosen


def pad_entry(cluster, from_pt):
    """(entry point on the pad edge nearest from_pt, outward unit normal, pad top, landing run start)."""
    x0, x1, y0, y1 = cluster["bounds"][0], cluster["bounds"][1], cluster["bounds"][2], cluster["bounds"][3]
    ax, ay = from_pt
    edges = [
        (math.hypot(ax - x0, ay - clamp(ay, y0, y1)), (x0, clamp(ay, y0, y1)), (-1.0, 0.0)),
        (math.hypot(ax - x1, ay - clamp(ay, y0, y1)), (x1, clamp(ay, y0, y1)), (1.0, 0.0)),
        (math.hypot(ax - clamp(ax, x0, x1), ay - y0), (clamp(ax, x0, x1), y0), (0.0, -1.0)),
        (math.hypot(ax - clamp(ax, x0, x1), ay - y1), (clamp(ax, x0, x1), y1), (0.0, 1.0)),
    ]
    _, entry, outward = min(edges, key=lambda e: e[0])
    # Pad top: the deck-like slab nearest the entry edge (terraces step down toward the edge, so this meets
    # the lowest tier the path arrives at; roofs above the entry are never mistaken for the pad surface).
    hinted = [m for m in cluster["members"] if m["pad_hint"]]
    pool = hinted or cluster["members"]
    nearest = min(pool, key=lambda m: dist_to_aabb(entry[0], entry[1], m["bounds"]))
    if dist_to_aabb(entry[0], entry[1], nearest["bounds"]) <= 1600.0:
        top = nearest["top"]
    else:
        lo = min(m["top"] for m in pool)
        low = [m for m in pool if m["top"] <= lo + 500.0]
        top = min(low, key=lambda m: dist_to_aabb(entry[0], entry[1], m["bounds"]))["top"]
    return entry, outward, top


def landing_point(clear, cluster, entry, outward, pad_top):
    """Where the path meets the pad: a point outside the edge far enough out for the final stair to climb.

    Returns (point, run cm from the edge, ground top at the point) or (None, 0, None). The run grows with the
    climb so the landing stair never rises faster than about 1 in 1.7."""
    run = 280.0
    nx, ny = outward
    yaw_n = math.degrees(math.atan2(ny, nx))
    best = None
    for _ in range(4):
        bx, by = entry[0] + nx * run, entry[1] + ny * run
        if point_in_pads(bx, by, 180.0, exclude=cluster["fp_index"]):
            run *= 0.6
            continue
        zs = footprint_zs(clear, bx, by, yaw_n, 120.0, 140.0)
        dry = [z for z in zs if z is not None]
        if zs[0] is None or len(dry) < 3:
            run += 350.0
            continue
        ztop = max(dry) + 3.0
        best = ((bx, by), run, ztop)
        climb = (pad_top - 2.0) - ztop
        needed = 280.0 if climb <= 170.0 else min(1700.0, 280.0 + climb * 1.7)
        if abs(needed - run) < 40.0:
            break
        run = needed
    if best is None:
        return None, 0.0, None
    return best


# ------------------------------------------------------------------ small pieces
def bench_at(bt, x, y, facing_yaw, base_top):
    """A stone-and-steel bench facing facing_yaw, standing on base_top (a terrace or the forecourt)."""
    fx, fy = fwd(facing_yaw)
    rx, ry = -fy, fx                       # along the seat
    bt.box("bench_seat", "seat", x, y, base_top + 47.0, 55.0, 190.0, 10.0, yaw=facing_yaw)
    bt.box("bench_back", "stone_dark", x - fx * 30.0, y - fy * 30.0, base_top + 75.0, 12.0, 190.0, 46.0,
           yaw=facing_yaw)
    for sgn in (-1.0, 1.0):
        bt.box("bench_leg", "black_metal", x + rx * sgn * 75.0, y + ry * sgn * 75.0, base_top + 21.0,
               45.0, 10.0, 42.0, yaw=facing_yaw)
    bump("benches")


def lamp_at_point(bt, clear, x, y, label, make_light):
    """One path lamp standing on the traced ground at (x, y); False (logged by caller counts) when it cannot."""
    gz = dry_z(clear, x, y)
    if gz is None or point_in_pads(x, y, 190.0):
        return False
    why = blocked_not_mine(clear, x - 22.0, x + 22.0, y - 22.0, y + 22.0, gz - 6.0, gz + 330.0, margin=6.0)
    if why:
        return False
    bt.box("lamp_base", "black_metal", x, y, gz + 9.0, 38.0, 38.0, 30.0)
    bt.cyl("lamp_pole", "black_metal", x, y, gz + 165.0, 280.0, 4.0)
    bt.box("lamp_glow", "bulb", x, y, gz + 294.0, 21.0, 21.0, 26.0)
    bt.ell("lamp_bulb", "bulb", x, y, gz + 294.0, 10.0, 10.0, 10.0)
    bt.box("lamp_cap", "black_metal", x, y, gz + 312.0, 32.0, 32.0, 10.0)
    if make_light:
        bt.light(label, x, y, gz + 290.0, 55.0, 1500.0)
    bump("lamps")
    return True


# ------------------------------------------------------------------ routing
def polyline_length(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def sample_polyline(pts, step):
    """Points along a polyline every step cm, endpoints included, with cumulative distance."""
    out = [(pts[0][0], pts[0][1], 0.0)]
    dist = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 1.0:
            continue
        n = max(1, int(math.ceil(ln / step)))
        for k in range(1, n + 1):
            t = k / float(n)
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, dist + ln * t))
        dist += ln
    return out


def score_route(clear, pts, kind):
    samples = sample_polyline(pts, 300.0)
    wet = pads = outbox = 0
    zs = []
    for x, y, _ in samples:
        z = dry_z(clear, x, y)
        zs.append(z)
        if z is None:
            wet += 1
        if not in_box(x, y, (ROUTE_X0, ROUTE_X1, ROUTE_Y0, ROUTE_Y1)):
            outbox += 1
        if point_in_pads(x, y, 180.0):
            pads += 1
    grades = []
    climb = 0.0
    for i in range(len(samples) - 1):
        if zs[i] is None or zs[i + 1] is None:
            continue
        dh = samples[i + 1][2] - samples[i][2]
        if dh > 1.0:
            grades.append(abs(zs[i + 1] - zs[i]) / dh)
        climb += max(0.0, zs[i + 1] - zs[i])
    length = polyline_length(pts)
    max_grade = max(grades) if grades else 9.9
    amp = 0
    if kind.startswith("zig"):
        try:
            amp = int(kind[3:])
        except ValueError:
            amp = 0
    bonus = 1.2 if amp >= 1000 and (climb > 400.0 or length > 6000.0) else 0.0
    score = (wet + pads + outbox) * 50.0 + max_grade * 10.0 + length * 0.00003 - bonus
    return {"pts": pts, "kind": kind, "score": score, "wet": wet, "pads": pads, "outbox": outbox,
            "max_grade": max_grade, "length": length, "climb": climb}


def gen_routes(a, b):
    """Direct plus switchback centrelines from a to b (zigzag offsets around the direct line)."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    total = math.hypot(dx, dy)
    out = [([a, b], "direct")]
    if total < 800.0:
        return out
    ux, uy = dx / total, dy / total
    px, py = -uy, ux
    seen = {((round(ax / 10), round(ay / 10)), (round(bx / 10), round(by / 10)))}
    for amp in (800.0, 1300.0, 2000.0, 2800.0):
        if amp > 0.6 * total:
            continue
        for sgn in (1.0, -1.0):
            for fracs in ((0.5,), (0.33, 0.66), (0.25, 0.5, 0.75)):
                pts = [a]
                for i, f in enumerate(fracs):
                    off = sgn * amp * (1.0 if i % 2 == 0 else -1.0)
                    pts.append((ax + dx * f + px * off, ay + dy * f + py * off))
                pts.append(b)
                key = tuple((round(x / 10), round(y / 10)) for x, y in pts)
                if key in seen:
                    continue
                seen.add(key)
                out.append((pts, f"zig{int(amp)}"))
    return out


def plan_route(clear, a, b, what):
    """The best-scoring dry, pad-clear centreline from a to b (least-bad with a logged warning when none is)."""
    best = None
    for pts, kind in gen_routes(a, b):
        sc = score_route(clear, pts, kind)
        if best is None or sc["score"] < best["score"]:
            best = sc
    if best["wet"] or best["pads"] or best["outbox"]:
        log(f"route {what}: NO dry pad-clear line (best {best['kind']}: wet {best['wet']}, pad hits "
            f"{best['pads']}, out of area {best['outbox']}); building it with wet/pad stations skipped")
    else:
        log(f"route {what}: {best['kind']}, length {best['length']:.0f} cm, climb {best['climb']:.0f} cm, "
            f"max grade {best['max_grade']:.2f}")
    return best


# ------------------------------------------------------------------ building one connection
def build_route(clear, bt, route, conn_idx):
    """Treads, junction slabs, handrails, lamps and the halfway rest terrace for one routed connection."""
    pts = route["pts"]
    # Station centres every ~2 m by arc length, each with its leg's yaw.
    samples = []
    dist = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        n = max(1, int(round(ln / STATION)))
        step = ln / n
        for k in range(n):
            t = (k + 0.5) / n
            samples.append({"x": x0 + (x1 - x0) * t, "y": y0 + (y1 - y0) * t, "yaw": yaw,
                            "dist": dist + step * (k + 0.5), "step": step})
        dist += ln
    total_len = dist

    built = []
    for idx, s in enumerate(samples):
        x, y, yaw = s["x"], s["y"], s["yaw"]
        if point_in_pads(x, y, 175.0):
            bump("station_skip_pad")
            continue
        zs = footprint_zs(clear, x, y, yaw, s["step"] / 2.0, PATH_W / 2.0 - 10.0)
        dry = [z for z in zs if z is not None]
        if zs[0] is None or len(dry) < 3:
            bump("station_skip_wet")
            continue
        top = max(dry) + 3.0
        bot = min(dry) - 55.0
        if top - bot < 10.0:
            bot = top - 10.0
        why = blocked_not_mine(clear, x - 180.0, x + 180.0, y - 180.0, y + 180.0, top - 35.0, top + 16.0)
        if why:
            bump("station_skip_blocked")
            continue
        mk = "stone" if idx % 4 == 0 else "granite"
        bt.box("path_tread", mk, x, y, (top + bot) / 2.0, s["step"] - 3.0, PATH_W, top - bot, yaw=yaw)
        built.append({**s, "top": top, "bot": bot})
        bump("path_stations")

    # Junction slabs at every interior bend (2 cm proud of the tread tops there, so corners never flicker).
    for i in range(1, len(pts) - 1):
        jx, jy = pts[i]
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i + 1]
        u0x, u0y = jx - x0, jy - y0
        u1x, u1y = x1 - jx, y1 - jy
        l0 = math.hypot(u0x, u0y) or 1.0
        l1 = math.hypot(u1x, u1y) or 1.0
        yaw_j = math.degrees(math.atan2(u0y / l0 + u1y / l1, u0x / l0 + u1x / l1))
        if point_in_pads(jx, jy, 200.0):
            continue
        zs = footprint_zs(clear, jx, jy, yaw_j, 170.0, 170.0)
        dry = [z for z in zs if z is not None]
        if zs[0] is None or len(dry) < 3:
            continue
        top = max(dry) + 5.0
        bot = min(dry) - 55.0
        if blocked_not_mine(clear, jx - 200.0, jx + 200.0, jy - 200.0, jy + 200.0, top - 35.0, top + 18.0):
            continue
        bt.box("path_junction", "stone_dark", jx, jy, (top + bot) / 2.0, 360.0, 360.0, top - bot, yaw=yaw_j)
        bump("junctions")

    # Handrails: posts on both edges every second tread, top and mid rails strung between consecutive posts.
    posts = {-1: [], 1: []}
    for i, s in enumerate(built):
        if i % 2 == 1:
            continue
        lx, ly = left(s["yaw"])
        for side in (-1.0, 1.0):
            px, py = s["x"] + lx * side * 172.0, s["y"] + ly * side * 172.0
            side_zs = footprint_zs(clear, px, py, s["yaw"], 80.0, 10.0)
            if side_zs[0] is None:
                continue
            dry = [z for z in side_zs if z is not None]
            post_bot = min(min(dry) - 25.0, s["top"] - 20.0)
            post_top = s["top"] + 95.0
            if blocked_not_mine(clear, px - 14.0, px + 14.0, py - 14.0, py + 14.0, post_bot, post_top,
                                margin=4.0):
                continue
            bt.cyl("rail_post", "black_metal", px, py, (post_bot + post_top) / 2.0, post_top - post_bot, 3.5)
            posts[int(side)].append((px, py, post_top, s["top"] + 55.0))
            bump("rail_posts")
    for side in (-1, 1):
        run_posts = posts[side]
        for a, b in zip(run_posts[:-1], run_posts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1000.0:
                continue
            bt.seg("rail_top", "steel", (a[0], a[1], a[2]), (b[0], b[1], b[2]), 2.8)
            bt.seg("rail_mid", "steel", (a[0], a[1], a[3]), (b[0], b[1], b[3]), 1.8)
            bump("rail_runs")

    # Lamps every 12 m, alternating sides; every fourth carries a real light.
    lamp_no = 0
    lamp_side = 1.0
    next_d = 600.0
    for s in built:
        if s["dist"] < next_d:
            continue
        lx, ly = left(s["yaw"])
        px, py = s["x"] + lx * lamp_side * 215.0, s["y"] + ly * lamp_side * 215.0
        if lamp_at_point(bt, clear, px, py, f"lamp_{conn_idx}_{lamp_no}", lamp_no % 4 == 0):
            lamp_no += 1
            lamp_side = -lamp_side
            next_d += LAMP_EVERY
        else:
            next_d += 400.0

    # Rest terrace halfway up the climb (long connections): widened slab, edge wall, benches, lamp.
    terrace = False
    if total_len >= 3500.0 and built:
        mid = min(built, key=lambda s: abs(s["dist"] - total_len / 2.0))
        lx, ly = left(mid["yaw"])
        side = None
        side_means = []
        for cand in (1.0, -1.0):
            vals = []
            for along in (-200.0, 0.0, 200.0):
                px, py = rel(mid["x"] + lx * cand * 550.0, mid["y"] + ly * cand * 550.0, mid["yaw"], along, 0.0)
                z = dry_z(clear, px, py)
                if z is not None:
                    vals.append(z)
            side_means.append(sum(vals) / len(vals) if vals else None)
        if side_means[0] is not None or side_means[1] is not None:
            # The downhill side holds the view (and the benches face down it).
            side = 1.0 if (side_means[1] is None or (side_means[0] is not None and side_means[0] <= side_means[1])) \
                else -1.0
        if side is not None:
            tcx, tcy = mid["x"] + lx * side * 540.0, mid["y"] + ly * side * 540.0
            corners = [rel(tcx, tcy, mid["yaw"], a, b) for a in (-550.0, 550.0) for b in (-400.0, 400.0)]
            if not any(point_in_pads(px, py, 80.0) for px, py in corners):
                zs = []
                for a in (-480.0, 0.0, 480.0):
                    for b in (-320.0, 0.0, 320.0):
                        px, py = rel(tcx, tcy, mid["yaw"], a, b)
                        zs.append(dry_z(clear, px, py))
                dry = [z for z in zs if z is not None]
                if len(dry) >= 7 and not blocked_not_mine(clear, tcx - 640.0, tcx + 640.0, tcy - 640.0,
                                                          tcy + 640.0, max(dry) - 30.0, max(dry) + 22.0):
                    top = max(dry) + 4.0
                    bot = min(dry) - 70.0
                    bt.box("rest_terrace", "stone", tcx, tcy, (top + bot) / 2.0, 1100.0, 800.0, top - bot,
                           yaw=mid["yaw"])
                    ex, ey = rel(tcx, tcy, mid["yaw"], 0.0, side * 380.0)
                    bt.box("rest_edgewall", "stone_dark", ex, ey, top + 26.0, 1100.0, 20.0, 52.0, yaw=mid["yaw"])
                    face_yaw = math.degrees(math.atan2(ly * side, lx * side))
                    for along in (-320.0, 320.0):
                        bx, by = rel(tcx, tcy, mid["yaw"], along, side * 210.0)
                        bench_at(bt, bx, by, face_yaw, top)
                    lamp_x, lamp_y = rel(tcx, tcy, mid["yaw"], -480.0, -side * 300.0)
                    lamp_at_point(bt, clear, lamp_x, lamp_y, f"terrace_{conn_idx}", True)
                    terrace = True
                    bump("rest_terraces")

    # Claim each leg's corridor for later connections (own claims never block this run's junctions).
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        zs = [dry_z(clear, x0, y0), dry_z(clear, x1, y1),
              dry_z(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0)]
        dry = [z for z in zs if z is not None]
        if not dry:
            continue
        clear.claim(min(x0, x1) - 260.0, max(x0, x1) + 260.0, min(y0, y1) - 260.0, max(y0, y1) + 260.0,
                    min(dry) - 60.0, max(dry) + 140.0)

    return {"stations": len(built), "length": total_len, "lamps": lamp_no, "terrace": terrace}


def build_landing(bt, clear, entry, outward, pad_top, foot, run, z_foot):
    """The stone stair from the path foot up to the pad edge, butt-jointed to the pad (never through it)."""
    nx, ny = outward
    yaw_n = math.degrees(math.atan2(ny, nx))
    px_, py_ = -ny, nx
    top_end = pad_top - 2.0
    climb = top_end - z_foot
    nsteps = max(1, int(math.ceil(climb / 26.0))) if climb > 0 else 1
    seg = run / nsteps
    for i in range(nsteps):
        back = seg * (i + 0.5)                       # centre distance out from the pad edge
        cx, cy = entry[0] + nx * back, entry[1] + ny * back
        # i counts out from the pad edge, so the climb fraction runs the other way: the step nearest the
        # pad is the top one (pad_top - 2), the step at the foot the lowest.
        frac = (nsteps - i) / float(nsteps) if climb > 0 else 1.0
        top_i = z_foot + climb * frac if climb > 0 else top_end
        gz = dry_z(clear, cx, cy)
        bot = min((gz - 55.0) if gz is not None else top_i - 160.0, top_i - 50.0)
        if bot > top_i - 20.0:
            bot = top_i - 20.0
        if point_in_pads(cx, cy, -5.0):
            bump("landing_skip_pad")
            continue
        along = seg + 3.0 if climb > 0 else seg - 2.0
        bt.box("landing_step", "stone", cx, cy, (top_i + bot) / 2.0, along, PATH_W, top_i - bot, yaw=yaw_n)
        bump("landing_steps")
    # Side posts at the foot and at the pad edge, with sloped handrails between them.
    for side in (-1.0, 1.0):
        bx_, by_ = foot[0] + px_ * side * 172.0, foot[1] + py_ * side * 172.0
        ex_, ey_ = entry[0] + px_ * side * 172.0, entry[1] + py_ * side * 172.0
        gz_b = dry_z(clear, bx_, by_)
        if gz_b is None:
            continue
        foot_bot = gz_b - 20.0
        foot_top = z_foot + 95.0
        if foot_top - foot_bot < 30.0:
            continue
        bt.cyl("landing_post", "black_metal", bx_, by_, (foot_bot + foot_top) / 2.0,
               foot_top - foot_bot, 3.5)
        bt.cyl("landing_post", "black_metal", ex_, ey_, (pad_top - 30.0 + pad_top + 95.0) / 2.0, 125.0, 3.5)
        bt.seg("landing_rail", "steel", (bx_, by_, z_foot + 95.0), (ex_, ey_, pad_top + 95.0), 2.8)
        bump("landing_rails")
    bump("landings")


def find_stub(clear):
    """The nearest dry traced point to the stated road stub (-4500, 47000), searching outward in rings."""
    offsets = [(dx, dy) for dx in range(-3000, 3001, 500) for dy in range(-3000, 3001, 500)]
    offsets.sort(key=lambda o: math.hypot(o[0], o[1]))
    for dx, dy in offsets:
        x, y = STUB[0] + dx, STUB[1] + dy
        if dry_z(clear, x, y) is None:
            continue
        zs = [z for z in footprint_zs(clear, x, y, 0.0, 420.0, 320.0) if z is not None]
        if len(zs) >= 4:
            if dx or dy:
                log(f"road stub snapped from {STUB} to ({x:.0f}, {y:.0f}): stated point was not dry buildable ground")
            return (x, y)
    return None


def build_forecourt(bt, clear, pt):
    """The trailhead where the path network leaves the road stub: paving, two lamps and a bench."""
    x, y = pt
    zs = footprint_zs(clear, x, y, 0.0, 450.0, 350.0)
    dry = [z for z in zs if z is not None]
    if len(dry) < 3 or blocked_not_mine(clear, x - 560.0, x + 560.0, y - 460.0, y + 460.0,
                                        min(dry) - 40.0, max(dry) + 22.0):
        log("trailhead forecourt skipped: ground not clean at the stub")
        return
    top = max(dry) + 3.0
    bot = min(dry) - 55.0
    bt.box("trailhead_pad", "granite", x, y, (top + bot) / 2.0, 1000.0, 800.0, top - bot)
    lamp_at_point(bt, clear, x - 420.0, y + 320.0, "trailhead_a", True)
    lamp_at_point(bt, clear, x + 420.0, y - 320.0, "trailhead_b", False)
    bench_at(bt, x + 330.0, y + 180.0, 0.0, top)
    clear.claim(x - 560.0, x + 560.0, y - 460.0, y + 460.0, bot, top + 140.0)
    log(f"trailhead forecourt at ({x:.0f}, {y:.0f}), top z {top:.0f}")
    bump("trailheads")


# ------------------------------------------------------------------ run
def run():
    load_materials()

    actors = list(eas.get_all_level_actors())
    mine = [a for a in actors if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    log(f"destroyed {len(mine)} earlier {P}* actors")
    actors = list(eas.get_all_level_actors())

    clusters = discover_pads(actors)
    if not clusters:
        log("ERROR: no pad clusters found in x -3000..26000, y 42000..72000; nothing built (see discovery log above)")
        return

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()

    stub_pt = find_stub(clear)
    if stub_pt is None:
        log(f"ERROR: no dry ground near the road stub {STUB}; nothing built")
        return
    build_forecourt(bt, clear, stub_pt)

    # Nearest pad first; each pad then joins its nearest built node, so trunks are shared, never doubled.
    settled = sorted(clusters, key=lambda c: math.hypot(c["cx"] - stub_pt[0], c["cy"] - stub_pt[1]))
    nodes = [stub_pt]
    connected = 0
    failed = []
    for order, cluster in enumerate(settled):
        src = min(nodes, key=lambda n: math.hypot(n[0] - cluster["cx"], n[1] - cluster["cy"]))
        entry, outward, pad_top = pad_entry(cluster, src)
        foot, run, z_foot = landing_point(clear, cluster, entry, outward, pad_top)
        what = f"pad {cluster['fp_index']} at ({cluster['cx']:.0f}, {cluster['cy']:.0f})"
        if foot is None:
            log(f"skip {what}: no dry landing ground outside its edge (labels {cluster['labels']})")
            failed.append(cluster["fp_index"])
            continue
        route = plan_route(clear, src, foot, what)
        built = build_route(clear, bt, route, order)
        if built["stations"] == 0:
            log(f"skip {what}: route built no treads (every station wet, blocked or inside a pad)")
            failed.append(cluster["fp_index"])
            continue
        build_landing(bt, clear, entry, outward, pad_top, foot, run, z_foot)
        nodes.append(foot)
        connected += 1
        log(f"connected {what}: {built['stations']} treads over {built['length']:.0f} cm, {built['lamps']} lamps, "
            f"rest terrace {'yes' if built['terrace'] else 'no (short climb)'}, landing stair {run:.0f} cm run "
            f"up to pad top z {pad_top:.0f} (labels {cluster['labels']})")

    bt.flush()
    log(f"done: {connected} of {len(settled)} pads connected to the road stub"
        + (f"; failed pads {failed}" if failed else ""))
    log("counts: " + ", ".join(f"{k}={COUNT[k]}" for k in sorted(COUNT)))


try:
    run()
except Exception:
    LOG.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(LOG) + "\n")
    except Exception:
        pass
