"""Job 15, city_grid: the streets of the new city, and the removal of the old one.

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world. ... a virtual city that is going to continually grow as users start using it more. ... we can have some empty
buildings downtown that people start to occupy ... we're going to need to pretty much redo the entire city because the
buildings that are built around are tiny little buildings."

Run in the live editor (no save step: whoever reviews the result saves it):
    py "Scripts/city_grid.py"
Safe to run again: it destroys every gridx_* actor first, then rebuilds. Imports unreal/Scripts/city_plan.py for the
layout (PASEO_*, AVENUES, CROSS_STREETS, COLS, ROWS, G); nothing of the grid is redefined here.

Label prefix gridx_, folder City/Grid. New materials, textures and meshes: /Game/City/Grid (PNG sources in
Content/City/Grid/Source). Log: city_grid.txt next to this script. Terrain: city_grid_terrain.json next to this script.

Removes (every label is logged):
- every actor whose folder is Bay/City (the old towers, and their roof plant, cranes, spires),
- the old road grid: bay_road_* (folder Bay/Ground) and the old lot plinths bay_lot_plinth* (folder Bay/Ground; they
  stood 14 cm proud of the ground on every old lot and would sit inside the new sidewalks),
- the old front street (tower_exterior.py): ext_street, ext_kerb, ext_kerb_far, ext_sidewalk_far, ext_dash0..26
  (ext_dash10 never existed: the crossing gap), ext_zebra0..14. On the FIRST run (no gridx_ actor in the level) every
  one of those that is missing is an error and nothing is touched; on a re-run they are already gone, which is fine.
Never touched: Bay/FarShore, Bay/Shore, Bay/Ground planes (ground_*, plaza_*, lawn*), the tower, the plaza (ext_plaza_*).
Left for job 20: carx_*, lampx_*, treex_* (the log counts how many of their instances stand on the old roads).

Builds (about 25 instanced actors, one per mesh + material; ~5800 instances):
- Asphalt: dry, worn asphalt (generated aggregate texture + normal map + a macro texture that varies brightness, damp
  patches and roughness) with darker, slightly polished tyre tracks in every lane. Slabs per piece of street: avenue
  segments (tracks along y), cross street segments (tracks along x), junction boxes (no tracks; tracks fade in over
  6 m from each junction) and the two Paseo halves (tracks in their own lane layout).
- Markings: 7 mm thick paint boxes 5 mm over the asphalt, worn where the aggregate shows through and in large
  patches. Yellow double centre line, dashed lane lines, solid parking edge lines and parking ticks (stopping at the
  gutter), stop bars, 17-bar zebra crossings 2.5..6.5 m from the block line on every junction leg.
- Kerbs: granite, 15 cm reveal, 2.5 cm chamfer and a 1 cm batter on the face, with a 40 cm granite gutter channel in
  front; the base of the kerb and the gutter carry road grime. Block corners: 5 m kerb returns swept as real curves (24
  segments, smooth normals). The two outer corners of the grid (where the west edge road meets the north and south edge
  roads) get a 6 m concave fillet. Paseo kerbs (both outer kerbs and the median kerbs) are finished on both faces.
- Sidewalks on both sides of every grid street, the outer side of the edge roads included (5 m: 25 cm kerb, 4.45 m
  broom-finished concrete scored every 150 cm with an expansion joint every 6 m, joints lined up with the block
  corners; 30 cm dark granite base course at the back, chamfered and taken down to the lot or the open ground).
- Crossings: at both ends of every zebra a dropped kerb (1 cm upstand over the 4 m crossing, 1.5 m transition kerbs),
  a 1:13 ramp in the sidewalk with 1:10 side flares, a level landing behind, and 80 cm of yellow truncated-dome tactile
  paving at the foot of the ramp.
- Drain grates (36 x 70 cm cast iron, slots across the flow) in the gutter: 10 m from both ends and in the middle of
  every block side, every 30 m on the outer sidewalks and the Paseo. Manhole covers (70 cm, cast pattern) in the lane
  between the wheel paths: one in the middle of every street segment, one in every junction, every 45 m on the Paseo.
- Lots: a 1 cm pad on every flat block; where the measured terrain stands above the pad the lot is raised to cover
  it: flush with the sidewalk when it is within 4 cm of it, otherwise a raised plinth (at least one 15 cm step) with a
  dark granite edge ring and, when it needs more than one riser, a 6 m flight of granite steps in the middle of every
  street side.
- Terrain: 9 line traces per block (corners, edge middles, centre) against the landscape only.
Heights (cm): ground planes -3799.3; lot pad top -3798.8; asphalt top -3798.0 (every street solid runs down to -3810,
below the ground planes, so no edge floats); manhole tops -3797.65, gutter top -3797.8..-3797.65, paint and grate tops
-3797.5; dropped kerb top -3797.0; kerb, sidewalk and base course tops -3783.0 (15 cm reveal). Paint, grates and
manholes never overlap each other or the gutter, so no two coplanar tops ever share ground.
Dev aid: set GRID_REGEN=1 to regenerate the PNGs (otherwise existing ones are reused).
"""
import json
import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
try:
    _HERE = os.path.abspath(__file__)
except NameError:
    _HERE = os.path.join(PROJECT, "Scripts", "city_grid.py")
HERE = os.path.dirname(_HERE)          # the folder this script lives in (has city_plan.py), not the project's Scripts
sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402

try:
    import importlib
    importlib.reload(CP)
except Exception:  # noqa: BLE001
    pass

LOG_PATH = os.path.splitext(_HERE)[0] + ".txt"
JSON_PATH = os.path.splitext(_HERE)[0] + "_terrain.json"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []

P = "gridx_"
FOLDER = "City/Grid"
GAME = "/Game/City/Grid"
MESHD = GAME + "/Meshes"
SRC = os.path.join(PROJECT, "Content", "City", "Grid", "Source")
CUBE, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Sphere"
FLIP = True        # triangle winding of generated meshes, same convention as tower_city_bay.py

# ------------------------------------------------------------------ heights (cm)
GZ = -3799.3                     # the old ground planes (Bay/Ground), which stay
DEEP = CP.G - 10.0               # bottom of every solid street piece: under the ground planes, so no edge floats
PAD_BOT, PAD_TOP = -3799.8, -3798.8      # 1 cm lot pad (0.5 cm over GZ)
ASPH_BOT, ASPH_TOP = DEEP, -3798.0
PAINT_BOT, PAINT_TOP = ASPH_TOP - 0.2, ASPH_TOP + 0.5
MANHOLE_TOP = ASPH_TOP + 0.35
GRATE_TOP = ASPH_TOP + 0.5
REVEAL = 15.0
SW_TOP = ASPH_TOP + REVEAL       # kerb top = sidewalk top = base course top = -3783.0
SOIL_TOP = SW_TOP - 2.0
GRADING_Z = -3700.0              # a block whose ground is above this needs grading

# ------------------------------------------------------------------ cross-section of a sidewalk (cm, from the kerb face)
SIDEWALK_W = CP.SIDEWALK         # 500
KERB_W = 25.0                    # granite kerb, 0..25
HEEL_W = 30.0                    # granite base course at the back, 470..500
WALK0, WALK1 = KERB_W, SIDEWALK_W - HEEL_W   # concrete 25..470
GUT_W = 40.0                     # granite gutter channel in front of the kerb (on the road, -40..0)
CH = 2.5                         # kerb chamfer
ROAD_HALF = 1000.0               # grid street carriageway half width (30 m - 2 x 5 m sidewalk = 20 m)
LANE = 375.0
RF = 600.0                       # radius of the concave kerb fillet at the two outer corners of the grid
NSEG = 24                        # segments per quarter circle

# crossings: zebra band XW0..XW1 from the block line; the dropped kerb is the band's width, flares either side
XW0, XW1 = 250.0, 650.0
DROP_HALF = (XW1 - XW0) / 2.0    # 200: flat dropped section
FLARE = 150.0                    # transition kerb / side flare length along the kerb
DROP_SPAN = DROP_HALF + FLARE    # 350: half length of a dropped-kerb module
DROP_T = -REVEAL + 1.0           # dropped kerb top: 1 cm over the asphalt (relative to SW_TOP)
RAMP_END = 205.0                 # ramp from the kerb back (25) to 205: 14 cm over 180 cm (1:13)
TACT_END = 105.0                 # tactile paving 25..105 (80 cm) at the foot of the ramp
STOP0, STOP1 = 750.0, 790.0      # stop bar, from the block line
LINE_GAP = 900.0                 # lane lines start/stop this far from the block line

# the old front street, tower_exterior.py: STREET_X (-4900, -3330), dashes every 900 from y -12000 (none at -3000)
EXT_REQUIRED = (["ext_street", "ext_kerb", "ext_kerb_far", "ext_sidewalk_far"]
                + [f"ext_dash{i}" for i in range(27) if i != 10] + [f"ext_zebra{i}" for i in range(15)])
EXT_PREFIXES = ("ext_dash", "ext_zebra")
EXT_EXACT = ("ext_street", "ext_kerb", "ext_kerb_far", "ext_sidewalk_far")


# ------------------------------------------------------------------ small helpers
def log(s):
    L.append(s)


def folder_of(a):
    try:
        return str(a.get_folder_path())
    except Exception:  # noqa: BLE001
        return ""


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]
made = []


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


NO_SHADOW = ("paint_white", "paint_yellow", "drain", "manhole")     # millimetres proud of the road: no shadow casting


class Batch:
    """Queues instances by key and turns each queue into one ISM actor (label gridx_<key>)."""
    def __init__(self):
        self.q = {}
        self.counts = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, [mat], [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.01 or y1 - y0 < 0.01:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self):
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat_list, ts, shadow and key not in NO_SHADOW)
            self.counts[key] = len(ts)
        n = sum(len(v[2]) for v in self.q.values())
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ generated meshes
def build_mesh(name, verts, uvs, groups):
    """A static mesh asset in /Game/City/Grid/Meshes. A triangle faces the way (b - a) x (c - a) points. Vertices that
    triangles share are smooth-shaded across them; faces with their own vertices get hard edges."""
    sm = unreal.load_asset(f"{MESHD}/{name}") or tools.create_asset(name, MESHD, unreal.StaticMesh, None)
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
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    try:      # walkable kerbs, ramps and corners: collide with the render triangles (best effort)
        bs = sm.get_editor_property("body_setup")
        if bs is not None:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception:  # noqa: BLE001
        pass
    return sm


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Geo:
    """Indexed triangle soup. tri() orders each triangle so that it faces `want` and drops zero-area ones."""
    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def tri(self, i, j, k, want, slot="m"):
        n = _cross(_sub(self.v[j], self.v[i]), _sub(self.v[k], self.v[i]))
        dot = n[0] * want[0] + n[1] * want[1] + n[2] * want[2]
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-8:
            return
        if dot < 0:
            j, k = k, j
        self.g.setdefault(slot, []).append((i, j, k))

    def quad(self, i, j, k, l_, want, slot="m"):
        self.tri(i, j, k, want, slot)
        self.tri(i, k, l_, want, slot)

    def build(self, name):
        return build_mesh(name, self.v, self.uv, list(self.g.items()))


