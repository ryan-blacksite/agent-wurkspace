"""out_west: the Arts District, the West district past the west edge road (job 37).

Themes from SWARM.md ("Themes for 35, 37, 38 and 39"): galleries with big white rooms behind tall glass, furniture and
design showrooms (ground floor one big lit showroom with sofas, tables and lamps set out), a market hall with rows of
small stalls, classrooms, two small theatres and coffee shops. Mostly 3-8 storeys, with trees and public art.

Blocks and uses come from district_plan.theme_blocks("arts") and district_plan.THEMES["arts"]. Sizes and gaps come from
outskirts_plan.py (EDGE_KEEP, SLOPE_BUILD, seed) and city_plan.py (G). Every spot is checked with city_clear.Clearance.

What it does (prefix owesx_, folder City/Outskirts/West):
- Additions only. At the start it destroys only its own owesx_ actors. It never moves, replaces, hides or deletes
  anything else. Removes: nothing. No terrain changes.
- Materials: existing /Game materials only (MAT_PATHS). It creates no material assets, and it stops before destroying
  anything if one of them is missing.
- Each lot's ground is sampled on a 5 x 5 grid. A lot whose ground varies by more than SLOPE_BUILD, or has no ground,
  is moved within its block or skipped and logged. A kept lot sits on a stone plinth from the lowest ground under it.
- Each lot is checked with city_clear.Clearance and claimed once placed. Park features are checked and claimed first.
- Repeated parts (windows, mullions, stalls, trees, cars, chairs) are instanced: one actor per part and material.

Run with the office Unreal Python runner in the editor. It writes out_west.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
THEME = "arts"

P = "owesx_"
FOLDER = "City/Outskirts/West"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Existing materials only (each checked to exist under unreal/Content). Whites, greys, glass, metal, dark greys, black.
MAT_PATHS = {
    "stone": "/Game/Bay/MI_Bay_Stone",                       # plinths
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",            # slabs, decks, floors
    "white": "/Game/Bay/MI_Bay_StoneWhite",                  # white facades, counters
    "grey": "/Game/Bay/MI_Bay_GridGray",                     # grey bands, awnings, planters, sofas
    "panel": "/Game/Bay/ReskinDetail/MI_Reskx_PanelWhite",   # upper-floor panel facades
    "glass": "/Game/Bay/MI_Bay_GlassGray",                   # shopfronts, ribbon glass
    "dark": "/Game/City/Furniture/M_Furn_DarkMetal",         # dark trims, canopies, fly towers
    "black": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",      # trunks, lamp stands, bench legs
    "metal": "/Game/Bay/M_Bay_Steel",                        # columns, rails, the steel art
    "green": "/Game/Bay/TreesDetail/M_TreeX_LeafMid",        # tree crowns
    "lawn": "/Game/Bay/MI_Bay_Lawn",                         # lawns
    "water": "/Game/Bay/MI_Bay_GlassBlue",                   # fountain pool
    "lit": "/Game/Bay/LampsDetail/M_LampX_Lens",             # lit panels and lamp shades
    "pave": "/Game/Bay/MI_Bay_PaveLight",                    # park paths
}

LOT = 4200.0              # the usual lot, 42 m square (its plinth adds 1.5 m a side)
LOT_BIG = 4500.0          # market hall and garage, 45 m square
Z_STEP = 20.0             # the plinth top sits this far above the highest ground under it
PLINTH_RIM = 150.0        # the plinth runs this far past the footprint on every side
TOP = 6500.0              # height claimed above the plinth top
SINK = 5.0                # every solid starts this far below the surface it stands on, inside it
GROUND_TOP = CP.G + 8000.0  # ground traces start 80 m above the street plan, not from the sky
LAWN_FLAT = 100.0         # a park lawn only where its ground varies by no more than this (cm)
PARK_SPOT = 260.0         # half width of the park path (cm)
TREE_GAP = 700.0          # least distance between two park trees (cm)
MARGIN_TREE = 750.0       # street trees this far inside the block line (cm), clear of the plinths

L = []
placed = {}
MATS = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms):
    """One actor carrying every instance of one mesh with one material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor. Coordinates are absolute."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        k = (key, mesh, mat.get_name())
        if k not in self.q:
            self.q[k] = (mat, [])
        self.q[k][1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def span(self, key, mat, x, y, z0, z1, sx, sy):
        """A box from z0 up to z1 (absolute), centred on x, y."""
        self.box(key, mat, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0)

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = z1 - z0
        if h < 1.0:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz):
        self._add(key, SPHERE, mat, xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        items = sorted(self.q.items(), key=lambda kv: kv[0])
        for i, ((key, mesh, _mat), (mat, ts)) in enumerate(items):
            ism_actor(f"{key}_{i:03d}", mesh, mat, ts)
            n += len(ts)
        self.q = {}
        log(f"instanced {n} pieces in {len(items)} actors")
        return n


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame on a lot: +x east, +y north, z up from the plinth top (0). Its yaw turns every part in it."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def _at(self, lx, ly, lz):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        return x, y, self.oz + lz

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        x, y, z = self._at(lx, ly, lz)
        self.b.box(key, mat, x, y, z, sx, sy, sz, self.yaw)

    def span(self, key, mat, lx, ly, z0, z1, sx, sy):
        self.box(key, mat, lx, ly, (z0 + z1) / 2.0, sx, sy, z1 - z0)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        x, y, z = self._at(lx, ly, lz)
        self.b.ell(key, mat, x, y, z, rx, ry, rz)


def sit(top, h, sink=SINK):
    """Centre and total height of a solid of height h standing on a surface at top (its base sinks by sink)."""
    return top - sink + (h + sink) / 2.0, h + sink


# ------------------------------------------------------------------ materials
def build_materials():
    """Load the existing materials. Raises (before anything is destroyed or built) if one is missing."""
    out = {}
    for key, path in MAT_PATHS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"existing material missing: {path}")
        out[key] = m
    return out


