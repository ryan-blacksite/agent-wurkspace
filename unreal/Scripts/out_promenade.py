"""River Walk keep-out fix on out_promenade.py (job 347 `fix_kp_out_promenade`).

Ryan's request (SWARM.md row 347, word for word): "Promenade trees: skip every spot
inside the River Walk keep-out (hand in `out_promenade.py`)".

SWARM.md 342-347, word for word: "Workers can only add their own files, so 339 handed in
the helper as `unreal/Scripts/rw_keepout.py` (`RWK.rw_keepout(x, y)`, import-safe) and these
six jobs apply it. Each hands in `fix_<script>.py`: a copy of that script from main whose only
change is, at every point where it places a tree, palm, shrub or planting, `import rw_keepout
as RWK` and skip the spot when `RWK.rw_keepout(x, y)` is True, counting the skips and logging
the total. Keep the original's prefix, folder, seeds and everything else the same. Bridget moves
each over its original on merge."

This file is that copy of out_promenade.py: prefix `promx_`, folder `Bay/PromenadeDetail`,
seeds and every build unchanged. The ONLY change is the keep-out guard at each of the six
vegetation placement sites in `build_plot` (two garden trees, front-bed shrubs, planter trees,
hedge leaf clumps, shrubs against the house): a spot inside `RWK.rw_keepout(x, y)` is skipped
(not planted), counted in `st["keepout_skipped"]` and logged in the summary. When nothing is
inside the keep-out the run is identical to the original. Safe to re-run: like the original it
destroys every `promx_*` actor first, then rebuilds. Bridget moves this over out_promenade.py
on merge; the PC reruns it as job 341.

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/out_promenade.py"
Log: out_promenade.txt next to this script (out_promenade.txt when run under this name).

Promenade detail: stone paving with joints and a border band, real stair treads, and rebuilt far-coast houses.

Job out_promenade (unreal/Jobs/SWARM.md job 13, label prefix promx_, folder Bay/PromenadeDetail). Ryan (Dec 9): "there's
still a lot of work to be done ... details are good in some places and absolute dog shit in other places. All you gotta
do is look around."  Job brief: "The waterfront promenade (west and north banks of Bay/Shore) has flat, noisy paving and
plain block steps, and the far coast shows white box houses on the hills (bay_coast_coast_house_*)."

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/out_promenade.py"
Log: out_promenade.txt next to this script.

Dec 13 photoreal pass (job 105 `pass_out_promenade_r`, same prefix `promx_`, same folder `Bay/PromenadeDetail`, edits
this script in place: real meshes instead of engine cubes, real thickness and materials, lit glass, no browns, no
people). Nothing moves: every paving piece, step, house and garden stays where it was; tops are unchanged. What
changed: paving is a 4 cm stone slab mesh (SM_Prom_Slab) instead of zero-thickness planes; the border band is real
granite setts (its own generated diffuse + normal, MI_Prom_PavingBorder) instead of stretched grey slabs; the step
nosing is a flush dark band in the tread (it was a 5 mm raised strip, a trip edge); the house shader loses its browns
(slate / blue-grey / grey roofs, anthracite garage doors, neutral soffit and mulch, cool grey bark and stone,
white-grey walls) and about a fifth of its windows are warmly lit from inside; and three pyflakes findings are fixed
(an unused leaf material, an unused height, a constant f-string).

Dec 13 fix (job 177 `fix_out_promenade`): the lit-window hash mixed a world coordinate with the window-local uv, so on
turned or scaled houses one pane could split into lit and unlit strips. It now hashes the window's CENTRE in world
space (the local offset stepped back along the wall tangent by its world length, read from screen derivatives) and the
sill height; and the warm interior light also feeds emissive, so lit windows glow in shade and at dusk.

Safe to re-run: it destroys every promx_* actor first, then rebuilds. It never saves.

What it builds (Unreal cm, z up; deck top z -3700 (planks at -3699.4), ground -3800, water -3750):
- Paving (west, north, north-west and south decks of Bay/Shore): pale stone slabs 60 x 30 cm in running bond with real
  joints (colour, roughness and a world-space normal map with recessed joints), laid at z -3698.6 = 0.8 cm over the
  deck planks. A 60 cm charcoal setts border band runs along both long edges and round the free ends, with a 30 cm
  cross band every 12 m. Borders and field butt edge to edge. The water-side stone coping (z -3700..-3678), railings,
  bollards and lamps are untouched; the paving stops 0 cm short of the coping.
- Steps (the two steps down from the west, north and south decks to the plaza): on top of each existing block step a
  stone tread 4 cm thick with a 3.5 cm nosing over the riser, a dark contrast strip on the nosing, a stone riser plate
  set 0.6 cm proud of the block face, and a 3 cm dark shadow-gap strip recessed under the nosing. The deck edge gets
  the same: a nosing lip on the paving border and a riser plate with a gap strip down the wall face.
- Coast houses: REBUILT (see COAST DECISION below), round 2: five archetype meshes (one storey and two storey, 7-10.5 m
  wide) built from real geometry in cm: recessed windows (10 cm reveals, glass at the back, white frames with mullions,
  sills, head trim, shutters on some), a front door in a raised landing with a canopy or porch, balconies on the big
  houses, a dark stone plinth, corner trim and a floor band, a gable roof with 40 cm eaves, fascia boards, soffit and a
  ridge cap, and a chimney. Each house also gets a garden: a paved terrace and path, a low stone front wall with gate
  posts, hedge on the other three sides, two small trees and shrubs. Round 3 (fix round 2): M_Prom_House is now LIT
  (roughness 0.85 walls / 0.7 tiles / 0.05 glass, specular 0.9 and a near-black base on glass, shadows on, no baked haze,
  the level's fog does that); the garden is separate instances: trees with trunk, limbs, sub-limbs and leaf-card clusters
  (builder from out_park.py, 5-8 m), hedges with leaf-clump tops and sides, shrubs of clumps; and every plot is grounded
  on the slope. Material: ONE lit material (M_Prom_House) makes stucco grain and dirt, plinth blocks, roof tile courses,
  glass, paint, pavers from the part id in uv.x (colours hashed per instance; fine detail fades with distance).
  Round 4 (fix round 3): the plot is SET INTO the slope, not stood on it. Ground is traced along all four plot edges (on
  the edge and 170 cm out) and under the house; the platform and the house floor sit at the median height (the door
  step and landing stay 23 / 52 cm over the terrace). Uphill the terrain covers the platform edge, with a low 40-60 cm
  stone wall where the ground stands 20+ cm over it. Downhill a retaining face shows at most ~150 cm; a bigger drop is
  terraced in 150 cm steps (up to three), each a 170 cm planted strip. Retaining walls, garden walls and posts are a
  warm dressed stone (~sRGB 160,150,130, 32 cm courses, coursed in world space by the house shader on SM_Prom_StoneBlock).
  Walls are warm whites and creams (~sRGB 205-225) so shaded faces stay readable; glass has a faint sky-tinted base
  (~0.02-0.05), never black. Every house gets a pale paver driveway from the front plot edge along one side (a parking
  pad, or an apron to a garage: SM_Prom_Garage, white, sectional door, flat roof, on about half the two-storey
  houses), with a stone ramp down to the ground if the front drops away; and a stone stair from the gate down to the
  ground when the front drops more than 30 cm.
  Round 5 ("make them real"): (1) ONE ground mesh (SM_Prom_Ground, house material, world-space vertices) carries every
  flat-to-the-terrain surface: a shared 4.5 m asphalt lane with 15 x 12 cm concrete kerbs that links neighbouring houses
  in order round the bay (bent round a garden in the way, 14 m run-on and a turning head at each end), each driveway
  (3 m pale pavers with edging) and gate path, all traced every 1.5 m (centre and edges) and laid 1.5-3 cm over the
  ground, cross slope capped at 8 %; grass skirts in the terrain's own material (SM_Prom_GrassBanks) hide every edge,
  and drives and paths meet the lane through dropped kerbs. Drives run beside the garden on the terrain, from a parking
  pad or a garage (garage on the ground, dropped where too steep). (2) Edges with up to ~110 cm drop are grass banks,
  not walls; bigger drops are 100 cm terraces of weathered grey-brown stone (moss and dirt at the foot, rain stains,
  clean tops), bark-mulch beds with shrubs at the wall feet and trailing plants over the tops. (3) Paint is muted (off-
  black, sage, slate blue, weathered grey, cream); about a third of the houses have no shutters. (4) 60 cm eaves, 4 x 28 cm
  fascia, dark stained soffit, 26 cm tile courses with per-tile shade and hue, darker ridge and hip caps, hip roofs on
  about a third, gutters on every eave and four downpipes. (5) Walls: broad tone drift, splash band over the plinth,
  rain streaks under sills, floor band and eaves. (6) Glass: window-local uv; sky reflection brighter at the top, a soft
  sheen, a darker room, curtains at the sides, shadow under the head and at the sill. (7) Mown lawn with mower stripes,
  bark-mulch beds with shrubs along the house front, two stone planters, two wheelie bins, a sedan on about half the
  drives (bay_cars_detail.py meshes, read only; skipped if absent or the drive is steeper than 13 degrees). (8) The gate
  stair stops where its next tread would meet the ground, blocks run into the ground, with stepped stone cheek walls.
  Round 6 (targeted): (1) the gate path is one run from the bottom tread straight out 80 cm and on to the nearest lane
  within 25 m, ending in its dropped kerb (else on the house's own drive), conformed like the drives. (2) Each stair
  step is a solid stone block from below the lowest ground under it to a 4 cm tread slab with a 3 cm nosing, with
  30 cm stone cheek walls over the full height on both sides. (3) Garages are one mesh per house in the house frame
  (SM_Prom_Garage_<n>), so the walls take that house's render colour; a five-panel sectional door in wood or
  anthracite in a white surround, a light over it, a white fascia with a metal coping cap, a side window on the outer
  side, a plinth skirting. (4) The platform clears the highest ground traced under it (a ~1.4 m grid) by 10 cm, so no
  terrain shows through; the lawn (1.5 cm over the platform) is a fine, brighter, even green with alternating 50 cm
  mow stripes and concrete edging against the beds. (5) Lane bends are rounded (corner cutting, ends kept) and a kerb
  ramps down flush over one station at junctions, run ends and next to a gap, instead of stopping open-ended.
  Round 7 (slope, rolled back): the "platform over the highest ground" rule and the stacked terraces are gone. The
  floor is the median of the plot's ground again; the garden is one draped surface, filled towards the floor by at
  most 90 cm (flat round the house) and grading down as a sloping lawn past that, following the slope up uphill so
  the terrain never shows through. Exposed house sides get a walk-out basement storey (plinth stone, small windows,
  a door where a full storey shows). Edges: grass banks; one uphill retaining wall (at most 150 cm) where the ground
  outside stands over the edge; at most ONE low downhill wall (at most 90 cm). Stronger mow stripes.
  Round 8: drives and gate paths are laid only as one straight clear slab (ground all the way, outside every garden)
  from the garage door / parking pad or the bottom gate tread to a stretch of lane that is really laid (or, for a
  path, its own drive); anything that cannot connect is not laid, and the log counts unconnected slabs and gate
  stairs with no landing path (both should be 0). No bin pad. The garage has a pitched tile roof in its house's roof
  colour with soffit, fascia and barge boards, ridge cap and gutters.
  Round 9: the gate stair is queued, not laid, until its landing path can be laid; the gate zone (|x| < 110) has no
  grass bank over the stair or the path (the bank used to cover the treads and the path start, leaving only the
  stepped cheeks showing); the path runs straight out past the front bank before turning to the lane; drives and
  paths keep their centre line clear of every garden's bank and end on lane that is not under a bank; drive and path
  slabs are raised on steep cross slopes so their full width shows; no grass skirt lies over a drive or path; a
  per-house dump lists every stair and slab with world coordinates and what each end touches.
  Houses face the tower. Houses whose anchor falls inside the future city grid (x -55330..-7330, y -37500..25500, from
  city_plan.py) are skipped, and so are houses within 18 m of an already placed one; both counts go in the log.

COAST DECISION: rebuild, not hide. The houses stand on the first slopes 430 - 700 m out. At that range an 8 m house is
13 - 20 px wide on a 1080p frame, so the roof pitch and the dark window row do read, and the old white boxes were the
one thing on those hills that looked like boxes. Without houses the hills lose their scale cue. The new houses use the
coast terrain's own unlit master (M_Bay_Coast: baked low sun on the normal plus aerial haze), so the two roof slopes
shade differently and the whole village fades into the haze exactly like the ground it stands on. (Round 3 replaced
that unlit master with the lit M_Prom_House; the level's fog does the haze.) Colours are muted and cool (white, light
grey and blue-grey walls; slate, blue-grey and grey roofs; no browns). Past 1 km they are just a lighter speckle,
which is the right answer there.

Hidden (not destroyed): bay_coast_coast_house_a / _b / _c (set hidden in game and in the editor). Their instance
transforms are read each run (and cached in out_promenade_source.json next to this script in case they are ever removed).
Nothing else from tower_city_bay.py is changed, moved or deleted.

New assets in /Game/Bay/PromenadeDetail: T_Prom_Paving_D / _N, T_Prom_Stone_D, M_Prom_Paving, M_Prom_Stone, M_Prom_Gap,
their MI_Prom_* instances (MI_Prom_Driveway among them), M_Prom_House, the house meshes SM_Prom_House_a0.._a4,
SM_Prom_Garage_<n>, SM_Prom_Basement_<n> and SM_Prom_StoneBlock, and the tree meshes. Needs tower_city_bay.py to have run
(M_Bay_Coast).
"""
import collections
import json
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
try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: no Unreal calls, no build on import
    _RWK_IMPORT_ERROR = None
except ImportError as e:  # noqa: BLE001 -- deferred to run() so it lands in the log file
    RWK = None
    _RWK_IMPORT_ERROR = e

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "promx_"
FOLDER = "Bay/PromenadeDetail"
PD = "/Game/Bay/PromenadeDetail"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "Content", "Bay", "PromenadeDetail", "Source")
LOG = os.path.splitext(__file__)[0] + ".txt"
SRC_JSON = os.path.splitext(__file__)[0] + "_source.json"
REGEN = bool(os.environ.get("PROM_REGEN"))

CUBE = "/Engine/BasicShapes/Cube"
COAST_MASTER = "/Game/Bay/M_Bay_Coast"
HOUSE_PREFIX = "bay_coast_coast_house_"

G = -3800.0             # plaza / landscape level
DECK = -3700.0          # boardwalk top (deck plane sits at DECK + 0.6)
PZ = DECK + 1.4         # top of the paving: 0.8 cm over the deck planks
L = []
touched = []


class PromError(Exception):
    pass


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