ZB = -REVEAL - 2.0               # foot of the kerb and gutter, relative to SW_TOP (2 cm into the asphalt)
ZBK = DEEP - SW_TOP              # foot of anything that faces open ground or a lot (-27)
GZO, GZI = -REVEAL + 0.35, -REVEAL + 0.2    # gutter top at its road edge and at the kerb face (falls to the kerb)


def kerb_profile(t, free=False):
    """Faces of the kerb cross-section for a kerb top at t (relative to SW_TOP). x = cm from the kerb face toward the
    sidewalk (the gutter is at negative x), z up. Each face: ([(x, z), (x, z)], outward (x, z) normal)."""
    ch = max(0.0, min(CH, t - GZI))
    f1z = t - ch
    bx = max(0.0, f1z - GZI) / (REVEAL - CH - 0.2)          # 1 cm batter over a full-height face
    top_end = KERB_W - (CH if free else 0.0)
    faces = [
        ([(-GUT_W, ZB), (-GUT_W, GZO)], (-1.0, 0.0)),        # gutter lip into the asphalt
        ([(-GUT_W, GZO), (0.0, GZI)], (0.0, 1.0)),           # gutter
        ([(0.0, GZI), (bx, f1z)], (-1.0, 0.0)),              # kerb face
        ([(bx, f1z), (bx + ch, t)], (-1.0, 1.0)),            # chamfer
        ([(bx + ch, t), (top_end, t)], (0.0, 1.0)),          # top
    ]
    if free:
        faces += [([(top_end, t), (KERB_W, t - CH)], (1.0, 1.0)),
                  ([(KERB_W, t - CH), (KERB_W, ZBK)], (1.0, 0.0))]
    outline = [(-GUT_W, ZB), (-GUT_W, GZO), (0.0, GZI), (bx, f1z), (bx + ch, t), (top_end, t)]
    outline += [(KERB_W, t - CH), (KERB_W, ZBK)] if free else [(KERB_W, ZB)]
    return faces, outline


def heel_profile():
    c = 2.0
    faces = [([(0.0, 0.0), (HEEL_W - c, 0.0)], (0.0, 1.0)),
             ([(HEEL_W - c, 0.0), (HEEL_W, -c)], (1.0, 1.0)),
             ([(HEEL_W, -c), (HEEL_W, ZBK)], (1.0, 0.0))]
    outline = [(0.0, ZBK), (0.0, 0.0), (HEEL_W - c, 0.0), (HEEL_W, -c), (HEEL_W, ZBK)]
    return faces, outline


def sweep(g, samples):
    """Sweep a profile along a path. samples: [(px, py, nx, ny, faces)], (nx, ny) = the profile's +x direction in plan.
    Every face keeps its own vertices (hard edges between faces) shared along the path (smooth along it)."""
    nf = len(samples[0][4])
    for k in range(nf):
        rows = []
        for (px, py, nx, ny, faces) in samples:
            pts = faces[k][0]
            rows.append([g.vert((px + nx * x, py + ny * x, z)) for (x, z) in pts])
        ox, oz = samples[0][4][k][1]
        for i in range(len(samples) - 1):
            nx = (samples[i][2] + samples[i + 1][2]) / 2
            ny = (samples[i][3] + samples[i + 1][3]) / 2
            want = (nx * ox, ny * ox, oz)
            a, b = rows[i], rows[i + 1]
            for j in range(len(a) - 1):
                g.quad(a[j], a[j + 1], b[j + 1], b[j], want)


def cap(g, px, py, nx, ny, outline, want):
    """Close the end of a swept profile (fan from the last outline point; the outlines here are star-shaped from it)."""
    idx = [g.vert((px + nx * x, py + ny * x, z)) for (x, z) in outline]
    for i in range(len(idx) - 2):
        g.tri(idx[-1], idx[i], idx[i + 1], want)


def straight(name, faces, outline):
    """A profile extruded along local +y from 0 to 100 (scale y per instance to the run length), capped at both ends."""
    g = Geo()
    sweep(g, [(0.0, 0.0, 1.0, 0.0, faces), (0.0, 100.0, 1.0, 0.0, faces)])
    cap(g, 0.0, 0.0, 1.0, 0.0, outline, (0.0, -1.0, 0.0))
    cap(g, 0.0, 100.0, 1.0, 0.0, outline, (0.0, 1.0, 0.0))
    return g.build(name)


def drop_t(y):
    """Kerb top along a dropped-kerb module (relative to SW_TOP)."""
    a = abs(y)
    if a <= DROP_HALF:
        return DROP_T
    return DROP_T * (1.0 - min(1.0, (a - DROP_HALF) / FLARE))


def make_meshes():
    """Local frames: x = from the kerb face into the sidewalk, y = along the kerb, z = 0 at SW_TOP (placed at SW_TOP)."""
    meshes = {}
    run_f, run_o = kerb_profile(0.0)
    meshes["kerb"] = straight("SM_Grid_Kerb", run_f, run_o)
    free_f, free_o = kerb_profile(0.0, free=True)
    meshes["kerb_free"] = straight("SM_Grid_KerbFree", free_f, free_o)
    hf, ho = heel_profile()
    meshes["base_course"] = straight("SM_Grid_BaseCourse", hf, ho)

    # convex kerb return at a block corner: kerb face on r = 500 round the block corner, quadrant +x +y
    g = Geo()
    sm_ = []
    for i in range(NSEG + 1):
        a = 0.5 * math.pi * i / NSEG
        c, s = math.cos(a), math.sin(a)
        sm_.append((SIDEWALK_W * c, SIDEWALK_W * s, -c, -s, run_f))
    sweep(g, sm_)
    meshes["kerb_arc"] = g.build("SM_Grid_KerbArc")
    # the sidewalk inside it: a quarter disc r = 475 (the kerb's back), same angular steps
    g = Geo()
    r = SIDEWALK_W - KERB_W
    c0 = g.vert((0.0, 0.0, 0.0))
    ring = [g.vert((r * math.cos(0.5 * math.pi * i / NSEG), r * math.sin(0.5 * math.pi * i / NSEG), 0.0))
            for i in range(NSEG + 1)]
    for i in range(NSEG):
        g.tri(c0, ring[i], ring[i + 1], (0.0, 0.0, 1.0))
    meshes["corner_pad"] = g.build("SM_Grid_CornerPad")

    # concave kerb fillet (outer corners of the grid): kerb face on r = RF, sidewalk outside it, quadrant -x +y
    g = Geo()
    sm_ = []
    for i in range(NSEG + 1):
        a = 0.5 * math.pi + 0.5 * math.pi * i / NSEG
        c, s = math.cos(a), math.sin(a)
        sm_.append((RF * c, RF * s, c, s, run_f))
    sweep(g, sm_)
    meshes["kerb_fillet"] = g.build("SM_Grid_KerbFillet")
    g = Geo()
    rb = RF + KERB_W
    k0 = g.vert((-rb, rb, 0.0))
    ring = [g.vert((rb * math.cos(0.5 * math.pi * (1 + i / NSEG)), rb * math.sin(0.5 * math.pi * (1 + i / NSEG)), 0.0))
            for i in range(NSEG + 1)]
    for i in range(NSEG):
        g.tri(k0, ring[i], ring[i + 1], (0.0, 0.0, 1.0))
    meshes["fillet_pad"] = g.build("SM_Grid_FilletPad")

    # dropped kerb module, centred on the crossing (y = 0): kerb, ramp + flares + landing, tactile paving
    g = Geo()
    ys = [-DROP_SPAN, -DROP_HALF, DROP_HALF, DROP_SPAN]
    sweep(g, [(0.0, y, 1.0, 0.0, kerb_profile(drop_t(y))[0]) for y in ys])
    meshes["drop_kerb"] = g.build("SM_Grid_DropKerb")

    def rz(x):          # ramp surface height at x (25 .. RAMP_END)
        return DROP_T * (1.0 - (x - KERB_W) / (RAMP_END - KERB_W))
    up = (0.0, 0.0, 1.0)
    g = Geo()
    for s in (1.0, -1.0):
        a = g.vert((KERB_W, s * DROP_HALF, DROP_T))
        b = g.vert((KERB_W, s * DROP_SPAN, 0.0))
        c = g.vert((RAMP_END, s * DROP_HALF, 0.0))
        g.tri(a, b, c, up)                                   # side flare
        a = g.vert((KERB_W, s * DROP_SPAN, 0.0))
        b = g.vert((RAMP_END, s * DROP_SPAN, 0.0))
        c = g.vert((RAMP_END, s * DROP_HALF, 0.0))
        g.tri(a, b, c, up)
    q = [g.vert(p) for p in ((TACT_END, -DROP_HALF, rz(TACT_END)), (TACT_END, DROP_HALF, rz(TACT_END)),
                             (RAMP_END, DROP_HALF, 0.0), (RAMP_END, -DROP_HALF, 0.0))]
    g.quad(q[0], q[1], q[2], q[3], up)                       # ramp above the tactile paving
    q = [g.vert(p) for p in ((RAMP_END, -DROP_SPAN, 0.0), (RAMP_END, DROP_SPAN, 0.0),
                             (WALK1, DROP_SPAN, 0.0), (WALK1, -DROP_SPAN, 0.0))]
    g.quad(q[0], q[1], q[2], q[3], up)                       # level landing
    meshes["drop_ramp"] = g.build("SM_Grid_DropRamp")
    g = Geo()
    tile = 40.0
    pts = ((KERB_W, -DROP_HALF, DROP_T), (KERB_W, DROP_HALF, DROP_T),
           (TACT_END, DROP_HALF, rz(TACT_END)), (TACT_END, -DROP_HALF, rz(TACT_END)))
    q = [g.vert(p, ((p[0] - KERB_W) / tile, (p[1] + DROP_HALF) / tile)) for p in pts]
    g.quad(q[0], q[1], q[2], q[3], up)
    meshes["drop_tactile"] = g.build("SM_Grid_DropTactile")

    # manhole cover: disc r 50, top at 0, 1 deep (scale per instance), uv across the disc
    g = Geo()
    n = 32
    c0 = g.vert((0.0, 0.0, 0.0), (0.5, 0.5))
    ring = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        x, y = 50.0 * math.cos(a), 50.0 * math.sin(a)
        ring.append(g.vert((x, y, 0.0), (x / 100 + 0.5, y / 100 + 0.5)))
    for i in range(n):
        g.tri(c0, ring[i], ring[i + 1], up)
    top = [g.vert(g.v[ring[i]], g.uv[ring[i]]) for i in range(n + 1)]
    bot = [g.vert((g.v[ring[i]][0], g.v[ring[i]][1], -1.0), g.uv[ring[i]]) for i in range(n + 1)]
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        g.quad(top[i], top[i + 1], bot[i + 1], bot[i], (math.cos(a), math.sin(a), 0.0))
    meshes["disc"] = g.build("SM_Grid_Disc")
    # grate plate: 100 x 100, top at 0, 1 deep; uv u along local y (along the kerb), v along local x (across)
    g = Geo()
    cs = [(-50.0, -50.0), (50.0, -50.0), (50.0, 50.0), (-50.0, 50.0)]
    q = [g.vert((x, y, 0.0), (y / 100 + 0.5, x / 100 + 0.5)) for x, y in cs]
    g.quad(q[0], q[1], q[2], q[3], up)
    for i in range(4):
        (xa, ya), (xb, yb) = cs[i], cs[(i + 1) % 4]
        q = [g.vert(p) for p in ((xa, ya, 0.0), (xb, yb, 0.0), (xb, yb, -1.0), (xa, ya, -1.0))]
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        g.quad(q[0], q[1], q[2], q[3], (mx, my, 0.0))
    meshes["plate"] = g.build("SM_Grid_Plate")
    return meshes