# ------------------------------------------------------------------ ground and lots
def ground_span(clear, cx, cy, sx, sy, n=5):
    """(lowest, highest) ground on an n x n grid over an sx x sy area centred at cx, cy.
    None if any point has no ground."""
    hs = []
    for i in range(n):
        for j in range(n):
            x = cx + (i / (n - 1.0) - 0.5) * sx
            y = cy + (j / (n - 1.0) - 0.5) * sy
            z = clear.ground(x, y, GROUND_TOP)
            if z is None:
                return None
            hs.append(z)
    return min(hs), max(hs)


def inset(block):
    x0, x1, y0, y1 = OP.block(block)
    return x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP


def candidates(cx, cy, sx, sy):
    """The nominal centre first, then the centre moved to each side and corner of the slack."""
    out = []
    for fx in (0.0, -1.0, 1.0):
        for fy in (0.0, -1.0, 1.0):
            out.append((cx + fx * sx, cy + fy * sy))
    return out


def slack(rect, w, d, multi=False):
    """How far a footprint may slide inside its block. Lots in a row may only slide along the row."""
    ix0, ix1, iy0, iy1 = rect
    sx = max(0.0, (ix1 - ix0 - w - 2 * PLINTH_RIM) / 2.0)
    sy = max(0.0, (iy1 - iy0 - d - 2 * PLINTH_RIM) / 2.0)
    return (0.0 if multi else sx), sy


def try_lot(clear, what, rect, cx, cy, w, d, rng_slack):
    """Find a spot for a w x d footprint with its plinth inside rect: flat enough, clear, and on ground.
    Returns (x, y, mn, mx, base) or None (the reasons are logged once)."""
    ix0, ix1, iy0, iy1 = rect
    hw, hd = w / 2.0 + PLINTH_RIM, d / 2.0 + PLINTH_RIM
    reasons = []
    for x, y in candidates(cx, cy, rng_slack[0], rng_slack[1]):
        if x - hw < ix0 or x + hw > ix1 or y - hd < iy0 or y + hd > iy1:
            continue
        gs = ground_span(clear, x, y, 2 * hw, 2 * hd)
        if gs is None:
            reasons.append("no ground")
            continue
        mn, mx = gs
        if mx - mn > OP.SLOPE_BUILD:
            reasons.append(f"ground varies {mx - mn:.0f} cm")
            continue
        base = mx + Z_STEP
        why = clear.blocked_by(x - hw, x + hw, y - hd, y + hd, mn - 100.0, base + TOP)
        if why is not None:
            reasons.append(f"blocked by {why}")
            continue
        return x, y, mn, mx, base
    why = list(dict.fromkeys(reasons))
    log(f"skip {what}: no clear, flat spot ({'; '.join(why) or 'no room in the block'})")
    return None