class Batch:
    """Queues instances by part (mesh + material) and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, mat, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0, (x1 - x0) / 100, (y1 - y0) / 100,
                                       (z1 - z0) / 100), shadow)

    def seg(self, key, p0, p1, r, sm, mat, shadow=True):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))     # negative pitch leans +z towards yaw
        yaw = math.degrees(math.atan2(dy, dx))
        t = unreal.Transform(unreal.Vector((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2),
                             unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), unreal.Vector(r / 50, r / 50, ln / 100))
        self.add(key, sm, mat, t, shadow)

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ textures (generated PNGs)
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
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Noise:
    """Tileable value noise on a size x size grid."""
    def __init__(self, rng, size, cells):
        self.size, self.cells = size, cells
        self.g = [[rng.random() for _ in range(cells)] for _ in range(cells)]

    def at(self, x, y):
        c = self.cells
        fx, fy = x / self.size * c, y / self.size * c
        x0, y0 = int(fx) % c, int(fy) % c
        x1, y1 = (x0 + 1) % c, (y0 + 1) % c
        tx, ty = fx - int(fx), fy - int(fy)
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def gen_paving(path_d, path_n, seed=7):
    """512 x 512 = 240 x 240 cm: slabs 60 x 30 cm (128 x 64 px) in running bond, 1.1 cm joints.
    Diffuse: RGB colour (alpha = low-frequency macro variation). Normal: WORLD-space vector (x, y, z) encoded 0.5 + 0.5 n,
    image column = world +x, image row = world +y, so the material needs no tangent frame (it transforms it itself)."""
    if os.path.exists(path_d) and os.path.exists(path_n) and not REGEN:
        return
    rng = random.Random(seed)
    S = 512
    nz, nz2, nz3, nzl = Noise(rng, S, 8), Noise(rng, S, 32), Noise(rng, S, 128), Noise(rng, S, 4)
    slab = {}
    height = [[0.0] * S for _ in range(S)]
    rows = []
    for y in range(S):
        r = y // 64
        off = 64 if r % 2 else 0
        jy = y % 64
        dyj = min(jy + 0.5, 64 - jy - 0.5)
        row = bytearray()
        hrow = height[y]
        for x in range(S):
            xs = (x + off) % S
            jx = xs % 128
            d = min(min(jx + 0.5, 128 - jx - 0.5), dyj)
            key = (r, xs // 128)
            sl = slab.get(key)
            if sl is None:
                sl = slab[key] = (rng.uniform(0.9, 1.1), rng.uniform(-0.03, 0.04))
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            mott = nz3.at(x, y)
            k = sl[0] * (0.88 + 0.24 * n) * (0.96 + 0.08 * gr) * (0.97 + 0.06 * mott)
            ao = 0.88 + 0.12 * sstep(1.2, 6.0, d)
            jt = 1.0 - sstep(1.0, 2.4, d)
            jc = 0.7 + 0.6 * gr
            br, bg, bb = 0.495 * (1 + sl[1]) * k * ao, 0.49 * k * ao, 0.48 * (1 - sl[1]) * k * ao
            r_, g_, b_ = br * (1 - jt) + 0.16 * jc * jt, bg * (1 - jt) + 0.15 * jc * jt, bb * (1 - jt) + 0.135 * jc * jt
            row += bytes((_s(r_), _s(g_), _s(b_), int(255 * nzl.at(x, y))))
            hrow[x] = 3.0 * sstep(0.9, 3.4, d) + 0.25 * n + 0.1 * gr
        rows.append(row)
    _png(path_d, S, S, rows)
    K = 0.7
    nrows = []
    for y in range(S):
        row = bytearray()
        hy0, hy1, hc = height[(y - 1) % S], height[(y + 1) % S], height[y]
        for x in range(S):
            gx = (hc[(x + 1) % S] - hc[(x - 1) % S]) * 0.5
            gy = (hy1[x] - hy0[x]) * 0.5
            nx, ny, nzz = -gx * K, -gy * K, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nzz * nzz)
            row += bytes((int((nx / ln * 0.5 + 0.5) * 255 + 0.5), int((ny / ln * 0.5 + 0.5) * 255 + 0.5),
                          int((nzz / ln * 0.5 + 0.5) * 255 + 0.5), 255))
        nrows.append(row)
    _png(path_n, S, S, nrows)


def gen_setts(path_d, path_n, seed=13):
    """512 x 512 = 240 x 240 cm: granite setts 15 x 15 cm in offset courses, ~0.6 cm joints, cool grey with
    per-sett brightness and hue drift (blue-grey to pearl, no brown). Diffuse alpha = macro variation; normal:
    image column = world +x, image row = world +y, joints recessed, stone tops softly domed."""
    if os.path.exists(path_d) and os.path.exists(path_n) and not REGEN:
        return
    rng = random.Random(seed)
    S = 512
    SW = 32                       # px: one 15 cm sett
    nz, nz2, nzl = Noise(rng, S, 8), Noise(rng, S, 64), Noise(rng, S, 4)
    sett = {}
    height = [[0.0] * S for _ in range(S)]
    rows = []
    for y in range(S):
        r = y // SW
        off = (SW // 2) if r % 2 else 0
        jy = y % SW
        dyj = min(jy + 0.5, SW - jy - 0.5)
        row = bytearray()
        hrow = height[y]
        for x in range(S):
            xs = (x + off) % S
            jx = xs % SW
            dxj = min(jx + 0.5, SW - jx - 0.5)
            d = min(dxj, dyj)
            key = (r % 16, xs // SW)
            sl = sett.get(key)
            if sl is None:
                sl = sett[key] = (rng.uniform(0.78, 1.16), rng.uniform(-0.035, 0.035), rng.uniform(0.0, 1.0))
            n = nz.at(x, y) * 0.6 + nz2.at(x, y) * 0.4
            gr = rng.random()
            k = sl[0] * (0.90 + 0.20 * n) * (0.96 + 0.08 * gr)
            jt = 1.0 - sstep(0.6, 1.7, d)                     # 1 at the joint
            fl = 0.90 + 0.10 * sstep(0.6, 4.0, d)             # edges a touch darker than the face
            br, bg, bb = 0.30 * k * fl, 0.305 * k * fl, 0.315 * k * fl
            hue = sl[1]
            br, bg, bb = br * (1 + hue), bg, bb * (1 - hue)
            sp = 1.0 if sl[2] > 0.9 else 0.0                  # a few pale speckles
            br, bg, bb = br + sp * 0.10, bg + sp * 0.10, bb + sp * 0.10
            row += bytes((_s(br * (1 - jt) + 0.045 * jt), _s(bg * (1 - jt) + 0.046 * jt), _s(bb * (1 - jt) + 0.05 * jt),
                          int(255 * nzl.at(x, y))))
            hrow[x] = 2.0 * sstep(0.5, 3.0, d) + 0.12 * n
        rows.append(row)
    _png(path_d, S, S, rows)
    K = 0.85
    nrows = []
    for y in range(S):
        row = bytearray()
        hy0, hy1, hc = height[(y - 1) % S], height[(y + 1) % S], height[y]
        for x in range(S):
            gx = (hc[(x + 1) % S] - hc[(x - 1) % S]) * 0.5
            gy = (hy1[x] - hy0[x]) * 0.5
            nx, ny, nzz = -gx * K, -gy * K, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nzz * nzz)
            row += bytes((int((nx / ln * 0.5 + 0.5) * 255 + 0.5), int((ny / ln * 0.5 + 0.5) * 255 + 0.5),
                          int((nzz / ln * 0.5 + 0.5) * 255 + 0.5), 255))
        nrows.append(row)
    _png(path_n, S, S, nrows)


def gen_stone(path, seed=11):
    """512 x 512 honed stone, no joints (treads, risers, nosings). Alpha = low-frequency macro variation."""
    if os.path.exists(path) and not REGEN:
        return
    rng = random.Random(seed)
    S = 512
    nz, nz2, nzl = Noise(rng, S, 8), Noise(rng, S, 64), Noise(rng, S, 4)
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            k = 0.86 + 0.28 * n
            if gr < 0.02:
                k *= 0.55
            elif gr > 0.985:
                k *= 1.25
            row += bytes((_s(0.49 * k), _s(0.488 * k), _s(0.48 * k), int(255 * nzl.at(x, y))))
        rows.append(row)
    _png(path, S, S, rows)


def import_tex(png, name, srgb=True, vector=False):
    full = f"{PD}/{name}"
    old = unreal.load_asset(full)
    if old is not None and not REGEN:
        return old
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = PD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(full)
    if tex is None:
        raise PromError(f"texture import failed: {png}")
    tex.set_editor_property("srgb", srgb)
    if vector:
        for nm in ("TC_VECTOR_DISPLACEMENTMAP", "TC_MASKS"):
            cs = getattr(unreal.TextureCompressionSettings, nm, None)
            if cs is not None:
                tex.set_editor_property("compression_settings", cs)
                break
    return tex


# ------------------------------------------------------------------ materials
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, "" if pin in ("Input", "VectorInput") else pin)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, "" if pin in ("Input", "VectorInput") else pin)
        else:
            mel.connect_material_expressions(v, "", e, "" if pin in ("Input", "VectorInput") else pin)
    return e


def mask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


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


def tparam(m, name, uvs, tex=None, props=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if tex is not None:
        e.set_editor_property("texture", tex)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset(f"{PD}/{name}") or tools.create_asset(name, PD, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset(f"{PD}/{name}") or tools.create_asset(name, PD, unreal.MaterialInstanceConstant,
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


def world_mapping(m):
    """u, v for a surface: planar x,y on tops, wall-aligned (x or y across, -z down) on vertical faces."""
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nrm = node(m, unreal.MaterialExpressionVertexNormalWS)
    wx, wy, wz = mask(m, wp, "r"), mask(m, wp, "g"), mask(m, wp, "b")
    ax = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "r"))
    ay = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "g"))
    az = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "b"))
    wall_u = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=ay),
                  B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=ax))
    wall_v = node(m, unreal.MaterialExpressionMultiply, A=wz, B=-1.0)
    roof = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionMultiply,
                                                                 A=node(m, unreal.MaterialExpressionSubtract, A=az, B=0.6), B=8.0))
    u = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_u, B=wx, Alpha=roof)
    v = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_v, B=wy, Alpha=roof)
    return node(m, unreal.MaterialExpressionAppendVector, A=u, B=v)


def build_materials():
    os.makedirs(SRC, exist_ok=True)
    gen_paving(os.path.join(SRC, "paving_d.png"), os.path.join(SRC, "paving_n.png"))
    gen_setts(os.path.join(SRC, "setts_d.png"), os.path.join(SRC, "setts_n.png"))
    gen_stone(os.path.join(SRC, "stone_d.png"))
    t_pd = import_tex("paving_d.png", "T_Prom_Paving_D")
    t_pn = import_tex("paving_n.png", "T_Prom_Paving_N", srgb=False, vector=True)
    t_std = import_tex("setts_d.png", "T_Prom_Setts_D")
    t_stn = import_tex("setts_n.png", "T_Prom_Setts_N", srgb=False, vector=True)
    t_sd = import_tex("stone_d.png", "T_Prom_Stone_D")
    mats = {}
    notes = []

    # --- paving master: flat tops only. World-planar uv, joints in the colour, roughness up in the joints, a
    # world-space normal map carried into tangent space, a second low-frequency sample so the 2.4 m tile never shows.
    m = new_material("M_Prom_Paving")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    wxy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False}, Input=wp)
    uv = node(m, unreal.MaterialExpressionDivide, A=wxy, B=sparam(m, "TileSize", 240.0))
    uv2 = node(m, unreal.MaterialExpressionDivide, A=wxy, B=sparam(m, "MacroSize", 1730.0))
    s1 = tparam(m, "Tex", uv, t_pd)
    s2 = tparam(m, "Tex2", uv2, t_pd)
    macro = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.84, B=1.14, Alpha=(s2, "A"))
    col = node(m, unreal.MaterialExpressionMultiply, A=(s1, "RGB"), B=node(m, unreal.MaterialExpressionMultiply,
                                                                          A=vparam(m, "Tint", 1, 1, 1), B=macro))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    joint = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionOneMinus, Input=node(
        m, unreal.MaterialExpressionDivide, A=(s1, "R"), B=0.3)))
    mel.connect_material_property(node(m, unreal.MaterialExpressionAdd, A=sparam(m, "Rough", 0.6),
                                       B=node(m, unreal.MaterialExpressionMultiply, A=joint, B=0.3)), "", MP.MP_ROUGHNESS)
    try:
        sn = tparam(m, "Nrm", uv, t_pn, {"sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR})
        vec = node(m, unreal.MaterialExpressionSubtract, A=node(m, unreal.MaterialExpressionMultiply, A=(sn, "RGB"), B=2.0), B=1.0)
        vec = node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(m, 0.0, 0.0, 1.0), B=vec, Alpha=sparam(m, "NormalStrength", 1.0))
        vec = node(m, unreal.MaterialExpressionNormalize, VectorInput=vec)
        tr = node(m, unreal.MaterialExpressionTransform,
                  {"transform_source_type": unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                   "transform_type": unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT}, Input=vec)
        mel.connect_material_property(tr, "", MP.MP_NORMAL)
    except Exception as e:  # noqa: BLE001
        notes.append(f"paving normal map not connected ({e}); paving shows colour and roughness only")
    mel.recompile_material(m)
    paving = m

    # --- stone master: vertical-aware world mapping (treads, risers, nosings), honed, no normal map
    m = new_material("M_Prom_Stone")
    uvw = node(m, unreal.MaterialExpressionDivide, A=world_mapping(m), B=sparam(m, "TileSize", 160.0))
    uvm = node(m, unreal.MaterialExpressionDivide, A=world_mapping(m), B=sparam(m, "MacroSize", 1100.0))
    s1 = tparam(m, "Tex", uvw, t_sd)
    s2 = tparam(m, "Tex2", uvm, t_sd)
    macro = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.88, B=1.1, Alpha=(s2, "A"))
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(s1, "RGB"), B=node(
        m, unreal.MaterialExpressionMultiply, A=vparam(m, "Tint", 1, 1, 1), B=macro)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.55), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    stone = m

    m = new_material("M_Prom_Gap")
    mel.connect_material_property(const3(m, 0.012, 0.012, 0.013), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.9}), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    mats["gap"] = m

    pt = {"Tex": t_pd, "Tex2": t_pd, "Nrm": t_pn}
    mats["field"] = new_mic("MI_Prom_PavingField", paving, {"TileSize": 240.0, "Rough": 0.6, "NormalStrength": 1.0},
                            {"Tint": (1.0, 1.0, 1.0)}, pt)
    # photoreal pass: the border band is granite setts (15 cm, offset courses, recessed joints), not stretched grey slabs
    mats["border"] = new_mic("MI_Prom_PavingBorder", paving, {"TileSize": 240.0, "Rough": 0.5, "NormalStrength": 1.0},
                             {"Tint": (0.78, 0.80, 0.84)}, {"Tex": t_std, "Tex2": t_std, "Nrm": t_stn})
    st = {"Tex": t_sd, "Tex2": t_sd}
    mats["tread"] = new_mic("MI_Prom_Tread", stone, {"TileSize": 160.0, "Rough": 0.55}, {"Tint": (1.06, 1.06, 1.06)}, st)
    mats["riser"] = new_mic("MI_Prom_Riser", stone, {"TileSize": 160.0, "Rough": 0.65}, {"Tint": (0.84, 0.84, 0.85)}, st)
    mats["edge"] = new_mic("MI_Prom_NosingStrip", stone, {"TileSize": 160.0, "Rough": 0.5}, {"Tint": (0.28, 0.28, 0.3)}, st)

    # --- the lit house material (see HOUSE_HLSL): base colour, roughness and specular come from the part id in uv.x
    m = new_material("M_Prom_House")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    uvn = node(m, unreal.MaterialExpressionTextureCoordinate)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    op = node(m, unreal.MaterialExpressionObjectPositionWS)
    nn = node(m, unreal.MaterialExpressionVertexNormalWS)
    base = custom(m, HOUSE_HLSL, 3, UV=uvn, WP=wp,
                  OP=op, Cam=node(m, unreal.MaterialExpressionCameraPositionWS),
                  N=nn)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    # fix job 177: the lit windows also feed emissive, so they glow in shade and at dusk (same lit mask as the base colour)
    mel.connect_material_property(custom(m, HOUSE_EMIT, 3, UV=uvn, WP=wp, OP=op, N=nn), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(custom(m, HOUSE_ROUGH, 1, UV=uvn), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(custom(m, HOUSE_SPEC, 1, UV=uvn), "", MP.MP_SPECULAR)
    mel.recompile_material(m)
    mats["house"] = m

    # --- trees and hedges: bark, masked two-sided leaf-sprig cards (recipe of out_park.py), garden ground materials
    gen_bark(os.path.join(SRC, "bark.png"))
    gen_leaf(os.path.join(SRC, "leaf_col.png"), os.path.join(SRC, "leaf_mask.png"))
    t_bark = import_tex("bark.png", "T_Prom_Bark")
    t_lc = import_tex("leaf_col.png", "T_Prom_LeafCol")
    t_lm = import_tex("leaf_mask.png", "T_Prom_LeafMask")
    mb = new_material("M_Prom_Bark")
    try:
        uvb = node(mb, unreal.MaterialExpressionTextureCoordinate, {"u_tiling": 2.0, "v_tiling": 1.0})
    except Exception as e:  # noqa: BLE001
        notes.append(f"bark tiling not set ({e})")
        uvb = node(mb, unreal.MaterialExpressionTextureCoordinate)
    tb = node(mb, unreal.MaterialExpressionTextureSample, {"texture": t_bark}, UVs=uvb)
    mel.connect_material_property(node(mb, unreal.MaterialExpressionMultiply, A=(tb, "RGB"), B=vparam(mb, "Tint", 1.0, 1.0, 1.0)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(mb, "Rough", 0.92), "", MP.MP_ROUGHNESS)
    mel.recompile_material(mb)
    mats["bark"] = mb
    ml = new_material("M_Prom_Leaf")
    ml.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    ml.set_editor_property("two_sided", True)
    uvl = node(ml, unreal.MaterialExpressionTextureCoordinate)
    tc = node(ml, unreal.MaterialExpressionTextureSample, {"texture": t_lc}, UVs=uvl)
    tm = node(ml, unreal.MaterialExpressionTextureSample, {"texture": t_lm}, UVs=uvl)
    bright = None
    try:
        rnd = node(ml, unreal.MaterialExpressionPerInstanceRandom)
        tint = node(ml, unreal.MaterialExpressionLinearInterpolate, A=vparam(ml, "TintA", 1.0, 1.0, 1.0),
                    B=vparam(ml, "TintB", 1.1, 1.1, 0.8), Alpha=rnd)
        fr = node(ml, unreal.MaterialExpressionFrac, Input=node(ml, unreal.MaterialExpressionMultiply, A=rnd, B=13.7))
        bright = node(ml, unreal.MaterialExpressionAdd, A=0.80, B=node(ml, unreal.MaterialExpressionMultiply, A=fr, B=0.42))
    except Exception as e:  # noqa: BLE001
        notes.append(f"leaf per-instance variation not built ({e})")
        tint = vparam(ml, "TintA", 1.0, 1.0, 1.0)
    lb = node(ml, unreal.MaterialExpressionMultiply, A=(tc, "RGB"), B=tint)
    if bright is not None:
        lb = node(ml, unreal.MaterialExpressionMultiply, A=lb, B=bright)
    mel.connect_material_property(lb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(tm, "R", MP.MP_OPACITY_MASK)
    mel.connect_material_property(node(ml, unreal.MaterialExpressionConstant, {"r": 0.72}), "", MP.MP_ROUGHNESS)
    try:
        ml.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        mel.connect_material_property(node(ml, unreal.MaterialExpressionMultiply, A=lb, B=0.6), "", MP.MP_SUBSURFACE_COLOR)
    except Exception as e:  # noqa: BLE001
        notes.append(f"two-sided foliage shading not set, default lit used ({e})")
    mel.recompile_material(ml)
    mats["leaf_tree"] = new_mic("MI_Prom_LeafTree", ml, None, {"TintA": (0.95, 1.05, 0.85), "TintB": (1.15, 1.15, 0.8)})
    mats["leaf_hedge"] = new_mic("MI_Prom_LeafHedge", ml, None, {"TintA": (0.62, 0.8, 0.62), "TintB": (0.85, 0.98, 0.65)})
    lawn = unreal.load_asset("/Game/Bay/MI_Bay_Lawn")
    mats["lawn"] = lawn or new_mic("MI_Prom_Lawn", stone, {"TileSize": 160.0, "Rough": 0.9}, {"Tint": (0.22, 0.45, 0.16)}, st)
    mats["hedgebase"] = new_mic("MI_Prom_HedgeBase", stone, {"TileSize": 160.0, "Rough": 0.95}, {"Tint": (0.15, 0.29, 0.10)}, st)
    # driveways and parking pads: pale concrete pavers (the paving master at half the slab size, lighter)
    mats["drive"] = new_mic("MI_Prom_Driveway", paving, {"TileSize": 120.0, "Rough": 0.66, "NormalStrength": 0.8},
                            {"Tint": (1.14, 1.12, 1.07)}, pt)
    return mats, notes


# ------------------------------------------------------------------ house shader (HLSL for the Custom node)
# The lit-window id, shared by the base-colour shader and the emissive one (fix job 177): one hash of the window's
# CENTRE in world space and its sill height, so a whole window lights, never half of one. The glass uv u (L.x) is cm
# from the window centre along the wall, but the house instances are turned and scaled, so the local offset is stepped
# back along the wall tangent by its WORLD length: the world-per-local scale is read from screen derivatives (the wall
# is planar, so it is the same over the whole window), which keeps the centre fixed across a pane on any house.
# Needs part, L, WP, N, hh, hh3 and curt (curtains) in scope.
HOUSE_LIT = """
    float2 wt = float2(-N.y, N.x);
    float wl = length(wt);
    wt = wl > 1e-4 ? wt / wl : float2(1.0, 0.0);
    float dxl = ddx(L.x);
    float dyl = ddy(L.x);
    float dxw = ddx(dot(WP.xy, wt));
    float dyw = ddy(dot(WP.xy, wt));
    float dl = abs(dxl) > abs(dyl) ? dxl : dyl;
    float dw = abs(dxl) > abs(dyl) ? dxw : dyw;
    float ws = abs(dl) > 1e-3 ? clamp(dw / dl, -2.0, 2.0) : 1.0;
    float2 wc = WP.xy - wt * (L.x * ws);
    float wid = H2(float2(floor(wc.x / 9.0) + floor(wc.y / 9.0) * 7.31, floor((WP.z - L.y) / 9.0)) + hh * 37.0);
    float lit = step(0.80, wid);
    float3 warm = lerp(float3(0.98, 0.60, 0.28), float3(1.0, 0.82, 0.55), hh3);
    float wsh = lerp(0.62, 1.0, smoothstep(0.0, 55.0, L.y)) * lerp(0.78, 1.0, smoothstep(0.0, 30.0, 140.0 - L.y));
    float3 glow = warm * wsh * lit * lerp(1.0, 0.55, curt);