# ------------------------------------------------------------------ PNG / texture generation
def _png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _s(v):
    """linear 0..1 -> sRGB byte"""
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def _b(v):
    return int(255.0 * max(0.0, min(1.0, v)) + 0.5)


class Noise:
    """Tileable value noise on a w x h pixel grid with cx x cy cells (square if h/cy are left out)."""
    def __init__(self, rng, size, cells, h=None, cy=None):
        self.w, self.h = size, (size if h is None else h)
        self.cx, self.cy = cells, (cells if cy is None else cy)
        self.g = [[rng.random() for _ in range(self.cx)] for _ in range(self.cy)]

    def at(self, x, y):
        cx, cy = self.cx, self.cy
        fx, fy = x / self.w * cx, y / self.h * cy
        x0, y0 = int(math.floor(fx)) % cx, int(math.floor(fy)) % cy
        x1, y1 = (x0 + 1) % cx, (y0 + 1) % cy
        tx, ty = fx - math.floor(fx), fy - math.floor(fy)
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _write_micro(name, W, H, R, G, B, A, Hf, normal_k, wrap=True):
    """Colour+roughness PNG (linear values in R,G,B; roughness in A) and a normal map from the height field Hf."""
    rows, nrows = [], []
    for y in range(H):
        row, nrow = bytearray(), bytearray()
        ym = ((y - 1) % H) if wrap else max(0, y - 1)
        yp = ((y + 1) % H) if wrap else min(H - 1, y + 1)
        for x in range(W):
            i = y * W + x
            row += bytes((_s(R[i]), _s(G[i]), _s(B[i]), _b(A[i])))
            xm = ((x - 1) % W) if wrap else max(0, x - 1)
            xp = ((x + 1) % W) if wrap else min(W - 1, x + 1)
            dx = Hf[y * W + xp] - Hf[y * W + xm]
            dy = Hf[yp * W + x] - Hf[ym * W + x]
            nx, ny, nz = -dx * normal_k, dy * normal_k, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            nrow += bytes((_b(nx / ln * 0.5 + 0.5), _b(ny / ln * 0.5 + 0.5), _b(nz / ln * 0.5 + 0.5), 255))
        rows.append(row)
        nrows.append(nrow)
    _png(os.path.join(SRC, f"{name}.png"), W, H, rows)
    _png(os.path.join(SRC, f"{name}_n.png"), W, H, nrows)