def plinth(batch, M, x, y, w, d, mn, base):
    """A stone plinth from 1 m under the lowest ground to the plinth top, past the footprint on every side."""
    hw, hd = w / 2.0 + PLINTH_RIM, d / 2.0 + PLINTH_RIM
    batch.span("plinth", M["stone"], x, y, mn - 100.0, base, 2 * hw, 2 * hd)


def claim_lot(clear, x, y, w, d, mn, base):
    m = 300.0
    clear.claim(x - w / 2.0 - m, x + w / 2.0 + m, y - d / 2.0 - m, y + d / 2.0 + m, mn - 100.0, base + TOP)


# ------------------------------------------------------------------ parts
def facade_ribbons(f, M, w, d, z0, z1, mull):
    """Glass ribbons from z0 to z1 on all four faces, with dark mullions every `mull` cm. The corners stay solid."""
    for side in (1.0, -1.0):
        span_x = w - 360.0
        f.span("fa_glass", M["glass"], 0.0, side * (d / 2.0 + 5.0), z0, z1, span_x, 10.0)
        n = int(span_x / mull) + 1
        for i in range(n):
            px = -span_x / 2.0 + span_x * i / max(1, n - 1)
            f.span("fa_mullion", M["dark"], px, side * (d / 2.0 + 5.0), z0, z1, 12.0, 12.0)
        span_y = d - 360.0
        f.span("fa_glass", M["glass"], side * (w / 2.0 + 5.0), 0.0, z0, z1, 10.0, span_y)
        n = int(span_y / mull) + 1
        for i in range(n):
            py = -span_y / 2.0 + span_y * i / max(1, n - 1)
            f.span("fa_mullion", M["dark"], side * (w / 2.0 + 5.0), py, z0, z1, 12.0, 12.0)


def car(f, M, lx, ly, lz, paint):
    """A saloon, long axis along x, standing on a surface whose top is lz (local)."""
    f.box("car_body", M[paint], lx, ly, lz + 40.0, 175.0, 78.0, 44.0)
    f.box("car_cabin", M["glass"], lx - 4.0, ly, lz + 76.0, 92.0, 68.0, 34.0)
    for dx, dy in ((-62.0, -36.0), (-62.0, 36.0), (62.0, -36.0), (62.0, 36.0)):
        f.box("car_wheel", M["black"], lx + dx, ly + dy, lz + 17.0, 28.0, 14.0, 34.0)


def tree(batch, M, rng, x, y, z, h=None):
    """A tree standing at absolute (x, y, z): one trunk, three crowns, a dark grate at the foot."""
    h = h or rng.uniform(700.0, 1150.0)
    batch.cyl("tree_trunk", M["black"], x, y, z - SINK, z + h * 0.62, rng.uniform(10.0, 16.0))
    for i in range(3):
        batch.ell("tree_crown", M["green"], x + rng.uniform(-70.0, 70.0), y + rng.uniform(-70.0, 70.0),
                  z + h * (0.62 + 0.14 * i), rng.uniform(85.0, 140.0), rng.uniform(85.0, 140.0),
                  rng.uniform(70.0, 120.0))
    batch.cyl("tree_grate", M["dark"], x, y, z - SINK, z + 4.0, 52.0)


def bench(f, M, lx, ly):
    """A bench on the local surface (z 0): grey seat, back on the -y side, two black legs. Its frame turns it."""
    f.span("bench_seat", M["grey"], lx, ly, 40.0, 48.0, 170.0, 42.0)
    f.span("bench_back", M["grey"], lx, ly - 22.0, 70.0, 110.0, 170.0, 6.0)
    for dx in (-70.0, 70.0):
        f.span("bench_leg", M["black"], lx + dx, ly, -SINK, 40.0, 8.0, 42.0)


def sofa(f, M, lx, ly):
    """A sofa, its back on the -y side, on the surface at z 0."""
    f.span("sofa_seat", M["grey"], lx, ly, 0.0, 45.0, 200.0, 90.0)
    f.span("sofa_back", M["grey"], lx, ly - 40.0, 45.0, 95.0, 200.0, 25.0)
    for dx in (-85.0, 85.0):
        f.span("sofa_arm", M["grey"], lx + dx, ly, 45.0, 62.0, 25.0, 88.0)


def lamp(f, M, lx, ly):
    """A floor lamp: a black stand and a lit shade, on the surface at z 0."""
    f.span("lamp_stand", M["black"], lx, ly, 0.0, 150.0, 8.0, 8.0)
    f.ell("lamp_shade", M["lit"], lx, ly, 175.0, 30.0, 30.0, 30.0)