"""

HOUSE_HLSL = """
#define H2(p) frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453)
float part = floor(UV.x / 4.0);
float2 L = float2(UV.x - 4.0 * part - 2.0, UV.y) * 1000.0;
float dist = length(WP - Cam);
float fd = saturate(1.0 - dist / 30000.0);
float fm = saturate(1.0 - dist / 120000.0);
float ft = saturate(1.0 - dist / 60000.0);
float hh = H2(OP.xy * 0.01);
float hh2 = frac(hh * 17.31 + 0.37);
float hh3 = frac(hh * 53.7 + 0.71);
float2 wq = frac(WP.xy / 2000.0) * 2000.0;
float top = step(0.7, abs(N.z));
float grain = H2(floor(L * 0.35 + part * 7.0));
float dirt = 0.5 + 0.5 * sin(L.x * 0.012 + hh * 40.0) * sin(L.y * 0.019 + hh2 * 40.0);
float3 rc = lerp(lerp(float3(0.14, 0.15, 0.16), float3(0.16, 0.18, 0.22), step(0.4, hh2)), float3(0.25, 0.25, 0.24), step(0.75, hh2));
float3 col = float3(0.5, 0.5, 0.5);
bool stone = abs(part - 10.0) < 0.5 || abs(part - 16.0) < 0.5;
if (part < 0.5)
{
    // stucco: whites and light greys, broad tone drift, a splash band over the plinth and rain
    // streaks under the sills (z 87 / 357) and under the floor band and eaves (z 268 / 538)
    float3 w0 = float3(0.76, 0.76, 0.75);
    float3 w1 = float3(0.67, 0.68, 0.68);
    float3 w2 = float3(0.72, 0.72, 0.71);
    float3 w3 = float3(0.80, 0.80, 0.79);
    float3 wc = lerp(lerp(w0, w1, step(0.25, hh)), lerp(w2, w3, step(0.75, hh)), step(0.5, hh));
    float k = (0.93 + 0.14 * grain * fd + 0.07 * (1.0 - fd) * 0.5) * (0.86 + 0.18 * dirt * fm + 0.09 * (1.0 - fm));
    k *= 0.95 + 0.10 * sin(L.x * 0.0021 + hh * 9.0) * sin(L.y * 0.0033 + hh2 * 7.0);
    k *= lerp(0.80, 1.0, smoothstep(60.0, 118.0, L.y));
    float sc_ = H2(float2(floor(L.x / 9.0), floor(hh * 31.0)));
    float sm = smoothstep(0.5, 0.95, sc_) * (0.6 + 0.4 * sin(L.x * 0.05 + hh * 20.0));
    float sz = 0.0;
    sz = max(sz, step(L.y, 87.0) * saturate(1.0 - (87.0 - L.y) / 70.0));
    sz = max(sz, step(L.y, 357.0) * saturate(1.0 - (357.0 - L.y) / 70.0));
    sz = max(sz, step(L.y, 268.0) * saturate(1.0 - (268.0 - L.y) / 95.0));
    sz = max(sz, step(L.y, 538.0) * saturate(1.0 - (538.0 - L.y) / 95.0));
    k *= 1.0 - 0.16 * sz * sm * fm;
    col = wc * k;
}
else if (part < 1.5)
{
    float row = floor(L.y / 35.0);
    float cell = floor(L.x / 70.0 + 0.5 * row);
    float br = 0.8 + 0.4 * H2(float2(cell, row));
    float mort = max(step(0.94, frac(L.y / 35.0)), step(0.96, frac(L.x / 70.0 + 0.5 * row)));
    col = float3(0.22, 0.22, 0.215) * lerp(1.0, br * (1.0 - 0.35 * mort), ft);
}
else if (part < 2.5)
{
    col = float3(0.80, 0.80, 0.78) * (0.93 + 0.07 * dirt);
}
else if (part < 3.5)
{
    // roof tiles: 26 cm courses with a shadow line under each, 22 cm tiles with per-tile shade and hue
    float row = floor(L.y / 26.0);
    float t = frac(L.y / 26.0);
    float u2 = L.x / 22.0 + 0.5 * row;
    float2 tid = float2(floor(u2), row);
    float tv = H2(frac(tid / 113.0) * 113.0);
    float th = H2(frac(tid / 71.0) * 71.0 + 5.3);
    float shade = lerp(0.52, 1.0, smoothstep(0.0, 0.4, t));
    float jt = 1.0 - 0.3 * step(0.92, frac(u2));
    float3 tc = rc * (0.8 + 0.4 * tv) * lerp(float3(0.94, 1.0, 1.06), float3(1.07, 1.0, 0.92), th);
    col = lerp(rc, tc * shade * jt, ft) * (0.9 + 0.15 * dirt) * 0.82;
}
else if (part < 4.5)
{
    // glass, uv in window cm (u across from the middle, v up from the sill): a sky reflection brighter at the top with
    // a soft sheen, a darker room behind, curtains a few cm back at both sides, shadow under the head and at the sill
    float hv = saturate(L.y / 140.0);
    float3 sky = lerp(float3(0.05, 0.065, 0.08), float3(0.15, 0.18, 0.22), hv);
    float sheen = 0.5 + 0.5 * sin((L.x + L.y * 0.6) * 0.035 + hh * 12.0);
    float3 g = lerp(float3(0.022, 0.025, 0.028), sky, 0.5 + 0.3 * sheen);
    float cw = 18.0 + 16.0 * hh3;
    float curt = step(60.0 - cw, abs(L.x));
    float folds = 0.82 + 0.18 * sin(abs(L.x) * 0.6);
    float3 cc = lerp(float3(0.56, 0.53, 0.46), float3(0.42, 0.44, 0.42), step(0.6, hh2)) * folds;
    g = lerp(g, cc * 0.55 + g * 0.45, curt);
""" + HOUSE_LIT + """
    g = lerp(g, warm * wsh * lerp(1.0, 0.55, curt), lit * 0.9);
    g *= lerp(0.55, 1.0, smoothstep(0.0, 18.0, 140.0 - L.y)) * lerp(0.7, 1.0, smoothstep(0.0, 9.0, L.y));
    col = g;
}
else if (part < 5.5)
{
    // shutters and doors: muted real paint (off-black, sage, slate blue, weathered grey, cream), slightly worn
    float pi_ = floor(hh3 * 5.0);
    float3 pc = float3(0.022, 0.022, 0.024);
    pc = lerp(pc, float3(0.20, 0.24, 0.17), step(0.5, pi_));
    pc = lerp(pc, float3(0.10, 0.14, 0.19), step(1.5, pi_));
    pc = lerp(pc, float3(0.26, 0.26, 0.24), step(2.5, pi_));
    pc = lerp(pc, float3(0.60, 0.56, 0.46), step(3.5, pi_));
    col = pc * (0.88 + 0.16 * dirt);
}
else if (part < 6.5)
{
    float j = max(step(0.97, frac(L.x / 60.0)), step(0.97, frac(L.y / 60.0)));
    col = float3(0.50, 0.47, 0.42) * (1.0 - 0.3 * j * ft) * (0.92 + 0.16 * grain * fd) * 0.82;
}
else if (part < 7.5)
{
    float2 cq = float2(floor(WP.x / 30.0) + floor(WP.z / 30.0) * 3.1, floor(WP.y / 30.0) + floor(WP.z / 30.0) * 5.7);
    col = float3(0.035, 0.10, 0.03) * (0.7 + 0.6 * lerp(0.5, H2(cq), fm)) * 0.82;
}
else if (part < 8.5)
{
    col = float3(0.055, 0.055, 0.055) * 0.82;
}
else if (part < 9.5)
{
    // sectional garage door, uv in cm (u across, v up from the floor): five 43 cm panels, each with a dark groove at
    // its foot and a lit lip above it, vertical boards in a pale composite grey (some houses an anthracite steel door)
    float pf = frac(L.y / 43.0);
    float gr_ = step(pf, 0.035);
    float lip = step(0.035, pf) * step(pf, 0.075);
    float bd = H2(float2(floor(L.x / 11.0), floor(hh * 23.0)));
    float wg = 0.9 + 0.1 * sin(L.y * 0.9 + bd * 6.0) * sin(L.x * 0.31 + bd * 3.0);
    float3 panel = float3(0.20, 0.21, 0.22) * (0.82 + 0.3 * bd) * wg;
    float3 steel = float3(0.055, 0.058, 0.062) * (0.95 + 0.08 * dirt);
    float3 dc = lerp(panel, steel, step(0.68, hh3));
    col = dc * (1.0 - 0.6 * gr_) * (1.0 + 0.25 * lip) * lerp(0.75, 1.0, smoothstep(0.0, 25.0, L.y));
}
else if (stone)
{
    // weathered grey-brown dressed stone, coursed in world space: 30 cm courses, 55 cm blocks; dirt and moss rise from
    // the foot of each face box (uv.v -50..50 on the sides), rain stains run down from the top; tops stay clean.
    // Part 16 (footings) is all foot.
    float cz = WP.z / 30.0;
    float row = floor(cz);
    float u = (wq.x + wq.y) * 0.7071 / 55.0 + 0.5 * row;
    float2 id = float2(floor(u), row);
    float bv = H2(frac(id / 97.0) * 97.0);
    float bt = H2(frac(id / 89.0) * 89.0 + 3.1);
    float sg = H2(floor(wq * 0.4 + frac(WP.z / 1000.0) * 77.0));
    float3 sc = float3(0.20, 0.20, 0.19) * (0.80 + 0.40 * bv);
    sc *= lerp(float3(0.96, 1.0, 1.05), float3(1.03, 1.0, 0.97), bt);
    float mort = max(step(0.92, frac(cz)), step(0.95, frac(u))) * (1.0 - top);
    col = lerp(sc, float3(0.10, 0.10, 0.095), mort * ft) * (0.92 + 0.16 * sg * fd);
    float tb = (part > 15.5) ? 0.0 : saturate((L.y + 50.0) / 100.0);
    tb = lerp(tb, 1.0, top);
    float mn = H2(floor(wq / 23.0) + floor(WP.z / 23.0) * 1.7);
    float moss = (1.0 - smoothstep(0.0, 0.42, tb)) * (0.55 + 0.45 * mn);
    float3 mc = lerp(float3(0.085, 0.075, 0.055), float3(0.055, 0.075, 0.032), mn);
    col = lerp(col, mc, moss * 0.85);
    float rs = smoothstep(0.6, 0.95, H2(float2(floor(u * 5.0), 7.0))) * smoothstep(0.55, 1.0, tb) * (1.0 - top);
    col *= 1.0 - 0.2 * rs * fd;
    col = lerp(col, col * float3(1.1, 1.08, 1.04), top);
}
else if (part < 11.5)
{
    // lane asphalt: fine aggregate speckle, broad patching, slightly lighter wheel tracks at +-110 cm
    float sp = H2(floor(wq / 3.0));
    float bl = 0.5 + 0.5 * sin(wq.x * 0.004 + 1.3) * sin(wq.y * 0.0031);
    float tq = (abs(L.x) - 110.0) / 45.0;
    float tr = exp(-tq * tq);
    col = float3(0.075, 0.075, 0.072) * (0.85 + 0.3 * lerp(0.5, sp, fd)) * (0.9 + 0.2 * bl) * (1.0 + 0.14 * tr);
}
else if (part < 12.5)
{
    // concrete kerb / edging: 100 cm units along the run
    float j = step(0.985, frac(L.y / 100.0));
    col = float3(0.36, 0.36, 0.35) * (1.0 - 0.35 * j * ft) * (0.9 + 0.12 * dirt) * (0.94 + 0.12 * grain * fd);
}
else if (part < 13.5)
{
    // driveway and path pavers: 20 x 10 cm in running bond along the run, per-paver shade
    float r = floor(L.x / 10.0);
    float pu = L.y / 20.0 + 0.5 * r;
    float2 pid = float2(floor(pu), r);
    float pv = H2(frac(pid / 97.0) * 97.0);
    float jn = max(step(0.92, frac(L.x / 10.0)), step(0.95, frac(pu)));
    float3 pc = float3(0.45, 0.45, 0.44) * (0.86 + 0.26 * pv);
    col = lerp(pc, float3(0.24, 0.24, 0.24), jn * ft) * (0.92 + 0.12 * dirt);
}
else if (part < 14.5)
{
    // mown lawn: alternating 50 cm mower stripes across the plot (light / dark, as the blades lie), a fine even sward
    // brighter and fresher than the hillside; only a faint grain and a very soft drift, so no coarse noise reads
    float stripe = step(0.5, frac(L.x / 100.0));
    float n1 = H2(floor(wq / 1.5));
    float n2 = 0.5 + 0.5 * sin(wq.x * 0.006 + 0.7) * sin(wq.y * 0.007 + 1.9);
    col = float3(0.09, 0.19, 0.045) * lerp(1.0, lerp(0.8, 1.2, stripe), saturate(ft * 1.5))
          * (0.97 + 0.06 * lerp(0.5, n1, fd)) * (0.96 + 0.06 * n2);
}
else if (part < 15.5)
{
    // bark mulch beds
    float m1 = H2(floor(wq / 2.5));
    float m2 = H2(floor(wq / 9.0) + 3.7);
    col = float3(0.095, 0.095, 0.10) * (0.7 + 0.5 * lerp(0.5, m1, fd)) * (0.85 + 0.3 * m2);
}
else if (part < 17.5)
{
    // soffit: dark stained boards along the eave, the shadow line under the roof
    float b = H2(float2(floor(L.y / 12.0), floor(hh * 17.0)));
    col = float3(0.10, 0.10, 0.10) * (0.85 + 0.3 * b);
}
else if (part < 18.5)
{
    col = float3(0.08, 0.08, 0.078) * (0.9 + 0.1 * dirt);
}
else
{
    // ridge and hip caps: the roof colour, darker
    col = rc * 0.48 * (0.9 + 0.15 * dirt);
}
return col;
"""

# The warm lit-window light as emissive (fix job 177): the glass branch of HOUSE_HLSL already tints lit windows in the
# base colour; this adds the same warm light to emissive so they still glow in shade and at dusk. Same HOUSE_LIT code,
# so the mask can never drift from the base colour's.
HOUSE_EMIT = """
#define H2(p) frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453)
float part = floor(UV.x / 4.0);
float2 L = float2(UV.x - 4.0 * part - 2.0, UV.y) * 1000.0;
float hh = H2(OP.xy * 0.01);
float hh3 = frac(hh * 53.7 + 0.71);
float3 e = float3(0.0, 0.0, 0.0);
if (part > 3.5 && part < 4.5)
{
    float curt = step(60.0 - (18.0 + 16.0 * hh3), abs(L.x));
""" + HOUSE_LIT + """
    e = glow * 1.05;
}
return e;
"""


HOUSE_ROUGH = """
float part = floor(UV.x / 4.0);
float r = 0.85;
if (part < 0.5) r = 0.85;
else if (part < 1.5) r = 0.88;
else if (part < 2.5) r = 0.6;
else if (part < 3.5) r = 0.7;
else if (part < 4.5) r = 0.05;
else if (part < 5.5) r = 0.5;
else if (part < 6.5) r = 0.75;
else if (part < 7.5) r = 0.9;
else if (part < 8.5) r = 0.55;
else if (part < 9.5) r = 0.45;
else if (part < 10.5) r = 0.88;
else if (part < 11.5) r = 0.85;
else if (part < 12.5) r = 0.8;
else if (part < 13.5) r = 0.75;
else if (part < 15.5) r = 0.95;
else if (part < 16.5) r = 0.92;
else if (part < 17.5) r = 0.8;
else if (part < 18.5) r = 0.4;
else r = 0.75;
return r;
"""
HOUSE_SPEC = """
float part = floor(UV.x / 4.0);
if (part > 3.5 && part < 4.5) return 0.9;
if (part > 13.5 && part < 15.5) return 0.3;
return 0.5;
"""


def sun_dir():
    try:
        for a in ea.get_all_level_actors():
            if a.get_class().get_name() == "DirectionalLight":
                f = unreal.MathLibrary.conv_rotator_to_vector(a.get_actor_rotation())
                return (-f.x, -f.y, -f.z)
    except Exception:  # noqa: BLE001
        pass
    return (0.919, -0.335, 0.208)


def custom(m, code, out_n, **ins):
    """A Custom (HLSL) node with named inputs (expressions or numbers)."""
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 3: unreal.CustomMaterialOutputType.CMOT_FLOAT3}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if not mel.connect_material_expressions(v, "", e, k):
            L.append(f"custom node: input {k} did not connect")
    return e


# ------------------------------------------------------------------ trees: textures, meshes, builder (from out_park.py)
def _png_buf(path, w, h, buf):
    raw = b"".join(b"\x00" + bytes(buf[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class Img:
    """w x h RGBA8 image, wraps at the edges (so every texture tiles)."""
    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.b = bytearray(w * h * 4)
        n = w * h
        self.b[0::4] = bytes([fill[0]]) * n
        self.b[1::4] = bytes([fill[1]]) * n
        self.b[2::4] = bytes([fill[2]]) * n
        self.b[3::4] = b"\xff" * n

    def put(self, x, y, r, g, b):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = 0 if r < 0 else (255 if r > 255 else int(r))
        bb[i + 1] = 0 if g < 0 else (255 if g > 255 else int(g))
        bb[i + 2] = 0 if b < 0 else (255 if b > 255 else int(b))

    def blend(self, x, y, r, g, b, a):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = int(bb[i] * (1 - a) + r * a)
        bb[i + 1] = int(bb[i + 1] * (1 - a) + g * a)
        bb[i + 2] = int(bb[i + 2] * (1 - a) + b * a)

    def get(self, x, y):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        return self.b[i], self.b[i + 1], self.b[i + 2]

    def save(self, path):
        _png_buf(path, self.w, self.h, self.b)


class TNoise:
    """Tileable value noise: cx x cy random cells over the unit square."""
    def __init__(self, rng, cx, cy):
        self.cx, self.cy = cx, cy
        self.g = [[rng.random() for _ in range(cx)] for _ in range(cy)]

    def at(self, u, v):
        fx, fy = (u % 1.0) * self.cx, (v % 1.0) * self.cy
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        x1, y1 = (x0 + 1) % self.cx, (y0 + 1) % self.cy
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _enc(f):
    """Linear 0..1 to an sRGB byte."""
    return int(255.0 * max(0.0, min(1.0, f)) ** (1.0 / 2.2) + 0.5)


def _need(path):
    return REGEN or not os.path.exists(path)

def gen_bark(path, seed=76, S=256):
    """Cool-grey bark with long vertical furrows, tiles; the trunk meshes carry the UVs."""
    if not _need(path):
        return
    rng = random.Random(seed)
    fur = TNoise(rng, 22, 3)
    det = TNoise(rng, 70, 9)
    pl = TNoise(rng, 7, 2)
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            r = 1.0 - abs(2.0 * fur.at(u, v) - 1.0)
            val = 0.30 + 0.70 * r ** 1.6
            d = 0.8 + 0.4 * det.at(u, v)
            p = 0.9 + 0.2 * pl.at(u, v)
            k = val * d * p * (0.92 + 0.16 * rng.random())
            im.put(x, y, 94 * k, 95 * k, 96 * k)
    im.save(path)

def gen_leaf(path_col, path_mask, seed=77, S=512):
    """One leaf sprig on a card: a curved main stem with leaf pairs, two side stems, a few extra leaves. Colour has
    per-leaf variation and a lighter midrib; the mask is white on leaves and stems, soft at the edges. Background
    colour is the mean leaf green so mip levels do not get dark fringes."""
    if not (_need(path_col) or _need(path_mask)):
        return
    rng = random.Random(seed)
    col = Img(S, S, (54, 84, 30))
    msk = Img(S, S, (0, 0, 0))

    def leaf(cx, cy, ang, ln, shade):
        wd = ln * rng.uniform(0.42, 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        base = (rng.uniform(40, 62), rng.uniform(70, 104), rng.uniform(22, 38))
        rad = int(ln * 0.62) + 3
        for py in range(int(cy) - rad, int(cy) + rad + 1):
            for px in range(int(cx) - rad, int(cx) + rad + 1):
                dx, dy = px - cx, py - cy
                u = dx * ca + dy * sa              # along the leaf, 0 at the stem end
                v = -dx * sa + dy * ca
                if u < -1.0 or u > ln + 1.0:
                    continue
                t = max(0.0, min(1.0, u / ln))
                hw = 0.5 * wd * math.sin(math.pi * t) ** 0.8
                cov = max(0.0, min(1.0, (hw - abs(v)) / 1.4 + 0.5))
                if cov <= 0.0:
                    continue
                side = 0.9 + 0.2 * (v / (hw + 1.0)) * 0.5
                k = shade * side * (1.0 + 0.5 * (1.0 if abs(v) < 1.4 else 0.0) * 0.5)
                rr, gg, bb = base[0] * k, base[1] * k, base[2] * k
                if abs(v) < 1.4:
                    rr, gg, bb = rr * 1.5 + 14, gg * 1.35 + 14, bb * 1.3 + 8
                i = ((py % S) * S + (px % S)) * 4
                old = msk.b[i]
                a = cov
                col.blend(px, py, rr, gg, bb, a)
                if cov * 255 > old:
                    msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = int(cov * 255)

    def stem(x0, y0, x1, y1, w):
        n = int(math.hypot(x1 - x0, y1 - y0))
        for s in range(n + 1):
            t = s / float(max(1, n))
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    if ox * ox + oy * oy <= w * w:
                        col.put(int(x) + ox, int(y) + oy, 60, 63, 60)
                        i = (((int(y) + oy) % S) * S + ((int(x) + ox) % S)) * 4
                        msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = 255

    def sprig(x0, y0, ang0, length, pairs, bend):
        x, y, a = x0, y0, ang0
        step = length / float(pairs)
        for k in range(pairs):
            nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            stem(x, y, nx, ny, 1)
            sz = 66 * (1.0 - 0.28 * k / float(pairs)) * rng.uniform(0.9, 1.15)
            for sgn in (-1, 1):
                leaf(nx, ny, a + sgn * rng.uniform(0.75, 1.1), sz, rng.uniform(0.85, 1.15))
            x, y, a = nx, ny, a + bend
        leaf(x, y, a, 70, rng.uniform(0.9, 1.15))

    sprig(S * 0.5, S * 0.96, -math.pi / 2 + 0.05, S * 0.80, 9, 0.035)
    sprig(S * 0.5 + 6, S * 0.60, -math.pi / 2 - 0.65, S * 0.36, 5, 0.06)
    sprig(S * 0.5 - 4, S * 0.44, -math.pi / 2 + 0.7, S * 0.34, 5, -0.06)
    for _ in range(14):
        leaf(rng.uniform(S * 0.12, S * 0.88), rng.uniform(S * 0.12, S * 0.9), rng.uniform(0, 2 * math.pi),
             rng.uniform(46, 66), rng.uniform(0.75, 1.05))
    col.save(path_col)
    msk.save(path_mask)

def build_mesh_c(name, verts, uvs, tris, centre_of):
    """A static mesh asset PD/name from raw triangles (recipe of build_mesh in bay_trees_detail.py, plus UVs).
    Every triangle is turned to face away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (PD, name)) or tools.create_asset(name, PD, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (PD, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar; rings [(z, radius)] bottom to top, smooth sides, seam vertices doubled for UVs
    (u round the bar 0..1, v along 0..vrep), flat top cap."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo)))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, uvs, tris


def leaf_cluster_data(seed, cards=18):
    """A ball of crossed leaf cards about 100 cm across: each card 42 cm, random facing, centres in a shell."""
    r_ = random.Random(seed)
    verts, uvs, tris = [], [], []
    for k in range(cards):
        for _ in range(20):
            d = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1) * 0.85)
            ln = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
            if ln > 1e-3:
                break
        rad = 31.0 * r_.uniform(0.18, 1.0) ** 0.7
        c = (d[0] / ln * rad, d[1] / ln * rad, d[2] / ln * rad)
        n = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1))
        nl = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        n = (n[0] / nl, n[1] / nl, n[2] / nl)
        up = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        t1 = (n[1] * up[2] - n[2] * up[1], n[2] * up[0] - n[0] * up[2], n[0] * up[1] - n[1] * up[0])
        tl = math.sqrt(t1[0] ** 2 + t1[1] ** 2 + t1[2] ** 2) or 1.0
        t1 = (t1[0] / tl, t1[1] / tl, t1[2] / tl)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        h = 21.0 * r_.uniform(0.92, 1.1)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        quv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        rot = r_.randrange(4)
        flip = r_.random() < 0.5
        b0 = len(verts)
        for q, (sx, sy) in enumerate(corners):
            verts.append((c[0] + (t1[0] * sx + t2[0] * sy) * h, c[1] + (t1[1] * sx + t2[1] * sy) * h,
                          c[2] + (t1[2] * sx + t2[2] * sy) * h))
            u, v = quv[(q + rot) % 4]
            uvs.append((1.0 - u if flip else u, v))
        tris.append((b0, b0 + 1, b0 + 2))
        tris.append((b0, b0 + 2, b0 + 3))
    return verts, uvs, tris