def gen_micro(kind, seed, S):
    """Fine surface textures. asphalt: 120 cm tile (0.23 cm/px); granite, soil, leaf: square tiles."""
    if os.path.exists(os.path.join(SRC, f"micro_{kind}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    rng = random.Random(seed)
    n1, n2, n3 = Noise(rng, S, max(4, S // 32)), Noise(rng, S, S // 8), Noise(rng, S, S // 2)
    N = S * S
    R, G, B, A, H = [0.0] * N, [0.0] * N, [0.0] * N, [0.5] * N, [0.0] * N
    if kind == "asphalt":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n1.at(x, y) * 0.35 + n2.at(x, y) * 0.35 + n3.at(x, y) * 0.3
                g = 0.030 + 0.034 * n               # bitumen with fine grit (linear)
                R[i], G[i], B[i] = g, g, g * 1.05
                A[i] = 0.30 + 0.35 * n3.at(x + 7, y + 3)
                H[i] = n3.at(x, y) * 0.35 + n2.at(x, y) * 0.15
        for _ in range(N // 22):                     # exposed aggregate chips
            cx, cy = rng.randrange(S), rng.randrange(S)
            r = rng.choice((1, 1, 1, 1, 2, 2, 3))
            tone = rng.uniform(0.06, 0.30) * (0.55 if rng.random() < 0.5 else 1.0)
            tint = rng.choice(((1.0, 1.0, 1.02), (1.05, 0.98, 0.94), (0.95, 0.98, 1.05)))
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d2 = dx * dx + dy * dy
                    if d2 <= r * r + 0.5:
                        j = ((cy + dy) % S) * S + (cx + dx) % S
                        k = 1.0 - d2 / (r * r + 1.0)
                        R[j] = R[j] * (1 - k) + tone * tint[0] * k
                        G[j] = G[j] * (1 - k) + tone * tint[1] * k
                        B[j] = B[j] * (1 - k) + tone * tint[2] * k
                        A[j] = A[j] * (1 - k) + 0.62 * k
                        H[j] += 0.8 * k * (0.5 + r * 0.3)
        k_norm = 2.4
    elif kind == "granite":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n2.at(x, y) * 0.5 + n3.at(x, y) * 0.5
                v = 0.26 * (0.85 + 0.3 * n)
                R[i], G[i], B[i] = v * 1.02, v, v * 0.98
                A[i] = 0.32 + 0.2 * n3.at(x + 3, y + 1)
                H[i] = n3.at(x, y) * 0.25
        for _ in range(N // 14):                      # speckle: black mica, white quartz, pink feldspar
            j = rng.randrange(N)
            c = rng.random()
            if c < 0.4:
                R[j], G[j], B[j] = 0.03, 0.03, 0.035
            elif c < 0.7:
                R[j], G[j], B[j] = 0.62, 0.62, 0.6
            else:
                R[j], G[j], B[j] = 0.40, 0.27, 0.25
            A[j] = 0.2
        k_norm = 0.8
    elif kind == "soil":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n1.at(x, y) * 0.3 + n2.at(x, y) * 0.4 + n3.at(x, y) * 0.3
                k = 0.35 + 1.1 * n
                R[i], G[i], B[i] = 0.052 * k, 0.034 * k, 0.022 * k
                A[i] = 0.88
                H[i] = n3.at(x, y) * 0.7 + n2.at(x, y) * 0.4
        k_norm = 2.0
    else:  # leaf
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n2.at(x, y) * 0.4 + n3.at(x, y) * 0.6
                k = 0.45 + 1.2 * n
                R[i], G[i], B[i] = 0.030 * k, 0.085 * k, 0.020 * k
                A[i] = 0.62 + 0.15 * n
                H[i] = n3.at(x, y) * 0.8
        k_norm = 2.0
    _write_micro(f"micro_{kind}", S, S, R, G, B, A, H, k_norm)


def gen_concrete(name="micro_concrete"):
    """Broom-finished sidewalk concrete, 600 x 150 cm per tile (1024 x 256 px, 0.59 cm/px). u runs along the sidewalk:
    a tooled score line every 150 cm (256 px), the one at u = 0 is a wider sealed expansion joint (every 6 m)."""
    if os.path.exists(os.path.join(SRC, f"{name}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    W, H_ = 1024, 256
    rng = random.Random(106)
    nA = Noise(rng, W, 8, H_, 2)
    nB = Noise(rng, W, 64, H_, 16)
    nC = Noise(rng, W, 256, H_, 64)
    broom = Noise(rng, W, 340, H_, 2)              # fine streaks across the walk (constant-ish along v)
    tone = [rng.uniform(0.94, 1.06) for _ in range(4)]
    warm = [rng.uniform(-0.015, 0.02) for _ in range(4)]
    N = W * H_
    R, G, B, A, Hf = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for y in range(H_):
        for x in range(W):
            i = y * W + x
            xc = x + 0.5
            m = xc % 256.0
            d = min(m, 256.0 - m)                        # px to the nearest joint
            exp_joint = int(round(xc / 256.0)) % 4 == 0
            jw = 1.7 if exp_joint else 1.0
            k = int(x // 256) % 4
            a, b_, c = nA.at(x, y), nB.at(x, y), nC.at(x, y)
            br = broom.at(x, y)
            lum = 0.29 * tone[k] * (0.90 + 0.2 * a) * (0.95 + 0.1 * b_) * (0.96 + 0.08 * c) + (br - 0.5) * 0.018
            rough = 0.50 + 0.10 * c + 0.06 * (br - 0.5)
            h = c * 0.25 + br * 0.35
            if d < jw:
                lum = 0.06 if exp_joint else 0.11
                rough, h = 0.92, -1.6
            elif d < jw + 5.0:                           # tooled margin: smoother, a touch lighter, rounded into the joint
                t = (d - jw) / 5.0
                lum *= 1.035
                rough -= 0.07
                h = -0.8 * (1.0 - t) * (1.0 - t) + h * t
            w = warm[k]
            R[i], G[i], B[i] = lum * (1.01 + w), lum, lum * (0.965 - w)
            A[i], Hf[i] = rough, h
    for _ in range(N // 70):                             # pores and sand grains
        j = rng.randrange(N)
        f = rng.uniform(0.7, 1.15)
        R[j] *= f
        G[j] *= f
        B[j] *= f
        Hf[j] -= 0.4 if f < 0.9 else -0.2
    for _ in range(18):                                  # a few old stains (gum, drips)
        cx, cy, r = rng.randrange(W), rng.randrange(H_), rng.uniform(2.0, 7.0)
        f = rng.uniform(0.78, 0.92)
        for dy in range(-int(r) - 1, int(r) + 2):
            for dx in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r:
                    j = ((cy + dy) % H_) * W + (cx + dx) % W
                    R[j] *= f
                    G[j] *= f
                    B[j] *= f
    _write_micro(name, W, H_, R, G, B, A, Hf, 2.0)


def gen_tactile(name="micro_tactile"):
    """Yellow truncated-dome tactile paving, one 40 x 40 cm slab per tile (256 px): 8 x 8 domes at 5 cm pitch."""
    if os.path.exists(os.path.join(SRC, f"{name}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    S = 256
    rng = random.Random(107)
    n2, n3 = Noise(rng, S, 16), Noise(rng, S, 64)
    N = S * S
    R, G, B, A, Hf = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for y in range(S):
        for x in range(S):
            i = y * S + x
            px, py = (x % 32) - 15.5, (y % 32) - 15.5
            r = math.sqrt(px * px + py * py)
            dome = 1.0 if r < 8.0 else max(0.0, 1.0 - (r - 8.0) / 4.5)
            n = n2.at(x, y) * 0.6 + n3.at(x, y) * 0.4
            dirt = 0.80 + 0.25 * n
            k = dirt * (1.08 if dome >= 1.0 else (0.92 + 0.12 * dome))
            R[i], G[i], B[i] = 0.50 * k, 0.33 * k, 0.04 * k
            A[i] = 0.62 - 0.14 * dome + 0.08 * n3.at(x + 9, y)
            Hf[i] = dome * 2.0 + n3.at(x, y) * 0.15
            if x < 1 or x >= S - 1 or y < 1 or y >= S - 1:     # slab joint
                R[i], G[i], B[i], A[i], Hf[i] = 0.06, 0.055, 0.045, 0.9, -1.0
    _write_micro(name, S, S, R, G, B, A, Hf, 1.6)


def gen_iron(name="micro_iron"):
    """Cast-iron manhole cover, the whole disc on one 256 px texture (uv 0..1 across the disc): a worn frame ring, the
    seating gap, a raised diamond lug pattern, a plain band, two pick holes; rust in the recesses."""
    if os.path.exists(os.path.join(SRC, f"{name}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    S = 256
    rng = random.Random(108)
    n2, n3 = Noise(rng, S, 16), Noise(rng, S, 64)
    N = S * S
    R, G, B, A, Hf = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for y in range(S):
        for x in range(S):
            i = y * S + x
            dx, dy = (x + 0.5) / S * 2 - 1, (y + 0.5) / S * 2 - 1
            rr = math.sqrt(dx * dx + dy * dy)
            n = n2.at(x, y) * 0.5 + n3.at(x, y) * 0.5
            if rr > 0.90 or 0.42 < rr < 0.52:              # frame ring, plain band: smooth, worn shiny
                v, ro, h, rust = 0.065, 0.34, 0.8, 0.1
            elif 0.875 < rr <= 0.90:                       # seating gap
                v, ro, h, rust = 0.008, 0.95, -1.5, 0.0
            else:                                          # diamond lugs
                u1, u2 = (x + y) % 18, (x - y) % 18
                lug = 3 <= u1 <= 13 and 3 <= u2 <= 13
                v, ro, h, rust = (0.072, 0.38, 1.0, 0.05) if lug else (0.034, 0.78, 0.0, 0.7)
            for hx in (-0.64, 0.64):                       # pick holes
                if (dx - hx) ** 2 + dy * dy < 0.045 ** 2:
                    v, ro, h, rust = 0.004, 1.0, -2.0, 0.0
            v *= 0.85 + 0.3 * n
            rust *= n
            R[i], G[i], B[i] = v * (1.0 + 1.1 * rust), v * (1.0 + 0.25 * rust), v * (1.02 - 0.4 * rust)
            A[i], Hf[i] = min(1.0, ro + 0.1 * rust), h
    _write_micro(name, S, S, R, G, B, A, Hf, 2.2, wrap=False)


def gen_grate(name="micro_grate"):
    """Gully grate, 70 x 36 cm on 512 x 256 px (u along the kerb): a frame, a centre rib and slots across the flow."""
    if os.path.exists(os.path.join(SRC, f"{name}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    W, H_ = 512, 256
    rng = random.Random(109)
    n2 = Noise(rng, W, 32, H_, 16)
    N = W * H_
    R, G, B, A, Hf = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for y in range(H_):
        for x in range(W):
            i = y * W + x
            n = n2.at(x, y)
            frame = x < 16 or x >= W - 16 or y < 16 or y >= H_ - 16
            rib = abs(y - 127.5) < 8
            slot = not frame and not rib and (x - 16) % 34 >= 15
            if slot:
                v, ro, h, rust = 0.004, 1.0, -2.0, 0.0
            elif frame:
                v, ro, h, rust = 0.06, 0.38, 1.0, 0.15
            else:
                v, ro, h, rust = 0.05, 0.45, 0.8, 0.45
            v *= 0.85 + 0.3 * n
            rust *= n
            R[i], G[i], B[i] = v * (1.0 + 1.1 * rust), v * (1.0 + 0.25 * rust), v * (1.02 - 0.4 * rust)
            A[i], Hf[i] = ro, h
    _write_micro(name, W, H_, R, G, B, A, Hf, 1.5, wrap=False)


def gen_macro(path, seed=77, S=256):
    """R: brightness patches (0.5 = neutral); G: dryness (1 = dry; damp patches here and there); B: large streaky
    wear / staining. Tile 1800 cm."""
    if os.path.exists(path) and not os.environ.get("GRID_REGEN"):
        return
    rng = random.Random(seed)
    ns = [Noise(rng, S, c) for c in (4, 8, 16, 32)]
    nw = [Noise(rng, S, c) for c in (6, 12, 24)]
    nb = [Noise(rng, S, 3, S, 12), Noise(rng, S, 12, S, 48), Noise(rng, S, 32)]
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            p = ns[0].at(x, y) * 0.35 + ns[1].at(x, y) * 0.3 + ns[2].at(x, y) * 0.2 + ns[3].at(x, y) * 0.15
            w = nw[0].at(x, y) * 0.5 + nw[1].at(x, y) * 0.3 + nw[2].at(x, y) * 0.2
            t = max(0.0, min(1.0, (w - 0.58) / 0.14))
            dry = 1.0 - 0.8 * t * t * (3 - 2 * t)          # mostly dry, with damp patches
            st = nb[0].at(x, y) * 0.5 + nb[1].at(x, y) * 0.3 + nb[2].at(x, y) * 0.2
            row += bytes((_b(p), _b(dry), _b(st), 255))
        rows.append(row)
    _png(path, S, S, rows)


def import_tex(png, name, srgb=True, normal=False):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = GAME, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{GAME}/{name}")
    tex.set_editor_property("srgb", srgb and not normal)
    if normal:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    return tex


# ------------------------------------------------------------------ material graph helpers
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pn)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pn)
        else:
            mel.connect_material_expressions(v, "", e, pn)
    return e


def mask(m, src, ch):
    props = {k: (k == ch) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props, Input=src)


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def tparam(m, name, uvs, tex=None, sampler=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if sampler is not None:
        e.set_editor_property("sampler_type", sampler)
    if tex is not None:
        e.set_editor_property("texture", tex)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.MaterialInstanceConstant,
                                                                   unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


# small math nodes (numbers become constants)
def _add(m, a, b):
    return node(m, unreal.MaterialExpressionAdd, A=a, B=b)


def _subt(m, a, b):
    return node(m, unreal.MaterialExpressionSubtract, A=a, B=b)


def _mul(m, a, b):
    return node(m, unreal.MaterialExpressionMultiply, A=a, B=b)


def _div(m, a, b):
    return node(m, unreal.MaterialExpressionDivide, A=a, B=b)


def _lerp(m, a, b, t):
    return node(m, unreal.MaterialExpressionLinearInterpolate, A=a, B=b, Alpha=t)


def _abs(m, a):
    return node(m, unreal.MaterialExpressionAbs, Input=a)


def _frac(m, a):
    return node(m, unreal.MaterialExpressionFrac, Input=a)


def _sat(m, a):
    return node(m, unreal.MaterialExpressionSaturate, Input=a)


def _one_minus(m, a):
    return node(m, unreal.MaterialExpressionOneMinus, Input=a)


def world_coords(m):
    """World x, y, z and a surface u, v: planar world x,y on tops (swapped to y,x when the Swap parameter is 1, so a
    texture's u can run along a strip either way), wall-aligned (x or y across, -z down) on vertical faces."""
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nrm = node(m, unreal.MaterialExpressionVertexNormalWS)
    wx, wy, wz = mask(m, wp, "r"), mask(m, wp, "g"), mask(m, wp, "b")
    ax = _abs(m, mask(m, nrm, "r"))
    ay = _abs(m, mask(m, nrm, "g"))
    az = _abs(m, mask(m, nrm, "b"))
    wall_u = _add(m, _mul(m, wx, ay), _mul(m, wy, ax))
    wall_v = _mul(m, wz, -1.0)
    top = _sat(m, _mul(m, _subt(m, az, 0.6), 8.0))
    swap = sparam(m, "Swap", 0.0)
    tu = _lerp(m, wx, wy, swap)
    tv = _lerp(m, wy, wx, swap)
    u = _lerp(m, wall_u, tu, top)
    v = _lerp(m, wall_v, tv, top)
    return {"x": wx, "y": wy, "z": wz, "u": u, "v": v}


def surface_master(name, tex, tracks=False):
    """World-aligned micro texture (colour + roughness in alpha + normal), tiled TileU x TileV from (OffsetU, OffsetV),
    times a big macro texture that varies brightness and dampness, so nothing visibly repeats. Optional grime toward
    the foot of a surface (below GrimeZ), and (tracks=True) darker, slightly polished tyre tracks in every lane."""
    m = new_material(name)
    W = world_coords(m)
    u0 = _div(m, _subt(m, W["u"], sparam(m, "OffsetU", 0.0)), sparam(m, "TileU", 120.0))
    v0 = _div(m, _subt(m, W["v"], sparam(m, "OffsetV", 0.0)), sparam(m, "TileV", 120.0))
    uv_micro = node(m, unreal.MaterialExpressionAppendVector, A=u0, B=v0)
    uv_macro = _div(m, node(m, unreal.MaterialExpressionAppendVector, A=W["u"], B=W["v"]), sparam(m, "TileMacro", 1800.0))
    micro = tparam(m, "Micro", uv_micro, tex["asphalt"])
    nrm_t = tparam(m, "Normal", uv_micro, tex["asphalt_n"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    macro = tparam(m, "Macro", uv_macro, tex["macro"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    ms = sparam(m, "MacroStrength", 0.3)
    bright = _lerp(m, _one_minus(m, ms), _add(m, 1.0, ms), (macro, "R"))
    base = _mul(m, _mul(m, (micro, "RGB"), bright), vparam(m, "Tint", 1, 1, 1))
    grime = _mul(m, _sat(m, _div(m, _subt(m, sparam(m, "GrimeZ", -1.0e6), W["z"]), sparam(m, "GrimeH", 5.0))),
                 sparam(m, "GrimeAmt", 0.0))
    base = _mul(m, base, _one_minus(m, grime))
    wet = _lerp(m, sparam(m, "RoughLo", 0.3), sparam(m, "RoughHi", 0.6), (macro, "G"))
    rough = _mul(m, wet, _add(m, 0.6, _mul(m, (micro, "A"), 0.8)))
    if tracks:
        axis = sparam(m, "TrackAxis", 0.0)
        s = _lerp(m, W["x"], W["y"], axis)                   # across the street
        s2 = _lerp(m, W["y"], W["x"], axis)                  # along it
        pitch = sparam(m, "TrackPitch", 12000.0)
        f = _frac(m, _add(m, _div(m, _subt(m, s, sparam(m, "TrackCentre", 0.0)), pitch), 0.5))
        d = _mul(m, _subt(m, f, 0.5), pitch)                 # signed cm from the nearest street centre line
        a = _subt(m, _abs(m, d), sparam(m, "TrackInner", 0.0))
        p = _frac(m, _div(m, a, sparam(m, "TrackLane", 375.0)))
        q = _abs(m, _subt(m, _abs(m, _subt(m, p, 0.5)), sparam(m, "TrackGauge", 0.227)))
        band = _sat(m, _subt(m, 1.0, _div(m, q, sparam(m, "TrackWidth", 0.09))))
        band = _mul(m, band, band)
        inside = _mul(m, _sat(m, _div(m, _subt(m, sparam(m, "TrackOuter", 750.0), a), 25.0)), _sat(m, _div(m, a, 25.0)))
        f2 = _frac(m, _add(m, _div(m, _subt(m, s2, sparam(m, "FadeCentre", 0.0)), 12000.0), 0.5))
        d2 = _abs(m, _mul(m, _subt(m, f2, 0.5), 12000.0))   # cm from the nearest junction centre along the street
        fade = _sat(m, _div(m, _subt(m, d2, sparam(m, "FadeStart", 1500.0)), 600.0))
        var = _lerp(m, 0.45, 1.0, (macro, "B"))
        t = _mul(m, _mul(m, _mul(m, band, inside), _mul(m, fade, var)), sparam(m, "TrackDark", 0.0))
        base = _mul(m, base, _one_minus(m, t))
        rough = _mul(m, rough, _one_minus(m, _mul(m, t, 0.8)))
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_sat(m, rough), "", MP.MP_ROUGHNESS)
    flat = const3(m, 0.0, 0.0, 1.0)
    mel.connect_material_property(_lerp(m, flat, (nrm_t, "RGB"), sparam(m, "NormalStrength", 1.0)), "", MP.MP_NORMAL)
    mel.recompile_material(m)
    return m


def uv_master(name, tex, ntex):
    """Mesh-uv material (cast iron, tactile paving): colour + roughness in alpha + normal, metallic from a parameter."""
    m = new_material(name)
    uv = _mul(m, node(m, unreal.MaterialExpressionTextureCoordinate),
              node(m, unreal.MaterialExpressionAppendVector, A=sparam(m, "TileU", 1.0), B=sparam(m, "TileV", 1.0)))
    t = tparam(m, "Tex", uv, tex)
    n = tparam(m, "Normal", uv, ntex, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(_mul(m, (t, "RGB"), vparam(m, "Tint", 1, 1, 1)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_sat(m, _mul(m, (t, "A"), sparam(m, "RoughScale", 1.0))), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(sparam(m, "Metallic", 0.0), "", MP.MP_METALLIC)
    mel.connect_material_property(_lerp(m, const3(m, 0.0, 0.0, 1.0), (n, "RGB"), sparam(m, "NormalStrength", 1.0)),
                                  "", MP.MP_NORMAL)
    mel.recompile_material(m)
    return m


def build_materials(track_cfg):
    os.makedirs(SRC, exist_ok=True)
    gen_micro("asphalt", 101, 512)
    gen_micro("granite", 103, 256)
    gen_micro("soil", 104, 256)
    gen_micro("leaf", 105, 256)
    gen_concrete()
    gen_tactile()
    gen_iron()
    gen_grate()
    gen_macro(os.path.join(SRC, "macro_v2.png"))
    tex = {}
    for kind in ("asphalt", "granite", "soil", "leaf", "concrete", "tactile", "iron", "grate"):
        tex[kind] = import_tex(f"micro_{kind}.png", f"T_Grid_{kind.capitalize()}")
        tex[kind + "_n"] = import_tex(f"micro_{kind}_n.png", f"T_Grid_{kind.capitalize()}_N", normal=True)
    tex["macro"] = import_tex("macro_v2.png", "T_Grid_Macro", srgb=False)

    surf = surface_master("M_Grid_Surface", tex)
    asph = surface_master("M_Grid_Asphalt", tex, tracks=True)

    def mi(name, parent, kind, tile, rough_lo, rough_hi, tint=(1, 1, 1), macro_s=0.3, nstr=1.0, **extra):
        tu, tv = tile if isinstance(tile, tuple) else (tile, tile)
        sc = {"TileU": tu, "TileV": tv, "RoughLo": rough_lo, "RoughHi": rough_hi, "MacroStrength": macro_s,
              "NormalStrength": nstr}
        sc.update(extra)
        return new_mic(name, parent, sc, {"Tint": tint}, {"Micro": tex[kind], "Normal": tex[kind + "_n"], "Macro": tex["macro"]})

    asph_common = dict(TrackGauge=0.227, TrackWidth=0.09)
    mats = {}
    for key, cfg in track_cfg.items():
        sc = dict(asph_common)
        sc.update(cfg)
        mats[key] = mi(f"MI_Grid_Asphalt_{key.split('_')[1].capitalize()}", asph, "asphalt", 120.0, 0.30, 0.66,
                       (1.0, 1.0, 1.0), 0.30, 1.0, **sc)
    col_a_x0 = CP.COLS["A"][0]
    row_y0 = min(r[0] for r in CP.ROWS.values())
    mats.update({
        # sidewalk concrete; u runs along the strip so the score lines cross it; joints line up with the block corners
        "walk_x": mi("MI_Grid_WalkX", surf, "concrete", (600.0, 150.0), 0.56, 0.80, (1.0, 1.0, 1.0), 0.12, 0.9,
                     OffsetU=col_a_x0 % 600.0, Swap=0.0),
        "walk_y": mi("MI_Grid_WalkY", surf, "concrete", (600.0, 150.0), 0.56, 0.80, (1.0, 1.0, 1.0), 0.12, 0.9,
                     OffsetU=row_y0 % 600.0, Swap=1.0),
        "granite": mi("MI_Grid_Granite", surf, "granite", 160.0, 0.30, 0.48, (1.1, 1.1, 1.12), 0.12, 0.5,
                      GrimeZ=ASPH_TOP + 5.0, GrimeH=6.0, GrimeAmt=0.38),
        "base": mi("MI_Grid_BaseCourse", surf, "granite", 160.0, 0.28, 0.42, (0.5, 0.5, 0.53), 0.1, 0.5,
                   GrimeZ=PAD_TOP + 6.0, GrimeH=6.0, GrimeAmt=0.3),
        "pad": mi("MI_Grid_LotPad", surf, "asphalt", 120.0, 0.55, 0.75, (3.0, 3.0, 2.9), 0.2, 0.6),
        "soil": mi("MI_Grid_Soil", surf, "soil", 100.0, 0.8, 0.95, (1, 1, 1), 0.25, 1.0),
        "leaf": mi("MI_Grid_Shrub", surf, "leaf", 60.0, 0.55, 0.75, (1, 1, 1), 0.35, 1.0),
    })

    # --- paint master: road paint over the asphalt texture: worn off the aggregate tops and in large patches
    m = new_material("M_Grid_Paint")
    W = world_coords(m)
    uv = node(m, unreal.MaterialExpressionAppendVector, A=W["u"], B=W["v"])
    mac = tparam(m, "Macro", _div(m, uv, 1800.0), tex["macro"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    mic = tparam(m, "Micro", _div(m, uv, 120.0), tex["asphalt"])
    mn = tparam(m, "Normal", _div(m, uv, 120.0), tex["asphalt_n"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    chips = _sat(m, _mul(m, _subt(m, (mic, "R"), 0.075), 9.0))
    patch = _sat(m, _mul(m, _subt(m, (mac, "B"), _subt(m, 1.0, sparam(m, "Wear", 0.35))), 3.0))
    wear = _sat(m, _add(m, _mul(m, chips, 0.55), patch))
    paint = _mul(m, vparam(m, "Tint", 0.95, 0.95, 0.92), _lerp(m, 0.82, 1.0, (mac, "R")))
    mel.connect_material_property(_lerp(m, paint, (mic, "RGB"), wear), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_lerp(m, _lerp(m, 0.38, 0.55, (mac, "G")), 0.65, wear), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_lerp(m, const3(m, 0.0, 0.0, 1.0), (mn, "RGB"), _add(m, 0.3, _mul(m, wear, 0.5))),
                                  "", MP.MP_NORMAL)
    mel.recompile_material(m)
    paint_tex = {"Macro": tex["macro"], "Micro": tex["asphalt"], "Normal": tex["asphalt_n"]}
    mats["white"] = new_mic("MI_Grid_PaintWhite", m, {"Wear": 0.35}, {"Tint": (0.95, 0.95, 0.92)}, paint_tex)
    mats["yellow"] = new_mic("MI_Grid_PaintYellow", m, {"Wear": 0.30}, {"Tint": (0.9, 0.62, 0.06)}, paint_tex)

    # --- mesh-uv master: cast iron (manholes, grates) and tactile paving
    m = uv_master("M_Grid_UV", tex["iron"], tex["iron_n"])
    mats["iron"] = new_mic("MI_Grid_Manhole", m, {"Metallic": 0.75}, {"Tint": (1, 1, 1)},
                           {"Tex": tex["iron"], "Normal": tex["iron_n"]})
    mats["grate"] = new_mic("MI_Grid_Grate", m, {"Metallic": 0.75}, {"Tint": (1, 1, 1)},
                            {"Tex": tex["grate"], "Normal": tex["grate_n"]})
    mats["tactile"] = new_mic("MI_Grid_Tactile", m, {"Metallic": 0.0, "NormalStrength": 1.0}, {"Tint": (1, 1, 1)},
                              {"Tex": tex["tactile"], "Normal": tex["tactile_n"]})
    return mats


# ------------------------------------------------------------------ removals
def _instances_in_rects(a, rects):
    """(total instances, instances inside any of the rects) of an actor."""
    try:
        comp = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:  # noqa: BLE001
        comp = None
    pts = []
    if comp is not None:
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            pts.append((t.translation.x, t.translation.y))
    else:
        loc = a.get_actor_location()
        pts.append((loc.x, loc.y))
    on = sum(1 for (x, y) in pts if any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in rects))
    return len(pts), on


def removals():
    acts = list(ea.get_all_level_actors())
    labels = {a.get_actor_label(): a for a in acts}
    first_run = not any(lb.startswith(P) for lb in labels)
    missing = [lb for lb in EXT_REQUIRED if lb not in labels]
    if first_run and missing:
        raise RuntimeError(f"first run, but these old street pieces from tower_exterior.py are missing "
                           f"({len(missing)}): {', '.join(missing)}. Nothing was changed.")
    log(f"first run: {first_run}; old front street pieces missing: {missing if missing else 'none'}")

    old_roads = [a for lb, a in labels.items() if lb.startswith("bay_road_")]
    rects = []
    for a in old_roads:
        o, e = a.get_actor_bounds(False)
        rects.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
    for pre in ("carx_", "lampx_", "treex_"):
        mine = [a for lb, a in labels.items() if lb.startswith(pre)]
        if not rects:
            log(f"{pre}: {len(mine)} actors; old roads already removed on an earlier run, on-road count not available")
            continue
        tot = on = 0
        for a in mine:
            t, o_ = _instances_in_rects(a, rects)
            tot += t
            on += o_
        log(f"{pre}: {len(mine)} actors, {tot} instances, {on} stand on the old road grid ({len(rects)} road pieces)")

    doomed = []
    for a in acts:
        lb = a.get_actor_label()
        f = folder_of(a)
        if lb.startswith(P):
            doomed.append((lb, a, "own"))
        elif f == "Bay/City" or f.startswith("Bay/City/"):
            doomed.append((lb, a, "Bay/City"))
        elif lb.startswith("bay_road_"):
            doomed.append((lb, a, "old road"))
        elif lb.startswith("bay_lot_plinth"):
            doomed.append((lb, a, "old lot plinth"))
        elif lb in EXT_EXACT or any(lb.startswith(p) for p in EXT_PREFIXES):
            doomed.append((lb, a, "old front street"))
    kinds = {}
    for lb, a, why in doomed:
        kinds[why] = kinds.get(why, 0) + 1
        if why != "own":
            log(f"removed [{why}] {lb}")
        ea.destroy_actor(a)
    log("removals: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + f" (total {len(doomed)})")
    # a marker so that a run that fails half way is still a "re-run" afterwards
    mk = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    mk.set_actor_label(P + "marker")
    mk.set_folder_path(FOLDER)


# ------------------------------------------------------------------ terrain
def _hit_of(r):
    """The HitResult inside a trace result (a HitResult, or a tuple holding one)."""
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = _hit_of(x)
            if h is not None:
                return h
    return None


_shape_logged = [False]


def terrain():
    """Max landscape z at the corners, edge middles and centre of every block, from line traces. Returns a dict.
    Trace: line_trace_single, trace_complex True, from z 60000 down to -20000. A hit counts when its actor is a
    LandscapeProxy; if something else is hit first (an old building), the trace restarts just below that hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cache = {}

    def ground_z(x, y):
        key = (round(x), round(y))
        if key in cache:
            return cache[key]
        z0, res = 60000.0, None
        for _ in range(16):
            r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z0), unreal.Vector(x, y, -20000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                       unreal.DrawDebugTrace.NONE, True)
            if not _shape_logged[0]:
                _shape_logged[0] = True
                log(f"first trace raw result: type {type(r).__name__}; {str(r)[:300]}")
            h = _hit_of(r)
            if h is None:
                break
            t = h.to_tuple()
            if not t[0]:
                break
            act, pt = t[9], t[5]
            if isinstance(act, unreal.LandscapeProxy):
                res = pt.z
                break
            z0 = pt.z - 1.0
        cache[key] = res
        return res

    out = {}
    unmeasured = 0
    for name in CP.blocks():
        x0, x1, y0, y1 = CP.block(name)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (xm, ym), (xm, y0), (xm, y1), (x0, ym), (x1, ym)]
        zs = [ground_z(x, y) for x, y in pts]
        got = [z for z in zs if z is not None]
        mx = max(got) if got else None
        if mx is None:
            unmeasured += 1
        out[name] = {"zone": CP.ZONE.get(name), "hits": len(got), "samples": [None if z is None else round(z, 1) for z in zs],
                     "max_z": None if mx is None else round(mx, 1),
                     "needs_grading": False if mx is None else mx > GRADING_Z,
                     "measured": mx is not None}
    log(f"terrain: {len(out)} blocks, {len(cache)} traces, {unmeasured} blocks with no landscape hit "
        f"(needs_grading false, measured false); hits per block: " + ", ".join(f"{k}={v['hits']}/9" for k, v in out.items()))
    return out


# ------------------------------------------------------------------ the build: markings
def lines_along(b, key, mat, axis, c, a0, a1, w, dashed=False, dash=300.0, gap=600.0):
    """A line (solid or dashed) of width w centred at c across, from a0 to a1 along `axis` ('y' = running along y)."""
    segs = []
    if dashed:
        s = a0
        while s + dash <= a1:
            segs.append((s, s + dash))
            s += dash + gap
    else:
        segs.append((a0, a1))
    for s0, s1 in segs:
        if axis == "y":
            b.box(key, c - w / 2, c + w / 2, s0, s1, PAINT_BOT, PAINT_TOP, mat)
        else:
            b.box(key, s0, s1, c - w / 2, c + w / 2, PAINT_BOT, PAINT_TOP, mat)
    return len(segs)


def street_marks(b, mats, axis, c, a0, a1, tick_ends=1500.0):
    """Markings of one grid street segment: centre = c (the street's centre line across), usable length a0..a1."""
    W, Y = mats["white"], mats["yellow"]
    lines_along(b, "paint_yellow", Y, axis, c - 20, a0, a1, 12.0)
    lines_along(b, "paint_yellow", Y, axis, c + 20, a0, a1, 12.0)
    for s in (-1, 1):
        lines_along(b, "paint_white", W, axis, c + s * LANE, a0, a1, 12.0, dashed=True)
        lines_along(b, "paint_white", W, axis, c + s * 2 * LANE, a0, a1, 15.0)
        t = a0 + tick_ends - 300.0
        while t + 12 <= a1 - tick_ends + 300.0:           # parking bay ticks across the parking lane, up to the gutter
            lo, hi = sorted((c + s * (2 * LANE + 8.0), c + s * (ROAD_HALF - GUT_W)))
            if axis == "y":
                b.box("paint_white", lo, hi, t, t + 12.0, PAINT_BOT, PAINT_TOP, W)
            else:
                b.box("paint_white", t, t + 12.0, lo, hi, PAINT_BOT, PAINT_TOP, W)
            t += 600.0


# ------------------------------------------------------------------ the build: kerb lines and sidewalk strips
class Line:
    """A straight kerb line. orient 'h': the kerb runs along x, its face at y = F; 'v': along y, face at x = F.
    sgn: +1 when the kerb and sidewalk lie on the + side of F (toward larger y or x), -1 otherwise."""
    def __init__(self, orient, F, sgn):
        self.o, self.F, self.sgn = orient, F, sgn
        n = (0.0, float(sgn)) if orient == "h" else (float(sgn), 0.0)
        self.yaw = math.degrees(math.atan2(n[1], n[0]))
        ld = (-n[1], n[0])                                   # the mesh's local +y in plan
        self.fwd = (ld[0] if orient == "h" else ld[1]) > 0

    def at(self, along, inward):
        p = self.F + self.sgn * inward
        return (along, p) if self.o == "h" else (p, along)

    def run(self, B, key, mesh, mat, a, b, inward=0.0):
        """A straight mesh (built along local y 0..100) from a to b along the line, local x = inward."""
        if b - a < 0.5:
            return 0
        x, y = self.at(a if self.fwd else b, inward)
        B.add(key, mesh, mat, xform(x, y, SW_TOP, self.yaw, 1.0, (b - a) / 100.0, 1.0))
        return 1

    def put(self, B, key, mesh, mat, along, inward=0.0, z=SW_TOP, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.at(along, inward)
        B.add(key, mesh, mat, xform(x, y, z, self.yaw, sx, sy, sz))


def _split(r0, r1, cuts, half):
    """Pieces of r0..r1 outside every [c - half, c + half]."""
    out, s = [], r0
    for c in sorted(cuts):
        out.append((s, c - half))
        s = c + half
    out.append((s, r1))
    return [(a, b) for a, b in out if b - a > 0.5]


def sidewalk(B, mats, meshes, line, kerb_rng, walk_rng, drops, drains, st, base_rng=None):
    """Kerb (kerb_rng), concrete (walk_rng) and base course (base_rng, default walk_rng) of one straight sidewalk,
    dropped kerbs at the crossing centres in `drops`, drain grates at the along-positions in `drains`."""
    base_rng = base_rng or walk_rng
    ds = []
    for c in sorted(set(round(d, 1) for d in drops)):
        if kerb_rng[0] + DROP_SPAN <= c <= kerb_rng[1] - DROP_SPAN:
            ds.append(c)
            st["drops_used"].add((line.o, round(line.F, 1), c))
    walk = mats["walk_x"] if line.o == "h" else mats["walk_y"]
    for a, b in _split(kerb_rng[0], kerb_rng[1], ds, DROP_SPAN):
        st["kerb_runs"] += line.run(B, "kerb", meshes["kerb"], mats["granite"], a, b)
    for a, b in _split(walk_rng[0], walk_rng[1], ds, DROP_SPAN):
        p0, p1 = line.at(a, WALK0), line.at(b, WALK1)
        B.box("walk_" + line.o, p0[0], p1[0], p0[1], p1[1], DEEP, SW_TOP, walk)
        st["walk_boxes"] += 1
    st["base_runs"] += line.run(B, "base_course", meshes["base_course"], mats["base"], base_rng[0], base_rng[1], WALK1)
    for c in ds:
        line.put(B, "drop_kerb", meshes["drop_kerb"], mats["granite"], c)
        line.put(B, "drop_ramp", meshes["drop_ramp"], walk, c)
        line.put(B, "drop_tactile", meshes["drop_tactile"], mats["tactile"], c)
        st["drops"] += 1
    for p in drains:
        if any(abs(p - c) < DROP_SPAN + 60.0 for c in ds) or not (kerb_rng[0] + 60 <= p <= kerb_rng[1] - 60):
            continue
        line.put(B, "drain", meshes["plate"], mats["grate"], p, -GUT_W / 2, GRATE_TOP, 0.36, 0.70, 3.0)
        st["drains"] += 1


# ------------------------------------------------------------------ the build: lots
def _cells(xs, ys):
    xs, ys = sorted(set(xs)), sorted(set(ys))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            yield xs[i], xs[i + 1], ys[j], ys[j + 1]


def lot(B, mats, name, x0, x1, y0, y1, z, sides):
    """The lot surface of one block, from its terrain samples. Returns a one-line description."""
    mz = z["max_z"]
    if mz is None or mz <= PAD_TOP - 0.3:
        B.box("lot_pad", x0, x1, y0, y1, PAD_BOT, PAD_TOP, mats["pad"])
        return "pad"
    want = mz + 4.0
    if want <= SW_TOP - 4.0:                             # terrain pokes through the pad: lift the pad over it
        B.box("lot_pad", x0, x1, y0, y1, DEEP, want, mats["pad"])
        return f"pad raised to {want:.1f} (terrain {mz})"
    if want <= SW_TOP + 4.0:                             # flush with the sidewalk
        B.box("lot_pad", x0, x1, y0, y1, DEEP, SW_TOP, mats["pad"])
        return f"flush with the sidewalk (terrain {mz})"
    top = max(want, SW_TOP + 15.0)
    h = top - SW_TOP
    n = max(1, int(math.ceil(h / 17.0)))
    hr, tread, ring, half = h / n, 35.0, 40.0, 300.0
    depth = (n - 1) * tread
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    notches = []                                         # (x0, x1, y0, y1, side)
    if n > 1:
        for s in sides:
            if s == "N":
                notches.append((xm - half, xm + half, y1 - depth, y1, s))
            elif s == "S":
                notches.append((xm - half, xm + half, y0, y0 + depth, s))
            elif s == "E":
                notches.append((x1 - depth, x1, ym - half, ym + half, s))
            else:
                notches.append((x0, x0 + depth, ym - half, ym + half, s))
    xs, ys = [x0, x1, x0 + ring, x1 - ring], [y0, y1, y0 + ring, y1 - ring]
    for (a0, a1, b0, b1, _) in notches:
        xs += [a0, a1, a0 - ring, a1 + ring]
        ys += [b0, b1, b0 - ring, b1 + ring]
    xs = [x for x in xs if x0 <= x <= x1]
    ys = [y for y in ys if y0 <= y <= y1]
    for (a0, a1, b0, b1) in _cells(xs, ys):
        cx, cy = (a0 + a1) / 2, (b0 + b1) / 2
        if any(n0 < cx < n1 and m0 < cy < m1 for (n0, n1, m0, m1, _) in notches):
            continue
        stone = (cx < x0 + ring or cx > x1 - ring or cy < y0 + ring or cy > y1 - ring
                 or any(n0 - ring < cx < n1 + ring and m0 - ring < cy < m1 + ring for (n0, n1, m0, m1, _) in notches))
        B.box("plinth_stone" if stone else "lot_pad", a0, a1, b0, b1, DEEP, top, mats["base"] if stone else mats["pad"])
    for (a0, a1, b0, b1, s) in notches:                  # granite steps, one slice per tread, rising into the block
        for k in range(1, n):
            zt = SW_TOP + k * hr
            if s == "N":
                B.box("plinth_step", a0, a1, y1 - k * tread, y1 - (k - 1) * tread, DEEP, zt, mats["base"])
            elif s == "S":
                B.box("plinth_step", a0, a1, y0 + (k - 1) * tread, y0 + k * tread, DEEP, zt, mats["base"])
            elif s == "E":
                B.box("plinth_step", x1 - k * tread, x1 - (k - 1) * tread, b0, b1, DEEP, zt, mats["base"])
            else:
                B.box("plinth_step", x0 + (k - 1) * tread, x0 + k * tread, b0, b1, DEEP, zt, mats["base"])
    return f"raised plinth top {top:.1f} ({h:.0f} cm over the sidewalk, {n} risers, steps on {''.join(sides) if n > 1 else '-'})" \
           f" (terrain {mz})"


# ------------------------------------------------------------------ the build
def _periodic(centres):
    """(first centre, pitch) when the centres are evenly spaced, else None."""
    cs = sorted(centres)
    if len(cs) < 2:
        return None
    p = cs[1] - cs[0]
    if all(abs((cs[i + 1] - cs[i]) - p) < 0.5 for i in range(len(cs) - 1)):
        return cs[0], p
    return None


def track_config():
    """Material parameters of the four asphalt instances (tyre tracks along each kind of street)."""
    avs = sorted(CP.AVENUES, key=lambda r: r[0])
    crs = sorted(CP.CROSS_STREETS, key=lambda r: r[2])
    ac = _periodic([(a[0] + a[1]) / 2 for a in avs])
    cc = _periodic([(c[2] + c[3]) / 2 for c in crs])
    grid = dict(TrackInner=0.0, TrackLane=LANE, TrackOuter=2 * LANE, FadeStart=ROAD_HALF + SIDEWALK_W)
    on = ac is not None and cc is not None and abs(ac[1] - 12000.0) < 0.5 and abs(cc[1] - 12000.0) < 0.5
    if not on:
        log("tyre tracks off on the grid streets: the street centres are not on a 12 m-periodic grid")
    m0, m1 = CP.PASEO_MEDIAN
    px0, px1 = CP.PASEO_ROAD[:2]
    cfg = {
        "asph_avenue": dict(grid, TrackAxis=0.0, TrackCentre=ac[0] if on else 0.0, TrackPitch=12000.0,
                            FadeCentre=cc[0] if on else 0.0, TrackDark=0.26 if on else 0.0),
        "asph_cross": dict(grid, TrackAxis=1.0, TrackCentre=cc[0] if on else 0.0, TrackPitch=12000.0,
                           FadeCentre=ac[0] if on else 0.0, TrackDark=0.26 if on else 0.0),
        "asph_junction": dict(grid, TrackDark=0.0),
        "asph_paseo": dict(TrackAxis=0.0, TrackCentre=(m0 + m1) / 2, TrackPitch=100000.0, TrackInner=(m1 - m0) / 2,
                           TrackLane=((px1 - KERB_W) - m1 - 250.0) / 2, TrackOuter=(px1 - KERB_W) - m1 - 250.0,
                           FadeCentre=0.0, FadeStart=-1.0e5, TrackDark=0.26),
    }
    return cfg


def build(mats, meshes, terr):
    avs = sorted(CP.AVENUES, key=lambda r: r[0])
    crs = sorted(CP.CROSS_STREETS, key=lambda r: r[2])
    B = Batch()
    W_, Y_, GR = mats["white"], mats["yellow"], mats["granite"]
    st = {"kerb_runs": 0, "walk_boxes": 0, "base_runs": 0, "drops": 0, "drains": 0, "drops_used": set()}
    nxing = nman = 0

    # ---------- asphalt: junction boxes, avenue segments between them, cross street segments between avenues
    n_asph = 0
    for (ax0, ax1, _, _) in avs:
        for (cx0, cx1, cy0, cy1) in crs:
            B.box("asph_junction", ax0, ax1, cy0, cy1, ASPH_BOT, ASPH_TOP, mats["asph_junction"])
            n_asph += 1
    gaps = [(crs[j][3], crs[j + 1][2]) for j in range(len(crs) - 1)]
    for (ax0, ax1, ay0, ay1) in avs:
        for g0, g1 in gaps:
            B.box("asph_avenue", ax0, ax1, g0, g1, ASPH_BOT, ASPH_TOP, mats["asph_avenue"])
            n_asph += 1
    for (x0, x1, cy0, cy1) in crs:
        xs = [(avs[i][1], avs[i + 1][0]) for i in range(len(avs) - 1)] + [(avs[-1][1], x1)]
        if x0 < avs[0][0]:
            xs.insert(0, (x0, avs[0][0]))
        for s0, s1 in xs:
            B.box("asph_cross", s0, s1, cy0, cy1, ASPH_BOT, ASPH_TOP, mats["asph_cross"])
            n_asph += 1

    # ---------- Paseo carriageway: two halves around a planted median, kerbs finished on both faces
    px0, px1, py0, py1 = CP.PASEO_ROAD
    m0, m1 = CP.PASEO_MEDIAN
    B.box("asph_paseo", px0 + KERB_W, m0, py0, py1, ASPH_BOT, ASPH_TOP, mats["asph_paseo"])
    B.box("asph_paseo", m1, px1 - KERB_W, py0, py1, ASPH_BOT, ASPH_TOP, mats["asph_paseo"])
    n_asph += 2
    paseo_lines = [Line("v", px0 + KERB_W, -1), Line("v", px1 - KERB_W, 1), Line("v", m0, 1), Line("v", m1, -1)]
    for ln in paseo_lines:
        ln.run(B, "kerb_free", meshes["kerb_free"], GR, py0, py1)
    B.box("soil", m0 + KERB_W, m1 - KERB_W, py0, py1, DEEP, SOIL_TOP, mats["soil"])
    rng = random.Random(CP.seed("PASEO"))
    y = py0 + 60.0
    nshrub = 0
    mc = (m0 + m1) / 2
    while y < py1 - 60.0:                                   # low clipped shrubs along the median
        r = rng.uniform(48.0, 62.0)
        B.ell("shrub", mc + rng.uniform(-14, 14), y, SOIL_TOP + 8.0, r, r * rng.uniform(0.9, 1.1), rng.uniform(34.0, 46.0),
              mats["leaf"], rng.uniform(0, 360))
        nshrub += 1
        y += rng.uniform(120.0, 150.0)
    # Paseo markings: parking edge lines (solid), lane lines (dashed), parking ticks; drains; manholes
    lane_lo, lane_hi = py0 + 600.0, py1 - 600.0
    for (kx, s, ln) in ((px0 + KERB_W, 1, paseo_lines[0]), (px1 - KERB_W, -1, paseo_lines[1])):
        edge = kx + s * 250.0
        lines_along(B, "paint_white", W_, "y", edge, lane_lo, lane_hi, 15.0)
        lines_along(B, "paint_white", W_, "y", edge + s * 325.0, lane_lo, lane_hi, 12.0, dashed=True)
        t = lane_lo
        while t + 12 <= lane_hi:
            lo, hi = sorted((kx + s * GUT_W, edge - s * 8.0))
            B.box("paint_white", lo, hi, t, t + 12.0, PAINT_BOT, PAINT_TOP, W_)
            t += 600.0
        t = py0 + 2000.0
        while t < py1 - 1000.0:
            ln.put(B, "drain", meshes["plate"], mats["grate"], t, -GUT_W / 2, GRATE_TOP, 0.36, 0.70, 3.0)
            st["drains"] += 1
            t += 3000.0
    inner = ((m0 + (px0 + KERB_W + 250.0 + 325.0)) / 2, (m1 + (px1 - KERB_W - 250.0 - 325.0)) / 2)   # inner lane centres
    k, t = 0, py0 + 1500.0
    while t < py1 - 1500.0:
        B.add("manhole", meshes["disc"], mats["iron"], xform(inner[k % 2], t, MANHOLE_TOP, (k * 37) % 360, 0.7, 0.7, 3.0))
        nman += 1
        k += 1
        t += 4500.0

    # ---------- junctions: stop bars and zebra crossings; the crossing ends are recorded for the dropped kerbs
    drops = {}

    def drop_at(orient, F, along):
        drops.setdefault((orient, round(F, 1)), []).append(along)

    mid_x = (XW0 + XW1) / 2
    for i, (ax0, ax1, ay0, ay1) in enumerate(avs):
        for j, (cx0, cx1, cy0, cy1) in enumerate(crs):
            cx, cy = (ax0 + ax1) / 2, (cy0 + cy1) / 2
            legs = []
            if ax0 > cx0 + 1:
                legs.append("W")
            if ax1 < cx1 - 1:
                legs.append("E")
            if cy0 > ay0 + 1:
                legs.append("S")
            if cy1 < ay1 - 1:
                legs.append("N")
            for side in legs:
                def R(a0, a1, l0, l1, side=side):
                    if side == "W":
                        return (ax0 - a1, ax0 - a0, cy + l0, cy + l1)
                    if side == "E":
                        return (ax1 + a0, ax1 + a1, cy + l0, cy + l1)
                    if side == "S":
                        return (cx + l0, cx + l1, cy0 - a1, cy0 - a0)
                    return (cx + l0, cx + l1, cy1 + a0, cy1 + a1)
                # approaching lanes when driving on the right (street_traffic: +y is the car's right), e.g. the
                # E leg's westbound cars drive at -y; the old signs put the bar over the departing lanes
                sgn = {"W": 1, "E": -1, "S": -1, "N": 1}[side]
                for k in range(17):                         # zebra: 17 bars 50 wide, 100 pitch, 400 long
                    l0 = -825.0 + 100.0 * k
                    r = R(XW0, XW1, l0, l0 + 50.0)
                    B.box("paint_white", r[0], r[1], r[2], r[3], PAINT_BOT, PAINT_TOP, W_)
                lo, hi = (30.0, 735.0) if sgn > 0 else (-735.0, -30.0)
                r = R(STOP0, STOP1, lo, hi)                 # stop bar across the approaching lanes
                B.box("paint_white", r[0], r[1], r[2], r[3], PAINT_BOT, PAINT_TOP, W_)
                nxing += 1
                if side == "W":
                    for F in (cy - ROAD_HALF, cy + ROAD_HALF):
                        drop_at("h", F, ax0 - mid_x)
                elif side == "E":
                    for F in (cy - ROAD_HALF, cy + ROAD_HALF):
                        drop_at("h", F, ax1 + mid_x)
                elif side == "S":
                    for F in (cx - ROAD_HALF, cx + ROAD_HALF):
                        drop_at("v", F, cy0 - mid_x)
                else:
                    for F in (cx - ROAD_HALF, cx + ROAD_HALF):
                        drop_at("v", F, cy1 + mid_x)
            # manhole in the junction box, in a lane between the wheel paths
            B.add("manhole", meshes["disc"], mats["iron"],
                  xform(cx + LANE / 2, cy - 1.5 * LANE, MANHOLE_TOP, (i * 53 + j * 29) % 360, 0.7, 0.7, 3.0))
            nman += 1

    # ---------- markings and manholes along the street segments
    for i, (ax0, ax1, ay0, ay1) in enumerate(avs):
        cx = (ax0 + ax1) / 2
        for j, (g0, g1) in enumerate(gaps):
            street_marks(B, mats, "y", cx, g0 + LINE_GAP, g1 - LINE_GAP)
            sd = 1 if (i + j) % 2 else -1
            B.add("manhole", meshes["disc"], mats["iron"],
                  xform(cx + sd * LANE / 2, (g0 + g1) / 2, MANHOLE_TOP, (i * 41 + j * 67) % 360, 0.7, 0.7, 3.0))
            nman += 1
    for j, (x0, x1, cy0, cy1) in enumerate(crs):
        cy = (cy0 + cy1) / 2
        xs = [(avs[i][1], avs[i + 1][0]) for i in range(len(avs) - 1)] + [(avs[-1][1], x1)]
        for k, (s0, s1) in enumerate(xs):
            end = 300.0 if k == len(xs) - 1 else LINE_GAP
            street_marks(B, mats, "x", cy, s0 + LINE_GAP, s1 - end)
            sd = 1 if (j + k) % 2 else -1
            B.add("manhole", meshes["disc"], mats["iron"],
                  xform((s0 + s1) / 2, cy + sd * LANE / 2, MANHOLE_TOP, (j * 61 + k * 23) % 360, 0.7, 0.7, 3.0))
            nman += 1

    # ---------- sidewalks of the blocks, kerb returns at their corners, lots
    lot_log = []
    ncorner = 0
    for name in CP.blocks():
        x0, x1, y0, y1 = CP.block(name)
        col = name.split("-")[0]
        lines = {"N": (Line("h", y1 + SIDEWALK_W, -1), (x0, x1)), "S": (Line("h", y0 - SIDEWALK_W, 1), (x0, x1)),
                 "E": (Line("v", x1 + SIDEWALK_W, -1), (y0, y1)), "W": (Line("v", x0 - SIDEWALK_W, 1), (y0, y1))}
        sides = []
        for side, (ln, rng_) in lines.items():
            if side == "E" and col == "A":
                continue                                    # faces the Paseo promenade (job 19)
            sides.append(side)
            a, b = rng_
            sidewalk(B, mats, meshes, ln, rng_, rng_, drops.get((ln.o, round(ln.F, 1)), []),
                     (a + 1000.0, (a + b) / 2, b - 1000.0), st)
        # kerb returns at the four block corners: quadrant (+x,+y) is yaw 0, (-x,+y) 90, (-x,-y) 180, (+x,-y) 270
        for (cx, cy, yaw, is_east) in ((x1, y1, 0.0, True), (x0, y1, 90.0, False), (x0, y0, 180.0, False), (x1, y0, 270.0, True)):
            if is_east and col == "A":
                continue
            B.add("corner_pad", meshes["corner_pad"], mats["walk_x"], xform(cx, cy, SW_TOP, yaw))
            B.add("kerb_arc", meshes["kerb_arc"], GR, xform(cx, cy, SW_TOP, yaw))
            ncorner += 1
        z = terr[name]
        if z["needs_grading"]:
            lot_log.append(f"{name}: needs grading, no lot")
        else:
            lot_log.append(f"{name}: " + lot(B, mats, name, x0, x1, y0, y1, z, sides))

    # ---------- the outer side of the edge roads (north, south, west): sidewalks onto the open land, concave fillets
    north, south, west = crs[-1], crs[0], avs[0]
    xE = north[1]
    FN = (north[2] + north[3]) / 2 + ROAD_HALF
    FS = (south[2] + south[3]) / 2 - ROAD_HALF
    FW = (west[0] + west[1]) / 2 - ROAD_HALF

    def every(a, b, step=3000.0, start=1500.0):
        out, p = [], a + start
        while p < b - 500.0:
            out.append(p)
            p += step
        return out
    # the west sidewalk's concrete stops at the north and south base courses, which run on to its own base course
    for ln, kr, wr, br in ((Line("h", FN, 1), (FW + RF, xE), (FW - KERB_W, xE), (FW - WALK1, xE)),
                           (Line("h", FS, -1), (FW + RF, xE), (FW - KERB_W, xE), (FW - WALK1, xE)),
                           (Line("v", FW, -1), (FS + RF, FN - RF), (FS - WALK1, FN + WALK1), (west[2], west[3]))):
        sidewalk(B, mats, meshes, ln, kr, wr, drops.get((ln.o, round(ln.F, 1)), []), every(kr[0], kr[1]), st, br)
    for (cx, cy, yaw) in ((FW + RF, FN - RF, 0.0), (FW + RF, FS + RF, 90.0)):
        B.add("kerb_fillet", meshes["kerb_fillet"], GR, xform(cx, cy, SW_TOP, yaw))
        B.add("fillet_pad", meshes["fillet_pad"], mats["walk_x"], xform(cx, cy, SW_TOP, yaw))

    wanted = {(o, F, round(c, 1)) for (o, F), cs in drops.items() for c in cs}
    used = len(wanted)
    skipped = sorted(wanted - st["drops_used"])
    k, n = B.flush()
    log(f"built: {k} instanced actors, {n} instances: " + ", ".join(f"{a}={c}" for a, c in sorted(B.counts.items())))
    log(f"asphalt slabs {n_asph}, shrubs {nshrub}, kerb runs {st['kerb_runs']}, sidewalk boxes {st['walk_boxes']}, "
        f"base course runs {st['base_runs']}, kerb returns {ncorner}, zebra legs {nxing}, crossing ends {used}, "
        f"dropped kerbs {st['drops']}, drains {st['drains']}, manholes {nman}")
    if skipped:
        log("crossing ends with no straight kerb long enough for a dropped kerb (left full height): "
            + "; ".join(f"{o} {F} @ {c}" for o, F, c in skipped))
    log("lots: " + " | ".join(lot_log))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    removals()
    terr = terrain()
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({"threshold_z": GRADING_Z, "ground_z": CP.G, "method": "line_trace_single (complex), landscape actors "
                   "only, 9 points per block (corners, edge middles, centre)",
                   "needs_grading": [k for k, v in terr.items() if v["needs_grading"]], "blocks": terr}, f, indent=1)
    log("terrain json: " + JSON_PATH + "; needs_grading: " + ", ".join(k for k, v in terr.items() if v["needs_grading"]))
    mats = build_materials(track_config())
    meshes = make_meshes()
    build(mats, meshes, terr)
    log(f"made {len(made)} actors")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
unreal.log("MCPGRID " + " | ".join(L))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