def table(f, M, lx, ly, size=120.0):
    """A low table: a white top on one black pedestal, on the surface at z 0."""
    f.span("table_top", M["white"], lx, ly, 36.0, 42.0, size, size)
    f.span("table_leg", M["black"], lx, ly, 0.0, 36.0, 20.0, 20.0)


# ------------------------------------------------------------------ the uses
def b_gallery(f, rng, M, w, d, floors):
    """A gallery: a tall glass ground storey all round (the big white rooms behind it), white upper floors with glass
    ribbons, a lit name band over the entrance, and two roof trees in planters."""
    gh = 560.0
    fh = 420.0
    h = gh + (floors - 1) * fh
    f.span("ga_body", M["white"], 0.0, 0.0, -10.0, h, w, d)
    f.span("ga_glass", M["glass"], 0.0, 0.0, -SINK, gh - 40.0, w + 8.0, d + 8.0)
    f.span("ga_sign", M["lit"], 0.0, -(d / 2.0 + 10.0), gh + 40.0, gh + 100.0, w * 0.5, 10.0)
    for k in range(1, floors):
        zb = gh + (k - 1) * fh
        f.span("ga_band", M["grey"], 0.0, 0.0, zb - 15.0, zb + 15.0, w + 30.0, d + 30.0)
        facade_ribbons(f, M, w, d, zb + 80.0, zb + fh - 90.0, 600.0)
    f.span("ga_roof", M["grey"], 0.0, 0.0, h - SINK, h + 60.0, w + 40.0, d + 40.0)
    for lx in (-w * 0.25, w * 0.25):
        f.span("ga_planter", M["grey"], lx, 0.0, h + 55.0, h + 110.0, 420.0, 420.0)
        tx, ty = to_world(f.ox, f.oy, f.yaw, lx, 0.0)
        tree(f.b, M, rng, tx, ty, f.oz + h + 110.0, 500.0)


def b_showroom(f, rng, M, w, d, floors):
    """A furniture and design showroom: the ground floor is one big lit glass box with sofas, tables and lamps set out;
    panel upper floors with glass ribbons."""
    gh = 520.0
    fh = 380.0
    h = gh + (floors - 1) * fh
    f.span("sr_body", M["panel"], 0.0, 0.0, -10.0, h, w, d)
    f.span("sr_glass", M["glass"], 0.0, 0.0, -SINK, gh - 30.0, w + 8.0, d + 8.0)
    for sx_ in (-w * 0.22, w * 0.12):
        sofa(f, M, sx_, -d * 0.16)
        table(f, M, sx_, -d * 0.02)
    lamp(f, M, -w * 0.32, -d * 0.16)
    lamp(f, M, w * 0.32, -d * 0.16)
    lamp(f, M, 0.0, -d * 0.02)
    f.span("sr_ceiling", M["lit"], 0.0, 0.0, gh - 80.0, gh - 60.0, w * 0.8, d * 0.8)
    for k in range(1, floors):
        zb = gh + (k - 1) * fh
        f.span("sr_band", M["grey"], 0.0, 0.0, zb - 15.0, zb + 15.0, w + 30.0, d + 30.0)
        facade_ribbons(f, M, w, d, zb + 70.0, zb + fh - 80.0, 500.0)
    f.span("sr_roof", M["grey"], 0.0, 0.0, h - SINK, h + 60.0, w + 40.0, d + 40.0)


def b_classrooms(f, rng, M, w, d, floors):
    """Classrooms: a panel block with a window on every classroom bay (a mullion every 2.4 m) and a glass atrium on the
    front face."""
    fh = 360.0
    h = floors * fh
    f.span("cl_body", M["panel"], 0.0, 0.0, -10.0, h, w, d)
    for k in range(floors):
        zb = k * fh
        if k:
            f.span("cl_band", M["white"], 0.0, 0.0, zb - 15.0, zb + 15.0, w + 30.0, d + 30.0)
        facade_ribbons(f, M, w, d, zb + 60.0, zb + fh - 80.0, 240.0)
    f.span("cl_atrium", M["glass"], 0.0, -(d / 2.0 + 6.0), -SINK, h - 60.0, w * 0.3, 12.0)
    f.span("cl_roof", M["grey"], 0.0, 0.0, h - SINK, h + 60.0, w + 40.0, d + 40.0)