def make_meshes():
    out = {}
    z_axis = lambda c: (0.0, 0.0, c[2])         # noqa: E731
    origin = lambda c: (0.0, 0.0, 0.0)          # noqa: E731
    rho_trunk, rho_limb = 0.80, 0.62
    specs = (
        ("flare", "SM_PromTree_Flare", lambda: taper_data([(-50.0, 86.0), (-34.0, 62.0), (-8.0, 52.0), (50.0, 50.0)],
                                                         12, 1.0), z_axis),
        ("trunk", "SM_PromTree_Trunk", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_trunk) / 2 * 0.99),
                                                         (50.0, 50.0 * rho_trunk)], 12, 2.0), z_axis),
        ("limb", "SM_PromTree_Limb", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_limb) / 2 * 0.98),
                                                       (50.0, 50.0 * rho_limb)], 8, 1.0), z_axis),
        ("leafA", "SM_PromTree_LeafA", lambda: leaf_cluster_data(11), origin),
        ("leafB", "SM_PromTree_LeafB", lambda: leaf_cluster_data(29), origin),
    )
    for key, name, data, centre_of in specs:
        verts, uvs, tris = data()
        out[key] = build_mesh_c(name, verts, uvs, tris, centre_of)
        L.append("mesh %s: %d triangles" % (name, len(tris)))
    out["rho_trunk"], out["rho_limb"] = rho_trunk, rho_limb
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.add_simple_collisions(out["trunk"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        L.append("trunk has no collision (%s)" % e)
    return out

def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    """Limb pieces through pts, radius shrinking by rho per piece (the mesh tapers by the same ratio), each
    piece run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        bt.seg(key, p0, _lerp(p0, p1, 1.03), r, mesh, mat)
        r *= rho


def build_tree(bt, mats, meshes, x, y, g, rng, sp, H):
    """One tree with its foot at (x, y, g): root flare, forked leaning trunk, scaffold limbs with sub-limbs and
    twigs, and leaf clusters on the twigs and through the crown. Returns the number of leaf clusters."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    lean = H * rng.uniform(0.0, 0.025)
    fork_h = H * rng.uniform(*sp["fork"])
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.9, 1.1)
    bark = mats["bark"]
    # root flare and trunk
    kb = sp["bark"]
    bt.seg("flare_" + kb, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, meshes["flare"], bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(bt, "trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2

    clusters = []           # (x, y, z, scale)

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):                    # sub-limbs
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):               # twigs carrying the clusters
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    # fill the crown: clusters scattered through the shell of the ellipsoid, fewer underneath
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        lk = sp["leaf"]
        if "alt" in sp and rng.random() < sp["alt_share"]:
            lk = sp["alt"]
        bt.add("leaf_%s_%s" % (lk, tag), mesh, mats["leaf_" + lk],
               xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                     pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters)


# ------------------------------------------------------------------ generated house meshes
FLIP = True             # same winding convention as tower_city_bay.build_mesh

# part ids carried in uv.x (see HOUSE_HLSL)
(WALL, PLINTH, TRIM, TILE, GLASS, PAINT, PAVER, HEDGE, DARK, GDOOR, RSTONE, ASPHALT, KERB, DRIVE, MOWN, MULCH, RFOOT,
 SOFFIT, METAL, RIDGE) = range(20)


def build_mesh(name, verts, uvs, tris):
    path = f"{PD}/{name}"
    sm = unreal.load_asset(path) or tools.create_asset(name, PD, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class Geo:
    """Triangles with their own vertices (hard edges). Every face takes an outward `hint` normal; the winding is fixed to
    match it, so the order of the points never matters. uv.x = 4 * part + 2 + u / 1000 cm, uv.y = v / 1000 cm, where (u, v)
    follows the dominant axis of the hint: x faces (y, z), y faces (x, z), z faces (x, y); roof slopes (roof=ridge z) use
    (x, distance down the slope)."""
    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _uv(self, part, p, hint, roof):
        if isinstance(roof, tuple):                     # hip end ("x", ridge z, ridge half length): courses along y
            u, v = p[1], math.hypot(abs(p[0]) - roof[2], p[2] - roof[1])
        elif roof is not None:
            u, v = p[0], math.hypot(p[1], p[2] - roof)
        else:
            ax = max(range(3), key=lambda i: abs(hint[i]))
            u, v = ((p[1], p[2]), (p[0], p[2]), (p[0], p[1]))[ax]
        return (4.0 * part + 2.0 + u / 1000.0, v / 1000.0)

    def q(self, part, pts, hint, roof=None):
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts = [pts[0], pts[3], pts[2], pts[1]]
        i = len(self.v)
        for p in pts:
            self.v.append(p)
            self.uv.append(self._uv(part, p, hint, roof))
        self.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    def qu(self, part, pts, uvl, hint):
        """A quad with explicit (u, v) in cm (|u| < 1900)."""
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts, uvl = [pts[0], pts[3], pts[2], pts[1]], [uvl[0], uvl[3], uvl[2], uvl[1]]
        i = len(self.v)
        for p, (u, v) in zip(pts, uvl):
            self.v.append(p)
            self.uv.append((4.0 * part + 2.0 + u / 1000.0, v / 1000.0))
        self.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    def tri(self, part, pts, hint, roof=None):
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts = [pts[0], pts[2], pts[1]]
        i = len(self.v)
        for p in pts:
            self.v.append(p)
            self.uv.append(self._uv(part, p, hint, roof))
        self.t.append((i, i + 1, i + 2))

    def bx(self, part, x0, x1, y0, y1, z0, z1, skip=("-z",)):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        f = {"+x": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
             "-x": ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
             "+y": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
             "-y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
             "+z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
             "-z": ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))}
        for k, (pts, h) in f.items():
            if k not in skip:
                self.q(part, pts, h)

    def blob(self, part, cx, cy, cz, rx, rz):
        """A faceted shrub / tree crown: two rings of six, a point above and a point below."""
        ring = lambda z, r, ph: [(cx + r * math.cos(ph + k * math.pi / 3), cy + r * math.sin(ph + k * math.pi / 3), z) for k in range(6)]
        r1, r2 = ring(cz - 0.2 * rz, 0.95 * rx, 0.0), ring(cz + 0.4 * rz, 0.75 * rx, 0.3)
        bot, top = (cx, cy, cz - 0.75 * rz), (cx, cy, cz + 0.85 * rz)
        c = (cx, cy, cz)

        def out(*ps):
            return tuple(sum(p[i] for p in ps) / len(ps) - c[i] for i in range(3))
        for k in range(6):
            a, b = r1[k], r1[(k + 1) % 6]
            self.tri(part, [bot, a, b], out(bot, a, b))
            a2, b2 = r2[k], r2[(k + 1) % 6]
            self.q(part, [a, b, b2, a2], out(a, b, b2, a2))
            self.tri(part, [top, a2, b2], out(top, a2, b2))

    def build(self, name):
        return build_mesh(name, self.v, self.uv, self.t)


# Archetypes: (name, W (x, ridge direction), D (y), floors, features). Front (the door side) is local -y.
FH = 270.0                      # floor height
EAVE, SLAB = 60.0, 12.0         # eave overhang, roof slab thickness
ARCH = (
    ("a0", 700.0, 500.0, 1, ("canopy", "shutters", "chimney_l")),
    ("a1", 860.0, 580.0, 1, ("porch", "shutters", "chimney_r")),
    ("a2", 860.0, 600.0, 2, ("canopy", "shutters", "chimney_l")),
    ("a3", 1050.0, 680.0, 2, ("porch", "balcony", "chimney_r")),
    ("a4", 960.0, 640.0, 2, ("canopy", "balcony", "shutters", "chimney_l")),
)


def wall_face(g, axis, sign, c, s0, s1, z0, z1, openings, part=WALL):
    """A wall face on the plane axis = c, spanning s0..s1 (the other horizontal axis) and z0..z1, with rectangular openings
    [(h0, h1, zb0, zb1)] cut out. Pieces butt; the face normal is axis * sign."""
    xs = sorted({s0, s1} | {o[0] for o in openings} | {o[1] for o in openings})

    def face(sa, sb, za, zb):
        if axis == "y":
            pts, hint = [(sa, c, za), (sb, c, za), (sb, c, zb), (sa, c, zb)], (0, sign, 0)
        else:
            pts, hint = [(c, sa, za), (c, sb, za), (c, sb, zb), (c, sa, zb)], (sign, 0, 0)
        g.q(part, pts, hint)
    for xa, xb in zip(xs, xs[1:]):
        mid = (xa + xb) / 2
        z = z0
        for oz0, oz1 in sorted((o[2], o[3]) for o in openings if o[0] <= mid <= o[1]):
            if oz0 > z:
                face(xa, xb, z, oz0)
            z = max(z, oz1)
        if z < z1:
            face(xa, xb, z, z1)


def hbox(g, part, axis, h0, h1, c0, c1, z0, z1):
    """A box on a wall: horizontal range h0..h1 along the wall, depth range c0..c1 along the wall's normal axis."""
    if axis == "y":
        g.bx(part, h0, h1, c0, c1, z0, z1)
    else:
        g.bx(part, c0, c1, h0, h1, z0, z1)


def opening_detail(g, axis, sign, c, o, kind, shutters, wall_part=WALL, leaf_part=None):
    """Recessed reveal, glass (or door leaf) 10 cm back, white frame with mullions, sill and head trim, optional shutters."""
    h0, h1, z0, z1 = o
    R = 10.0 if kind != "door" else 12.0
    cd = c - sign * R

    def pl(h, ca, cb, za, zb):                      # a quad in the plane h = const spanning depth ca..cb
        return [(h, ca, za), (h, cb, za), (h, cb, zb), (h, ca, zb)] if axis == "y" else [(ca, h, za), (cb, h, za), (cb, h, zb), (ca, h, zb)]

    def fl(z, ca, cb, ha, hb):                      # a quad at height z
        return [(ha, ca, z), (hb, ca, z), (hb, cb, z), (ha, cb, z)] if axis == "y" else [(ca, ha, z), (ca, hb, z), (cb, hb, z), (cb, ha, z)]

    def nrm(h=0.0, n=0.0, z=0.0):
        return (h, n, z) if axis == "y" else (n, h, z)
    g.q(wall_part, pl(h0, c, cd, z0, z1), nrm(h=1.0))
    g.q(wall_part, pl(h1, c, cd, z0, z1), nrm(h=-1.0))
    g.q(wall_part, fl(z0, c, cd, h0, h1), nrm(z=1.0))
    g.q(wall_part, fl(z1, c, cd, h0, h1), nrm(z=-1.0))
    # glass or door leaf at the back of the reveal
    plane = ([(h0, cd, z0), (h1, cd, z0), (h1, cd, z1), (h0, cd, z1)] if axis == "y"
             else [(cd, h0, z0), (cd, h1, z0), (cd, h1, z1), (cd, h0, z1)])
    if kind == "door":
        g.q(leaf_part if leaf_part is not None else PAINT, plane, nrm(n=sign))
    else:                                           # glass: window-local uv for the shader (curtains, sky, shadows)
        hm = (h0 + h1) / 2.0
        g.qu(GLASS, plane, [(h0 - hm, 0.0), (h1 - hm, 0.0), (h1 - hm, z1 - z0), (h0 - hm, z1 - z0)], nrm(n=sign))
    d0, d1 = sorted((cd, cd + sign * 6.0))                                  # frame: 6 cm deep, in front of the glass
    fw = 6.0
    hbox(g, TRIM, axis, h0, h0 + fw, d0, d1, z0, z1)
    hbox(g, TRIM, axis, h1 - fw, h1, d0, d1, z0, z1)
    hbox(g, TRIM, axis, h0, h1, d0, d1, z1 - fw, z1)
    hbox(g, TRIM, axis, h0, h1, d0, d1, z0, z0 + fw)
    if kind == "win":
        hm, zm = (h0 + h1) / 2, (z0 + z1) / 2
        hbox(g, TRIM, axis, hm - 2.0, hm + 2.0, d0, d1, z0, z1)
        hbox(g, TRIM, axis, h0, h1, d0, d1, zm - 2.0, zm + 2.0)
    s0_, s1_ = sorted((c, c + sign * 8.0))
    hbox(g, TRIM, axis, h0 - 8.0, h1 + 8.0, s0_, s1_, z0 - 8.0, z0)             # sill
    t0_, t1_ = sorted((c, c + sign * 4.0))
    hbox(g, TRIM, axis, h0 - 6.0, h1 + 6.0, t0_, t1_, z1, z1 + 10.0)            # head
    if shutters and kind == "win":
        sh0, sh1 = sorted((c, c + sign * 3.0))
        hbox(g, PAINT, axis, h0 - 52.0, h0 - 5.0, sh0, sh1, z0, z1)
        hbox(g, PAINT, axis, h1 + 5.0, h1 + 52.0, sh0, sh1, z0, z1)


def make_house(name, W, D, floors, feats, hip=False):
    g = Geo()
    hx, hy = W / 2.0, D / 2.0
    WH = floors * FH
    base = -250.0
    # --- openings per face: ground floor z 95..235, first floor +FH; door on the front (-y)
    def win(h, f):
        return (h - 60.0, h + 60.0, f * FH + 95.0, f * FH + 235.0)
    front, back, side_r, side_l = [], [], [], []
    for f in range(floors):
        for h in (-0.3 * W, 0.3 * W):
            front.append(win(h, f))
        back.extend(win(h, f) for h in (-0.3 * W, 0.0, 0.3 * W))
        side_r.append(win(0.0, f))
        side_l.append(win(0.0, f))
    door = (-52.0, 52.0, 62.0, 245.0)
    front.append(door)
    balc = None
    if floors == 2:
        if "balcony" in feats:
            balc = (-55.0, 55.0, FH + 4.0, FH + 214.0)
            front.append(balc)
        else:
            front.append(win(0.0, 1))
    wall_face(g, "y", -1, -hy, -hx, hx, base, WH, front)
    wall_face(g, "y", 1, hy, -hx, hx, base, WH, back)
    wall_face(g, "x", 1, hx, -hy, hy, base, WH, side_r)
    wall_face(g, "x", -1, -hx, -hy, hy, base, WH, side_l)
    shut = "shutters" in feats
    for o in front:
        if o is door:
            opening_detail(g, "y", -1, -hy, o, "door", False)
        elif o is balc:
            opening_detail(g, "y", -1, -hy, o, "balc", False)
        else:
            opening_detail(g, "y", -1, -hy, o, "win", shut)
    for o in back:
        opening_detail(g, "y", 1, hy, o, "win", False)
    for o in side_r:
        opening_detail(g, "x", 1, hx, o, "win", False)
    for o in side_l:
        opening_detail(g, "x", -1, -hx, o, "win", False)
    # --- plinth (proud 4 cm), corner trim, floor band
    g.bx(PLINTH, -hx - 4, hx + 4, -hy - 4, hy + 4, base, 60.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = (hx - 14.0, hx + 3.0) if sx > 0 else (-hx - 3.0, -hx + 14.0)
            y0, y1 = (hy - 14.0, hy + 3.0) if sy > 0 else (-hy - 3.0, -hy + 14.0)
            g.bx(TRIM, x0, x1, y0, y1, 60.0, WH)
    if floors == 2 and balc is None:
        g.bx(TRIM, -hx - 3, hx + 3, -hy - 3, hy + 3, FH - 8.0, FH + 8.0)
    # --- roof: gable along x (or hipped), 60 cm eaves, 12 cm slab, dark stained soffit, 4 x 28 cm fascia, darker ridge
    HS = hy + EAVE
    ZE = WH + 4.0
    RZ = ZE + HS * 0.5
    X = hx + EAVE
    T = SLAB
    if hip:
        XH = X - HS                                                       # ridge half length (45 degree hips in plan)
        for sy in (-1, 1):
            g.q(TILE, [(-X, sy * HS, ZE), (X, sy * HS, ZE), (XH, 0.0, RZ), (-XH, 0.0, RZ)], (0, 0.5 * sy, 1), roof=RZ)
            g.q(SOFFIT, [(-X, sy * HS, ZE - T), (X, sy * HS, ZE - T), (XH, 0.0, RZ - T), (-XH, 0.0, RZ - T)], (0, -0.5 * sy, -1))
        for sx in (-1, 1):
            g.tri(TILE, [(sx * X, -HS, ZE), (sx * X, HS, ZE), (sx * XH, 0.0, RZ)], (0.5 * sx, 0, 1), roof=("x", RZ, XH))
            g.tri(SOFFIT, [(sx * X, -HS, ZE - T), (sx * X, HS, ZE - T), (sx * XH, 0.0, RZ - T)], (-0.5 * sx, 0, -1))
            for sy in (-1, 1):                                            # hip caps: a low ridge along each hip
                A, B = (sx * X, sy * HS, ZE), (sx * XH, 0.0, RZ)
                px, py = sy / math.sqrt(2.0), -sx / math.sqrt(2.0)
                for sg in (-1.0, 1.0):
                    w = 9.0 * sg
                    g.q(RIDGE, [(A[0] + px * w, A[1] + py * w, A[2] - 1.0), (B[0] + px * w, B[1] + py * w, B[2] - 1.0),
                                (B[0], B[1], B[2] + 6.0), (A[0], A[1], A[2] + 6.0)], (px * sg, py * sg, 1.0))
        g.bx(RIDGE, -XH, XH, -13.0, 13.0, RZ - 5.0, RZ + 9.0)
        for sx in (-1, 1):                                                # side fascias (front and back ones below)
            x0, x1 = sorted((sx * X, sx * (X + 4.0)))
            g.bx(TRIM, x0, x1, -HS, HS, ZE - 24.0, ZE + 4.0)
        fx = X + 4.0
    else:
        g.q(TILE, [(-X, HS, ZE), (X, HS, ZE), (X, 0.0, RZ), (-X, 0.0, RZ)], (0, 0.5, 1), roof=RZ)
        g.q(TILE, [(-X, -HS, ZE), (X, -HS, ZE), (X, 0.0, RZ), (-X, 0.0, RZ)], (0, -0.5, 1), roof=RZ)
        g.q(SOFFIT, [(-X, HS, ZE - T), (X, HS, ZE - T), (X, 0.0, RZ - T), (-X, 0.0, RZ - T)], (0, -0.5, -1))
        g.q(SOFFIT, [(-X, -HS, ZE - T), (X, -HS, ZE - T), (X, 0.0, RZ - T), (-X, 0.0, RZ - T)], (0, 0.5, -1))
        for sgn in (-1, 1):                                              # barge edges at both gable ends
            for sy in (-1, 1):
                g.q(TRIM, [(sgn * X, sy * HS, ZE - T), (sgn * X, 0.0, RZ - T), (sgn * X, 0.0, RZ), (sgn * X, sy * HS, ZE)], (sgn, 0, 0))
        g.bx(RIDGE, -X, X, -13.0, 13.0, RZ - 5.0, RZ + 9.0)
        apex = RZ - T - 2.0
        g.tri(WALL, [(hx, -hy, WH), (hx, hy, WH), (hx, 0.0, apex)], (1, 0, 0))
        g.tri(WALL, [(-hx, -hy, WH), (-hx, hy, WH), (-hx, 0.0, apex)], (-1, 0, 0))
        fx = X
    g.bx(TRIM, -fx, fx, HS, HS + 4.0, ZE - 24.0, ZE + 4.0)                # front and back fascia boards
    g.bx(TRIM, -fx, fx, -HS - 4.0, -HS, ZE - 24.0, ZE + 4.0)
    # --- gutters (12 x 12 cm, all eaves) and four downpipes with a swan neck to the gutter
    gx = X + 16.0 if hip else X
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (HS + 4.0), sy * (HS + 16.0)))
        g.bx(METAL, -gx, gx, y0, y1, ZE - 26.0, ZE - 14.0)
    if hip:
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (X + 4.0), sx * (X + 16.0)))
            g.bx(METAL, x0, x1, -HS - 4.0, HS + 4.0, ZE - 26.0, ZE - 14.0)
    for sy in (-1, 1):
        for sx in (-1, 1):
            px = sx * (hx - 18.0)
            y0, y1 = sorted((sy * (hy + 6.0), sy * (hy + 14.0)))
            g.bx(METAL, px - 4.0, px + 4.0, y0, y1, -6.0, ZE - 34.0)
            c0, c1 = sorted((sy * (hy + 6.0), sy * (HS + 10.0)))
            g.bx(METAL, px - 4.0, px + 4.0, c0, c1, ZE - 34.0, ZE - 26.0)
    # --- chimney
    cxp = (-0.28 if "chimney_l" in feats else 0.28) * W
    g.bx(PLINTH, cxp - 36, cxp + 36, hy * 0.25 - 36, hy * 0.25 + 36, WH, RZ + 110.0)
    g.bx(TRIM, cxp - 44, cxp + 44, hy * 0.25 - 44, hy * 0.25 + 44, RZ + 110.0, RZ + 122.0)
    # --- door: raised landing and step, canopy (and porch posts)
    g.bx(PAVER, -85.0, 85.0, -hy - 100.0, -hy - 4.0, base, 57.0)
    g.bx(PAVER, -105.0, 105.0, -hy - 150.0, -hy - 100.0, base, 28.0)
    if "canopy" in feats or "porch" in feats:
        dep = 105.0 if "porch" in feats else 80.0
        g.bx(TRIM, -115.0, 115.0, -hy - dep, -hy, 262.0, 274.0)
        g.bx(TILE, -125.0, 125.0, -hy - dep - 6.0, -hy, 274.0, 280.0)
    if "porch" in feats:
        for sx in (-1, 1):
            g.bx(TRIM, sx * 105.0 - 7, sx * 105.0 + 7, -hy - 99.0, -hy - 85.0, 57.0, 262.0)
    # --- balcony (first-floor door-window, slab, rail, balusters)
    if balc is not None:
        g.bx(TRIM, -135.0, 135.0, -hy - 95.0, -hy, FH - 16.0, FH - 2.0)
        for (x0, x1, y0, y1) in ((-135.0, 135.0, -hy - 95.0, -hy - 91.0), (-135.0, -131.0, -hy - 95.0, -hy), (131.0, 135.0, -hy - 95.0, -hy)):
            g.bx(DARK, x0, x1, y0, y1, FH + 96.0, FH + 104.0)
        for k in range(15):
            xb = -131.0 + k * 262.0 / 14
            g.bx(DARK, xb - 1.5, xb + 1.5, -hy - 94.0, -hy - 91.0, FH - 2.0, FH + 96.0)
        for sx in (-1, 1):
            for k in range(1, 5):
                yb = -hy - k * 19.0
                g.bx(DARK, sx * 133.0 - 1.5, sx * 133.0 + 1.5, yb - 1.5, yb + 1.5, FH - 2.0, FH + 96.0)
    return g.build("SM_Prom_House_" + name)


