"""city_crossings: every crossing brought up to the photoreal bar (job 32 of the office swarm).

SWARM.md job 32, word for word:
"Detail on what `city_grid` laid: kerb ramps with tactile paving at every crossing, traffic signals and pedestrian
signals on poles at every grid intersection, stop lines, lane arrows, street name signs (invented names) at the
corners, storm drains and manholes where missing. **Where:** the intersections and the 10 m of street and corner
sidewalk around each one. Road markings float 0.5 cm above the asphalt; check there is no existing marking there
first."

Bridget's brief for the Dec 12 pass: "Bring every crossing up to the Dec 12 photoreal bar: real zebra paint with worn
edges, kerb ramps with tactile paving, proper signal poles and push buttons, refuge islands. Real-looking meshes or
pack assets only, no engine-cube stand-ins, no people, no real brands (Wurkit logo only), no browns. Seam-check it
against job 34's roads, the district jobs 35-39 and the tram line on main, so no crossing lands on a tram track, a kerb
or a planter."

Which crossings: every junction leg that carries a zebra, downtown (city_grid, gridx_) and in the outskirts (job 34's
out_roads, oroadx_). The junctions come from the plans (city_plan, outskirts_plan, and out_roads' street list); a leg
counts only where a downward trace at three of its zebra bars stands on city_grid's or job 34's white paint. A leg
whose bars are under job 68's cobble crossing (upbx_crossing_*) or under anything else within 40 cm is left alone and
logged. Junctions with three or more zebra legs are signalised; the others get the paint wear, the ramp check, the
arrows and the refuges only.

What it does (prefix xwkx_, folder City/Crossings, new assets only in /Game/City/Crossings):
- Additions only. At the start it destroys only its own xwkx_ actors (the Dec 11 run's cube-and-cylinder signals and
  box arrows among them). Removes nothing else, moves nothing, saves nothing. No engine shapes are used any more.
- Worn zebra paint: one deferred decal over each zebra (M_XWear, world-aligned to the bars, so no UV guesswork): the
  bar edges are chipped and frayed (2-6 cm, generated mask T_XWear), more in the wheel paths of every lane, with a
  light road film in the wheel paths. Where the paint is worn through, city_grid's asphalt texture shows. The decal
  covers the zebra band only (16 cm deep) and changes nothing between the bars.
- Kerb ramps with tactile paving: city_grid and job 34 already lay a dropped kerb, a ramp and 80 cm of truncated-dome
  paving at both ends of every zebra. Each end is checked with a trace (dropped kerb ~1 cm over the road vs. a 15 cm
  kerb). Where a zebra ends at a full-height kerb with a sidewalk behind it, a bolt-on asphalt kerb ramp goes in the
  gutter (between the bar ends and the kerb face) with a 60 cm tactile strip on the sidewalk at its head. Ends with no
  sidewalk, or a road too steep for a bolt-on ramp, are logged.
- Signals, on generated meshes: on the corner to the right of each approach, a tapered round pole on a bolted base
  plate with clamp collars; a tapered mast arm over the inbound lanes; a three-aspect vehicle head over each inbound
  lane (backplate with a white retroreflective border, tube visors, domed lenses) and a second head on the pole; two
  pedestrian heads (hooded, raised-hand and walking-figure lenses from a generated icon texture) aimed at the far ends
  of the two zebras at that corner; a green street-name plate on the arm, lettered both sides (TextRender, invented
  names). One phase city-wide: avenues green, cross streets red; people crossing a cross street see the walking
  figure, people crossing an avenue the raised hand.
- Push buttons: at both ends of every zebra of a signalised junction, a post on the ramp's level landing with a
  push-button unit facing the crossing (steel button, walking-figure sign, raised tactile arrow pointing across).
- Refuge islands: where a zebra crosses a road with a median (the tram roads and the Paseo north, out_roads'
  TRAM_ROADS), a kerbed island nose either side of the zebra on the median line (2 m wide like the median, granite
  kerb, pavers), the zebra itself the at-grade cut-through between them, and a reflective bollard on each nose. The
  far nose fills the gap between the zebra and job 34's median cap at 9 m.
- Lane arrows: one per inbound lane, tip 60 cm behind the stop bar, generated outlines painted with city_grid's worn
  white paint: straight, straight-and-left, straight-and-right, left or right, from the legs open at that junction.
- Stop lines, drains and manholes: city_grid and job 34 lay them on every leg already, so none is added.
- Every height comes from a downward trace that reads what it stands on. Poles and posts stand only on sidewalk,
  corner pad or ramp-landing tops at sidewalk height (never on a kerb), arrows and islands only on bare asphalt, and
  every piece taller than a marking is checked with city_clear.Clearance (tram columns and stations, lamps, trees,
  planters, cars) and claimed once built.
- Instanced: one actor per part and material across the city, plus one decal actor per zebra and the name texts.

Run in the live editor (PC session only, after jobs 34-39, 60 and 68):
    py "Scripts/city_crossings.py"
Log: city_crossings.txt next to this script. The two source PNGs are in Content/City/Crossings/Source; set the
environment variable XWALK_REGEN=1 to generate them again.
"""
import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())

P = "xwkx_"
FOLDER = "City/Crossings"
ASSETS = "/Game/City/Crossings"
MESHD = ASSETS + "/Meshes"
GRID = "/Game/City/Grid"
SRC = os.path.join(PROJECT, "Content", "City", "Crossings", "Source")
FLIP = True        # triangle winding of generated meshes, as city_grid / neon_globe

# ------------------------------------------------------------------ the streets (cm), as city_grid / out_roads
SW = CP.SIDEWALK                 # 500
REVEAL = 15.0                    # kerb / sidewalk top over the asphalt
XW0, XW1 = 250.0, 650.0          # zebra band, out from the block line
MED_HALF = 100.0                 # tram-road median: kerb faces at +-100
PASEO_C = (OP.PASEO_NORTH[0] + OP.PASEO_NORTH[1]) / 2.0          # -4330
PASEO_HC = (OP.PASEO_NORTH[1] - OP.PASEO_NORTH[0]) / 2.0 - 25.0  # 975
PASEO_EAST = PASEO_C + PASEO_HC + SW                              # -2855
TRAM_ROADS = {("x", 60000.0), ("x", -72000.0), ("y", -89830.0), ("y", PASEO_C)}   # out_roads.TRAM_ROADS
LANES = {"grid": (225.0, 575.0), "median": (315.0, 745.0), "paseo": (250.0, 562.5)}   # inbound lane centres
WHEEL = {"grid": (0.0, 375.0, 750.0), "median": (100.0, 430.0, 960.0), "paseo": (100.0, 312.5, 725.0)}  # in, lane, out

AVENUE_NAMES = {-17830.0: "AL NOOR AVENUE", -29830.0: "MARINA AVENUE", -41830.0: "ORCHID AVENUE",
                -53830.0: "WEST GATE AVENUE", -65830.0: "CEDAR HILL AVENUE", -77830.0: "CANYON AVENUE",
                -89830.0: "SKYLINE DRIVE", PASEO_C: "THE PASEO"}
CROSS_NAMES = {24000.0: "NORTH GATE ROAD", 12000.0: "GARDEN ROAD", 0.0: "CENTRAL AXIS", -12000.0: "HARBOUR ROAD",
               -24000.0: "SOUTH GATE ROAD", -36000.0: "SUNSET ROAD", 36000.0: "HALCYON BOULEVARD",
               48000.0: "LAUREL ROAD", 60000.0: "NORTH RIM ROAD", -48000.0: "MERIDIAN ROAD",
               -60000.0: "JASMINE ROAD", -72000.0: "SOUTH RIM ROAD"}

# ------------------------------------------------------------------ the hardware (cm)
POLE_IN = 250.0          # signal pole: this far in from both box edges of its corner
POLE_H = 650.0
ARM_Z = 600.0            # mast arm centre line over the sidewalk
HEAD_Z = 520.0           # vehicle heads on the arm (housing centre); the hanger reaches the arm
SIDE_HEAD_Z = 345.0      # second vehicle head, on the pole
PED_Z = 245.0            # pedestrian heads (housing centre)
PLATE_D = 260.0          # name plate centre, out along the arm from the pole
BTN_S = 215.0            # push-button post: along the leg (35 cm short of the zebra) ...
BTN_V = 250.0            # ... and in from the kerb face (the ramp's level landing)
NOSE_A = (655.0, 899.5)  # refuge nose beyond the zebra, up to job 34's median cap (900)
NOSE_B = (45.0, 245.0)   # refuge nose on the junction side
ARROW_TIP, ARROW_LEN = 850.0, 450.0
SURF_TOL = 3.0           # a pole / post spot: within this of sidewalk height over the nearest asphalt ...
SURF_GRADE = 0.05        # ... plus this much a cm of distance from where that asphalt was read (graded streets)

STREET_P = ("gridx_", "oroadx_")
SURF_KEYS = ("asph_", "paint_", "walk_", "kerb", "corner_pad", "fillet_pad", "drop_", "drain", "manhole",
             "base_course", "median_soil", "end_wall", "retaining")
COBBLE = "upbx_crossing"