def b_theater(f, rng, M, w, d):
    """A small theatre: a white three-storey house with a glass foyer, a dark canopy with a lit marquee, and a dark fly
    tower behind."""
    f.span("th_body", M["white"], 0.0, 0.0, -10.0, 1300.0, w, d)
    facade_ribbons(f, M, w, d, 300.0, 1100.0, 400.0)
    f.span("th_foyer", M["glass"], 0.0, -(d / 2.0 + 6.0), -SINK, 560.0, w * 0.6, 12.0)
    f.span("th_canopy", M["dark"], 0.0, -(d / 2.0 + 260.0), 380.0, 400.0, w * 0.5, 520.0)
    f.span("th_marquee", M["lit"], 0.0, -(d / 2.0 + 528.0), 330.0, 380.0, w * 0.5, 16.0)
    f.span("th_fly", M["dark"], 0.0, d / 2.0 - d * 0.22, 1295.0, 1900.0, w * 0.36, d * 0.34)


def b_cafe_row(f, rng, M, w, d):
    """A row of four cafes, two storeys, each with a glass shopfront under a grey awning, and two tables with chairs on
    the stone plinth in front."""
    bd = d * 0.55
    by = d / 2.0 - bd / 2.0
    fy = d / 2.0 - bd                         # the front face of the row (faces -y)
    f.span("cr_body", M["white"], 0.0, by, -10.0, 860.0, w, bd)
    units = 4
    uw = w / units
    for i in range(units):
        cx = -w / 2.0 + uw * (i + 0.5)
        f.span("cr_glass", M["glass"], cx, fy - 6.0, -SINK, 380.0, uw - 120.0, 12.0)
        f.span("cr_awning", M["grey"], cx, fy - 80.0, 380.0, 400.0, uw - 100.0, 160.0)
        f.span("cr_window", M["glass"], cx, fy - 6.0, 470.0, 800.0, uw - 150.0, 12.0)
        for tx in (-uw * 0.2, uw * 0.2):
            table(f, M, cx + tx, fy - 420.0, 80.0)
            f.span("cr_chair", M["grey"], cx + tx, fy - 490.0, -SINK, 46.0, 46.0, 46.0)
            f.span("cr_chair", M["grey"], cx + tx, fy - 350.0, -SINK, 46.0, 46.0, 46.0)


def b_market_hall(f, rng, M, w, d):
    """A market hall: a glass roof on a grid of slim metal columns, with two rows of small stalls for trinkets and small
    sellers."""
    hw, hd = w * 0.84, d * 0.84
    f.span("mk_floor", M["concrete"], 0.0, 0.0, -SINK, 12.0, hw, hd)
    f.span("mk_roof", M["glass"], 0.0, 0.0, 600.0, 620.0, hw + 200.0, hd + 200.0)
    for ox in (-hw / 2.0, 0.0, hw / 2.0):
        for oy in (-hd / 2.0, 0.0, hd / 2.0):
            f.span("mk_col", M["metal"], ox, oy, -SINK, 600.0, 60.0, 60.0)
    for oy in (-hd * 0.25, hd * 0.25):
        for i in range(5):
            sx_ = -hw * 0.36 + i * hw * 0.18
            f.span("mk_counter", M["white"], sx_, oy, 12.0, 100.0, 300.0, 560.0)
            f.span("mk_goods", M["grey"], sx_, oy, 100.0, 170.0, 260.0, 500.0)


def b_parking(f, rng, M, w, d, decks):
    """An open-sided garage: four to six decks on columns, a dark screen round every deck (the roof too), a stair
    and lift core, and parked cars on each deck."""
    lh = 330.0                                  # floor to floor; a deck's top is k * lh + 40
    top = decks * lh + 40.0
    for ox in (-w / 2.0 + 100.0, -w / 6.0, w / 6.0, w / 2.0 - 100.0):
        for oy in (-d / 2.0 + 100.0, d / 2.0 - 100.0):
            f.span("pk_col", M["metal"], ox, oy, -SINK, top, 70.0, 70.0)
    for k in range(decks + 1):
        f.span("pk_slab", M["concrete"], 0.0, 0.0, k * lh - SINK, k * lh + 40.0, w, d)
        z = k * lh + 40.0
        for sgn in (1.0, -1.0):
            f.span("pk_screen", M["dark"], 0.0, sgn * (d / 2.0), z, z + 120.0, w, 40.0)
            f.span("pk_screen", M["dark"], sgn * (w / 2.0), 0.0, z, z + 120.0, 40.0, d)
    for k in range(decks):
        z = k * lh + 40.0
        for i in range(5):
            f.span("pk_stripe", M["white"], -w / 2.0 + 500.0 + i * (w - 1000.0) / 4.0, 0.0, z - 1.0, z + 4.0,
                   8.0, d - 300.0)
        for i in range(3):
            car(f, M, -550.0 + i * 900.0, -300.0, z, "white" if i % 2 else "grey")
    f.span("pk_core", M["concrete"], w / 2.0 - 450.0, d / 2.0 - 450.0, -SINK, top, 600.0, 600.0)
    f.span("pk_core_glass", M["glass"], w / 2.0 - 450.0, d / 2.0 - 755.0, 40.0, top - 60.0, 420.0, 10.0)