# ------------------------------------------------------------------ paving
BW = 60.0       # border band width
TB = 30.0       # cross band width
TS = 1200.0     # cross band spacing
PAVE_MESH = []


def make_slab(name="SM_Prom_Slab"):
    """A paving slab 100 x 100 cm, 4 cm thick, top at z 0; instances scale it in x / y only, so every top stays
    exactly where the old zero-thickness plane was and the edge now shows real stone thickness."""
    g = Geo()
    g.bx(PAVER, -50.0, 50.0, -50.0, 50.0, -4.0, 0.0)
    return g.build(name)


def pave_bank(bt, mats, axis, field_s, field_t, borders):
    """A paved strip: field slabs between cross bands over (along range field_s, lateral range field_t), plus border pieces
    [(s0, s1, t0, t1), ...]. axis 'x': along = x, lateral = y; axis 'y': along = y, lateral = x. All at PZ, butting."""
    if not PAVE_MESH:
        PAVE_MESH.append(make_slab())

    def put(key, s0, s1, t0, t1):
        if s1 - s0 < 0.5 or t1 - t0 < 0.5:
            return 0
        if axis == "x":
            cx, cy, sx, sy = (s0 + s1) / 2, (t0 + t1) / 2, s1 - s0, t1 - t0
        else:
            cx, cy, sx, sy = (t0 + t1) / 2, (s0 + s1) / 2, t1 - t0, s1 - s0
        bt.add("pave_" + key, PAVE_MESH[0], mats[key], xform(cx, cy, PZ, 0.0, sx / 100, sy / 100, 1.0), False)
        return 1
    n = 0
    for b in borders:
        n += put("border", *b)
    f0, f1 = field_s
    t0, t1 = field_t
    cuts = []
    p = f0 + TS * 0.5
    while p + TB < f1 - 300.0:
        cuts.append(p)
        p += TS
    s = f0
    for c in cuts:
        n += put("field", s, c, t0, t1)
        n += put("border", c, c + TB, t0, t1)
        s = c + TB
    n += put("field", s, f1, t0, t1)
    return n


def build_paving(bt, mats):
    n = 0
    # west deck: x 5600..6440 (coping 6440..6500), y -9900 .. 5660 field; the water-side border runs on to y 6440
    n += pave_bank(bt, mats, "y", (-9840.0, 5660.0), (5660.0, 6380.0), [
        (-9900.0, -9840.0, 5600.0, 6440.0),            # free-end cap
        (-9840.0, 5660.0, 5600.0, 5660.0),             # land-side border
        (-9840.0, 6440.0, 6380.0, 6440.0)])            # water-side border (also the north deck's east end)
    # north deck: y 5600..6440 (coping 6440..6500), x -3290 .. 6380 (the west deck's border closes the east end)
    n += pave_bank(bt, mats, "x", (-3230.0, 6380.0), (5660.0, 6380.0), [
        (-3290.0, -3230.0, 5600.0, 6440.0),            # west end cap
        (-3230.0, 5600.0, 5600.0, 5660.0),             # land-side border
        (-3230.0, 6380.0, 6380.0, 6440.0)])            # water-side border
    # north-west deck: x -3290..-2560 (coping -2560..-2500), y 6500 .. 30000
    n += pave_bank(bt, mats, "y", (6560.0, 29940.0), (-3230.0, -2620.0), [
        (6500.0, 6560.0, -3290.0, -2560.0), (29940.0, 30000.0, -3290.0, -2560.0),
        (6560.0, 29940.0, -3290.0, -3230.0), (6560.0, 29940.0, -2620.0, -2560.0)])
    # south deck: y -9900..-9060 (coping -9060..-9000), x 6500 .. 24000
    n += pave_bank(bt, mats, "x", (6560.0, 23940.0), (-9840.0, -9120.0), [
        (6500.0, 6560.0, -9900.0, -9060.0), (23940.0, 24000.0, -9900.0, -9060.0),
        (6560.0, 23940.0, -9900.0, -9840.0), (6560.0, 23940.0, -9120.0, -9060.0)])
    return n


# ------------------------------------------------------------------ steps
NOSE = 3.5      # nosing overhang past the riser
TREAD = 4.0     # tread slab thickness
RISER = 0.6     # riser plate thickness (proud of the block face)
GAP = 3.0       # shadow-gap strip height under the nosing


def sbox(bt, key, axis, mat, s0, s1, t0, t1, z0, z1, shadow=True):
    if axis == "x":
        bt.box(key, s0, s1, t0, t1, z0, z1, mat, shadow)
    else:
        bt.box(key, t0, t1, s0, s1, z0, z1, mat, shadow)


def build_steps(bt, mats):
    """Existing block steps (tower_city_bay.shore): two per bank, 80 cm deep, tops at DECK-33 and DECK-66, going down
    towards -along. Treads, nosings, riser plates and gap strips go on the blocks; nothing is moved or removed."""
    banks = (("west", "x", 5600.0, lambda k: (-9900.0, 5600.0), (-9900.0, 5600.0)),
             ("north", "y", 5600.0, lambda k: (-2500.0, 5600.0 - 80.0 * (k + 1)), (-3290.0, 5600.0)),
             ("south", "y", -9900.0, lambda k: (6500.0, 24000.0), (6500.0, 24000.0)))
    n = 0
    for name, axis, a_top, lat, lip in banks:
        for k in (0, 1):
            zt = DECK - 33.0 * (k + 1)
            a_hi, a_lo = a_top - 80.0 * k, a_top - 80.0 * (k + 1)
            t0, t1 = lat(k)
            below = (DECK - 66.0 + TREAD) if k == 0 else G
            sbox(bt, "step_nosing", axis, mats["edge"], a_lo - NOSE, a_lo, t0, t1, zt, zt + TREAD, False)
            sbox(bt, "step_tread", axis, mats["tread"], a_lo, a_hi, t0, t1, zt, zt + TREAD)
            sbox(bt, "step_riser", axis, mats["riser"], a_lo - RISER, a_lo, t0, t1, below - 1.0, zt - GAP)
            sbox(bt, "step_gap", axis, mats["gap"], a_lo - 0.1, a_lo, t0, t1, zt - GAP, zt)
            n += 4
        # the deck edge: nosing lip butting the paving border (same top), riser plate on the wall face, dark gap under it
        zt0 = DECK - 33.0 + TREAD                       # top of the first tread
        sbox(bt, "deck_nosing", axis, mats["edge"], a_top - NOSE, a_top, lip[0], lip[1], DECK - TREAD, PZ)
        r0, r1 = lip[0], lip[1]
        if name == "north":
            r0 = -2500.0                                    # no steps (and no block below the wall) west of x -2500
        sbox(bt, "deck_riser", axis, mats["riser"], a_top - RISER, a_top, r0, r1, zt0, DECK - TREAD - GAP)
        sbox(bt, "deck_gap", axis, mats["gap"], a_top - 0.1, a_top, lip[0], lip[1], DECK - TREAD - GAP, DECK - TREAD)
        n += 3
    return n


# ------------------------------------------------------------------ coast houses and their gardens
CITY_BOX = (-55330.0, -7330.0, -37500.0, 25500.0)       # city_plan.py: AXIS x range, COLS/ROWS y extent (future city grid)
MIN_SPACING = 2100.0                                     # cm between house anchors, so gardens do not overlap
TREE_SP = dict(crown=0.40, rz=0.32, fork=(0.28, 0.36), scaf=(4, 5), n=90, leaf="tree", bark="bark")
TERRAIN_LABEL = "bay_coast_terrain"


def read_house_sources(actors):
    srcs = [a for a in actors if a.get_actor_label().startswith(HOUSE_PREFIX)]
    out = []
    for a in srcs:
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append({"x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                            "sx": t.scale3d.x, "sy": t.scale3d.y, "sz": t.scale3d.z, "yaw": t.rotation.rotator().yaw})
    return srcs, out


class Ground:
    """Heights of the coast terrain mesh under (x, y): a complex line trace from above that skips everything else."""
    def __init__(self, ignore):
        self.world = unreal.EditorLevelLibrary.get_editor_world()
        self.ign = list(ignore)
        self.tt = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        self.cache = {}
        self.misses = 0

    def z(self, x, y):
        key = (round(x / 20.0), round(y / 20.0))
        if key in self.cache:
            return self.cache[key]
        out = None
        top = 60000.0
        for _ in range(8):
            res = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top), unreal.Vector(x, y, -20000.0), self.tt, True,
                                                         self.ign, unreal.DrawDebugTrace.NONE, True)
            hit = res[1] if isinstance(res, tuple) else res
            if hit is None:
                break
            t = hit.to_tuple()
            actor = t[9]
            if actor is not None and actor.get_actor_label() == TERRAIN_LABEL:
                out = t[4].z
                break
            if actor is None:
                break
            self.ign.append(actor)
        if out is None:
            self.misses += 1
        self.cache[key] = out
        return out


FILL = 90.0             # the garden is filled up towards the floor level by at most this; past it the lawn follows the slope
BERM = 200.0            # plot edges: grass bank this wide (also the outer trace line)
NSEG = 8                # intervals sampled along each plot edge
STEP_RISE, STEP_RUN = 17.0, 30.0
LANE_HALF, KERB_W, KERB_H = 225.0, 15.0, 12.0
DRIVE_HALF, PATH_HALF = 150.0, 60.0
PATH_REACH = 2500.0      # a gate path runs to a lane this close, else to its own drive
STATION = 150.0         # ribbon station spacing along lanes, drives and paths
LANE_LINK = 7000.0      # neighbouring houses closer than this (lane points) share a lane
HEAD_R = 550.0          # turning head at each lane end
BIG = ("a2", "a3", "a4")  # two-storey archetypes; about half of them get a garage
CAR_DIR = "/Game/Bay/CarsDetail"     # cars of bay_cars_detail.py, reused read-only (skipped if they are not there)
CAR_PAINTS = ("w", "k", "s", "b")


def puv(part, u, v):
    return (4.0 * part + 2.0 + u / 1000.0, v / 1000.0)


class RawMesh:
    """World-space quads with explicit uvs; winding fixed to an outward hint (same convention as Geo)."""
    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def quad(self, pts, uvs, hint):
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts, uvs = [pts[0], pts[3], pts[2], pts[1]], [uvs[0], uvs[3], uvs[2], uvs[1]]
        i = len(self.v)
        self.v.extend(pts)
        self.uv.extend(uvs)
        self.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    def poly(self, pts, uvs, hint):
        """A quad that may have collapsed to a triangle (coincident corners dropped) or to nothing."""
        kp = []
        for k in range(4):
            if all(_dot(_sub(pts[k], pts[j]), _sub(pts[k], pts[j])) > 1e-4 for j, _ in kp):
                kp.append((k, None))
        idx = [k for k, _ in kp]
        if len(idx) == 4:
            self.quad(pts, uvs, hint)
            return 1
        if len(idx) < 3:
            return 0
        P_, U_ = [pts[k] for k in idx], [uvs[k] for k in idx]
        n = _cross(_sub(P_[1], P_[0]), _sub(P_[2], P_[0]))
        if _dot(n, n) < 1e-6:
            return 0
        if _dot(n, hint) < 0:
            P_, U_ = [P_[0], P_[2], P_[1]], [U_[0], U_[2], U_[1]]
        i = len(self.v)
        self.v.extend(P_)
        self.uv.extend(U_)
        self.t.append((i, i + 1, i + 2))
        return 1


def guv(p):
    """Grass skirts and banks carry the terrain's own uv (x, y / 200 m, as tower_city_bay.py builds the coast mesh)."""
    return (p[0] / 20000.0, p[1] / 20000.0)


def make_block(name, part):
    """A 100 cm cube (bottom open), every face one part. RSTONE: retaining faces (moss and dirt rise from the foot of
    the box, clean top); RFOOT: footings below them (all foot)."""
    g = Geo()
    g.bx(part, -50.0, 50.0, -50.0, 50.0, -50.0, 50.0)
    return g.build(name)


def make_garage(name, ox, oy, side):
    """A single garage 3.2 x 6 m: door face on garage-local y = 0 looking -y, floor at z 0. The vertices are then moved
    by (ox, oy) so the mesh sits in its HOUSE's frame and is instanced at the house origin: the instance position (the
    shader's per-house hash) is the house's, so the walls take the house's render colour (WALL) and the roof its tile
    colour (TILE). A pitched roof like the house's (gable, ridge running back from the door, 1:2 pitch, 30 cm eaves,
    dark soffit, white fascia and barge boards, a ridge cap, a gutter on each eave), gable walls in the wall colour; a
    sectional door (GDOOR: five panels, wood or anthracite) in a 12 cm reveal with a white surround, a light over it, a
    side window on the outer side (`side`, local x sign), a plinth skirting. Walls run 150 cm below the floor so a
    slope never shows under them."""
    g = Geo()
    W, D, H, base = 320.0, 600.0, 262.0, -150.0
    hx = W / 2.0
    door = (-125.0, 125.0, 0.0, 215.0)
    win = (D / 2.0 - 55.0, D / 2.0 + 55.0, 110.0, 200.0)
    wall_face(g, "y", -1, 0.0, -hx, hx, base, H, [door], WALL)
    wall_face(g, "y", 1, D, -hx, hx, base, H, [], WALL)
    wall_face(g, "x", side, side * hx, 0.0, D, base, H + 10.0, [win], WALL)
    wall_face(g, "x", -side, -side * hx, 0.0, D, base, H + 10.0, [], WALL)
    opening_detail(g, "y", -1, 0.0, door, "door", False, wall_part=WALL, leaf_part=GDOOR)
    opening_detail(g, "x", side, side * hx, win, "win", False, wall_part=WALL)
    for sx in (-1, 1):                                                    # door surround: jambs and head, 6 cm proud
        j0, j1 = sorted((sx * 125.0, sx * 139.0))
        g.bx(TRIM, j0, j1, -6.0, 0.0, 0.0, 225.0)
    g.bx(TRIM, -139.0, 139.0, -6.0, 0.0, 225.0, 235.0)
    g.bx(METAL, -8.0, 8.0, -14.0, 0.0, 238.0, 256.0)                      # light over the door, frosted diffuser under it
    g.bx(TRIM, -6.0, 6.0, -12.0, -2.0, 236.0, 238.0, skip=())
    # --- pitched roof
    EV, T = 30.0, 10.0
    X = hx + EV
    ZE = H + 4.0
    RZ = ZE + X * 0.5
    Y0, Y1 = -EV, D + EV
    for sx in (-1, 1):
        g.q(TILE, [(sx * X, Y0, ZE), (sx * X, Y1, ZE), (0.0, Y1, RZ), (0.0, Y0, RZ)], (0.5 * sx, 0, 1), roof=("x", RZ, 0.0))
        g.q(SOFFIT, [(sx * X, Y0, ZE - T), (sx * X, Y1, ZE - T), (0.0, Y1, RZ - T), (0.0, Y0, RZ - T)], (-0.5 * sx, 0, -1))
        for yb, sy in ((Y0, -1), (Y1, 1)):                                # barge boards on both gable ends
            g.q(TRIM, [(sx * X, yb, ZE - T - 8.0), (0.0, yb, RZ - T - 8.0), (0.0, yb, RZ + 2.0), (sx * X, yb, ZE + 2.0)], (0, sy, 0))
            g.q(TRIM, [(sx * X, yb + sy * -0.5, ZE - T - 8.0), (0.0, yb + sy * -0.5, RZ - T - 8.0), (0.0, yb + sy * -0.5, RZ + 2.0),
                       (sx * X, yb + sy * -0.5, ZE + 2.0)], (0, -sy, 0))
        x0, x1 = sorted((sx * X, sx * (X + 4.0)))                         # eave fascia and gutter
        g.bx(TRIM, x0, x1, Y0, Y1, ZE - 24.0, ZE + 4.0)
        x0, x1 = sorted((sx * (X + 4.0), sx * (X + 16.0)))
        g.bx(METAL, x0, x1, Y0, Y1, ZE - 26.0, ZE - 14.0)
    g.bx(RIDGE, -11.0, 11.0, Y0, Y1, RZ - 5.0, RZ + 8.0)
    apex = RZ - T - 2.0
    g.tri(WALL, [(-hx, 0.0, H), (hx, 0.0, H), (0.0, 0.0, apex)], (0, -1, 0))  # gable walls
    g.tri(WALL, [(-hx, D, H), (hx, D, H), (0.0, D, apex)], (0, 1, 0))
    g.bx(PLINTH, -hx - 2.0, hx + 2.0, D - 2.0, D + 2.0, -20.0, 22.0)          # skirting on the back, sides and front
    g.bx(PLINTH, -hx - 2.0, -hx + 2.0, 2.0, D - 2.0, -20.0, 22.0)
    g.bx(PLINTH, hx - 2.0, hx + 2.0, 2.0, D - 2.0, -20.0, 22.0)
    g.bx(PLINTH, -hx - 2.0, -141.0, -2.0, 2.0, -20.0, 22.0)
    g.bx(PLINTH, 141.0, hx + 2.0, -2.0, 2.0, -20.0, 22.0)
    g.v = [(p[0] + ox, p[1] + oy, p[2]) for p in g.v]
    return g.build(name)


def grid_lines(a0, a1, specials, step):
    """Grid lines from a0 to a1 about `step` apart, with a line on every special value inside (bed, paving and house
    edges), uniform lines closer than 15 cm to a special dropped."""
    sp = sorted({v for v in specials if a0 + 1.0 < v < a1 - 1.0})
    n = max(1, int(math.ceil((a1 - a0) / step)))
    uni = [a0 + (a1 - a0) * k / n for k in range(1, n)]
    vals = sorted(set([a0, a1] + sp + [u for u in uni if all(abs(u - v) > 15.0 for v in sp)]))
    return vals


def make_basement(name, hx, hy, depth, exposed):
    """A walk-out basement storey in plinth stone round a house footprint (half sizes hx, hy, the house frame, floor at
    z 0): faces 16 cm proud of the house plinth from -depth up to the floor line, a stone cap ring at the floor line.
    exposed: per face (front -y, back, left -x, right) the mean height the face stands over the garden; a face showing
    110 cm or more gets two small windows high up, one showing a full storey (225 cm) a door at the garden level
    (not the front: the house door and landing are there)."""
    g = Geo()
    o = 16.0
    X, Y = hx + o, hy + o
    for nm, axis, sign, cc, s0, s1 in (("front", "y", -1, -Y, -X, X), ("back", "y", 1, Y, -X, X),
                                       ("left", "x", -1, -X, -Y, Y), ("right", "x", 1, X, -Y, Y)):
        e = exposed.get(nm, 0.0)
        ops, kinds = [], []
        if e >= 110.0:
            span = s1 - s0
            for h in (-0.3 * span, 0.3 * span):
                if nm == "front" and abs(h) < 165.0:
                    continue
                ops.append((h - 45.0, h + 45.0, -85.0, -25.0))
                kinds.append("win")
            if e >= 225.0 and nm != "front":
                zd = -e + 3.0
                ops.append((-45.0, 45.0, zd, zd + 205.0))
                kinds.append("door")
        wall_face(g, axis, sign, cc, s0, s1, -depth, 0.0, ops, PLINTH)
        for op, kd in zip(ops, kinds):
            opening_detail(g, axis, sign, cc, op, kd, False, wall_part=PLINTH)
    g.bx(PLINTH, -X - 2.0, X + 2.0, -Y - 2.0, -hy - 4.0, -6.0, 0.0)              # cap ring at the floor line
    g.bx(PLINTH, -X - 2.0, X + 2.0, hy + 4.0, Y + 2.0, -6.0, 0.0)
    g.bx(PLINTH, -X - 2.0, -hx - 4.0, -hy - 4.0, hy + 4.0, -6.0, 0.0)
    g.bx(PLINTH, hx + 4.0, X + 2.0, -hy - 4.0, hy + 4.0, -6.0, 0.0)
    return g.build(name)


def make_bin():
    """A wheelie bin 58 x 72 x 100 cm: painted body (the house paint palette, per bin), dark lid and handle."""
    g = Geo()
    g.bx(PAINT, -29.0, 29.0, -36.0, 36.0, 0.0, 98.0)
    g.bx(DARK, -31.0, 31.0, -38.0, 38.0, 98.0, 104.0)
    g.bx(DARK, -31.0, 31.0, 38.0, 43.0, 90.0, 97.0)
    return g.build("SM_Prom_Bin")