L = []
COUNT = {}
TEXTS = []
DECALS = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(k, n=1):
    COUNT[k] = COUNT.get(k, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by part key (one mesh, one material list and one shadow flag per key); flush() spawns one
    actor each."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mats, t, shadow=True):
        self.q.setdefault(key, (mesh, mats, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (mesh, mats, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, mats, ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}
        return n


# ------------------------------------------------------------------ generated meshes
def build_mesh(name, verts, uvs, groups, collision=None):
    """A static mesh asset in MESHD (neon_globe's builder). A triangle faces the way (b - a) x (c - a) points.
    collision: None (visual only: markings, overhead parts), "complex" (collides with its own triangles, for the
    walkable kerb ramps, tactile strips and refuge islands, as city_grid does its kerbs and ramps) or "upright" (a
    simple 10-sided k-DOP round the vertical axis, for poles, posts and bollards)."""
    path = f"{MESHD}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    sm = sm or tools.create_asset(name, MESHD, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(sum(len(t) for _, t in groups))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    for slot, tris in groups:
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, slot)
        for a, b, c in tris:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    if collision:
        set_collision(sm, name, collision)
    return sm


def set_collision(sm, name, kind):
    """Collision for a generated mesh (best effort, logged when the editor refuses it)."""
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.remove_collisions(sm)          # a rerun would stack a second k-DOP on the first
        if kind == "upright":
            sub.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: simple collision not set ({e})")
    try:
        bs = sm.get_editor_property("body_setup")
        flag = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if kind == "complex" else \
            unreal.CollisionTraceFlag.CTF_USE_DEFAULT
        if bs is not None:
            bs.set_editor_property("collision_trace_flag", flag)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: collision trace flag not set ({e})")


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _area2(poly):
    n = len(poly)
    return sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))