# ------------------------------------------------------------------ park
def overlaps(r, x0, x1, y0, y1, m=0.0):
    return r[0] - m < x1 and x0 < r[1] + m and r[2] - m < y1 and y0 < r[3] + m


def build_park(clear, batch, M, rect, rng, block):
    """A park: fountain, playground, a ring of steel spheres as public art, lawns on the ground, a path, trees, benches.
    The features are checked and claimed first; the lawns and trees are fitted around them."""
    ix0, ix1, iy0, iy1 = rect
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    W, H = ix1 - ix0, iy1 - iy0
    fountain_r = 420.0
    feats = []                                   # rectangles of the features (kept clear of lawns and trees)

    # fountain: a stone disc and a pool on the path's gap, if the ground under it is flat
    fs = ground_span(clear, cx, cy, 860.0, 860.0, n=3)
    fountain = fs is not None and fs[1] - fs[0] <= 100.0 and clear.is_clear(
        cx - 430.0, cx + 430.0, cy - 430.0, cy + 430.0, fs[0], fs[1] + 260.0, what="fountain")
    if fountain:
        clear.claim(cx - 430.0, cx + 430.0, cy - 430.0, cy + 430.0, fs[0], fs[1] + 260.0)
        feats.append((cx - 430.0, cx + 430.0, cy - 430.0, cy + 430.0))
        mx = fs[1]
        batch.cyl("ft_stone", M["stone"], cx, cy, fs[0] - 60.0, mx + 40.0, fountain_r)
        batch.cyl("ft_water", M["water"], cx, cy, mx + 20.0, mx + 44.0, 360.0)
        batch.cyl("ft_jet", M["water"], cx, cy, mx + 39.0, mx + 200.0, 25.0)
    else:
        log(f"park {block}: fountain skipped (ground varies, no ground, or blocked)")

    # playground in the far corner, only on ground flat enough to take a slab
    px, py = ix0 + 1200.0, iy0 + 1100.0
    gs = ground_span(clear, px, py, 1600.0, 1400.0)
    if gs is not None and gs[1] - gs[0] <= 100.0 and clear.is_clear(
            px - 800.0, px + 800.0, py - 700.0, py + 700.0, gs[0], gs[1] + 350.0, what="playground"):
        clear.claim(px - 800.0, px + 800.0, py - 700.0, py + 700.0, gs[0], gs[1] + 350.0)
        feats.append((px - 800.0, px + 800.0, py - 700.0, py + 700.0))
        mx = gs[1]
        batch.span("pg_floor", M["concrete"], px, py, gs[0] - 60.0, mx + 6.0, 1600.0, 1400.0)
        for ox, oy in ((-450.0, -350.0), (-150.0, -350.0), (150.0, -350.0), (-450.0, 350.0), (150.0, 350.0)):
            batch.span("pg_post", M["metal"], px + ox, py + oy, mx + 6.0 - SINK, mx + 306.0, 60.0, 60.0)
        batch.span("pg_top", M["metal"], px - 150.0, py, mx + 300.0, mx + 340.0, 660.0, 760.0)
        batch.span("pg_slide", M["glass"], px + 380.0, py, mx + 6.0 - SINK, mx + 306.0, 40.0, 700.0)
        batch.span("pg_swing", M["dark"], px - 150.0, py + 350.0, mx + 240.0, mx + 260.0, 400.0, 40.0)
    else:
        log(f"park {block}: playground skipped (ground varies, no ground, or blocked)")

    # public art: a ring of eight steel spheres on a stone plinth, in the far east corner
    ax, ay = ix1 - 1200.0, iy0 + 1000.0
    ga = ground_span(clear, ax, ay, 1400.0, 1400.0)
    art = ga is not None and ga[1] - ga[0] <= 100.0 and clear.is_clear(
        ax - 700.0, ax + 700.0, ay - 700.0, ay + 700.0, ga[0], ga[1] + 700.0, what="public art")
    if art:
        clear.claim(ax - 700.0, ax + 700.0, ay - 700.0, ay + 700.0, ga[0], ga[1] + 700.0)
        feats.append((ax - 700.0, ax + 700.0, ay - 700.0, ay + 700.0))
        mx = ga[1]
        batch.cyl("art_plinth", M["stone"], ax, ay, ga[0] - 60.0, mx + 60.0, 650.0)
        for i in range(8):
            t = 2.0 * math.pi * i / 8.0
            batch.ell("art_sphere", M["metal"], ax + 520.0 * math.cos(t), ay + 520.0 * math.sin(t),
                      mx + 60.0 + 110.0, 120.0, 120.0, 120.0)
        batch.cyl("art_core", M["dark"], ax, ay, mx + 60.0 - SINK, mx + 320.0, 60.0)

    # lawns: a 3 x 3 grid of beds; the middle row is the path, and no lawn sits on a feature
    lawns = 0
    for gx in range(3):
        for gy in (0, 2):
            lx = ix0 + W * (gx + 0.5) / 3.0
            ly = iy0 + H * (gy + 0.5) / 3.0
            if any(overlaps(r, lx - 675.0, lx + 675.0, ly - 675.0, ly + 675.0) for r in feats):
                continue
            gl = ground_span(clear, lx, ly, 1350.0, 1350.0)
            if gl is None or gl[1] - gl[0] > LAWN_FLAT:
                log(f"park {block}: lawn at ({lx:.0f},{ly:.0f}) skipped (no ground or too steep)")
                continue
            batch.span("pa_lawn", M["lawn"], lx, ly, gl[0] - 60.0, gl[1] + 4.0, 1350.0, 1350.0)
            lawns += 1

    # the path: nine segments along the middle row, butted end to end, skipped where the fountain stands
    paths = 0
    seg = W / 9.0
    for i in range(9):
        px_ = ix0 + seg * (i + 0.5)
        if fountain and abs(px_ - cx) < fountain_r + seg / 2.0 + 20.0:
            continue
        pz = clear.ground(px_, cy, GROUND_TOP)
        if pz is None:
            log(f"park {block}: path segment {i} skipped (no ground)")
            continue
        batch.span("pa_path", M["pave"], px_, cy, pz - 60.0, pz + 14.0, seg, PARK_SPOT * 2.0)
        paths += 1

    # trees on purpose: clear of the path, the features and each other
    trees = []
    for _ in range(60):
        if len(trees) >= 14:
            break
        tx = rng.uniform(ix0 + 300.0, ix1 - 300.0)
        ty = rng.uniform(iy0 + 300.0, iy1 - 300.0)
        if abs(ty - cy) < PARK_SPOT + 320.0 or math.hypot(tx - cx, ty - cy) < fountain_r + 300.0:
            continue
        if any(overlaps(r, tx - 200.0, tx + 200.0, ty - 200.0, ty + 200.0) for r in feats):
            continue
        if any(math.hypot(tx - ux, ty - uy) < TREE_GAP for ux, uy in trees):
            continue
        tz = clear.ground(tx, ty, GROUND_TOP)
        if tz is None or not clear.is_clear(tx - 120.0, tx + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1300.0):
            continue
        clear.claim(tx - 120.0, tx + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1300.0)
        tree(batch, M, rng, tx, ty, tz)
        trees.append((tx, ty))

    # benches on both sides of the path; the seat faces the path
    benches = 0
    for i in range(8):
        bx = ix0 + W * (i + 0.5) / 8.0
        for by in (cy - 330.0, cy + 330.0):
            bz = clear.ground(bx, by, GROUND_TOP)
            if bz is None or not clear.is_clear(bx - 100.0, bx + 100.0, by - 40.0, by + 40.0, bz, bz + 100.0):
                continue
            clear.claim(bx - 100.0, bx + 100.0, by - 40.0, by + 40.0, bz, bz + 100.0)
            bench(Frame(batch, bx, by, bz, 0.0 if by < cy else 180.0), M, 0.0, 0.0)
            benches += 1
    placed["park"] = placed.get("park", 0) + 1
    log(f"park {block}: {lawns} lawns, {paths} path segments, {len(trees)} trees, {benches} benches, "
        f"fountain {'yes' if fountain else 'no'}, public art {'yes' if art else 'no'}")