def make_planter():
    """A stone planter, 100 cm unit (scaled per use): 6 cm walls, bark mulch 8 cm under the rim."""
    g = Geo()
    for x0, x1, y0, y1 in ((-50.0, 50.0, -50.0, -44.0), (-50.0, 50.0, 44.0, 50.0), (-50.0, -44.0, -44.0, 44.0),
                           (44.0, 50.0, -44.0, 44.0)):
        g.bx(RSTONE, x0, x1, y0, y1, -50.0, 50.0)
    g.q(MULCH, [(-44.0, -44.0, 42.0), (44.0, -44.0, 42.0), (44.0, 44.0, 42.0), (-44.0, 44.0, 42.0)], (0, 0, 1))
    return g.build("SM_Prom_Planter")


def resample(poly, step):
    out = [poly[0]]
    for a, b in zip(poly, poly[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step)))
        for k in range(1, n + 1):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return out


def ribbon(gm, grs, gr, poly, prof, parts, z_up, skirt, st, key, cap=0.08, skip=None, gap=None, no_skirt=None, lift=False,
           skirt_gap=None):
    """A strip laid on the terrain along poly (world x, y). Every station (STATION apart) is traced at the centre and at
    the two edges; the top is z_up over the centre ground and follows the cross slope up to `cap` (a steeper uphill
    edge tucks under the terrain, a steeper downhill edge is covered by the grass skirt). prof: [(offset, left +, dz)]
    left to right, parts: the part of each span. A grass skirt (terrain material) runs from the two outer vertices
    down (or up) to the terrain `skirt` further out, so no slab edge shows. skip(pt): leave the station out;
    gap(pt): no kerb or skirt there (junctions); no_skirt(pt): no skirt to that outer point (inside a garden).
    lift: where the cross slope is steeper than the cap, raise the strip so its uphill edge stays on the ground instead
    of tucking under it (the full width always shows; the downhill edge's skirt covers the rise). skirt_gap(pt): no
    skirt quad touching that point (it would lie over a drive or path)."""
    pts = resample(poly, STATION)
    ow = (prof[0][0], prof[-1][0])
    half = max(abs(ow[0]), abs(ow[1]))
    sts, acc = [], 0.0
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
        if i:
            acc += math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        gc = gr.z(*p)
        if gc is None or (skip is not None and skip(p)):
            sts.append(None)
            continue
        gl, grr = gr.z(p[0] + nx * half, p[1] + ny * half), gr.z(p[0] - nx * half, p[1] - ny * half)
        sl = 0.0 if gl is None or grr is None else max(-cap, min(cap, (gl - grr) / (2.0 * half)))
        zc = gc + z_up
        if lift and gl is not None and grr is not None:
            zc += max(0.0, gl + z_up - (zc + sl * half), grr + z_up - (zc - sl * half))
        outs = []
        for o in ow:
            oo = o + math.copysign(skirt, o)
            q = (p[0] + nx * oo, p[1] + ny * oo)
            g = gr.z(*q) if skirt > 0.0 else None
            outs.append(None if g is None else (q[0], q[1], g + 1.0))
        sts.append((p, (nx, ny), acc, zc, sl, outs))

    def V0(s_, o, dz):
        return (s_[0][0] + s_[1][0] * o, s_[0][1] + s_[1][1] * o, s_[3] + o * s_[4] + dz)
    # kerb factor per station and side: 1 = full kerb, 0 = dropped flush with the surface. A kerb drops at junctions
    # (gap), at the ends of the run and next to a hole, so it ramps down over one station (a dropped-kerb return)
    # instead of stopping open-ended.
    kfs = []
    for i, s_ in enumerate(sts):
        if s_ is None:
            kfs.append(None)
            continue
        end = i == 0 or i == len(sts) - 1 or sts[i - 1] is None or sts[i + 1] is None
        kfs.append(tuple(0.0 if end or (gap is not None and gap(V0(s_, o, 0.0))) else 1.0 for o in (ow[0], ow[1])))

    def V(s_, o, dz, kf):
        return V0(s_, o, dz * (kf[0] if o > 0 else kf[1]))
    nq = 0
    for i in range(len(sts) - 1):
        s0, s1 = sts[i], sts[i + 1]
        if s0 is None or s1 is None:
            st["holes"] += 1
            continue
        k0, k1 = kfs[i], kfs[i + 1]
        for k in range(len(prof) - 1):
            (oa, da), (ob, db) = prof[k], prof[k + 1]
            part = parts[k]
            if abs(oa - ob) < 1e-3:
                sg = -1.0 if oa > 0 else 1.0                    # a kerb face looks at the middle of the lane
                hint = (s0[1][0] * sg, s0[1][1] * sg, 0.0)
            else:
                hint = (0.0, 0.0, 1.0)
            nq += gm.poly([V(s0, oa, da, k0), V(s0, ob, db, k0), V(s1, ob, db, k1), V(s1, oa, da, k1)],
                          [puv(part, oa, s0[2]), puv(part, ob, s0[2]), puv(part, ob, s1[2]), puv(part, oa, s1[2])], hint)
            if part == KERB and da != db and (k0[0 if oa > 0 else 1] < 1.0 or k1[0 if oa > 0 else 1] < 1.0):
                st["kerb_drops"] += 1
        for j, (o, dz) in enumerate((prof[0], prof[-1])):
            q0, q1 = s0[5][j], s1[5][j]
            if q0 is None or q1 is None:
                continue
            e0, e1 = V(s0, o, dz, k0), V(s1, o, dz, k1)
            if gap is not None and gap(e0):
                continue
            if skirt_gap is not None and any(skirt_gap(v) for v in (e0, e1, q0, q1)):
                continue
            if no_skirt is not None and (no_skirt(q0) or no_skirt(q1)):
                continue
            grs.quad([e0, e1, q1, q0], [guv(e0), guv(e1), guv(q1), guv(q0)], (0.0, 0.0, 1.0))
            st["skirts"] += 1
    st[key] += acc
    return nq


def turning_head(gm, gr, cx, cy, z_up=2.4):
    """A conformed asphalt disc at a lane end (0.6 cm under the lane top where they overlap), its lip turned down."""
    n = 16
    c0 = gr.z(cx, cy)
    if c0 is None:
        return 0

    def V(r, k, dz=0.0):
        a = 2.0 * math.pi * k / n
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        g = gr.z(px, py)
        return (px, py, (c0 if g is None else g) + z_up + dz), (r * math.cos(a), r * math.sin(a))
    rings = (0.0, HEAD_R * 0.5, HEAD_R)
    for i in range(2):
        for k in range(n):
            a, b, c, d = V(rings[i], k), V(rings[i], k + 1), V(rings[i + 1], k + 1), V(rings[i + 1], k)
            gm.quad([a[0], b[0], c[0], d[0]],
                    [puv(ASPHALT, *a[1]), puv(ASPHALT, *b[1]), puv(ASPHALT, *c[1]), puv(ASPHALT, *d[1])], (0.0, 0.0, 1.0))
    for k in range(n):
        a, b = V(HEAD_R, k), V(HEAD_R, k + 1)
        c, d = V(HEAD_R + 18.0, k + 1, -9.0), V(HEAD_R + 18.0, k, -9.0)
        gm.quad([a[0], b[0], c[0], d[0]], [puv(KERB, 0.0, 0.0), puv(KERB, 0.0, 30.0), puv(KERB, 18.0, 30.0), puv(KERB, 18.0, 0.0)],
                (0.0, 0.0, 1.0))
    return 1