def ear_clip(poly):
    """Triangles (index triples) of a simple polygon given in 2D, either winding."""
    idx = list(range(len(poly)))
    if _area2(poly) < 0:
        idx.reverse()

    def side(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    def inside(p, a, b, c):
        d1, d2, d3 = side(p, a, b), side(p, b, c), side(p, c, a)
        return not ((d1 < -1e-9 or d2 < -1e-9 or d3 < -1e-9) and (d1 > 1e-9 or d2 > 1e-9 or d3 > 1e-9))
    out = []
    while len(idx) > 3:
        n = len(idx)
        for k in range(n):
            i0, i1, i2 = idx[(k - 1) % n], idx[k], idx[(k + 1) % n]
            a, b, c = poly[i0], poly[i1], poly[i2]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(cr) <= 1e-9:            # a straight-through vertex: drop it (no area)
                idx.pop(k)
                break
            if cr < 0:
                continue                   # reflex: not an ear
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            raise RuntimeError(f"ear_clip: no ear left in a polygon of {len(poly)} points")
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def ident(p):
    return p


def about_x(dx=0.0, dy=0.0, dz=0.0):
    """Local (x, y, z) of a lathe about local z -> mesh (z + dx, x + dy, y + dz): the axis runs along mesh +x."""
    return lambda p: (p[2] + dx, p[0] + dy, p[1] + dz)


def yz_plane(x0):
    """Local (x, y, z) of a prism -> mesh (z + x0, x, y): a shape drawn in the mesh's y-z plane, extruded along +x."""
    return lambda p: (p[2] + x0, p[0], p[1])


class Geo:
    """Indexed triangles; tri() orders each triangle so it faces `want`; slots keep their first-use order. A mapping
    xf (local -> mesh coordinates: a rotation and a shift) lets one builder make parts that face any way."""

    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append((float(uv[0]), float(uv[1])))
        return len(self.v) - 1

    def tri(self, i, j, k, want, slot):
        n = _cross(_sub(self.v[j], self.v[i]), _sub(self.v[k], self.v[i]))
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-10:
            return
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            j, k = k, j
        self.g.setdefault(slot, []).append((i, j, k))

    def quad(self, a, b, c, d, want, slot):
        self.tri(a, b, c, want, slot)
        self.tri(a, c, d, want, slot)

    @staticmethod
    def _dir(xf, p, w):
        q0, q1 = xf(p), xf((p[0] + w[0], p[1] + w[1], p[2] + w[2]))
        return (q1[0] - q0[0], q1[1] - q0[1], q1[2] - q0[2])

    def lathe(self, prof, seg, slot, xf=ident, a0=0.0, a1=2 * math.pi, flip=False):
        """A surface of revolution about local z. prof is [(r, z), ...] going out, up and back in, so its faces point
        away from the axis (flip=True: toward it). Hard edges between profile segments."""
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            nr, nz = z1 - z0, -(r1 - r0)                 # outward normal in the (r, z) plane
            if flip:
                nr, nz = -nr, -nz
            ring = []
            for s in range(seg + 1):
                a = a0 + (a1 - a0) * s / seg
                ca, sa = math.cos(a), math.sin(a)
                ring.append((self.vert(xf((r0 * ca, r0 * sa, z0)), (s / seg * 2.0, z0 / 50.0)),
                             self.vert(xf((r1 * ca, r1 * sa, z1)), (s / seg * 2.0, z1 / 50.0))))
            for s in range(seg):
                am = a0 + (a1 - a0) * (s + 0.5) / seg
                rm, zm = (r0 + r1) / 2.0, (z0 + z1) / 2.0
                want = self._dir(xf, (rm * math.cos(am), rm * math.sin(am), zm),
                                 (nr * math.cos(am), nr * math.sin(am), nz))
                self.quad(ring[s][0], ring[s + 1][0], ring[s + 1][1], ring[s][1], want, slot)

    def prism(self, poly, z0, z1, slot, xf=ident, top=True, bottom=True, sides=True, uvs=None, inward=False):
        """A polygon (local x, y) extruded from z0 to z1: hard-edged sides (facing out, or in), caps by ear clipping."""
        n = len(poly)
        ccw = _area2(poly) > 0
        if sides:
            for i in range(n):
                (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
                dx, dy = x1 - x0, y1 - y0
                nrm = (dy, -dx, 0.0) if ccw else (-dy, dx, 0.0)
                if inward:
                    nrm = (-nrm[0], -nrm[1], 0.0)
                ln = math.hypot(dx, dy)
                ids = [self.vert(xf((x0, y0, z0)), (0.0, z0 / 50.0)),
                       self.vert(xf((x1, y1, z0)), (ln / 50.0, z0 / 50.0)),
                       self.vert(xf((x1, y1, z1)), (ln / 50.0, z1 / 50.0)),
                       self.vert(xf((x0, y0, z1)), (0.0, z1 / 50.0))]
                self.quad(*ids, want=self._dir(xf, ((x0 + x1) / 2, (y0 + y1) / 2, z0), nrm), slot=slot)
        tris = ear_clip(poly) if (top or bottom) else []
        for z, up, on in ((z1, 1.0, top), (z0, -1.0, bottom)):
            if not on:
                continue
            ids = [self.vert(xf((x, y, z)), uvs((x, y)) if uvs else (x / 50.0, y / 50.0)) for x, y in poly]
            for a, b, c in tris:
                self.tri(ids[a], ids[b], ids[c], self._dir(xf, (poly[a][0], poly[a][1], z), (0.0, 0.0, up)), slot)

    def band(self, outer, inner, z_out, z_in, up, slot, xf=ident):
        """A band between two polygons with matching vertex counts (a frame or a chamfer), facing up (or down)."""
        n = len(outer)
        for i in range(n):
            j = (i + 1) % n
            ids = [self.vert(xf((outer[i][0], outer[i][1], z_out))), self.vert(xf((outer[j][0], outer[j][1], z_out))),
                   self.vert(xf((inner[j][0], inner[j][1], z_in))), self.vert(xf((inner[i][0], inner[i][1], z_in)))]
            mx, my = (outer[i][0] + outer[j][0]) / 2.0, (outer[i][1] + outer[j][1]) / 2.0
            ix, iy = (inner[i][0] + inner[j][0]) / 2.0, (inner[i][1] + inner[j][1]) / 2.0
            k = 0.0 if abs(z_out - z_in) < 1e-6 else 1.0
            w = ((mx - ix) * k, (my - iy) * k, up * max(abs(mx - ix), abs(my - iy), 1.0))
            self.quad(*ids, want=self._dir(xf, (mx, my, z_out), w), slot=slot)

    def shell(self, r, t, z0, z1, a0, a1, seg, slot, xf=ident):
        """A visor: part of a thin cylindrical shell about local z, angles a0..a1, inner radius r, thickness t."""
        ro = r + t
        self.lathe([(ro, z0), (ro, z1)], seg, slot, xf, a0, a1)                  # outer face
        self.lathe([(r, z0), (r, z1)], seg, slot, xf, a0, a1, flip=True)         # inner face
        self.lathe([(r, z1), (ro, z1)], seg, slot, xf, a0, a1)                   # front rim
        self.lathe([(r, z0), (ro, z0)], seg, slot, xf, a0, a1, flip=True)        # back rim
        for a, sgn in ((a0, -1.0), (a1, 1.0)):                                   # the two cut edges
            ca, sa = math.cos(a), math.sin(a)
            ids = [self.vert(xf((r * ca, r * sa, z0))), self.vert(xf((ro * ca, ro * sa, z0))),
                   self.vert(xf((ro * ca, ro * sa, z1))), self.vert(xf((r * ca, r * sa, z1)))]
            self.quad(*ids, want=self._dir(xf, (r * ca, r * sa, z0), (-sa * sgn, ca * sgn, 0.0)), slot=slot)

    def build(self, name, collision=None):
        return build_mesh(name, self.v, self.uv, list(self.g.items()), collision)


def rrect(w, h, r, n=4, cx=0.0, cy=0.0):
    """Rounded rectangle (w x h, corner radius r, n steps a corner), counter-clockwise."""
    out = []
    for qx, qy, a0 in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        ox, oy = cx + qx * (w / 2.0 - r), cy + qy * (h / 2.0 - r)
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            out.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return out


def chamfer_rect(w, h, c):
    x, y = w / 2.0, h / 2.0
    return [(x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c)]


def offset_convex(poly, d):
    """A convex counter-clockwise polygon moved d inward (vertex count kept)."""
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*e1) or 1.0, math.hypot(*e2) or 1.0
        n1 = (-e1[1] / l1, e1[0] / l1)                  # inward normals of a CCW polygon
        n2 = (-e2[1] / l2, e2[0] / l2)
        b = (n1[0] + n2[0], n1[1] + n2[1])
        bl = math.hypot(*b) or 1.0
        cos_h = max(0.2, (b[0] * n1[0] + b[1] * n1[1]) / bl)
        out.append((p1[0] + b[0] / bl * d / cos_h, p1[1] + b[1] / bl * d / cos_h))
    return out


def m_pole():
    """Signal pole, origin at the base on the paving: bolted base plate (2 cm into the paving), anchor nuts, cast base
    collar, shaft tapering 11 -> 8 cm, cap, and clamp collars at the arm, the side head and the pedestrian heads."""
    g = Geo()
    g.prism(chamfer_rect(46.0, 46.0, 5.0), -2.0, 2.0, "metal")
    for bx, by in ((16, 16), (-16, 16), (-16, -16), (16, -16)):
        g.lathe([(0.0, 1.5), (2.0, 1.5), (2.0, 4.0), (1.4, 4.6), (0.0, 4.6)], 6, "metal",
                lambda p, bx=bx, by=by: (p[0] + bx, p[1] + by, p[2]))

    def r_at(z):
        return 11.0 - 3.0 * (z - 30.0) / (POLE_H - 30.0)
    g.lathe([(0.0, 1.5), (15.0, 1.5), (15.0, 8.0), (11.0, 30.0)], 20, "metal")
    g.lathe([(11.0, 30.0), (r_at(POLE_H), POLE_H), (6.0, POLE_H + 4.0), (0.0, POLE_H + 6.0)], 20, "metal")
    for zc, h in ((ARM_Z, 12.0), (SIDE_HEAD_Z, 7.0), (PED_Z, 6.0)):
        r = r_at(zc)
        g.lathe([(r - 0.4, zc - h - 2), (r + 1.8, zc - h), (r + 1.8, zc + h), (r - 0.4, zc + h + 2)], 20, "metal")
    return g.build("SM_XSig_Pole", "upright")


def m_arm():
    g = Geo()   # along +x, 0..100 (scaled to length); tapers 7 -> 5 cm; its root is inside the pole
    g.lathe([(7.0, 0.0), (5.0, 100.0), (0.0, 100.0)], 16, "metal", about_x())
    return g.build("SM_XSig_Arm")


def m_head(variant):
    """Three-aspect vehicle head facing +x, origin at the housing centre (housing x -14..10). 'arm': a hanger up to
    the mast arm; 'side': a bracket back to the pole. Slots: body, border."""
    g = Geo()
    g.prism(chamfer_rect(24.0, 30.0, 3.0), -50.0, 50.0, "body", lambda p: (p[0] - 2.0, p[1], p[2]))
    for zc in (33.0, 0.0, -33.0):                                              # tube visors, open underneath
        g.shell(12.0, 0.8, 0.0, 24.0, math.radians(-25.0), math.radians(205.0), 16, "body", about_x(10.0, 0.0, zc))
        g.lathe([(14.5, 0.0), (14.5, 0.6), (11.0, 0.6)], 20, "body", about_x(10.0, 0.0, zc))   # lens rim
    plate = rrect(50.0, 124.0, 6.0)
    g.prism(plate, 0.0, 2.5, "body", yz_plane(-16.0))                          # backplate, x -16 .. -13.5
    g.band(plate, offset_convex(plate, 4.0), 3.0, 3.0, 1.0, "border", yz_plane(-16.0))   # 0.5 proud of its face
    if variant == "arm":
        g.lathe([(0.0, 50.0), (2.5, 50.0), (2.5, ARM_Z - HEAD_Z), (0.0, ARM_Z - HEAD_Z)], 10, "body",
                lambda p: (p[0] - 2.0, p[1], p[2]))
    else:
        g.lathe([(3.0, 0.0), (3.0, 28.0), (0.0, 28.0)], 10, "body", lambda p: (-16.0 - p[2], p[0], p[1]))
    return g.build("SM_XSig_Head" + ("" if variant == "arm" else "Side"))


def m_lens():
    g = Geo()   # domed lens facing +x, r 10.5, base at x 0
    g.lathe([(10.5, 0.0), (10.5, 0.6), (7.5, 1.5), (3.5, 1.95), (0.0, 2.1)], 20, "lens", about_x())
    return g.build("SM_XSig_Lens")


def m_ped():
    """Pedestrian head facing +x (housing x -12..10, 34 wide, 64 tall): two lens openings under one hood with a
    divider, and a bracket back to the pole."""
    g = Geo()
    g.prism(chamfer_rect(22.0, 34.0, 3.0), -32.0, 32.0, "body", lambda p: (p[0] - 1.0, p[1], p[2]))
    g.prism([(10.0, -17.8), (24.0, -17.8), (24.0, 17.8), (10.0, 17.8)], 32.0, 32.8, "body")             # hood top
    for sy in (-1.0, 1.0):                                                       # hood sides, deepest at the top
        side = [(10.0, 32.8), (24.0, 32.8), (14.0, -32.0), (10.0, -32.0)]
        y0, y1 = sorted((sy * 17.0, sy * 17.8))
        g.prism(side, y0, y1, "body", lambda p: (p[0], p[2], p[1]))
    g.prism([(10.0, -17.0), (19.0, -17.0), (19.0, 17.0), (10.0, 17.0)], -0.4, 0.4, "body")              # divider
    g.lathe([(3.0, 0.0), (3.0, 30.0), (0.0, 30.0)], 10, "body", lambda p: (-12.0 - p[2], p[0], p[1]))   # bracket
    return g.build("SM_XSig_Ped")


def m_ped_lens():
    """Square icon lens facing +x, 26 cm, x 0..0.6; UV 0..1 upright as seen from the front (the viewer's right is
    mesh -y)."""
    g = Geo()
    g.prism(rrect(26.0, 26.0, 2.0, 3), 0.0, 0.6, "lens", yz_plane(0.0), bottom=False,
            uvs=lambda q: (0.5 - q[0] / 26.0, 0.5 - q[1] / 26.0))
    return g.build("SM_XSig_PedLens")


def m_button(sgn):
    """Push-button unit facing +x (centre at the origin, back at x -5, 26 tall): steel button, a walking-figure sign
    above it, and a raised arrow on top pointing to local +y (sgn 1) or -y (sgn -1): the way across. Slots: body,
    button, sign."""
    g = Geo()
    g.prism(chamfer_rect(10.0, 13.0, 1.5), -13.0, 13.0, "body")
    g.lathe([(0.0, 5.0), (4.0, 5.0), (4.0, 5.6), (3.2, 5.6), (3.2, 6.4), (2.4, 7.0), (0.0, 7.2)], 18, "button",
            about_x(0.0, 0.0, -6.0))
    g.prism(rrect(11.0, 11.0, 1.2, 3, 0.0, 5.5), 0.0, 0.5, "sign", yz_plane(5.0), bottom=False,
            uvs=lambda q: (0.5 - q[0] / 11.0, 0.5 - (q[1] - 5.5) / 11.0))
    arrow = [(-2.0, -4.5), (2.0, -4.5), (2.0, 1.0), (3.6, 1.0), (0.0, 5.0), (-3.6, 1.0), (-2.0, 1.0)]
    g.prism([(x, y * sgn) for x, y in arrow], 12.6, 13.6, "button")
    return g.build("SM_XSig_Button" + ("P" if sgn > 0 else "N"))


def m_post():
    g = Geo()   # push-button post, 9 cm, 121 tall, on a small flange
    g.lathe([(0.0, -2.0), (8.0, -2.0), (8.0, 1.0), (4.5, 3.0), (4.5, 118.0), (3.6, 120.0), (0.0, 121.0)], 16, "metal")
    return g.build("SM_XSig_Post", "upright")


def m_plate():
    """Street-name plate facing +x (lettered both faces), origin at its bottom centre: 240 x 36, 2 thick, a
    retroreflective border 0.5 proud on both faces, two clamps down to the arm. Slots: plate, border, metal."""
    g = Geo()
    pl = rrect(240.0, 36.0, 4.0, 3, 0.0, 18.0)
    inner = offset_convex(pl, 2.5)
    g.prism(pl, -1.0, 1.0, "plate", yz_plane(0.0))
    g.band(pl, inner, 1.5, 1.5, 1.0, "border", yz_plane(0.0))
    g.band(pl, inner, -1.5, -1.5, -1.0, "border", yz_plane(0.0))
    for cy in (-80.0, 80.0):
        g.prism(chamfer_rect(5.0, 6.0, 1.0), -7.5, 0.5, "metal", lambda p, cy=cy: (p[0], p[1] + cy, p[2]))
    return g.build("SM_XSig_Plate")


def m_bollard():
    g = Geo()   # refuge bollard, 100 tall, 1 cm into the paving, two reflective bands. Slots: body, band
    g.lathe([(0.0, -1.0), (12.0, -1.0), (12.0, 2.0), (10.0, 4.0), (9.4, 92.0), (6.0, 98.5), (0.0, 100.0)], 20, "body")
    for z0, z1 in ((72.0, 79.0), (83.0, 88.0)):
        r0, r1 = 10.0 - 0.6 * (z0 - 4.0) / 88.0 + 0.3, 10.0 - 0.6 * (z1 - 4.0) / 88.0 + 0.3
        g.lathe([(r0 - 0.3, z0 - 0.3), (r0, z0), (r1, z1), (r1 - 0.3, z1 + 0.3)], 20, "band")
    return g.build("SM_XBollard", "upright")


def m_nose(name, length, round_far):
    """Refuge island nose 200 wide on local x 0..length (x 0 faces the zebra): a granite kerb (15 cm, chamfered,
    8 cm into the road) round a paver fill 0.5 cm below the kerb top. round_far: a semicircular far end. Slots:
    kerb, fill."""
    g = Geo()
    if round_far:
        rr = 100.0
        out = [(0.0, -100.0)] + [(length - rr + rr * math.sin(math.radians(a)), -rr * math.cos(math.radians(a)))
                                 for a in range(0, 181, 15)] + [(0.0, 100.0)]
    else:
        out = [(0.0, -100.0), (length, -100.0), (length, 100.0), (0.0, 100.0)]
    ch = offset_convex(out, 2.5)
    inn = offset_convex(out, 25.0)
    g.prism(out, -8.0, 12.5, "kerb", top=False, bottom=False)                   # kerb face
    g.band(out, ch, 12.5, 15.0, 1.0, "kerb")                                    # chamfer 12.5 -> 15
    g.band(ch, inn, 15.0, 15.0, 1.0, "kerb")                                    # kerb top
    g.prism(inn, 14.5, 15.0, "kerb", top=False, bottom=False, inward=True)      # inner lip, facing the fill
    g.prism(inn, -8.0, 14.5, "fill", bottom=False, sides=False,
            uvs=lambda q: (q[0] / 100.0, q[1] / 100.0))                         # pavers, 0.5 below the kerb top
    return g.build(name, "complex")


def m_kerb_ramp():
    """Bolt-on asphalt kerb ramp: local x 0 (foot, 0.5 cm lip) .. 170 (against the kerb face), flat part y +-200,
    flares out to +-290; its top rises to 14.5 cm (0.5 under the kerb top); 2 cm into the road."""
    g = Geo()
    zt, zf = 14.5, 0.5
    ids = [g.vert(p, (p[0] / 100.0, p[1] / 100.0)) for p in ((0, -200, zf), (170, -200, zt), (170, 200, zt),
                                                              (0, 200, zf))]
    g.quad(*ids, want=(-1.0, 0.0, 10.0), slot="ramp")
    for s in (-1.0, 1.0):
        a, b, c = (0.0, s * 200.0, zf), (170.0, s * 200.0, zt), (170.0, s * 290.0, zf)
        g.tri(g.vert(a, (0.0, a[1] / 100.0)), g.vert(b, (1.7, b[1] / 100.0)), g.vert(c, (1.7, c[1] / 100.0)),
              (-0.05, 0.15 * s, 1.0), "ramp")
        lip = [(0.0, s * 200.0, -2.0), (170.0, s * 290.0, -2.0), (170.0, s * 290.0, zf), (0.0, s * 200.0, zf)]
        g.quad(*[g.vert(p) for p in lip], want=(-90.0 * s, 170.0 * s, 0.0), slot="ramp")
    lip = [(0.0, -200.0, -2.0), (0.0, 200.0, -2.0), (0.0, 200.0, zf), (0.0, -200.0, zf)]
    g.quad(*[g.vert(p) for p in lip], want=(-1.0, 0.0, 0.0), slot="ramp")
    return g.build("SM_XKerbRamp", "complex")


def m_tactile_strip():
    g = Geo()   # 60 (x, across) by 400 (y, along), top +0.5, bottom -0.5; one UV unit per 40 cm tile
    g.prism([(-30.0, -200.0), (30.0, -200.0), (30.0, 200.0), (-30.0, 200.0)], -0.5, 0.5, "tactile",
            uvs=lambda q: ((q[0] + 30.0) / 40.0, (q[1] + 200.0) / 40.0))
    return g.build("SM_XTactileStrip", "complex")


A_HW, A_HD, A_HEAD = 7.5, 30.0, 120.0        # arrow shaft half width; straight head half width and length
B_HB, B_HL = 25.0, 60.0                      # branch head half base and length


def branch_seq(s, xs, R, through):
    """Outline points of a branch leaving the shaft at x = xs and turning 90 degrees to side s (-1 left, +1 right),
    centre-line radius R, listed from the tail side outward. through: the shaft carries on past it (the outer edge
    rejoins the shaft's edge), else the branch is the whole arrow (the outer edge runs back to the shaft's far edge)."""
    hw = A_HW
    steps = [math.radians(90.0 * k / 8) for k in range(9)]
    inner = [(xs + (R - hw) * math.sin(t), s * (R - (R - hw) * math.cos(t))) for t in steps]
    outer = [(xs + (R + hw) * math.sin(t), s * (R - (R + hw) * math.cos(t))) for t in steps]
    head = [(xs + R - B_HB, s * R), (xs + R, s * (R + B_HL)), (xs + R + B_HB, s * R)]
    if through:
        tc = math.acos((R - hw) / (R + hw))
        back = [p for t, p in zip(steps, outer) if t > tc + 1e-6][::-1] + [(xs + (R + hw) * math.sin(tc), s * hw)]
    else:
        back = outer[::-1]
    return [inner[0]] + inner[1:] + head + back


def arrow_outline(kind):
    """Lane arrow outline: local x forward (tail 0, tip 450), y to the drivers' right."""
    hw = A_HW
    if kind in ("L", "R"):
        s = -1.0 if kind == "L" else 1.0
        return [(0.0, s * hw)] + branch_seq(s, 220.0, 70.0, False) + [(0.0, -s * hw)]
    pts = [(0.0, -hw)]
    if "L" in kind:
        pts += branch_seq(-1.0, 150.0, 60.0, True)
    tip0 = ARROW_LEN - A_HEAD
    pts += [(tip0, -hw), (tip0, -A_HD), (ARROW_LEN, 0.0), (tip0, A_HD), (tip0, hw)]
    if "R" in kind:
        pts += branch_seq(1.0, 150.0, 60.0, True)[::-1]
    return pts + [(0.0, hw)]


def m_arrow(kind):
    g = Geo()
    g.prism(arrow_outline(kind), -1.0, 0.5, "paint", bottom=False)
    return g.build("SM_XArrow_" + kind)


def build_meshes():
    m = {"pole": m_pole(), "arm": m_arm(), "head": m_head("arm"), "head_side": m_head("side"), "lens": m_lens(),
         "ped": m_ped(), "ped_lens": m_ped_lens(), "btn_p": m_button(1), "btn_n": m_button(-1), "post": m_post(),
         "plate": m_plate(), "bollard": m_bollard(), "nose_a": m_nose("SM_XNoseA", NOSE_A[1] - NOSE_A[0], False),
         "nose_b": m_nose("SM_XNoseB", NOSE_B[1] - NOSE_B[0], True), "kerb_ramp": m_kerb_ramp(),
         "tactile": m_tactile_strip()}
    for k in ("S", "SL", "SR", "L", "R"):
        m["arrow_" + k] = m_arrow(k)
    log(f"meshes: {len(m)} generated in {MESHD}")
    return m


# ------------------------------------------------------------------ textures (generated once; PNGs kept in Source)
WEAR_W, WEAR_H = 1024, 512     # four bars (400 cm) across by 200 cm along: 0.39 cm a pixel
ICON = 128


def png_gray(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class VNoise:
    """Tileable value noise: cx x cy cells over a w x h pixel tile, smoothstep interpolation."""

    def __init__(self, rng, w, h, cx, cy):
        self.w, self.h, self.cx, self.cy = w, h, cx, cy
        self.g = [[rng.random() for _ in range(cx)] for _ in range(cy)]

    def at(self, x, y):
        fx, fy = x / self.w * self.cx, y / self.h * self.cy
        x0, y0 = int(math.floor(fx)), int(math.floor(fy))
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        g = self.g
        a = g[y0 % self.cy][x0 % self.cx]
        b = g[y0 % self.cy][(x0 + 1) % self.cx]
        c = g[(y0 + 1) % self.cy][x0 % self.cx]
        d = g[(y0 + 1) % self.cy][(x0 + 1) % self.cx]
        return (a + (b - a) * tx) + ((c + (d - c) * tx) - (a + (b - a) * tx)) * ty


def wear_rows(seed=3201):
    """Wear field of four zebra bars (centres at u 0.125, 0.375, 0.625, 0.875): 0 between the bars; inside a bar 0.03
    (clean) up to 1 (worn first): highest along the bar edges, frayed by noise, with scattered pits. Tiles both ways."""
    rng = random.Random(seed)
    W, H = WEAR_W, WEAR_H
    n1 = VNoise(rng, W, H, 64, 32)       # ~6 cm blobs
    n2 = VNoise(rng, W, H, 256, 128)     # ~1.5 cm grain
    n3 = VNoise(rng, W, H, 16, 8)        # ~25 cm patches
    px = 400.0 / W
    rows = []
    for y in range(H):
        row = bytearray(W)
        for x in range(W):
            u = (x + 0.5) * px
            c = (math.floor(u / 100.0) + 0.5) * 100.0
            d = 25.0 - abs(u - c)                    # cm in from the nearest long edge; <= 0 between the bars
            if d <= 0.0:
                continue
            a, b, p = n1.at(x, y), n2.at(x, y), n3.at(x, y)
            edge = math.exp(-d / (1.8 + 4.2 * a))    # frayed: the edge band breathes 1.8..6 cm
            f = 0.12 + 0.70 * edge + 0.20 * (b - 0.5) + 0.34 * (a - 0.5) + 0.22 * (p - 0.5)
            if b > 0.86 and a > 0.55:                # scattered pits away from the edge
                f += 0.35
            row[x] = max(8, min(255, int(f * 255.0 + 0.5)))
        rows.append(row)
    return rows


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _walker(x, y):
    """Walking figure in a unit square (y down): head, torso, arms and legs mid-stride (a sign pictogram)."""
    if math.hypot(x - 0.53, y - 0.15) < 0.085:
        return True
    segs = (((0.52, 0.28), (0.47, 0.56), 0.065),
            ((0.50, 0.33), (0.66, 0.46), 0.04), ((0.66, 0.46), (0.74, 0.58), 0.035),
            ((0.49, 0.33), (0.36, 0.45), 0.04), ((0.36, 0.45), (0.30, 0.56), 0.035),
            ((0.47, 0.56), (0.62, 0.72), 0.05), ((0.62, 0.72), (0.66, 0.90), 0.045),
            ((0.47, 0.56), (0.38, 0.73), 0.05), ((0.38, 0.73), (0.26, 0.86), 0.045))
    return any(_seg_dist(x, y, a[0], a[1], b[0], b[1]) < r for a, b, r in segs)


def _hand(x, y):
    """Raised open hand in a unit square (y down): palm, four fingers, thumb."""
    if 0.30 <= x <= 0.70 and 0.42 <= y <= 0.80 and math.hypot(max(0, abs(x - 0.5) - 0.12), max(0, y - 0.70)) < 0.09:
        return True
    for fx, top in ((0.345, 0.20), (0.445, 0.13), (0.545, 0.14), (0.645, 0.22)):
        if _seg_dist(x, y, fx, top, fx, 0.50) < 0.045:
            return True
    return _seg_dist(x, y, 0.30, 0.62, 0.17, 0.44) < 0.05


def icon_rows():
    """Two icons side by side, 4x supersampled: the raised hand (left half) and the walking figure (right half)."""
    S, ss = ICON, 4
    rows = []
    for y in range(S):
        row = bytearray(2 * S)
        for x in range(2 * S):
            fn, ox = (_hand, 0) if x < S else (_walker, S)
            n = 0
            for j in range(ss):
                for i in range(ss):
                    if fn((x - ox + (i + 0.5) / ss) / S, (y + (j + 0.5) / ss) / S):
                        n += 1
            row[x] = int(255 * n / (ss * ss) + 0.5)
        rows.append(row)
    return rows


SOURCES = (("xwalk_wear.png", WEAR_W, WEAR_H, wear_rows), ("xwalk_icons.png", 2 * ICON, ICON, icon_rows))


def make_sources(regen=False):
    for png, w, h, fn in SOURCES:
        if regen or not os.path.exists(os.path.join(SRC, png)):
            png_gray(os.path.join(SRC, png), w, h, fn())
            log(f"generated {png}")


def import_tex(png, name):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = ASSETS, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{ASSETS}/{name}")
    tex.set_editor_property("srgb", False)
    # a grayscale PNG imports as G8 / TC_Grayscale: make it plain linear colour, as the material samples it
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
    return tex


def build_textures():
    make_sources(bool(os.environ.get("XWALK_REGEN")))
    return {"wear": import_tex("xwalk_wear.png", "T_XWear"), "icons": import_tex("xwalk_icons.png", "T_XPedIcons")}


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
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


_pos = [0]


def node(m, cls, props=None, **ins):
    """A material expression; inputs are expressions, (expression, output name) pairs or numbers (made constants)."""
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin == "Input" else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pn)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pn)
        else:
            mel.connect_material_expressions(v, "", e, pn)
    return e