def margin_trees(clear, batch, M, rng, rect, block):
    """Street trees in the band between the block line and the buildings, about 7.5 m in, a few per block."""
    ix0, ix1, iy0, iy1 = rect
    ty = iy0 - MARGIN_TREE
    n = 0
    x = ix0 + 700.0
    while x <= ix1 - 700.0:
        tz = clear.ground(x, ty, GROUND_TOP)
        if tz is not None and clear.is_clear(x - 120.0, x + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1300.0):
            clear.claim(x - 120.0, x + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1300.0)
            tree(batch, M, rng, x, ty, tz, 900.0)
            n += 1
        x += 1400.0
    if n:
        log(f"{block}: {n} street trees in the margin")


# ------------------------------------------------------------------ the mix
TRIM_ORDER = ["market_hall", "classrooms", "cafe_row", "showroom", "gallery", "small_theater", "park", "parking"]


def theme_counts(n, mix):
    """Whole blocks for each use: round the theme's fraction, keep every use above zero at one or more, then trim (in
    TRIM_ORDER) or top up to exactly n blocks."""
    counts = {k: max(1, int(round(n * f))) for k, f in mix.items() if f > 0}
    total = sum(counts.values())
    while total > n:
        k = next((k for k in TRIM_ORDER if counts.get(k, 0) > 1), None)
        if k is None:
            raise ValueError(f"{n} blocks are too few for the theme mix")
        counts[k] -= 1
        total -= 1
    keys = list(counts)
    i = 0
    while total < n:
        counts[keys[i % len(keys)]] += 1
        total += 1
        i += 1
    return counts