def build_plot(bt, gm, grs, mats, meshes, rng, gr, x, y, ground, yaw, hx, hy, big, st):
    """The garden round one house, set into the slope. Returns a dict for the lane pass (floor level P over `ground`,
    the lane point, the drive and path, the garden rectangle, an optional car spot).

    Ground is traced along all four plot edges (on the edge and BERM further out) and under the house; the house floor
    sits at the MEDIAN height (never more than 260 cm under the highest sample). The garden is one draped surface
    (lz): the ground filled up towards the floor by at most FILL, so it is flat at the floor round the house and grades
    down as a sloping lawn past that; uphill it follows the slope up, so the terrain never shows through. Where the
    garden next to the house falls more than ~60 cm under the floor, the house gets a walk-out basement storey
    (plinth stone, small windows, a door where a full storey shows). Plot edges are grass banks; uphill a single
    retaining wall where the ground outside stands 40+ cm over the edge (at most 150 cm showing), downhill ONE low wall
    (at most 90 cm) where the edge stands 120+ cm over the ground outside. No stacked terraces. The driveway runs on
    the terrain beside the garden (from a parking pad or a garage down to the lane), laid flush by the lane pass."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ds = 1 if rng.random() < 0.5 else -1                       # driveway side (local x sign)
    garage = big and rng.random() < 0.55
    GW, GD = hx + 260.0, hx + 150.0                            # platform half width: plain side, driveway side
    XL, XR = (-GW, GD) if ds > 0 else (-GD, GW)
    GF, GB = hy + 420.0, hy + 260.0

    def wxy(lx, ly):
        return x + c * lx - s * ly, y + s * lx + c * ly

    def gz(lx, ly):
        w = gr.z(*wxy(lx, ly))
        return None if w is None else w - ground

    emap = {"front": (XL, XR, lambda a, o: (a, -GF - o), (0.0, -1.0)), "back": (XL, XR, lambda a, o: (a, GB + o), (0.0, 1.0)),
            "left": (-GF, GB, lambda a, o: (XL - o, a), (-1.0, 0.0)), "right": (-GF, GB, lambda a, o: (XR + o, a), (1.0, 0.0))}

    def eb(nm, a0, a1, o0, o1):
        """An edge-frame rectangle (along a0..a1, outward o0..o1) as local x0, x1, y0, y1."""
        f = emap[nm][2]
        p, q = f(a0, o0), f(a1, o1)
        return min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])

    prof, inner = {}, []
    for nm, (a0, a1, f, _) in emap.items():
        pts = []
        for i in range(NSEG + 1):
            a = a0 + (a1 - a0) * i / NSEG
            gl, go = gz(*f(a, 0.0)), gz(*f(a, BERM))
            pts.append((a, gl, go))
            if gl is not None:
                inner.append(gl)
        prof[nm] = pts
    for lx, ly in ((0.0, 0.0), (-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy)):
        g = gz(lx, ly)
        if g is not None:
            inner.append(g)
    if inner:
        srt = sorted(inner)
        P = 0.5 * (srt[(len(srt) - 1) // 2] + srt[len(srt) // 2])           # the median of the plot's ground
        P = max(P, srt[-1] - 260.0)
        st["rise"].append(P - srt[0])
    else:
        P = 0.0
    st["level"].append(P)

    def wz(lx, ly, z):
        wx, wy = wxy(lx, ly)
        return (wx, wy, ground + z)

    def lbox(key, x0, x1, y0, y1, z0, z1, mat, shadow=True, sm=CUBE):
        cx, cy = wxy((x0 + x1) / 2, (y0 + y1) / 2)
        bt.add(key, sm, mat, xform(cx, cy, ground + (z0 + z1) / 2, yaw, (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100), shadow)

    def lstone(x0, x1, y0, y1, z0, z1, face=115.0):
        """Stone: the top `face` cm is a weathered face box (moss and dirt at its foot), anything below a footing."""
        zf = max(z0, z1 - face)
        lbox("garden_stone", x0, x1, y0, y1, zf, z1, mats["house"], True, meshes["stone"])
        if zf - z0 > 1.0:
            lbox("garden_stonefoot", x0, x1, y0, y1, z0, zf, mats["house"], True, meshes["stonefoot"])

    lzc = {}

    def lz(lx, ly):
        """The garden surface (lawn top) at a local point: the ground filled up towards the floor level by at most FILL
        (so round the house it is flat at the floor level unless the ground falls away more), and never under the
        ground (uphill the lawn follows the slope up, so the terrain cannot show through it)."""
        k = (round(lx, 1), round(ly, 1))
        if k not in lzc:
            g = gz(lx, ly)
            lzc[k] = P - 2.5 if g is None else g + 3.0 + max(0.0, min(FILL, P - 5.5 - g))
        return lzc[k]

    nclump = [0]

    def clump(lx, ly, z, sc, key="hedge"):
        wx, wy = wxy(lx, ly)
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        bt.add("leaf_%s_%s" % (key, tag), mesh, mats["leaf_" + key],
               xform(wx, wy, ground + z, rng.uniform(0.0, 360.0), sc, sc * rng.uniform(0.9, 1.1), sc * rng.uniform(0.7, 0.95),
                     pitch=rng.uniform(-18.0, 18.0), roll=rng.uniform(-18.0, 18.0)))
        nclump[0] += 1

    # --- walk-out basement: where the garden next to the house falls more than ~60 cm under the floor, the house wall
    # carries on down as a basement storey of plinth stone (16 cm proud of the house plinth, a stone cap at the floor
    # line), with two small windows on each exposed face and a door where a full storey shows
    exp = {}
    for nm, pts_ in (("front", [(t * hx, -hy - 46.0) for t in (-0.8, -0.4, 0.0, 0.4, 0.8)]),
                     ("back", [(t * hx, hy + 46.0) for t in (-0.8, -0.4, 0.0, 0.4, 0.8)]),
                     ("left", [(-hx - 46.0, t * hy) for t in (-0.8, -0.4, 0.0, 0.4, 0.8)]),
                     ("right", [(hx + 46.0, t * hy) for t in (-0.8, -0.4, 0.0, 0.4, 0.8)])):
        lv = [lz(*q) for q in pts_]
        exp[nm] = (P - sum(lv) / len(lv), P - min(lv))
    emax = max(e[1] for e in exp.values())
    HR = 4.0
    if emax > 60.0:
        HR = 16.0
        depth = 10.0 * math.ceil((emax + 60.0) / 10.0)
        bi = st["basements"]
        bm = make_basement("SM_Prom_Basement_%d" % bi, hx, hy, depth, {k: v[0] for k, v in exp.items()})
        bt.add("basement_%d" % bi, bm, mats["house"], xform(x, y, ground + P, yaw), True)
        st["basements"] += 1
        st["basement_h"].append(emax)
    HX, HY = hx + HR, hy + HR

    # --- the garden surface: one draped grid (about 80 cm cells, lines on every bed, paving and house edge) over the
    # plot. Lawn (MOWN) on lz, bark mulch 1.5 cm over it, pavers (forecourt, door apron, inner gate path, bin pad)
    # 3 cm over it; a vertical edge face (concrete edging / soil edge) wherever two of them meet, so every edge is cut
    # clean and nothing shows through. Under the house: nothing.
    b0, b1 = sorted((ds * (hx + 18.0), ds * (hx + 88.0)))
    xs = grid_lines(XL, XR, (-HX, HX, -hx, hx, -110.0, 110.0, -70.0, 70.0, b0, b1), 80.0)
    ys = grid_lines(-GF, GB, (-HY, HY, -hy - 110.0, -hy - 260.0, hy - 175.0, hy - 25.0), 80.0)

    def kind(cx, cy):
        if abs(cx) < HX and abs(cy) < HY:
            return None
        if -hy - 110.0 < cy < -HY and abs(cx) < 110.0:
            return DRIVE                                    # door apron
        if -hy - 110.0 < cy < -HY and 110.0 < abs(cx) < hx:
            return MULCH                                    # beds along the house front
        if -hy - 260.0 < cy < -hy - 110.0 and abs(cx) < hx:
            return DRIVE                                    # forecourt
        if cy < -hy - 260.0 and abs(cx) < 70.0:
            return DRIVE                                    # path to the gate
        return MOWN
    offs = {MOWN: 0.0, MULCH: 1.5, DRIVE: 3.0}
    nx_, ny_ = len(xs) - 1, len(ys) - 1
    zv = {(i, j): lz(xs[i], ys[j]) for i in range(nx_ + 1) for j in range(ny_ + 1)}
    K = {}
    for i in range(nx_):
        for j in range(ny_):
            k = kind(0.5 * (xs[i] + xs[i + 1]), 0.5 * (ys[j] + ys[j + 1]))
            K[i, j] = k
            if k is None:
                continue
            o = offs[k]
            cn = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            gm.quad([wz(xs[a], ys[b], zv[a, b] + o) for a, b in cn], [puv(k, xs[a], ys[b]) for a, b in cn], (0.0, 0.0, 1.0))
            st["lawn_cells" if k == MOWN else "pave_cells" if k == DRIVE else "bed_cells"] += 1
    for i in range(nx_):
        for j in range(ny_):
            for di, dj in ((1, 0), (0, 1)):
                ni, nj = i + di, j + dj
                if (ni, nj) not in K:
                    continue
                ka, kb = K[i, j], K[ni, nj]
                if ka is None or kb is None or ka == kb:
                    continue
                v1, v2 = ((i + 1, j), (i + 1, j + 1)) if di else ((i, j + 1), (i + 1, j + 1))
                lo, hi = sorted((offs[ka], offs[kb]))
                sg = 1.0 if offs[kb] < offs[ka] else -1.0       # the face looks at the lower side
                hx_, hy_ = di * sg, dj * sg
                part = KERB if DRIVE in (ka, kb) else MULCH
                al = (lambda v: ys[v[1]]) if di else (lambda v: xs[v[0]])
                gm.quad([wz(xs[v1[0]], ys[v1[1]], zv[v1] + lo), wz(xs[v2[0]], ys[v2[1]], zv[v2] + lo),
                         wz(xs[v2[0]], ys[v2[1]], zv[v2] + hi), wz(xs[v1[0]], ys[v1[1]], zv[v1] + hi)],
                        [puv(part, al(v1), 0.0), puv(part, al(v2), 0.0), puv(part, al(v2), hi - lo), puv(part, al(v1), hi - lo)],
                        (c * hx_ - s * hy_, s * hx_ + c * hy_, 0.0))
                st["edgings"] += 1

    # --- gate stair (the ONLY stair generator in the gardens; the house mesh carries the door landing and step):
    # a 30 cm landing at the gate level across the gate zone (|x| < 110), then a flight down until the next tread would
    # meet the ground (the bottom one sits half a rise or more over it). Every step is a SOLID weathered-stone block
    # from below the lowest ground under it up to a 4 cm tread slab with a 3 cm nosing; cheek walls 37 cm wide (to the
    # edge of the gate zone) run the full height on both sides, stepped 25 cm over each tread. NOTHING is emitted here:
    # the parts are queued and laid by the lane pass only if a landing path from the bottom tread can be laid; if not,
    # the gate zone gets its grass bank instead.
    top = lz(0.0, -GF) + 3.0
    gate_ops = []
    gl_ = [v for v in (gz(lx, -GF - 15.0) for lx in (-110.0, 0.0, 110.0)) if v is not None] or [top - 30.0]
    gate_ops.append((lstone, (-110.0, 110.0, -GF - 30.0, -GF, min(gl_) - 80.0, top - 4.0)))
    gate_ops.append((lbox, ("garden_steps", -110.0, 110.0, -GF - 33.0, -GF, top - 4.0, top, mats["tread"])))
    y_land = -GF - 30.0
    zt, k = top, 0
    while True:
        if k >= 60:
            st["stair_capped"] += 1
            break
        yk0, yk1 = y_land - STEP_RUN * (k + 1), y_land - STEP_RUN * k
        gk = [v for v in [gz(lx, (yk0 + yk1) / 2) for lx in (0.0, -73.0, 73.0, -110.0, 110.0)] +
              [gz(0.0, yk0), gz(0.0, yk1)] if v is not None]
        if not gk or zt - STEP_RISE - max(gk) < STEP_RISE * 0.5:
            break
        zt -= STEP_RISE
        zb = min(gk) - 80.0
        gate_ops.append((lstone, (-73.0, 73.0, yk0, yk1, zb, zt - 4.0)))
        gate_ops.append((lbox, ("garden_steps", -73.0, 73.0, yk0 - 3.0, yk1, zt - 4.0, zt, mats["tread"])))
        for sx in (-1, 1):
            c0, c1 = sorted((sx * 73.0, sx * 110.0))
            gate_ops.append((lstone, (c0, c1, yk0, yk1, zb, zt + 25.0)))
        k += 1
    foot = y_land - STEP_RUN * k
    gate_banks = []
    stair_steps = k

    # --- plot edges, per grid segment: a grass bank (the terrain's material) from the garden edge to the ground BERM
    # out. Uphill, where the ground out there stands more than 40 cm over the garden edge, a single weathered-stone
    # retaining wall (at most 150 cm showing) holds the slope and the bank climbs on from its top. Downhill, where the
    # edge stands more than 120 cm over the ground out there, ONE low wall (at most 90 cm) and a bank below it.
    edges = (("front", [(xv, -GF) for xv in xs], [K[i, 0] for i in range(nx_)], (0.0, -1.0)),
             ("back", [(xv, GB) for xv in xs], [K[i, ny_ - 1] for i in range(nx_)], (0.0, 1.0)),
             ("left", [(XL, yv) for yv in ys], [K[0, j] for j in range(ny_)], (-1.0, 0.0)),
             ("right", [(XR, yv) for yv in ys], [K[nx_ - 1, j] for j in range(ny_)], (1.0, 0.0)))
    endw, ends = {}, {}
    front_ext = 0.0
    for nm, vs, ks, (ox, oy) in edges:
        zE = [lz(*v) for v in vs]
        gO = [gz(v[0] + ox * BERM, v[1] + oy * BERM) for v in vs]
        prev = None
        for t in range(len(vs) - 1):
            o = offs[ks[t]] if ks[t] is not None else 0.0
            (ax, ay), (bx_, by_) = vs[t], vs[t + 1]
            za, zb_ = zE[t] + o, zE[t + 1] + o
            ga, gb = gO[t], gO[t + 1]
            if ga is None or gb is None:
                continue
            r = 0.5 * (ga + gb) - 0.5 * (za + zb_)
            stair_zone = nm == "front" and abs(0.5 * (ax + bx_)) < 110.0
            ha = hb = 0.0
            wall = None
            if r > 40.0 and not stair_zone:
                wall = "up"
                ha, hb = (min(150.0, max(0.0, gv - zv_ - 10.0)) for gv, zv_ in ((ga, za), (gb, zb_)))
            elif r < -120.0 and not stair_zone:
                wall = "down"
                ha, hb = (-min(90.0, max(0.0, zv_ - gv - 60.0)) for gv, zv_ in ((ga, za), (gb, zb_)))
            if wall and wall != prev:
                st["wall_up_runs" if wall == "up" else "terrace_runs"] += 1
            prev = wall
            off = 30.0 if wall else 0.0
            e0 = wz(ax + ox * off, ay + oy * off, za + ha)
            e1 = wz(bx_ + ox * off, by_ + oy * off, zb_ + hb)
            if wall:
                x0, x1 = sorted((ax, bx_, ax + ox * 30.0, bx_ + ox * 30.0))[::3]
                y0, y1 = sorted((ay, by_, ay + oy * 30.0, by_ + oy * 30.0))[::3]
                if wall == "up":
                    lstone(x0, x1, y0, y1, min(za, zb_) - 25.0, max(za + ha, zb_ + hb))
                    st["wall_up_h"].append(max(ha, hb))
                    st["wall_up"] += 1
                else:
                    lstone(x0, x1, y0, y1, min(za + ha, zb_ + hb) - 40.0, max(za, zb_) + 3.0)
                    st["wall_down_h"].append(-min(ha, hb))
                    st["terraces"] += 1
                if nm == "front":
                    front_ext = 30.0
                if t == 0:
                    endw[(nm, 0)] = True
                if t == len(vs) - 2:
                    endw[(nm, 1)] = True
            q0 = wz(ax + ox * BERM, ay + oy * BERM, ga + 1.0)
            q1 = wz(bx_ + ox * BERM, by_ + oy * BERM, gb + 1.0)
            if stair_zone:
                gate_banks.append([e0, e1, q1, q0])          # laid only if the gate stair is not
                continue
            grs.quad([e0, e1, q1, q0], [guv(e0), guv(e1), guv(q1), guv(q0)], (0.0, 0.0, 1.0))
            st["banks"] += 1
        ends[nm] = ((vs[0], zE[0] + (offs[ks[0]] if ks[0] is not None else 0.0), gO[0]),
                    (vs[-1], zE[-1] + (offs[ks[-1]] if ks[-1] is not None else 0.0), gO[-1]))
    # bank corners where neither edge at the corner has a wall there
    for e_a, ia, e_b, ib in (("front", 0, "left", 0), ("front", 1, "right", 0), ("back", 0, "left", 1), ("back", 1, "right", 1)):
        if endw.get((e_a, ia)) or endw.get((e_b, ib)):
            continue
        (cl, zc, ga), (_, _, gb) = ends[e_a][ia], ends[e_b][ib]
        oa = {"front": (0.0, -1.0), "back": (0.0, 1.0)}[e_a]
        ob = {"left": (-1.0, 0.0), "right": (1.0, 0.0)}[e_b]
        dl = (cl[0] + BERM * (oa[0] + ob[0]), cl[1] + BERM * (oa[1] + ob[1]))
        gd = gz(*dl)
        if ga is None or gb is None or gd is None:
            continue
        cp = wz(cl[0], cl[1], zc)
        qa = wz(cl[0] + BERM * oa[0], cl[1] + BERM * oa[1], ga + 1.0)
        qb = wz(cl[0] + BERM * ob[0], cl[1] + BERM * ob[1], gb + 1.0)
        qd = wz(dl[0], dl[1], gd + 1.0)
        grs.quad([cp, qa, qd, qb], [guv(cp), guv(qa), guv(qd), guv(qb)], (0.0, 0.0, 1.0))
        st["banks"] += 1

    # --- front: shrubs in the beds along the house front, two stone planters on the forecourt, a low weathered-stone
    # front wall with a gate and gate posts, stepping with the garden
    for bx0, bx1 in ((-hx, -110.0), (110.0, hx)):
        st["beds"] += 1
        n = max(1, int((bx1 - bx0) // 55.0))
        for q in range(n):
            bxq = bx0 + (q + 0.5) * (bx1 - bx0) / n
            yq = -hy - 40.0 + rng.uniform(-10, 10)
            wx, wy = wxy(bxq, yq)
            if RWK.rw_keepout(wx, wy):
                st["keepout_skipped"] += 1            # job 347: no planting inside the River Walk keep-out
            else:
                clump(bxq, yq, lz(bxq, yq) + rng.uniform(22.0, 44.0), rng.uniform(0.55, 0.8), "tree")
            if q % 2:
                yq = -hy - 85.0 + rng.uniform(-8, 8)
                wx, wy = wxy(bxq, yq)
                if RWK.rw_keepout(wx, wy):
                    st["keepout_skipped"] += 1        # job 347: no planting inside the River Walk keep-out
                else:
                    clump(bxq, yq, lz(bxq, yq) + rng.uniform(12.0, 26.0), rng.uniform(0.42, 0.6), "hedge")
    for sx in (-1, 1):
        plx = sx * max(170.0, hx * 0.6)
        pz = lz(plx, -hy - 185.0) + 3.0
        px_, py_ = wxy(plx, -hy - 185.0)
        bt.add("planter", meshes["planter"], mats["house"], xform(px_, py_, ground + pz + 27.5, yaw, 0.6, 0.6, 0.55), True)
        if RWK.rw_keepout(px_, py_):
            st["keepout_skipped"] += 1                # job 347: no planting inside the River Walk keep-out
        else:
            clump(plx, -hy - 185.0, pz + 62.0, rng.uniform(0.5, 0.62), "tree")
        st["planters"] += 1

    def seg_run(a0, a1, step=100.0):
        n = max(1, int(math.ceil((a1 - a0) / step)))
        return [(a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n) for k in range(n)]
    for o0, o1 in ((XL, -80.0), (80.0, XR)):
        for s0, s1 in seg_run(o0, o1):
            zz = [lz(s0, -GF + 14.0), lz(s1, -GF + 14.0)]
            lstone(s0, s1, -GF + 2.0, -GF + 26.0, min(zz) - 25.0, max(zz) + 72.0)
    for px in (-80.0, 80.0):
        zp = lz(px, -GF + 15.0)
        lstone(px - 15.0, px + 15.0, -GF, -GF + 30.0, zp - 25.0, zp + 95.0)

    # --- hedges on the two sides and the back, stepping with the garden: base blocks, leaf clumps on top and both faces
    for (x0, x1, y0, y1, along_x) in ((XL + 2.0, XL + 58.0, -GF + 30.0, GB - 2.0, False),
                                      (XR - 58.0, XR - 2.0, -GF + 30.0, GB - 2.0, False),
                                      (XL + 58.0, XR - 58.0, GB - 58.0, GB - 2.0, True)):
        a0, a1 = (x0, x1) if along_x else (y0, y1)
        for s0, s1 in seg_run(a0, a1):
            r_ = (s0, s1, y0, y1) if along_x else (x0, x1, s0, s1)
            zz = [lz(r_[0], r_[2]), lz(r_[1], r_[2]), lz(r_[0], r_[3]), lz(r_[1], r_[3])]
            lbox("garden_hedge_base", r_[0], r_[1], r_[2], r_[3], min(zz) - 20.0, max(zz) + 62.0, mats["hedgebase"])
        ln = a1 - a0
        n = int(ln // 46.0) + 1
        for i in range(n):
            t = i / float(max(1, n - 1))
            for off, dz, sc in ((0.0, 78.0, rng.uniform(1.0, 1.25)), (-26.0, 34.0, rng.uniform(0.8, 1.0)),
                                (26.0, 34.0, rng.uniform(0.8, 1.0))):
                px, py = (a0 + ln * t, (y0 + y1) / 2 + off) if along_x else ((x0 + x1) / 2 + off, a0 + ln * t)
                wx, wy = wxy(px, py)
                if RWK.rw_keepout(wx, wy):
                    st["keepout_skipped"] += 1        # job 347: no planting inside the River Walk keep-out
                else:
                    clump(px, py, lz(px, py) + dz + rng.uniform(-6, 6), sc)

    # --- bins on the lawn at the back corner on the driveway side
    for by in (hy - 140.0, hy - 62.0):
        bx_, by_ = wxy(ds * (hx + 53.0), by)
        bt.add("bin", meshes["bin"], mats["house"], xform(bx_, by_, ground + lz(ds * (hx + 53.0), by) + 0.2,
                                                          yaw + 90.0 * ds + rng.uniform(-8.0, 8.0)), True)
        st["bins"] += 1

    y_out = min(foot - 80.0, -GF - 30.0 - BERM - PATH_HALF - 20.0)    # the path runs straight out past the front bank
    lane_off = max(620.0, front_ext + 300.0, -GF - foot + 300.0, -GF - y_out + LANE_HALF + 60.0)
    # the driveway strip runs on the terrain clear of the driveway-side bank (and any wall on it)
    side_off = BERM + 40.0                                    # drive centre clear of the bank by more than its half width
    lane = tuple(sorted((ds * (GD + side_off), ds * (GD + side_off + 300.0))))
    lc = 0.5 * (lane[0] + lane[1])
    st["drive_off"].append(side_off)

    # --- driveway on the terrain beside the platform (the lane pass lays it): from a garage or a parking pad to the lane
    pad1 = (-hy + 40.0) if garage else hy * 0.2
    if garage:
        zg = gz(lc, -hy + 40.0)
        cs = [gz(lc + sx * 160.0, -hy + 40.0 + dy) for sx in (-1, 1) for dy in (0.0, 600.0)]
        if zg is None or None in cs or max(cs) - zg > 220.0 or zg - min(cs) > 130.0:
            garage = False
            pad1 = hy * 0.2
            st["garage_skipped"] += 1
        else:
            # its own mesh in the house frame, instanced at the house origin: the walls share the house's colour
            gi = st["garage"]
            gm_ = make_garage("SM_Prom_Garage_%d" % gi, lc, -hy + 40.0, ds)
            bt.add("garage_%d" % gi, gm_, mats["house"], xform(x, y, ground + zg + 3.0, yaw), True)
            st["garage"] += 1
    lp = wxy(lc, -GF - lane_off)
    drive = [wxy(lc, pad1), wxy(lc, -GF - lane_off + LANE_HALF - 40.0)]
    path = [wxy(0.0, foot), wxy(0.0, -GF - lane_off + LANE_HALF - 30.0)]
    car = None
    if rng.random() < 0.5:
        cy_ = pad1 - 300.0
        car = (wxy(lc, cy_), yaw + 90.0, wxy(lc, cy_ + 130.0), wxy(lc, cy_ - 130.0))

    # --- two garden trees on the plain side and three shrubs against the house
    for tx, ty in ((-ds * (hx + 130.0), -hy - 220.0), (-ds * (hx + 165.0), hy + 140.0)):
        wx, wy = wxy(tx, ty)
        if RWK.rw_keepout(wx, wy):
            st["keepout_skipped"] += 1                # job 347: no trees inside the River Walk keep-out
            continue
        build_tree(bt, mats, meshes, wx, wy, ground + lz(tx, ty), rng, TREE_SP, rng.uniform(520.0, 780.0))
        st["trees"] += 1
    for sx_, sy_ in ((-ds * (hx + 45.0), -hy + 40.0), (ds * (hx + 45.0), -hy + 60.0), (-ds * (hx + 45.0), hy - 80.0)):
        for _ in range(6):
            cx_, cy_ = sx_ + rng.uniform(-30, 30), sy_ + rng.uniform(-30, 30)
            wx, wy = wxy(cx_, cy_)
            if RWK.rw_keepout(wx, wy):
                st["keepout_skipped"] += 1            # job 347: no planting inside the River Walk keep-out
                continue
            clump(cx_, cy_, lz(cx_, cy_) + rng.uniform(25.0, 70.0), rng.uniform(0.55, 0.85), "tree")
    st["clumps"] += nclump[0]

    def gate_emit():
        """Lay the queued gate stair, and grass curtains at the sides of the gate zone past its foot (the banks either
        side end there)."""
        for fn, args in gate_ops:
            fn(*args)
        st["stair"] += 1
        st["steps"] += stair_steps
        if foot > -GF - BERM:
            for sx in (-1.0, 1.0):
                ze, go = lz(sx * 110.0, -GF), gz(sx * 110.0, -GF - BERM)
                if go is None:
                    continue
                ys_ = [foot + (-GF - BERM - foot) * t / 4.0 for t in range(5)]
                for ya, yb in zip(ys_, ys_[1:]):
                    za_, zb2 = (ze + (go + 1.0 - ze) * ((-GF - yy) / BERM) for yy in (ya, yb))
                    ga_, gb2 = gz(sx * 110.0, ya), gz(sx * 110.0, yb)
                    if ga_ is None or gb2 is None or (za_ <= ga_ and zb2 <= gb2):
                        continue
                    pts_ = [wz(sx * 110.0, ya, ga_ - 2.0), wz(sx * 110.0, yb, gb2 - 2.0), wz(sx * 110.0, yb, max(zb2, gb2)),
                            wz(sx * 110.0, ya, max(za_, ga_))]
                    grs.quad(pts_, [guv(q) for q in pts_], (-sx * c, -sx * s, 0.0))

    def bank_emit():
        for q4 in gate_banks:
            grs.quad(q4, [guv(q) for q in q4], (0.0, 0.0, 1.0))
            st["banks"] += 1
    return {"P": P, "lp": lp, "drive": drive, "path": path, "car": car, "x": x, "y": y, "c": c, "s": s,
            "foot": wxy(0.0, foot), "fout": wxy(0.0, y_out), "fdir": (s, -c), "stair": stair_steps > 0,
            "stair_xy": wxy(0.0, foot + (STEP_RUN if stair_steps else 30.0) * 0.5), "steps": stair_steps,
            "gate_emit": gate_emit, "bank_emit": bank_emit, "garage": garage,
            "rect": (XL - 30.0, XR + 30.0, -GF - front_ext, GB + 30.0),
            "lane_off": lane_off}


def in_rect(info, px, py, m=0.0):
    dx, dy = px - info["x"], py - info["y"]
    lx, ly = info["c"] * dx + info["s"] * dy, -info["s"] * dx + info["c"] * dy
    x0, x1, y0, y1 = info["rect"]
    return x0 - m <= lx <= x1 + m and y0 - m <= ly <= y1 + m


def nearest_on(polys, pt):
    """(distance, nearest point) of pt on a set of polylines."""
    best = (1e18, None)
    for pts in polys:
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            ll = dx * dx + dy * dy
            t = 0.0 if ll < 1e-6 else max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / ll))
            q = (a[0] + dx * t, a[1] + dy * t)
            d = math.hypot(pt[0] - q[0], pt[1] - q[1])
            if d < best[0]:
                best = (d, q)
    return best


def round_bends(pts, blocked, st, it=3, cut=600.0):
    """Corner cutting (Chaikin, a quarter of each leg but at most `cut`), ends kept: bends and junction turns become
    smooth arcs so the kerb offsets never cross into spikes. A corner whose cut points would enter a garden is kept."""
    for _ in range(it):
        out = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            la, lc = math.hypot(a[0] - b[0], a[1] - b[1]), math.hypot(c[0] - b[0], c[1] - b[1])
            if la < 1.0 or lc < 1.0:
                out.append(b)
                continue
            ta, tc = min(0.25 * la, cut) / la, min(0.25 * lc, cut) / lc
            p0 = (b[0] + (a[0] - b[0]) * ta, b[1] + (a[1] - b[1]) * ta)
            p1 = (b[0] + (c[0] - b[0]) * tc, b[1] + (c[1] - b[1]) * tc)
            if blocked(p0) or blocked(p1) or blocked(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)):
                out.append(b)
                st["bends_kept"] += 1
                continue
            out.extend((p0, p1))
        out.append(pts[-1])
        pts = out
    return pts


def build_lanes(gm, grs, gr, plots, st):
    """The shared lane: houses in order round the bay are linked where their lane points (in front of each plot) are
    closer than LANE_LINK and the straight run misses every garden; each lane runs on 14 m past its end houses to a
    turning head. Drives and gate paths join it through dropped kerbs."""
    order = sorted(plots, key=lambda p: math.atan2(p["lp"][1], p["lp"][0]))

    def clear(a, b):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(2, int(d // 200.0))
        for k in range(1, n):
            px, py = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            if any(in_rect(p, px, py, LANE_HALF + 20.0) for p in plots):
                return False
        return True
    chains, cur = [], [[order[0]["lp"]], [order[0]]]
    for a, b in zip(order, order[1:]):
        A, B = a["lp"], b["lp"]
        link = None
        if math.hypot(B[0] - A[0], B[1] - A[1]) < LANE_LINK:
            if clear(A, B):
                link = [B]
            else:                                   # bend round the garden in the way: a detour point towards the bay
                m = ((A[0] + B[0]) / 2.0, (A[1] + B[1]) / 2.0)
                r = math.hypot(*m) or 1.0
                for k in range(1, 7):
                    q = (m[0] - m[0] / r * 400.0 * k, m[1] - m[1] / r * 400.0 * k)
                    if clear(A, q) and clear(q, B):
                        link = [q, B]
                        st["links_bent"] += 1
                        break
                if link is None:
                    st["links_blocked"] += 1
        if link:
            cur[0].extend(link)
            cur[1].append(b)
        else:
            chains.append(cur)
            cur = [[B], [b]]
    chains.append(cur)
    junc = []
    lines, heads = [], []
    for pts, ch in chains:
        pts = list(pts)
        if len(pts) == 1:
            p = ch[0]
            pts = [(pts[0][0] - p["c"] * 1400.0, pts[0][1] - p["s"] * 1400.0), pts[0],
                   (pts[0][0] + p["c"] * 1400.0, pts[0][1] + p["s"] * 1400.0)]
        else:
            for at in (0, -1):
                end, nxt = pts[at], pts[1 if at == 0 else -2]
                ln = math.hypot(end[0] - nxt[0], end[1] - nxt[1]) or 1.0
                e = (end[0] + (end[0] - nxt[0]) / ln * 1400.0, end[1] + (end[1] - nxt[1]) / ln * 1400.0)
                if at == 0:
                    pts.insert(0, e)
                else:
                    pts.append(e)
        for e in (pts[0], pts[-1]):
            if not any(in_rect(p, e[0], e[1], HEAD_R) for p in plots):
                heads.append(e)
                junc.append((e, HEAD_R + 40.0))
        lines.append(round_bends(pts, lambda q: any(in_rect(p, q[0], q[1], LANE_HALF + 20.0) for p in plots), st))
        st["chains"] += 1
        st["chain_houses"].append(len(ch))

    def toward(q, a, d):
        ln = math.hypot(a[0] - q[0], a[1] - q[1]) or 1.0
        return (q[0] + (a[0] - q[0]) / ln * d, q[1] + (a[1] - q[1]) / ln * d)
    def in_any(pt, m=0.0):
        return any(in_rect(p, pt[0], pt[1], m) for p in plots)

    # where the lane surface will really be: stations that are laid (ground found, outside every garden) with a laid
    # neighbour, and the turning heads
    lane_pts = []
    for pts in lines:
        rs = resample(pts, STATION)
        ok = [gr.z(*q) is not None and not in_any(q) for q in rs]
        for i in range(len(rs) - 1):
            if ok[i] and ok[i + 1]:
                lane_pts.append(rs[i])
                lane_pts.append(((rs[i][0] + rs[i + 1][0]) / 2.0, (rs[i][1] + rs[i + 1][1]) / 2.0))
                lane_pts.append(rs[i + 1])
    lane_pts.extend(h for h in heads if gr.z(*h) is not None)

    def clear(a, b, m):
        """A straight slab a -> b: ground under it all the way, its centre line at least m from every garden (so no
        garden bank, which reaches BERM out, lies over it)."""
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(d // 75.0))
        for k in range(n + 1):
            q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            if gr.z(*q) is None or in_any(q, m):
                return False
        return True

    open_lane = [q for q in lane_pts if not in_any(q, BERM + 60.0)]     # lane not under any garden's bank

    def reach(S, back, maxd, m, fwd=None):
        """The nearest open laid lane point within maxd that a clear straight slab from S reaches (ending `back` short
        of the lane centre, inside the lane), optionally only ahead of direction fwd."""
        cands = sorted((math.hypot(q[0] - S[0], q[1] - S[1]), q) for q in open_lane)
        for d, q in cands:
            if d > maxd:
                break
            if d < back + 20.0:
                continue
            if fwd is not None and ((q[0] - S[0]) * fwd[0] + (q[1] - S[1]) * fwd[1]) / d < 0.2:
                continue
            e = toward(q, S, back)
            if clear(S, e, m):
                return e
        return None

    def on_lane(e):
        return any(math.hypot(e[0] - q[0], e[1] - q[1]) < LANE_HALF + 10.0 for q in open_lane)
    MD, MP = BERM + DRIVE_HALF, BERM + PATH_HALF
    # drives: from the garage door or parking pad straight to an open laid stretch of lane (ending inside it, through
    # a dropped kerb), the centre line clear of every garden and its banks. Gate paths (1.2 m, constant width): from
    # the bottom tread straight out past the front bank, then to an open laid stretch of lane ahead within PATH_REACH,
    # else to the house's own drive, else to any lane ahead within 60 m. A slab that cannot reach anything is not laid
    # (nor its car); a gate stair whose path is not laid is not laid either (its gate zone gets the grass bank).
    for p in plots:
        S = p["drive"][0]
        e = reach(S, LANE_HALF - 40.0, 6000.0, MD) if gr.z(*S) is not None and not in_any(S, MD - 20.0) else None
        p["drive"] = [S, e] if e is not None else None
        p["drive_to"] = "lane" if e is not None else "nothing (not laid)"
        if e is None:
            p["car"] = None
            st["drive_dropped"] += 1
        f, f1 = p["foot"], p["fout"]
        p["path_to"] = "nothing (not laid)"
        ok = gr.z(*f) is not None and clear(f, f1, 0.0) and not in_any(f1, MP - 10.0)
        end = reach(f1, LANE_HALF - 30.0, PATH_REACH, MP, p["fdir"]) if ok else None
        if end is not None:
            p["path_to"] = "lane"
        elif ok and p["drive"] is not None:
            d, q = nearest_on([p["drive"]], f1)
            e2 = toward(q, f1, DRIVE_HALF - 20.0)
            if clear(f1, e2, MP):
                end = e2
                p["path_to"] = "own drive"
        if end is None and ok:
            end = reach(f1, LANE_HALF - 30.0, 6000.0, MP, p["fdir"])
            if end is not None:
                p["path_to"] = "lane"
        if end is None:
            p["path"] = None
            st["path_dropped"] += 1
            p["bank_emit"]()
            if p["stair"]:
                st["stair_dropped"] += 1
        else:
            st["path_to_lane" if p["path_to"] == "lane" else "path_to_drive"] += 1
            p["path"] = [f, f1] + ([end] if math.hypot(end[0] - f1[0], end[1] - f1[1]) > 20.0 else [])
            junc.append((p["path"][-1], PATH_HALF + 60.0))
            p["gate_emit"]()
        if p["drive"] is not None:
            junc.append((p["drive"][-1], DRIVE_HALF + 70.0))
    # check: every laid drive ends on an open laid lane; every laid path starts at its bottom tread and ends on an open
    # laid lane or on its own laid drive; every laid stair has its path
    for p in plots:
        if p["drive"] is not None and not on_lane(p["drive"][-1]):
            st["slabs_unconnected"] += 1
        if p["path"] is not None:
            e = p["path"][-1]
            dd = nearest_on([p["drive"]], e)[0] if p["drive"] is not None else 1e18
            if not on_lane(e) and dd > DRIVE_HALF:
                st["slabs_unconnected"] += 1
        elif p["stair"]:
            st["stair_no_path"] += 1                    # (never laid: counted only if it slipped through)

    def fmt(q):
        return "(%.0f, %.0f)" % (q[0], q[1])
    for p in plots:
        dump = [f"house {p['idx']} at {fmt((p['x'], p['y']))}"]
        dump.append("door landing and step (house mesh) at the door, on the paved forecourt")
        if p["path"] is not None:
            dump.append(f"gate stair (gate-stair generator, {p['steps']} treads + landing) bottom tread {fmt(p['stair_xy'])}")
            dump.append(f"gate path {fmt(p['path'][0])} [bottom tread] -> {fmt(p['path'][-1])} [{p['path_to']}]")
        else:
            dump.append("gate stair and gate path not laid (nothing reachable)")
        if p["drive"] is not None:
            dump.append(f"drive {fmt(p['drive'][0])} [{'garage door' if p['garage'] else 'parking pad'}] -> "
                        f"{fmt(p['drive'][-1])} [{p['drive_to']}]")
        else:
            dump.append(f"drive not laid (no lane reachable){'; garage stands without one' if p['garage'] else ''}")
        st["dump"].append("; ".join(dump))

    def gap(pt):
        return any(math.hypot(pt[0] - j[0], pt[1] - j[1]) < r for j, r in junc)

    slabs = [(p["drive"], DRIVE_HALF) for p in plots if p["drive"] is not None] +             [(p["path"], PATH_HALF) for p in plots if p["path"] is not None]

    def over_slab(pt, own=None):
        """A point over (or within 15 cm of) a laid drive or path other than `own`: no grass skirt may lie there."""
        for pl, h in slabs:
            if pl is own:
                continue
            if nearest_on([pl], pt)[0] < h + 15.0:
                return True
        return False
    for pts in lines:
        ribbon(gm, grs, gr, pts,
               [(LANE_HALF + KERB_W, KERB_H), (LANE_HALF, KERB_H), (LANE_HALF, 0.0), (0.0, 0.0), (-LANE_HALF, 0.0),
                (-LANE_HALF, KERB_H), (-LANE_HALF - KERB_W, KERB_H)],
               [KERB, KERB, ASPHALT, ASPHALT, KERB, KERB], 3.0, 140.0, st, "lane_cm", skip=in_any, gap=gap, no_skirt=in_any,
               skirt_gap=over_slab)
    for h in heads:
        st["heads"] += turning_head(gm, gr, h[0], h[1])
    for p in plots:
        if p["drive"] is not None:
            ribbon(gm, grs, gr, p["drive"],
                   [(DRIVE_HALF, 0.0), (DRIVE_HALF - 12.0, 0.0), (0.0, 0.0), (-DRIVE_HALF + 12.0, 0.0), (-DRIVE_HALF, 0.0)],
                   [KERB, DRIVE, DRIVE, KERB], 2.0, 110.0, st, "drive_cm", no_skirt=in_any, lift=True,
                   skirt_gap=lambda q, own=p["drive"]: over_slab(q, own))
            st["drives"] += 1
        if p["path"] is not None and len(p["path"]) > 1:
            ribbon(gm, grs, gr, p["path"], [(PATH_HALF, 0.0), (0.0, 0.0), (-PATH_HALF, 0.0)], [DRIVE, DRIVE], 1.5, 70.0,
                   st, "path_cm", no_skirt=in_any, lift=True, skirt_gap=lambda q, own=p["path"]: over_slab(q, own))
            st["paths"] += 1


def car_assets():
    eal = unreal.EditorAssetLibrary
    need = {"body": "SM_CarsDetail_Body_sedan", "glass": "SM_CarsDetail_Glass_sedan", "trim": "SM_CarsDetail_Trim_sedan",
            "tyre": "SM_CarsDetail_Tyre", "rim": "SM_CarsDetail_Rim", "m_glass": "M_Bay_CarGlass", "m_trim": "M_CarsDetail_Trim",
            "m_tyre": "M_CarsDetail_Tyre", "m_rim": "M_CarsDetail_Rim"}
    out = {}
    for k, nm in need.items():
        path = f"{CAR_DIR}/{nm}"
        if not eal.does_asset_exist(path):
            return None, nm
        out[k] = unreal.load_asset(path)
    out["paint"] = []
    for key in CAR_PAINTS:
        path = f"{CAR_DIR}/M_CarsDetail_Paint_{key}"
        if eal.does_asset_exist(path):
            out["paint"].append((key, unreal.load_asset(path)))
    if not out["paint"]:
        return None, "M_CarsDetail_Paint_*"
    return out, None


def place_car(bt, ca, gr, rng, spot, z_up):
    """A sedan (bay_cars_detail.py meshes) on the driveway, nose to the house, pitched and rolled to the drive."""
    (cx, cy), yaw, fr, bk = spot
    zf, zb = gr.z(*fr), gr.z(*bk)
    cyaw = math.radians(yaw)
    lft = (cx - math.sin(cyaw) * 80.0, cy + math.cos(cyaw) * 80.0)
    rgt = (cx + math.sin(cyaw) * 80.0, cy - math.cos(cyaw) * 80.0)
    zl, zr = gr.z(*lft), gr.z(*rgt)
    if None in (zf, zb, zl, zr):
        return False
    pitch = math.degrees(math.atan2(zf - zb, 260.0))
    if abs(pitch) > 13.0:
        return False
    dzs = max(-0.08, min(0.08, (zl - zr) / 160.0)) * 160.0          # the drive's cross slope is capped at 8 %
    roll = math.degrees(math.atan2(dzs, 160.0))
    # pick the signs from the engine's own rotation (nose up when the front is higher, left side up when it is)
    fv = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    if abs(zf - zb) > 1.0 and (fv.z > 0) != (zf > zb):
        pitch = -pitch
    rv = unreal.MathLibrary.get_right_vector(unreal.Rotator(roll=roll, pitch=0.0, yaw=yaw))   # engine +y = car left (+y)
    if abs(dzs) > 1.0 and (rv.z > 0) != (dzs > 0):
        roll = -roll
    zc = 0.25 * (zf + zb) + 0.5 * (0.5 * (zl + zr))
    T = unreal.Transform(unreal.Vector(cx, cy, zc + z_up), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(1.0, 1.0, 1.0))
    key, paint = ca["paint"][rng.randrange(len(ca["paint"]))]

    def put(k, mesh, mat, lx, ly, lz, sx=1.0, sy=1.0, sz=1.0):
        tp = unreal.Transform(unreal.Vector(lx, ly, lz), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), unreal.Vector(sx, sy, sz))
        bt.add(k, mesh, mat, unreal.MathLibrary.compose_transforms(tp, T), True)
    put("car_body_" + key, ca["body"], paint, 0.0, 0.0, 0.0)
    put("car_glass", ca["glass"], ca["m_glass"], 0.0, 0.0, 0.0)
    put("car_trim", ca["trim"], ca["m_trim"], 0.0, 0.0, 0.0)
    wr, tw, ty = 33.0, 24.0, 91.0 - 12.0
    for sy in (-1.0, 1.0):
        for lx in (-130.0, 130.0):
            put("car_tyre", ca["tyre"], ca["m_tyre"], lx, sy * ty, wr, 2 * wr / 100.0, tw / 100.0, 2 * wr / 100.0)
            put("car_rim", ca["rim"], ca["m_rim"], lx, sy * ty, wr, 2 * wr / 100.0, tw / 100.0, 2 * wr / 100.0)
    return True


def terrain_material(mats):
    for a in ea.get_all_level_actors():
        if a.get_actor_label() == TERRAIN_LABEL:
            for comp in a.get_components_by_class(unreal.StaticMeshComponent):
                m = comp.get_material(0)
                if m is not None:
                    return m, "banks use the terrain material " + m.get_name()
    return mats["lawn"], "terrain material not found, banks use the lawn"


def build_houses(bt, mats, houses, ign):
    rng = random.Random(21)
    meshes = make_meshes()
    meshes["stone"] = make_block("SM_Prom_StoneBlock", RSTONE)
    meshes["stonefoot"] = make_block("SM_Prom_StoneFoot", RFOOT)
    meshes["bin"] = make_bin()
    meshes["planter"] = make_planter()
    archs = {a[0]: a for a in ARCH}
    built = {}

    def house_mesh(name, hip, shut):
        key = (name, hip, shut)
        if key not in built:
            a = archs[name]
            feats = tuple(f for f in a[4] if shut or f != "shutters")
            built[key] = make_house(name + ("_hip" if hip else "") + ("" if shut else "_plain"), a[1], a[2], a[3], feats, hip)
        return built[key]
    gr = Ground(ign)
    gm, grs = RawMesh(), RawMesh()
    kept, plots = [], []
    in_city = close = 0
    st = collections.defaultdict(int)
    for k in ("drive_off", "rise", "level", "chain_houses", "wall_up_h", "wall_down_h", "basement_h", "dump"):
        st[k] = []
    for h in houses:
        x, y = h["x"], h["y"]
        if CITY_BOX[0] <= x <= CITY_BOX[1] and CITY_BOX[2] <= y <= CITY_BOX[3]:
            in_city += 1
            continue
        if any(math.hypot(x - k[0], y - k[1]) < MIN_SPACING for k in kept):
            close += 1
            continue
        kept.append((x, y))
        w, d, hh = h["sx"] * 100.0, h["sy"] * 100.0, h["sz"] * 100.0
        ground = h["z"] - hh / 2.0 + 120.0                        # old boxes were centred 120 cm under the terrain sample
        if hh < 400.0:
            name = "a0" if w < 800.0 else "a1"
        else:
            name = "a2" if w < 950.0 else ("a4" if w < 1030.0 else "a3")
        _, aw, ad, _, feats = archs[name]
        r = math.hypot(x, y) or 1.0
        yaw = math.degrees(math.atan2(-x / r, y / r)) + rng.uniform(-25.0, 25.0)       # door side (-y) faces the tower / the bay
        xs, ys = max(0.88, min(1.2, w / aw)), max(0.88, min(1.2, d / ad))
        hip = rng.random() < 0.35
        shut = "shutters" in feats and rng.random() >= 0.2
        st["hip"] += int(hip)
        st["no_shutters"] += int(not shut)
        info = build_plot(bt, gm, grs, mats, meshes, rng, gr, x, y, ground, yaw, aw * xs / 2.0, ad * ys / 2.0, name in BIG, st)
        bt.add("house_%s%s%s" % (name, "_hip" if hip else "", "" if shut else "_plain"), house_mesh(name, hip, shut), mats["house"],
               xform(x, y, ground + info["P"], yaw, xs, ys, 1.0), True)                               # floor = platform
        info["idx"] = len(plots)
        plots.append(info)

    if plots:
        build_lanes(gm, grs, gr, plots, st)
    ca, missing = car_assets()
    if ca is None:
        L.append(f"cars: skipped, {CAR_DIR}/{missing} not found (bay_cars_detail.py has not run)")
    else:
        for p in plots:
            if p["car"] is not None:
                if place_car(bt, ca, gr, rng, p["car"], 2.0):
                    st["cars"] += 1
                else:
                    st["cars_skipped"] += 1
    if gm.t:
        bt.add("ground_surfaces", build_mesh("SM_Prom_Ground", gm.v, gm.uv, gm.t), mats["house"], xform(0.0, 0.0, 0.0), False)
    gmat, gnote = terrain_material(mats)
    if grs.t:
        bt.add("ground_banks", build_mesh("SM_Prom_GrassBanks", grs.v, grs.uv, grs.t), gmat, xform(0.0, 0.0, 0.0), False)

    def rng_s(v):
        return f"{min(v):.0f}..{max(v):.0f}" if v else "none"
    L.append(f"coast houses: {len(houses)} read, {in_city} skipped inside the city grid x {CITY_BOX[0]:.0f}..{CITY_BOX[1]:.0f}, "
             f"y {CITY_BOX[2]:.0f}..{CITY_BOX[3]:.0f}, {close} skipped for overlap (< {MIN_SPACING:.0f} cm apart), {len(kept)} built")
    L.append(f"houses: {st['hip']} hip roofs, {len(kept) - st['hip']} gable; {st['no_shutters']} without shutters; "
             f"{len(built)} house meshes; every house: 60 cm eaves, dark soffit, gutters on all eaves, 4 downpipes")
    L.append(f"gardens: {st['trees']} trees, {st['clumps']} leaf clumps; garden surface {st['lawn_cells']} lawn, "
             f"{st['bed_cells']} bed and {st['pave_cells']} paver cells, {st['edgings']} edging faces; {st['beds']} front mulch beds, {st['planters']} planters, {st['bins']} bins; "
             f"{st['garage']} garages, one mesh each in the house's wall colour ({st['garage_skipped']} dropped: too steep); {st['cars']} cars ({st['cars_skipped']} "
             f"dropped: drive too steep)")
    L.append(f"keep-out (job 347): {st['keepout_skipped']} tree/shrub spots skipped inside the River Walk keep-out "
             f"(rw_keepout.py); every other spot planted exactly as the original")
    L.append(f"slope: floor vs old anchor (cm) {rng_s(st['level'])}; floor over the plot's lowest ground (cm) {rng_s(st['rise'])}; "
             f"{st['banks']} grass banks; {st['wall_up_runs']} uphill retaining walls ({st['wall_up']} pieces, height cm {rng_s(st['wall_up_h'])}); "
             f"{st['terrace_runs']} low downhill terrace walls ({st['terraces']} pieces, height cm {rng_s(st['wall_down_h'])}); {st['basements']} walk-out "
             f"basements (floor over the garden beside them, cm {rng_s(st['basement_h'])}); "
             f"driveway clear of the garden by (cm) {rng_s(st['drive_off'])}; {st['stair']} gate stairs, "
             f"{st['steps']} treads ({st['stair_capped']} stopped at 60 treads)")
    L.append(f"lanes: {st['chains']} lanes (houses per lane {st['chain_houses']}), {st['links_bent']} links bent round a garden, "
             f"{st['links_blocked']} dropped (no way round), {st['lane_cm'] / 100.0:.0f} m of lane with kerbs, {st['heads']} turning heads; "
             f"{st['drives']} driveways ({st['drive_cm'] / 100.0:.0f} m), {st['paths']} gate paths ({st['path_cm'] / 100.0:.0f} m); "
             f"{st['path_to_lane']} gate paths run to a lane, {st['path_to_drive']} to their own drive; "
             f"{st['drive_dropped']} drives and {st['path_dropped']} gate paths not laid (nothing reachable); "
             f"UNCONNECTED SLABS {st['slabs_unconnected']}; GATE STAIRS WITH NO LANDING PATH {st['stair_no_path']} "
             f"({st['stair_dropped']} stairs not laid because no path could be); "
             f"{st['kerb_drops']} kerb quads ramped down (junctions, ends, returns), {st['bends_kept']} bend corners kept "
             f"(rounding would enter a garden); "
             f"{st['skirts']} grass skirt quads, {st['holes']} ribbon gaps (inside a garden or no ground); "
             f"ground mesh {len(gm.v)} verts, bank mesh {len(grs.v)} verts; {gnote}")
    L.append(f"ground traces that missed the terrain: {gr.misses} of {len(gr.cache)}")
    L.append("per-house stairs and slabs (world cm; stair generators: the gate stair in build_plot is the only garden "
             "stair, the door landing and step are part of the house mesh; slabs: drives and gate paths in build_lanes, "
             "plus the forecourt / door apron / inner gate path cells of the garden surface, which join the door and the gate):")
    L.extend("  " + d for d in st["dump"])
    return len(kept)


# ------------------------------------------------------------------ run
def run():
    if RWK is None:
        raise PromError(f"RW_KEEPOUT_MISSING: could not import rw_keepout.py ({_RWK_IMPORT_ERROR}); "
                        "job 339's helper must be on main first")
    actors = list(ea.get_all_level_actors())
    mine = [a for a in actors if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    L.append(f"destroyed {len(mine)} earlier {P}* actors")

    srcs, houses = read_house_sources(actors)
    if srcs and houses:
        try:
            with open(SRC_JSON, "w", encoding="utf-8") as f:
                json.dump(houses, f)
        except OSError as e:  # noqa: BLE001
            L.append(f"could not cache house transforms: {e}")
    elif os.path.isfile(SRC_JSON):
        with open(SRC_JSON, encoding="utf-8") as f:
            houses = json.load(f)
        L.append(f"old coast house actors gone; read {len(houses)} houses from {SRC_JSON}")
    else:
        raise PromError(f"PROM_SOURCE_MISSING: no {HOUSE_PREFIX}* actors and no {SRC_JSON} (run tower_city_bay.py first)")
    L.append(f"coast houses: {len(houses)} instances read from {len(srcs)} old actors")

    mats, notes = build_materials()
    L.extend(notes)
    L.append("photoreal pass: paving 4 cm stone slabs (tops unchanged) with a granite-sett border; step nosing flush in "
             "the tread; house roofs / garage doors / soffit / mulch / bark / stone / walls de-browned; about a fifth of "
             "the house windows lit from inside")
    bt = Batch()
    npave = build_paving(bt, mats)
    nstep = build_steps(bt, mats)
    nh = build_houses(bt, mats, houses, list(srcs))
    k, n = bt.flush()
    L.append(f"built {n} instances in {k} instanced actors: {npave} paving pieces, {nstep} step pieces, {nh} houses")

    for a in srcs:                                              # hide, do not destroy
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
    L.append("hidden: " + (", ".join(sorted(a.get_actor_label() for a in srcs)) or "none (old actors already gone)"))
    L.append(f"actors touched this run: {len(touched)}")


# Rebuilding a mesh that is still in an async build (distance field) crashed the editor on the PC re-run
# (RenderResource.cpp: "A FRenderResource was deleted without being released first", SM_Prom_House_a3_hip_plain).
# Static mesh builds are made synchronous for this run and the editor's own setting is put back afterwards.
_ASYNC_CVAR = "Editor.AsyncStaticMeshCompilation"
_async_was = unreal.SystemLibrary.get_console_variable_int_value(_ASYNC_CVAR)
unreal.SystemLibrary.execute_console_command(None, f"{_ASYNC_CVAR} 0")
try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("MCPPROM " + " | ".join(L))
else:
    unreal.log("MCPPROM " + " | ".join(L))
finally:
    unreal.SystemLibrary.execute_console_command(None, f"{_ASYNC_CVAR} {_async_was}")
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"MCPPROM could not write {LOG}: {e}")