def _mask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


def _c1(m, v):
    return node(m, unreal.MaterialExpressionConstant, {"r": float(v)})


def _c3(m, r, g, b):
    return node(m, unreal.MaterialExpressionConstant3Vector, {"constant": unreal.LinearColor(r, g, b, 1.0)})


def _sp(m, name, v):
    return node(m, unreal.MaterialExpressionScalarParameter, {"parameter_name": name, "default_value": float(v)})


def _tex(m, uvs, tex, sampler):
    return node(m, unreal.MaterialExpressionTextureSample, {"texture": tex, "sampler_type": sampler}, UVs=uvs)


def _append(m, a, b):
    return node(m, unreal.MaterialExpressionAppendVector, A=a, B=b)


def _op(cls):
    return lambda m, a, b: node(m, cls, A=a, B=b)


def _one(cls):
    return lambda m, a: node(m, cls, Input=a)


_add, _subt = _op(unreal.MaterialExpressionAdd), _op(unreal.MaterialExpressionSubtract)
_mul, _div = _op(unreal.MaterialExpressionMultiply), _op(unreal.MaterialExpressionDivide)
_max = _op(unreal.MaterialExpressionMax)
_abs, _frac = _one(unreal.MaterialExpressionAbs), _one(unreal.MaterialExpressionFrac)
_sat = _one(unreal.MaterialExpressionSaturate)
LINEAR = unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
COLOR = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR


def _lerp(m, a, b, t):
    return node(m, unreal.MaterialExpressionLinearInterpolate, A=a, B=b, Alpha=t)


def new_material(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    m = m or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars):
    path = f"{ASSETS}/{name}"
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    mi = mi or tools.create_asset(name, ASSETS, unreal.MaterialInstanceConstant,
                                  unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    mel.update_material_instance(mi)
    return mi


def wear_master(tex, asph, macro):
    """Deferred decal over a zebra: chips the bar edges (T_XWear, world-aligned to the bars), more in the wheel paths,
    and lays a light road film in the wheel paths; city_grid's asphalt shows where the paint is worn through. Changes
    nothing between the bars. Parameters: AcrossY (0: the bars' across axis is world x, 1: world y), Phase (the street
    centre line on that axis mod 2400, so the bar centres sit at Phase + 100 n), LaneIn / LaneW / LaneOut (where the
    lanes are, for the wheel paths), Wear, Sharp, WheelWear."""
    m = new_material("M_XWear")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_DEFERRED_DECAL)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try:      # older engines read the decal blend mode from its own property
        m.set_editor_property("decal_blend_mode", unreal.DecalBlendMode.DBM_TRANSLUCENT)
    except Exception:  # noqa: BLE001
        pass
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    wx, wy = _mask(m, wp, "r"), _mask(m, wp, "g")
    ay = _sp(m, "AcrossY", 0.0)
    across, along = _lerp(m, wx, wy, ay), _lerp(m, wy, wx, ay)
    rel = _subt(m, across, _sp(m, "Phase", 0.0))
    f = _mask(m, _tex(m, _append(m, _add(m, _div(m, rel, 400.0), 0.125), _div(m, along, 200.0)), tex, LINEAR), "r")
    a = _abs(m, _subt(m, _mul(m, _frac(m, _add(m, _div(m, rel, 2400.0), 0.5)), 2400.0), 1200.0))   # |v|
    lin, lw, lout = _sp(m, "LaneIn", 0.0), _sp(m, "LaneW", 375.0), _sp(m, "LaneOut", 750.0)
    t = _mul(m, _frac(m, _div(m, _subt(m, a, lin), lw)), lw)                       # across the lane
    path = _sat(m, _subt(m, 1.0, _div(m, _abs(m, _subt(m, _abs(m, _subt(m, t, _mul(m, lw, 0.5))), 85.0)), 45.0)))
    on_road = _mul(m, _sat(m, _div(m, _subt(m, _add(m, lout, 30.0), a), 30.0)),
                   _sat(m, _div(m, _subt(m, a, lin), 10.0)))
    wheel = _mul(m, path, on_road)
    mac = _mask(m, _tex(m, _append(m, _div(m, wx, 1800.0), _div(m, wy, 1800.0)), macro, LINEAR), "r")
    worn = _add(m, _add(m, f, _mul(m, wheel, _sp(m, "WheelWear", 0.32))), _mul(m, _subt(m, mac, 0.5), 0.3))
    chip = _sat(m, _mul(m, _subt(m, worn, _subt(m, 1.0, _sp(m, "Wear", 0.36))), _sp(m, "Sharp", 9.0)))
    presence = _sat(m, _mul(m, _subt(m, f, 0.015), 60.0))                          # 0 between the bars
    dirt = _mul(m, _mul(m, presence, _add(m, 0.06, _mul(m, wheel, 0.16))), _add(m, 0.6, _mul(m, mac, 0.8)))
    asph_rgb = (_tex(m, _append(m, _div(m, wx, 120.0), _div(m, wy, 120.0)), asph, COLOR), "RGB")
    mel.connect_material_property(_lerp(m, _c3(m, 0.30, 0.30, 0.30), asph_rgb, _sat(m, _mul(m, chip, 3.0))), "",
                                  MP.MP_BASE_COLOR)
    mel.connect_material_property(_lerp(m, 0.72, 0.85, chip), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_max(m, chip, dirt), "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def icon_mat(name, icons, u0, tint, lit=False, sign=False):
    """A lens with an icon from T_XPedIcons (u0 0: the raised hand, 0.5: the walking figure). lit: the icon glows in
    tint; unlit: a faint grey icon on a black lens. sign: a white sign with the icon in black (push-button units)."""
    m = new_material(name)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    tc = node(m, unreal.MaterialExpressionTextureCoordinate)
    uv = _add(m, _mul(m, tc, _append(m, 0.5, 1.0)), _append(m, float(u0), 0.0))
    ic = _mask(m, _tex(m, uv, icons, LINEAR), "r")
    if sign:
        col, rough = _lerp(m, _c3(m, 0.82, 0.82, 0.80), _c3(m, 0.015, 0.015, 0.016), ic), 0.45
    elif lit:
        col, rough = _lerp(m, _c3(m, 0.01, 0.01, 0.012), _c3(m, tint[0] * 0.5, tint[1] * 0.5, tint[2] * 0.5), ic), 0.12
        mel.connect_material_property(_mul(m, _c3(m, tint[0] * 6.0, tint[1] * 6.0, tint[2] * 6.0), ic), "",
                                      MP.MP_EMISSIVE_COLOR)
    else:
        col, rough = _lerp(m, _c3(m, 0.01, 0.01, 0.012), _c3(m, 0.05, 0.05, 0.05), ic), 0.12
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_c1(m, rough), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def grid_asset(name):
    path = f"{GRID}/{name}"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError(f"{path} is missing: run city_grid.py first")
    return unreal.load_asset(path)


def build_materials(tex):
    M = {
        "metal": make_mat("M_XDarkMetal", (0.050, 0.050, 0.055), 0.40, 0.85),
        "black": make_mat("M_XBlack", (0.012, 0.012, 0.014), 0.50, 0.30),
        "reflect": make_mat("M_XReflect", (0.80, 0.80, 0.78), 0.32, 0.0),
        "plate": make_mat("M_XSignPlate", (0.020, 0.20, 0.11), 0.50, 0.20),
        "steel": make_mat("M_XSteel", (0.62, 0.62, 0.63), 0.22, 1.0),
        "red_on": make_mat("M_XRed", (0.90, 0.04, 0.02), 0.20, 0.0, emit=6.0),
        "green_on": make_mat("M_XGreen", (0.05, 0.85, 0.45), 0.20, 0.0, emit=6.0),
        "red_off": make_mat("M_XRedOff", (0.06, 0.008, 0.010), 0.10, 0.0),      # unlit lenses: dark tinted glass
        "amber_off": make_mat("M_XAmberOff", (0.030, 0.030, 0.030), 0.10, 0.0),  # smoked, neutral: no browns
        "green_off": make_mat("M_XGreenOff", (0.006, 0.045, 0.030), 0.10, 0.0),
    }
    M["hand_on"] = icon_mat("M_XPedHandOn", tex["icons"], 0.0, (1.0, 0.30, 0.05), lit=True)
    M["hand_off"] = icon_mat("M_XPedHandOff", tex["icons"], 0.0, (1.0, 0.30, 0.05))
    M["walk_on"] = icon_mat("M_XPedWalkOn", tex["icons"], 0.5, (0.92, 0.95, 1.0), lit=True)
    M["walk_off"] = icon_mat("M_XPedWalkOff", tex["icons"], 0.5, (0.92, 0.95, 1.0))
    M["sign"] = icon_mat("M_XButtonSign", tex["icons"], 0.5, (1.0, 1.0, 1.0), sign=True)
    for k, n in (("paint", "MI_Grid_PaintWhite"), ("granite", "MI_Grid_Granite"), ("pavers", "MI_Grid_Pavers"),
                 ("tactile", "MI_Grid_Tactile"), ("asphalt", "MI_Grid_Asphalt_Junction")):
        M[k] = grid_asset(n)
    M["wear_master"] = wear_master(tex["wear"], grid_asset("T_Grid_Asphalt"), grid_asset("T_Grid_Macro"))
    M["wear"] = {}
    return M


def wear_mi(M, across_y, kind, phase):
    key = (across_y, kind, int(round(phase)))
    if key not in M["wear"]:
        lin, lw, lout = WHEEL[kind]
        name = f"MI_XWear_{'Y' if across_y else 'X'}{kind.capitalize()}{key[2]}"
        M["wear"][key] = new_mic(name, M["wear_master"], {"AcrossY": 1.0 if across_y else 0.0, "Phase": phase,
                                                          "LaneIn": lin, "LaneW": lw, "LaneOut": lout})
    return M["wear"][key]


# ------------------------------------------------------------------ the street plan
def street(ax, c, hc, a0, a1, dt, kind="grid"):
    names = AVENUE_NAMES if ax == "y" else CROSS_NAMES
    st = dict(ax=ax, c=c, hc=hc, hb=hc + SW, a0=a0, a1=a1, dt=dt, name=names.get(round(c, 1), "") or "")
    st["median"] = (not dt) and any(ax == a and abs(c - cc) < 1.0 for a, cc in TRAM_ROADS)
    st["kind"] = kind if kind != "grid" else ("median" if st["median"] else "grid")
    return st


def streets():
    """Downtown's streets (city_plan) and job 34's (out_roads.make_streets: the outskirts streets, the cross streets
    carried on to the Paseo north, and the Paseo north)."""
    out = []
    for x0, x1, y0, y1 in CP.AVENUES:
        out.append(street("y", (x0 + x1) / 2.0, (x1 - x0) / 2.0 - SW, y0, y1, True))
    for x0, x1, y0, y1 in CP.CROSS_STREETS:
        out.append(street("x", (y0 + y1) / 2.0, (y1 - y0) / 2.0 - SW, x0, x1, True))
    for x0, x1, y0, y1 in OP.NEW_AVENUES:
        out.append(street("y", (x0 + x1) / 2.0, (x1 - x0) / 2.0 - SW, y0, y1, False))
    for x0, x1, y0, y1 in OP.NEW_CROSS_STREETS:
        if y0 >= OP.PASEO_NORTH[2] - 1.0 and abs(x1 - (-7330.0)) < 1.0:
            x1 = PASEO_EAST
        out.append(street("x", (y0 + y1) / 2.0, (y1 - y0) / 2.0 - SW, x0, x1, False))
    out.append(street("y", PASEO_C, PASEO_HC, OP.PASEO_NORTH[2], OP.PASEO_NORTH[3], False, "paseo"))
    return out


def junctions(sts):
    """Every avenue x cross street box: downtown with downtown, outskirts with outskirts (as out_roads pairs them)."""
    out = []
    for a in (s for s in sts if s["ax"] == "y"):
        for c in (s for s in sts if s["ax"] == "x"):
            if a["dt"] != c["dt"]:
                continue
            if not (c["a0"] - 1 <= a["c"] <= c["a1"] + 1 and a["a0"] - 1 <= c["c"] <= a["a1"] + 1):
                continue
            out.append(dict(av=a, cr=c, x=a["c"], y=c["c"], bx=a["hb"], by=c["hb"],
                            name=f"{a['name'] or 'avenue %.0f' % a['c']} / {c['name'] or 'road %.0f' % c['c']}"))
    return out


SIDES = {"W": (-1.0, 0.0), "E": (1.0, 0.0), "S": (0.0, -1.0), "N": (0.0, 1.0)}
OPPOSITE = {"W": "E", "E": "W", "S": "N", "N": "S"}


class Leg:
    """One junction leg. Frame: s outward from the box edge (u), v across (w, +v on the inbound side: the right of
    the arriving cars, as street_traffic drives on the right)."""

    def __init__(self, j, side):
        self.j, self.side = j, side
        self.u = SIDES[side]
        self.w = (self.u[1], -self.u[0])
        self.st = j["cr"] if side in "WE" else j["av"]
        self.bu = j["bx"] if side in "WE" else j["by"]       # box half extent along u
        self.bw = j["by"] if side in "WE" else j["bx"]       # ... and across (this street's hb)
        self.zebra = False
        self.open = False

    def p(self, s, v):
        return (self.j["x"] + self.u[0] * (self.bu + s) + self.w[0] * v,
                self.j["y"] + self.u[1] * (self.bu + s) + self.w[1] * v)

    def yaw_u(self):
        return math.degrees(math.atan2(self.u[1], self.u[0]))

    def continues(self, sts):
        """The street (or its continuation by another plan) carries on at least 1 m past the box edge."""
        st, j = self.st, self.j
        sg = self.u[0] + self.u[1]
        edge = (j["x"] if st["ax"] == "x" else j["y"]) + sg * self.bu
        for o in sts:
            if o["ax"] == st["ax"] and abs(o["c"] - st["c"]) < 1.0 and o["a0"] - 1 <= edge <= o["a1"] + 1:
                if (o["a1"] > edge + 100.0) if sg > 0 else (o["a0"] < edge - 100.0):
                    return True
        return False


# ------------------------------------------------------------------ reading the ground
def key_of(lab):
    """city_grid / job 34 part key of a label ('paint_white', 'walk_x', ...), or the label itself."""
    for pre in STREET_P:
        if lab and lab.startswith(pre):
            return lab[len(pre):]
    return lab or ""


class Probe:
    """Downward traces that say what they stand on. surface(x, y) -> (z, label, cover): the first city_grid / job 34
    street surface (or job 68 cobble crossing, or landscape) going down, past anything else (tram deck, lamps,
    canopies, trees, cars); cover is the label of anything else hit within 40 cm above that surface."""

    def __init__(self):
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        self.own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
        self.cache = {}

    @staticmethod
    def accepted(lab):
        if lab.startswith(COBBLE):
            return True
        return lab.startswith(STREET_P) and key_of(lab).startswith(SURF_KEYS)

    def surface(self, x, y):
        k = (round(x, 1), round(y, 1))
        if k in self.cache:
            return self.cache[k]
        ignore = list(self.own)
        others = []
        res = (None, None, None)
        for _ in range(16):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, 60000.0),
                                                       unreal.Vector(x, y, -20000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            t = h.to_tuple() if h is not None else None
            if not t or not t[0]:
                break
            z = t[5].z
            a = t[9] if len(t) > 9 else None
            if a is None:
                res = (z, "", None)
                break
            lab = a.get_actor_label()
            cls = a.get_class().get_name()
            if lab.startswith(P) or "HLOD" in lab or cls.startswith(("WorldPartitionHLOD", "LandscapeStreamingProxy")):
                ignore.append(a)
                continue
            if cls.startswith("Landscape"):
                res = (z, "landscape", None)
                break
            if self.accepted(lab):
                cov = [o for oz, o in others if oz - z < 40.0]
                res = (z, lab, cov[-1] if cov else None)
                break
            others.append((z, lab))
            ignore.append(a)
        self.cache[k] = res
        return res


# ------------------------------------------------------------------ the crossings
class Crossings:
    def __init__(self, M, S, clear, probe, sts):
        self.M, self.S, self.clear, self.pr, self.sts = M, S, clear, probe, sts
        self.B = Batch()

    def why(self, x0, x1, y0, y1, z0, z1, margin=10.0, veg_ok=False):
        return self.clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=margin, veg_ok=veg_ok)

    @staticmethod
    def box_of(pts, z0, z1, pad=0.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return (min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad, z0, z1)

    @staticmethod
    def at_walk(z, zr, dist):
        """z is sidewalk height over asphalt read at zr, dist cm away (a 5% grade allowed in between)."""
        return abs(z - (zr + REVEAL)) <= SURF_TOL + SURF_GRADE * dist

    def road_z(self, lg, s, v):
        """z of bare asphalt at (s, v), or None (paint, kerb, anything else, nothing)."""
        z, lab, cov = self.pr.surface(*lg.p(s, v))
        return z if key_of(lab).startswith("asph_") and lab.startswith(STREET_P) and not cov else None

    # --- legs
    def read_leg(self, lg):
        """Zebra there? Three bar centres (v 0, +400, -800) at the band's middle must stand on white street paint."""
        if not lg.continues(self.sts):
            return "street ends"
        hits, cobble, cover, other = 0, False, None, None
        for v in (0.0, 400.0, -800.0):
            z, lab, cov = self.pr.surface(*lg.p(450.0, v))
            if lab and lab.startswith(COBBLE):
                cobble = True
            elif lab and lab.startswith(STREET_P) and key_of(lab).startswith("paint_white"):
                hits += 1
                cover = cover or cov
            else:
                other = other or lab
        _, lab_open, _ = self.pr.surface(*lg.p(450.0, 600.0))
        lg.open = cobble or hits >= 2 or (lab_open or "").startswith(STREET_P) and \
            key_of(lab_open).startswith(("asph_", "paint_"))
        if cobble:
            return "job 68 cobble crossing"
        if hits < 2:
            return f"no zebra paint ({key_of(other) or 'nothing'})"
        if cover:
            return f"zebra covered by {cover}"
        lg.zebra = True
        return None

    # --- worn paint
    def wear(self, lg):
        z0, _, _ = self.pr.surface(*lg.p(XW0 + 10.0, 0.0))
        z1, _, _ = self.pr.surface(*lg.p(XW1 - 10.0, 0.0))
        if z0 is None or z1 is None:
            return
        cx, cy = lg.p((XW0 + XW1) / 2.0, 0.0)
        d = math.degrees(math.atan2(z1 - z0, XW1 - XW0 - 20.0))
        a = ea.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(cx, cy, (z0 + z1) / 2.0),
                                      unreal.Rotator(roll=0.0, pitch=-90.0 + d, yaw=lg.yaw_u()))
        comp = a.get_editor_property("decal")
        st = lg.st
        comp.set_decal_material(wear_mi(self.M, st["ax"] == "x", st["kind"], st["c"] % 2400.0))
        # half extents: 8 cm deep (local x, down), across the bars (local y), along the leg (local z)
        comp.set_editor_property("decal_size", unreal.Vector(8.0, 870.0, (XW1 - XW0) / 2.0 + 4.0))
        for prop, val in (("sort_order", 10), ("fade_screen_size", 0.0005)):
            try:
                comp.set_editor_property(prop, val)
            except Exception:  # noqa: BLE001
                pass
        a.set_actor_label(f"{P}wear_{len(DECALS):03d}")
        a.set_folder_path(FOLDER + "/Wear")
        DECALS.append(a)
        bump("worn zebras")

    # --- kerb ramps
    def ramps(self, lg):
        st = lg.st
        for sg in (-1.0, 1.0):
            tag = f"{lg.j['name']} {lg.side}{'+' if sg > 0 else '-'}"
            zk, lk, _ = self.pr.surface(*lg.p(450.0, sg * (st["hc"] + 12.0)))
            zr = self.road_z(lg, 450.0, sg * 900.0)
            if zk is None or zr is None:
                log(f"  crossing end {tag}: no reading ({key_of(lk) or 'nothing'})")
                bump("crossing ends unread")
                continue
            if key_of(lk).startswith("drop_") or zk - zr < 6.0:
                bump("crossing ends with a dropped kerb")
                continue
            zw, lw, _ = self.pr.surface(*lg.p(450.0, sg * (st["hc"] + BTN_V)))
            log(f"  crossing end {tag}: full-height kerb ({key_of(lk)}, {zk - zr:.1f} cm) where a dropped kerb "
                f"should be")
            if not key_of(lw).startswith("walk_") or not self.at_walk(zw, zr, 900.0 - st["hc"] + BTN_V):
                log(f"    no sidewalk behind it ({key_of(lw) or 'nothing'}): left alone")
                bump("crossing ends without a ramp (logged)")
                continue
            za, zb = self.road_z(lg, XW0, sg * 900.0), self.road_z(lg, XW1, sg * 900.0)
            if za is None or zb is None or abs(za - zb) > 2.0 or not (10.0 <= zk - zr <= 20.0):
                log("    road not level enough for a bolt-on ramp: left alone")
                bump("crossing ends without a ramp (logged)")
                continue
            foot = max(830.0, st["hc"] - 170.0)
            ln = st["hc"] - 0.5 - foot
            fx, fy = lg.p(450.0, sg * foot)
            yaw = math.degrees(math.atan2(lg.w[1] * sg, lg.w[0] * sg))
            ramp = [lg.p(450.0 + a, sg * b) for a in (-290.0, 290.0) for b in (foot, st["hc"])]
            why = self.why(*self.box_of(ramp, zr, zr + 40.0))
            if why:
                log(f"    bolt-on ramp blocked by {why}")
                bump("crossing ends without a ramp (logged)")
                continue
            self.B.add("kerb_ramp", self.S["kerb_ramp"], [self.M["asphalt"]],
                       xform(fx, fy, zr, yaw, ln / 170.0, 1.0, 1.0))
            tx, ty = lg.p(450.0, sg * (st["hc"] + 55.0))
            self.B.add("tactile_strip", self.S["tactile"], [self.M["tactile"]], xform(tx, ty, zw, yaw))
            log("    bolt-on ramp and tactile strip added")
            bump("bolt-on kerb ramps")

    # --- refuge islands
    def refuge(self, lg):
        if not lg.st["median"]:
            return
        for key, (s0, s1) in (("nose_a", NOSE_A), ("nose_b", NOSE_B)):
            tag = f"{lg.j['name']} {lg.side} {key}"
            o, far = (s0, s1) if key == "nose_a" else (s1, s0)       # o: the end facing the zebra
            sgn = 1.0 if far > o else -1.0
            ln = abs(far - o)
            zo, zm, zf = (self.road_z(lg, o + sgn * 5.0, 0.0), self.road_z(lg, (s0 + s1) / 2.0, 0.0),
                          self.road_z(lg, far - sgn * 5.0, 0.0))
            if None in (zo, zm, zf):
                labs = [key_of(self.pr.surface(*lg.p(s, 0.0))[1]) or "nothing" for s in (o, (s0 + s1) / 2.0, far)]
                log(f"  refuge {tag}: not bare asphalt on the median line ({', '.join(labs)}); skipped")
                bump("refuge noses skipped")
                continue
            pts = [lg.p(s, v) for s in (s0, s1) for v in (-MED_HALF, MED_HALF)]
            why = self.why(*self.box_of(pts, min(zo, zf), max(zo, zf) + 115.0))
            if why:
                log(f"  refuge {tag}: blocked by {why}")
                bump("refuge noses skipped")
                continue
            yaw = math.degrees(math.atan2(lg.u[1] * sgn, lg.u[0] * sgn))
            pitch = math.degrees(math.atan2(zf - zo, ln - 10.0))
            ox, oy = lg.p(o, 0.0)
            z0 = zo - (zf - zo) * 5.0 / (ln - 10.0)                     # zo was read 5 cm in
            self.B.add("refuge_" + key, self.S[key], [self.M["granite"], self.M["pavers"]],
                       xform(ox, oy, z0, yaw, pitch=pitch))
            bx, by = lg.p(o + sgn * 30.0, 0.0)
            self.B.add("refuge_bollard", self.S["bollard"], [self.M["black"], self.M["reflect"]],
                       xform(bx, by, z0 + (zf - zo) * 30.0 / (ln - 10.0) + 14.5))
            self.clear.claim(*self.box_of(pts, min(zo, zf), max(zo, zf) + 115.0))
            bump("refuge noses")

    # --- lane arrows
    def arrows(self, lg, legs):
        st = lg.st
        opp = legs[OPPOSITE[lg.side]].open
        left = any(o.open and abs(o.u[0] + lg.w[0]) < 1e-6 and abs(o.u[1] + lg.w[1]) < 1e-6 for o in legs.values())
        right = any(o.open and abs(o.u[0] - lg.w[0]) < 1e-6 and abs(o.u[1] - lg.w[1]) < 1e-6 for o in legs.values())
        inner = ("SL" if left else "S") if opp else ("L" if left else None)
        outer = ("SR" if right else "S") if opp else ("R" if right else None)
        tail = ARROW_TIP + ARROW_LEN
        for v, kind in zip(LANES[st["kind"]], (inner, outer)):
            if kind is None:
                continue
            tag = f"{lg.j['name']} {lg.side} lane {v:.0f}"
            ss = (tail, tail - ARROW_LEN / 2.0, ARROW_TIP)
            zs = [self.road_z(lg, s, v) for s in ss]
            if None in zs:
                labs = [key_of(self.pr.surface(*lg.p(s, v))[1]) or "nothing" for s in ss]
                log(f"  arrow {tag}: not bare asphalt ({', '.join(labs)}); skipped")
                bump("arrows skipped")
                continue
            box = self.box_of([lg.p(s, v + dv) for s in (ARROW_TIP, tail) for dv in (-150.0, 150.0)],
                              min(zs) - 20.0, max(zs) + 250.0)
            why = self.why(*box, margin=0.0)
            if why:
                log(f"  arrow {tag}: blocked by {why}")
                bump("arrows skipped")
                continue
            lift = max(0.0, zs[1] - (zs[0] + zs[2]) / 2.0)      # on a crest: lift it so its middle is not buried
            pitch = math.degrees(math.atan2(zs[2] - zs[0], ARROW_LEN))
            x, y = lg.p(tail, v)
            yaw = math.degrees(math.atan2(-lg.u[1], -lg.u[0]))
            self.B.add("arrow_" + kind, self.S["arrow_" + kind], [self.M["paint"]],
                       xform(x, y, zs[0] + lift, yaw, pitch=pitch), shadow=False)
            bump("lane arrows")

    # --- push buttons
    def buttons(self, lg):
        st = lg.st
        for sg in (-1.0, 1.0):
            tag = f"{lg.j['name']} {lg.side}{'+' if sg > 0 else '-'}"
            x, y = lg.p(BTN_S, sg * (st["hc"] + BTN_V))
            z, lab, cov = self.pr.surface(x, y)
            zr = self.road_z(lg, BTN_S, sg * 900.0)
            if zr is None or z is None or cov or not key_of(lab).startswith(("drop_", "walk_", "corner_pad")) \
                    or not self.at_walk(z, zr, 900.0 - st["hc"] + BTN_V):
                log(f"  push button {tag}: not on the sidewalk ({key_of(lab) or 'nothing'}); skipped")
                bump("push buttons skipped")
                continue
            why = self.why(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z, z + 125.0)
            if why:
                log(f"  push button {tag}: blocked by {why}")
                bump("push buttons skipped")
                continue
            self.clear.claim(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z, z + 125.0)
            yaw = lg.yaw_u()
            self.B.add("btn_post", self.S["post"], [self.M["metal"]], xform(x, y, z, yaw))
            # the unit faces +u; its local +y is -w, and people at +v cross toward -w
            mesh = "btn_p" if sg > 0 else "btn_n"
            self.B.add("btn_unit_" + mesh[-1], self.S[mesh], [self.M["black"], self.M["steel"], self.M["sign"]],
                       xform(x + lg.u[0] * 9.4, y + lg.u[1] * 9.4, z + 100.0, yaw))
            bump("push buttons")

    # --- signals
    def signal(self, lg, legs):
        j, st = lg.j, lg.st
        tag = f"{j['name']} {lg.side}"
        px = j["x"] + lg.u[0] * (lg.bu - POLE_IN) + lg.w[0] * (lg.bw - POLE_IN)
        py = j["y"] + lg.u[1] * (lg.bu - POLE_IN) + lg.w[1] * (lg.bw - POLE_IN)
        z, lab, cov = self.pr.surface(px, py)
        # the junction asphalt nearest the pole: the inner corner of the box's carriageway
        zr = self.road_z(lg, -(SW + 50.0), lg.bw - SW - 50.0)
        dist = math.hypot(SW + 50.0 - POLE_IN, SW + 50.0 - POLE_IN)
        if zr is None:
            zr, dist = j["z"], math.hypot(px - j["x"] + 300.0, py - j["y"] - 300.0)
        if z is None or cov or not key_of(lab).startswith(("walk_", "corner_pad", "fillet_pad")) \
                or not self.at_walk(z, zr, dist):
            log(f"  signal {tag}: pole spot not on the corner sidewalk ({key_of(lab) or 'nothing'}); skipped")
            bump("signals skipped")
            return
        lanes = LANES[st["kind"]]
        reach = (lg.bw - POLE_IN) - (lanes[0] - 60.0)            # pole to the arm's tip, over the inbound lanes
        tip = (px - lg.w[0] * reach, py - lg.w[1] * reach)
        pole_box = (px - 30.0, px + 30.0, py - 30.0, py + 30.0, z, z + POLE_H + 10.0)
        arm_box = self.box_of([(px, py), tip], z + HEAD_Z - 65.0, z + ARM_Z + 50.0, pad=25.0)
        why = self.why(*pole_box) or self.why(*arm_box, margin=0.0, veg_ok=True)
        if why:
            log(f"  signal {tag}: blocked by {why}")
            bump("signals skipped")
            return
        self.clear.claim(*pole_box)
        self.clear.claim(*arm_box)
        M, S, B = self.M, self.S, self.B
        green = st["ax"] == "y"                                  # one phase city-wide: avenues green
        yu = lg.yaw_u()
        B.add("sig_pole", S["pole"], [M["metal"]], xform(px, py, z, yu))
        B.add("sig_arm", S["arm"], [M["metal"]],
              xform(px, py, z + ARM_Z, math.degrees(math.atan2(-lg.w[1], -lg.w[0])), reach / 100.0, 1.0, 1.0))
        lens = ("red_off", "amber_off", "green_on") if green else ("red_on", "amber_off", "green_off")

        def head(hx, hy, hz, mesh):
            B.add("sig_" + mesh, S[mesh], [M["black"], M["reflect"]], xform(hx, hy, hz, yu))
            for zc, mk in zip((33.0, 0.0, -33.0), lens):
                B.add("sig_lens_" + mk, S["lens"], [M[mk]], xform(hx + lg.u[0] * 9.7, hy + lg.u[1] * 9.7, hz + zc, yu),
                      shadow=False)
        for v in lanes:                                          # one over each inbound lane, on the arm
            d = (lg.bw - POLE_IN) - v
            head(px - lg.w[0] * d, py - lg.w[1] * d, z + HEAD_Z, "head")
        sd = 52.0                                                # the second head, on the pole, toward the traffic
        head(px + lg.u[0] * sd, py + lg.u[1] * sd, z + SIDE_HEAD_Z, "head_side")
        cx, cy = px - lg.w[0] * PLATE_D, py - lg.w[1] * PLATE_D  # the name plate on the arm, lettered both sides
        B.add("sig_plate", S["plate"], [M["plate"], M["reflect"], M["metal"]], xform(cx, cy, z + ARM_Z + 7.5, yu))
        for side in (1.0, -1.0):
            street_name(st["name"] or "", cx + lg.u[0] * 1.6 * side, cy + lg.u[1] * 1.6 * side, z + ARM_Z + 25.5,
                        yu if side > 0 else yu + 180.0)
        # pedestrian heads, each aimed at the far end of its zebra; the other zebra at this corner is the leg out +w
        aims = [(lg, lg.p(450.0, -(st["hc"] + 100.0)))]
        lw = [o for o in legs.values() if abs(o.u[0] - lg.w[0]) < 1e-6 and abs(o.u[1] - lg.w[1]) < 1e-6]
        if lw and lw[0].zebra:
            o = lw[0]
            aims.append((o, (j["x"] + lg.w[0] * (lg.bw + 450.0) - lg.u[0] * (o.st["hc"] + 100.0),
                             j["y"] + lg.w[1] * (lg.bw + 450.0) - lg.u[1] * (o.st["hc"] + 100.0))))
        for o, (tx, ty) in aims:
            yaw = math.degrees(math.atan2(ty - py, tx - px))
            walk = o.st["ax"] == "x"                             # crossing a cross street while the avenues run
            ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            hx, hy = px + ca * 48.0, py + sa * 48.0
            B.add("sig_ped", S["ped"], [M["black"]], xform(hx, hy, z + PED_Z, yaw))
            for zc, mk in ((15.5, "hand_off" if walk else "hand_on"), (-15.5, "walk_on" if walk else "walk_off")):
                B.add("sig_pedlens_" + mk, S["ped_lens"], [M[mk]],
                      xform(hx + ca * 9.9, hy + sa * 9.9, z + PED_Z + zc, yaw), shadow=False)
        bump("signal poles")

    # --- one junction
    def junction(self, j):
        z, lab, _ = self.pr.surface(j["x"] - 300.0, j["y"] + 300.0)
        if z is None or not key_of(lab).startswith("asph_"):
            log(f"{j['name']}: no junction asphalt at the centre ({key_of(lab) or 'nothing'}); skipped")
            bump("junctions skipped")
            return
        j["z"] = z
        legs = {s: Leg(j, s) for s in SIDES}
        notes = []
        for s, lg in legs.items():
            why = self.read_leg(lg)
            if why and why != "street ends":
                notes.append(f"{s}: {why}")
        zl = [lg for lg in legs.values() if lg.zebra]
        signalised = len(zl) >= 3
        log(f"{j['name']} ({j['x']:.0f}, {j['y']:.0f}): zebras {''.join(lg.side for lg in zl) or '-'}"
            f"{'; signals' if signalised else ''}{'; ' + '; '.join(notes) if notes else ''}")
        bump("junctions")
        if signalised:
            bump("signalised junctions")
        for lg in zl:
            self.wear(lg)
            self.ramps(lg)
            self.refuge(lg)
            self.arrows(lg, legs)
            if signalised:
                self.buttons(lg)
                self.signal(lg, legs)


def street_name(name, x, y, z, yaw, size=20.0):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", name), ("world_size", size),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER),
                      ("text_render_color", unreal.Color(r=240, g=242, b=238, a=255))):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            try:
                c.set_text(name)
            except Exception:  # noqa: BLE001
                pass
    a.set_actor_label(f"{P}text_{len(TEXTS):03d}_" + name.replace(" ", "_"))
    a.set_folder_path(FOLDER + "/Text")
    TEXTS.append(a)


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials(build_textures())
    S = build_meshes()
    sts = streets()
    js = junctions(sts)
    log(f"junctions in the plans: {len(js)}")
    X = Crossings(M, S, clear, Probe(), sts)
    for j in js:
        X.junction(j)
    X.B.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"wear decals {len(DECALS)}, street-name texts {len(TEXTS)}, wear instances {len(M['wear'])}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