def assign_uses(blocks):
    mix = DP.THEMES[THEME]
    counts = theme_counts(len(blocks), mix)
    order = sorted(blocks, key=lambda b: OP.seed(b))
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed("arts-uses")).shuffle(uses)
    return {b: u for b, u in zip(order, uses)}, counts


# ------------------------------------------------------------------ one block
def build_block(block, use, clear, batch, M, rng):
    rect = inset(block)
    ix0, ix1, iy0, iy1 = rect
    if use == "park":
        build_park(clear, batch, M, rect, rng, block)
        return True
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    big = use in ("market_hall", "parking")
    w = d = LOT_BIG if big else LOT
    lot = try_lot(clear, f"{use} in {block}", rect, cx, cy, w, d, slack(rect, w, d))
    if lot is None:
        return False
    x, y, mn, mx, base = lot
    f = Frame(batch, x, y, base)
    plinth(batch, M, x, y, w, d, mn, base)
    if use == "gallery":
        b_gallery(f, rng, M, w, d, rng.randint(3, 8))
    elif use == "showroom":
        b_showroom(f, rng, M, w, d, rng.randint(3, 6))
    elif use == "classrooms":
        b_classrooms(f, rng, M, w, d, rng.randint(3, 6))
    elif use == "small_theater":
        b_theater(f, rng, M, w, d)
    elif use == "cafe_row":
        b_cafe_row(f, rng, M, w, d)
    elif use == "market_hall":
        b_market_hall(f, rng, M, w, d)
    elif use == "parking":
        b_parking(f, rng, M, w, d, rng.randint(4, 6))
    else:
        raise ValueError(f"no builder for use {use}")
    claim_lot(clear, x, y, w, d, mn, base)
    margin_trees(clear, batch, M, rng, rect, block)
    placed[use] = placed.get(use, 0) + 1
    log(f"{use} on {block} at ({x:.0f},{y:.0f}), ground {mn:.0f}..{mx:.0f}, plinth top {base:.0f}")
    return True


# ------------------------------------------------------------------ run
def run():
    global MATS
    MATS = build_materials()                    # before anything is destroyed: a missing material stops the run here
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log("uses per theme: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{b}={uses[b]}" for b in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        rng = random.Random(OP.seed(block))
        try:
            if not build_block(block, uses[block], clear, batch, MATS, rng):
                log(f"{block} ({uses[block]}): left empty")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}): {e}\n{traceback.format_exc()[-1200:]}")
    batch.flush()
    total = sum(placed.values())
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing") + f" (total {total})")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
