"""r3_pockets (SWARM.md job 358): Ring 3 pocket parks on leftover corners.

Ryan's request, word for word (SWARM.md row 358):
"Ring 3 pocket parks on leftover corners: lawn, trees, benches, a small fountain, a play area or a dog park"

Governing text (SWARM.md, "Ring 3 life (349-359, Dec 13)"):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and
between the buildings 190-198 put up, loaded with places to hang out (Ryan's utopia rule).
Read that district's script first (`r3_lakeside.py` etc.) and match its look; find its
buildings at run time with `city_clear.Clearance` and dress around them, never through
them. Stand everything on `clear.ground(x, y)`, and where that finds nothing or only
water, skip the spot and log it (ring 3's landscape is unchecked). Stay off asphalt
except parked and moving cars (357); keep kerbs, crossings and building doors clear.
Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3` (357-359 cover
all of ring 3). Invented names only, no real brands, no people, no browns on furniture.
Every RULES.md pass (bug pass, cleanup pass, the photoreal bar, cross-check by another
AI family) holds."

And (SWARM.md, "Ring 3: new districts (190-198)"): "A third ring round ring 2, laid out
in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`, `RING3_CROSS_STREETS`,
`DISTRICTS_RING3`) ... Nobody has checked that the landscape reaches ring 3: where
`clear.ground(x, y)` finds nothing, or only water, skip that spot and log it (a district
with nothing to stand on logs that and ends cleanly). Every other rule of 112-118 holds:
follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`,
`outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names."

What it builds (label prefix r3pk_, folder City/Ring3/Pockets; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- On the four 26 x 26 m corners of every ring 3 block (outskirts_plan.DISTRICTS_RING3, all
  eight districts, 3 m inside the block line), wherever the whole site is clear: a walled
  pocket park.
- Each park: a lawn panel with a stone kerb ring, two pale-paver cross paths meeting on a
  stone centre disc, four corner trees (tapered two-stage trunks, five-piece crowns in three
  greens), clipped hedges along two inner edges, four backless stone benches facing the
  centre, bollards with warm emissive caps at the path mouths, and a stone name monolith
  with a lit TextRender invented name facing the street corner.
- Centre feature, rotating per park: a square stone fountain (rim, water sheet, pedestal,
  upper bowl, jet column and foam disc), a play corner (muted-sage safety surface, steel
  A-frame swing set with two swings, a steel slide with ladder and side rails, a low seat
  wall), or a dog run (dark-metal post-and-rail fence with a double-gate entry, paved
  run, waste bin, bench, hoop jump, ramp and weave poles, water bowl station).
- Every site follows the traced ground (lawn top 12 cm over the highest ground under it,
  kerb and plinth down 40 cm under the lowest). Sites with no ground, water under them, or
  ground spread over SLOPE_BUILD are skipped and logged. Every site is checked with
  city_clear.Clearance before anything is placed and claimed after.

Run in the live editor (PC session only, after jobs 190-198 whose buildings it dresses
around):
    py "Scripts/r3_pockets.py"
Log: r3_pockets.txt next to this script. Safe to re-run: it destroys every r3pk_ actor first.

Fix 155 lessons carried over from r2_pockets.py (SWARM.md "Fix jobs"): the slide line is
offset sideways of the swing line so the chute cannot run through a swing seat; the name
monolith is turned broad-face to the street corner with its text just off that face,
facing out.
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
import outskirts_plan as OP  # noqa: E402

P = "r3pk_"
FOLDER = "City/Ring3/Pockets"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

M = {
    "lawn": "/Game/Bay/ParkDetail/MI_ParkX_Grass",
    "pave": "/Game/Bay/ParkDetail/MI_ParkX_Pave",
    "kerb": "/Game/Bay/ParkDetail/MI_ParkX_Kerb",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "dark_metal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "pole": "/Game/City/StreetLife/M_Lifex_Black",
    "brushed": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "bark": "/Game/Bay/ParkDetail/MI_ParkX_Bark",
    "leaf_a": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane",
    "leaf_b": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime",
    "leaf_c": "/Game/City/Plazas/M_PLZ_LeafC",
    "shrub": "/Game/City/Plazas/M_PLZ_Shrub",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "jet": "/Game/City/Plazas/M_PLZ_Jet",
    "play": "/Game/City/Storefronts/M_SF_PlasterSage",
    "play_edge": "/Game/City/Storefronts/M_SF_PlasterNavy",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "sign_glow": "/Game/City/Signage/M_SGN_GlowWarm",
}

L = []
counts = {}


def log(msg):
    L.append(msg)


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
        if isinstance(m_, str):
            m_ = unreal.load_asset(m_)
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by part key; flush() makes one ISM actor per key labelled <prefix><key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, pitch=0.0, shadow=True):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                         abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100,
                                         pitch=pitch), shadow)

    def cyl(self, key, x, y, z_bot, z_top, r, mat, shadow=True, sxr=None):
        h = z_top - z_bot
        if h <= 0 or r <= 0:
            return
        rr = r / 50.0
        self.add(key, CYL, [mat], xform(x, y, (z_bot + z_top) / 2, 0.0,
                                        rr if sxr is None else sxr, rr, h / 100.0), shadow)

    def sph(self, key, x, y, z, rx, ry, rz, mat, shadow=True):
        if rx <= 0 or ry <= 0 or rz <= 0:
            return
        self.add(key, SPHERE, [mat], xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def seg(self, key, p0, p1, r, mat, shadow=True):
        """A z-up, 100 cm tall cylinder mesh stretched from p0 (bottom) to p1 (top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, CYL, [mat], xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                        yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch), shadow)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            sm, mat_list, ts, shadow = self.q[key]
            ism_actor(P + key, sm, mat_list, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# Invented park names only (never a real place). Dealt out in order, one per park.
PARK_NAMES = [
    "Alderwick Green", "Brackenfield Green", "Clovermere Green", "Dovecote Green",
    "Elmsworth Green", "Fallowmere Green", "Gorsefield Green", "Heathcote Green",
    "Ivycombe Green", "Juniper Green", "Kestrel Rise Green", "Larkmoor Green",
    "Meadowlark Green", "Nuthatch Green", "Osier Green", "Poppyfield Green",
    "Quayside Green", "Redpoll Green", "Skylark Green", "Thistledown Green",
    "Underwood Green", "Vireo Green", "Waxwing Green", "Xenops Green",
    "Yellowhammer Green", "Zephyr Green", "Amberfield Green", "Birchwood Green",
    "Celandine Green", "Dunlin Green", "Egret Green", "Fieldfare Green",
    "Goldfinch Green", "Hawthorn Green", "Iris Green", "Jackdaw Green",
    "Kinglet Green", "Linnet Green", "Mallow Green", "Nightjar Green",
    "Oriole Green", "Pipit Green", "Quail Green", "Reedbed Green",
    "Sedge Green", "Teal Green", "Umbel Green", "Vervain Green",
]

SITE = 2600.0       # corner site square, 26 m
INSET = 300.0       # 3 m inside the block line
LAWN_UP = 12.0      # lawn top above the highest ground under the site
FOOT_DN = 40.0      # kerb / plinth footing below the lowest ground
PATH_W = 240.0      # cross path width
KERB_W = 30.0       # kerb ring width
SLIDE_OFF = 200.0   # the slide line sits this far sideways (local +y) of the swing
                    # line: the A-frame legs span 140 cm, plus 60 cm clearance, so the
                    # chute and rails never cross a swing seat
TREES = [(-880.0, -880.0), (880.0, -880.0), (-880.0, 880.0), (880.0, 880.0)]


def corner_sites(block):
    """The four 26 m corner squares of a block rect, 3 m inside the block line."""
    x0, x1, y0, y1 = OP.block(block)
    s = SITE + INSET
    return [
        (x0 + INSET, x0 + s, y0 + INSET, y0 + s, "SW"),
        (x1 - s, x1 - INSET, y0 + INSET, y0 + s, "SE"),
        (x0 + INSET, x0 + s, y1 - s, y1 - INSET, "NW"),
        (x1 - s, x1 - INSET, y1 - s, y1 - INSET, "NE"),
    ]


def sample_grounds(clear, sx0, sx1, sy0, sy1):
    pts = [(sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1), ((sx0 + sx1) / 2, (sy0 + sy1) / 2)]
    zs = []
    for (x, y) in pts:
        z = clear.ground(x, y)
        if z is None:
            return None
        zs.append(z)
    return min(zs), max(zs)


def build_tree(bt, cx, cy, gz, rng, leaf):
    """A street-scale tree: root flare, two-stage tapered trunk, five-piece crown with a dark core."""
    tz = gz
    hs = rng.uniform(0.9, 1.1)
    k = rng.uniform(0.9, 1.15)
    bt.cyl("tree_flare", cx, cy, tz - 20.0, tz + 60.0, 42.0, M["bark"])
    bt.cyl("tree_trunk_lo", cx, cy, tz + 40.0, tz + 300.0 * hs, 26.0, M["bark"])
    lx = cx + rng.uniform(-40.0, 40.0)
    ly = cy + rng.uniform(-40.0, 40.0)
    top = tz + 520.0 * hs
    bt.seg("tree_trunk_hi", (cx, cy, tz + 280.0 * hs), (lx, ly, top), 17.0, M["bark"])
    bt.sph("tree_core", lx, ly, top + 60.0 * hs, 120.0 * k, 120.0 * k, 110.0 * k, M["shrub"],
           shadow=False)
    bt.sph("tree_crown", lx, ly, top + 130.0 * hs, 210.0 * k, 210.0 * k, 170.0 * k, leaf)
    bt.sph("tree_crown", lx + 150.0 * k, ly - 90.0 * k, top + 40.0 * hs, 140.0 * k, 140.0 * k,
           120.0 * k, leaf)
    bt.sph("tree_crown", lx - 140.0 * k, ly + 100.0 * k, top + 50.0 * hs, 150.0 * k, 150.0 * k,
           125.0 * k, leaf)
    bt.sph("tree_crown", lx + 20.0 * k, ly + 130.0 * k, top + 210.0 * hs, 130.0 * k, 130.0 * k,
           110.0 * k, leaf)


def build_bench(bt, cx, cy, yaw, gz):
    """A backless stone bench facing the park centre."""
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx  # along the seat
    x0, x1 = cx - px * 100.0, cx + px * 100.0
    y0, y1 = cy - py * 100.0, cy + py * 100.0
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    bt.box("bench_seat", mx - 110.0, mx + 110.0, my - 28.0, my + 28.0, gz + 45.0, gz + 57.0,
           M["white"], yaw=yaw + 90.0)  # long axis along (px, py), same as the legs
    for sgn in (-1.0, 1.0):
        sx, sy = cx + px * 70.0 * sgn, cy + py * 70.0 * sgn
        bt.box("bench_leg", sx - 14.0, sx + 14.0, sy - 24.0, sy + 24.0, gz, gz + 45.0,
               M["stone_dark"], yaw=yaw + 90.0)


def build_bollard(bt, cx, cy, gz):
    bt.cyl("bollard", cx, cy, gz, gz + 70.0, 9.0, M["dark_metal"])
    bt.box("bollard_cap", cx - 10.0, cx + 10.0, cy - 10.0, cy + 10.0, gz + 70.0, gz + 76.0,
           M["bulb"], shadow=False)


def build_fountain(bt, cx, cy, gz):
    """A square stone fountain: rim, water sheet, pedestal, upper bowl, jet and foam."""
    s = 300.0
    rim_t, rim_h = 40.0, 62.0
    bt.box("fountain_rim_n", cx - s, cx + s, cy + s - rim_t, cy + s, gz, gz + rim_h, M["stone"])
    bt.box("fountain_rim_s", cx - s, cx + s, cy - s, cy - s + rim_t, gz, gz + rim_h, M["stone"])
    bt.box("fountain_rim_e", cx + s - rim_t, cx + s, cy - s + rim_t, cy + s - rim_t, gz, gz + rim_h,
           M["stone"])
    bt.box("fountain_rim_w", cx - s, cx - s + rim_t, cy - s + rim_t, cy + s - rim_t, gz, gz + rim_h,
           M["stone"])
    bt.box("fountain_coping_n", cx - s - 6.0, cx + s + 6.0, cy + s - rim_t - 6.0, cy + s + 6.0,
           gz + rim_h, gz + rim_h + 8.0, M["white"])
    bt.box("fountain_coping_s", cx - s - 6.0, cx + s + 6.0, cy - s - 6.0, cy - s + rim_t + 6.0,
           gz + rim_h, gz + rim_h + 8.0, M["white"])
    bt.box("fountain_coping_e", cx + s - rim_t - 6.0, cx + s + 6.0, cy - s + rim_t + 6.0,
           cy + s - rim_t - 6.0, gz + rim_h, gz + rim_h + 8.0, M["white"])
    bt.box("fountain_coping_w", cx - s - 6.0, cx - s + rim_t + 6.0, cy - s + rim_t + 6.0,
           cy + s - rim_t - 6.0, gz + rim_h, gz + rim_h + 8.0, M["white"])
    bt.box("fountain_water", cx - s + rim_t, cx + s - rim_t, cy - s + rim_t, cy + s - rim_t,
           gz + rim_h - 16.0, gz + rim_h - 12.0, M["water"], shadow=False)
    bt.cyl("fountain_pedestal", cx, cy, gz, gz + 130.0, 34.0, M["stone"])
    bt.cyl("fountain_bowl", cx, cy, gz + 130.0, gz + 152.0, 120.0, M["white"])
    bt.cyl("fountain_bowl_water", cx, cy, gz + 152.0, gz + 156.0, 108.0, M["water"], shadow=False)
    bt.cyl("fountain_jet", cx, cy, gz + 152.0, gz + 330.0, 10.0, M["jet"], shadow=False)
    bt.cyl("fountain_foam", cx, cy, gz + 326.0, gz + 336.0, 34.0, M["white"], shadow=False)


def build_play(bt, cx, cy, gz, yaw, half_s=350.0):
    """A small play corner: safety surface, swing set, slide, seat wall. No people."""
    s = half_s
    bt.box("play_surface", cx - s, cx + s, cy - s, cy + s, gz, gz + 4.0, M["play"], shadow=False)
    bt.box("play_edge_n", cx - s, cx + s, cy + s - 12.0, cy + s, gz + 4.0, gz + 12.0, M["play_edge"])
    bt.box("play_edge_s", cx - s, cx + s, cy - s, cy - s + 12.0, gz + 4.0, gz + 12.0, M["play_edge"])
    # swing set along local x: two A-frames and a top bar, two swings on chains
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    top_z = gz + 244.0
    for sgn in (-1.0, 1.0):
        ex, ey = cx + dx * 180.0 * sgn, cy + dy * 180.0 * sgn
        bt.seg("play_frame", (ex - px * 70.0, ey - py * 70.0, gz + 4.0), (ex, ey, top_z), 7.0,
               M["dark_metal"])
        bt.seg("play_frame", (ex + px * 70.0, ey + py * 70.0, gz + 4.0), (ex, ey, top_z), 7.0,
               M["dark_metal"])
    bt.seg("play_frame", (cx - dx * 180.0, cy - dy * 180.0, top_z),
           (cx + dx * 180.0, cy + dy * 180.0, top_z), 7.0, M["dark_metal"])
    for sgn in (-0.5, 0.5):
        sx, sy = cx + dx * 180.0 * sgn, cy + dy * 180.0 * sgn
        for w in (-24.0, 24.0):
            wx, wy = sx + px * w, sy + py * w
            bt.seg("play_chain", (wx, wy, top_z - 4.0), (wx, wy, gz + 64.0), 1.6, M["brushed"],
                   shadow=False)
        bt.box("play_seat", sx - 26.0, sx + 26.0, sy - 13.0, sy + 13.0, gz + 56.0, gz + 62.0,
               M["black"], yaw=yaw)
    # slide: ladder, platform, sloped chute with side rails, steel. The whole slide
    # stands off the swing line by SLIDE_OFF sideways, so the chute cannot run
    # through a swing seat. Every slide part below is shifted by (ox, oy).
    ox, oy = px * SLIDE_OFF, py * SLIDE_OFF
    bx, by = cx - dx * 250.0 + ox, cy - dy * 250.0 + oy
    plat_z = gz + 150.0
    for w in (-30.0, 30.0):
        lx, ly = bx + px * w, by + py * w
        bt.seg("play_ladder", (lx, ly, gz + 4.0), (lx, ly, plat_z), 4.0, M["brushed"])
    for i in range(4):
        z = gz + 30.0 + i * 32.0
        bt.seg("play_ladder", (bx - px * 30.0, by - py * 30.0, z), (bx + px * 30.0, by + py * 30.0, z),
               3.0, M["brushed"])
    # platform 80 wide (160..240 sideways of the play centre): flush with the safety
    # surface edge, which spans +-240, so nothing overhangs the lawn
    bt.box("play_platform", bx - 40.0, bx + 40.0, by - 40.0, by + 40.0, plat_z - 8.0, plat_z,
           M["brushed"])
    ex, ey = bx + dx * 260.0, by + dy * 260.0
    ln = math.hypot(260.0, plat_z - gz)
    ang = math.degrees(math.asin((plat_z - gz) / ln))
    mx, my = (bx + ex) / 2, (by + ey) / 2
    bt.add("play_chute", CUBE, [M["brushed"]],
           xform(mx, my, (plat_z + gz) / 2, yaw=yaw, sx=ln / 100.0, sy=0.52, sz=0.06, pitch=-ang))
    for w in (-30.0, 30.0):
        qx, qy = px * w, py * w
        bt.add("play_rail", CUBE, [M["dark_metal"]],
               xform(mx + qx, my + qy, (plat_z + gz) / 2 + 22.0, yaw=yaw,
                     sx=ln / 100.0, sy=0.05, sz=0.44, pitch=-ang))
    # low seat wall on the play corner's street side
    wx0, wy0 = cx - dx * s - px * 120.0, cy - dy * s - py * 120.0
    wx1, wy1 = cx - dx * s + px * 120.0, cy - dy * s + py * 120.0
    mx, my = (wx0 + wx1) / 2, (wy0 + wy1) / 2
    bt.box("play_seatwall", mx - 120.0, mx + 120.0, my - 20.0, my + 20.0, gz, gz + 46.0,
           M["stone"], yaw=yaw)


def build_dogrun(bt, cx, cy, gz, _yaw, half_s=350.0):
    """A fenced dog run: double-gate entry, paved run, bench, bin, hoop, ramp, weave poles, water bowls."""
    s = half_s
    # run surface buried 10 cm into the paths and lawn it covers, so no gap shows at its foot
    bt.box("dog_surface", cx - s, cx + s, cy - s, cy + s, gz - 10.0, gz + 4.0, M["pave"],
           shadow=False)
    bt.box("dog_edge_n", cx - s, cx + s, cy + s - 12.0, cy + s, gz + 4.0, gz + 12.0, M["stone"])
    bt.box("dog_edge_s", cx - s, cx + s, cy - s, cy - s + 12.0, gz + 4.0, gz + 12.0, M["stone"])
    fence_h = 120.0
    # post-and-double-rail fence round the run, in segments so the rails butt post to post
    steps = 7
    for k in range(steps):
        t0 = -s + 2.0 * s * k / steps
        t1 = -s + 2.0 * s * (k + 1) / steps
        for (fx, fy, along_x) in ((0.0, s, True), (0.0, -s, True), (s, 0.0, False), (-s, 0.0, False)):
            if along_x:
                ax0, ay0 = cx + t0, cy + fy
                ax1, ay1 = cx + t1, cy + fy
            else:
                ax0, ay0 = cx + fx, cy + t0
                ax1, ay1 = cx + fx, cy + t1
            bt.seg("dog_rail_lo", (ax0, ay0, gz + 45.0), (ax1, ay1, gz + 45.0), 4.0, M["dark_metal"])
            bt.seg("dog_rail_hi", (ax0, ay0, gz + fence_h), (ax1, ay1, gz + fence_h), 4.0,
                   M["dark_metal"])
    # posts: interior divisions per side plus the four corners once (no duplicates),
    # skipping the gate opening on the street side
    for k in range(1, steps):
        t = -s + 2.0 * s * k / steps
        for (fx, fy) in ((0.0, s), (0.0, -s), (s, 0.0), (-s, 0.0)):
            if fx == 0.0:
                qx, qy = cx + t, cy + fy
            else:
                qx, qy = cx + fx, cy + t
            if fy == -s and abs(t) < 110.0:
                continue
            bt.cyl("dog_post", qx, qy, gz - 12.0, gz + fence_h + 6.0, 5.0, M["dark_metal"])
    for (qx, qy) in ((cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s), (cx + s, cy + s)):
        bt.cyl("dog_post", qx, qy, gz - 12.0, gz + fence_h + 6.0, 5.0, M["dark_metal"])
    # double-gate entry on the street side: two gate posts and two steel gates
    gx, gy = cx, cy - s
    bt.cyl("dog_post", gx - 110.0, gy, gz - 12.0, gz + fence_h + 6.0, 6.0, M["dark_metal"])
    bt.cyl("dog_post", gx + 110.0, gy, gz - 12.0, gz + fence_h + 6.0, 6.0, M["dark_metal"])
    for sgn in (-1.0, 1.0):
        mx = gx + sgn * 55.0
        bt.box("dog_gate", mx - 50.0, mx + 50.0, gy - 4.0, gy + 4.0, gz + 10.0, gz + 100.0,
               M["steel"], yaw=0.0)
    # bench and waste bin inside, clear of the agility line
    build_bench(bt, cx - s + 220.0, cy + s - 260.0, 180.0, gz + 4.0)
    bt.cyl("dog_bin", cx + s - 200.0, cy + s - 220.0, gz + 4.0, gz + 84.0, 26.0, M["dark_metal"])
    bt.cyl("dog_bin_lid", cx + s - 200.0, cy + s - 220.0, gz + 84.0, gz + 96.0, 30.0, M["black"])
    # hoop jump: two uprights and an open ring (eight short segments) threaded through them
    hx, hy = cx - 60.0, cy - 40.0
    bt.cyl("dog_hoop_leg", hx - 55.0, hy, gz + 4.0, gz + 116.0, 4.0, M["brushed"])
    bt.cyl("dog_hoop_leg", hx + 55.0, hy, gz + 4.0, gz + 116.0, 4.0, M["brushed"])
    ring_pts = [(hx + 55.0 * math.cos(math.radians(d)), hy,
                 gz + 110.0 + 55.0 * math.sin(math.radians(d))) for d in range(0, 360, 45)]
    for i in range(8):
        bt.seg("dog_hoop", ring_pts[i], ring_pts[(i + 1) % 8], 3.5, M["brushed"])
    # ramp: low platform with a sloped walk up its south side (length along local x at
    # yaw 90, i.e. world y; pitch positive so the north end meets the platform top)
    rx, ry = cx + 120.0, cy - 120.0
    bt.box("dog_ramp_top", rx - 60.0, rx + 60.0, ry - 60.0, ry + 60.0, gz + 56.0, gz + 64.0,
           M["brushed"])
    bt.add("dog_ramp_walk", CUBE, [M["brushed"]],
           xform(rx, ry - 128.0, gz + 32.0, yaw=90.0, sx=1.36, sy=1.4, sz=0.06, pitch=28.07))
    for w in (-55.0, 55.0):
        bt.cyl("dog_ramp_leg", rx + w, ry + 40.0, gz + 4.0, gz + 56.0, 4.0, M["dark_metal"])
    # weave poles: six short poles in a line
    for i in range(6):
        wx = cx - 180.0 + i * 70.0
        bt.cyl("dog_weave", wx, cy + 140.0, gz + 4.0, gz + 94.0, 3.5, M["white"])
    # water station: low trough on legs with a water sheet
    tx, ty = cx + 40.0, cy + 190.0
    for w in (-40.0, 40.0):
        bt.cyl("dog_bowl_leg", tx + w, ty, gz + 4.0, gz + 34.0, 4.0, M["dark_metal"])
    bt.box("dog_bowl", tx - 55.0, tx + 55.0, ty - 25.0, ty + 25.0, gz + 34.0, gz + 52.0,
           M["steel"])
    bt.box("dog_bowl_water", tx - 47.0, tx + 47.0, ty - 17.0, ty + 17.0, gz + 44.0, gz + 48.0,
           M["water"], shadow=False)


def build_park(bt, texts, clear, block, sx0, sx1, sy0, sy1, corner, idx):
    seed = OP.seed(block) * 1000 + {"SW": 11, "SE": 22, "NW": 33, "NE": 44}[corner] + idx
    rng = random.Random(seed)
    span = abs(sx1 - sx0)
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    mm = sample_grounds(clear, sx0, sx1, sy0, sy1)
    if mm is None:
        log("skip %s %s: no ground (landscape does not reach it)" % (block, corner))
        return False
    glo, ghi = mm
    if ghi - glo > OP.SLOPE_BUILD:
        log("skip %s %s: ground spread %.0f over limit %.0f" % (block, corner, ghi - glo,
                                                                OP.SLOPE_BUILD))
        return False
    lawn = ghi + LAWN_UP
    foot = glo - FOOT_DN
    top = lawn + 1100.0
    if not clear.is_clear(sx0, sx1, sy0, sy1, foot, top, what="%s %s park" % (block, corner)):
        return False
    yaw = rng.choice([0.0, 90.0, 180.0, 270.0])
    half = span / 2
    # lawn body and kerb ring
    bt.box("lawn", sx0 + KERB_W, sx1 - KERB_W, sy0 + KERB_W, sy1 - KERB_W, foot, lawn, M["soil"])
    bt.box("lawn_grass", sx0 + KERB_W, sx1 - KERB_W, sy0 + KERB_W, sy1 - KERB_W, lawn, lawn + 6.0,
           M["lawn"], shadow=False)
    bt.box("kerb_n", sx0 + KERB_W, sx1 - KERB_W, sy1 - KERB_W, sy1, foot, lawn + 25.0, M["kerb"])
    bt.box("kerb_s", sx0 + KERB_W, sx1 - KERB_W, sy0, sy0 + KERB_W, foot, lawn + 25.0, M["kerb"])
    bt.box("kerb_e", sx1 - KERB_W, sx1, sy0, sy1, foot, lawn + 25.0, M["kerb"])
    bt.box("kerb_w", sx0, sx0 + KERB_W, sy0, sy1, foot, lawn + 25.0, M["kerb"])
    # cross paths and centre disc
    pz = lawn + 6.0
    bt.box("path_ns", cx - PATH_W / 2, cx + PATH_W / 2, sy0 + KERB_W, sy1 - KERB_W, pz, pz + 6.0,
           M["pave"], shadow=False)
    bt.box("path_ew", sx0 + KERB_W, sx1 - KERB_W, cy - PATH_W / 2, cy + PATH_W / 2, pz, pz + 6.0,
           M["pave"], shadow=False)
    bt.cyl("plaza", cx, cy, pz, pz + 12.0, 330.0, M["stone"], shadow=False)
    gz = pz + 12.0
    # centre feature: fountain, play corner, or dog run, rotating per park
    if idx % 3 == 0:
        build_fountain(bt, cx, cy, gz)
        feat = "fountain"
    elif idx % 3 == 1:
        build_play(bt, cx + 480.0, cy - 560.0, pz, yaw, half_s=240.0)
        feat = "play"
    else:
        build_dogrun(bt, cx, cy, pz, yaw, half_s=350.0)
        feat = "dogrun"
    # trees in the four lawn quadrants
    leaves = [M["leaf_a"], M["leaf_b"], M["leaf_c"], M["leaf_a"]]
    for k, (ox, oy) in enumerate(TREES):
        build_tree(bt, cx + ox, cy + oy, pz, rng, leaves[(k + idx) % len(leaves)])
    # hedges flanking the paths on the north and east inner edges (clear of trees and paths)
    for (hx0, hx1) in [(sx0 + 640.0, cx - 260.0), (cx + 260.0, sx1 - 640.0)]:
        bt.box("hedge_soil", hx0, hx1, sy1 - 370.0, sy1 - 170.0, pz, pz + 10.0, M["soil"],
               shadow=False)
        bt.box("hedge", hx0, hx1, sy1 - 360.0, sy1 - 180.0, pz + 10.0,
               pz + 68.0 + rng.uniform(-6.0, 6.0), M["shrub"])
    for (hy0, hy1) in [(sy0 + 640.0, cy - 260.0), (cy + 260.0, sy1 - 640.0)]:
        bt.box("hedge_soil", sx1 - 370.0, sx1 - 170.0, hy0, hy1, pz, pz + 10.0, M["soil"],
               shadow=False)
        bt.box("hedge", sx1 - 360.0, sx1 - 180.0, hy0, hy1, pz + 10.0,
               pz + 68.0 + rng.uniform(-6.0, 6.0), M["shrub"])
    # benches on the paths facing the centre, bollards flanking the path mouths on the grass
    for (ox, oy, bwy) in [(-560.0, 0.0, 90.0), (560.0, 0.0, -90.0),
                          (0.0, -560.0, 0.0), (0.0, 560.0, 180.0)]:
        build_bench(bt, cx + ox, cy + oy, (bwy + yaw) % 360.0, pz + 6.0)
    for (ox, oy) in [(180.0, half - 160.0), (-180.0, half - 160.0),
                     (180.0, -half + 160.0), (-180.0, -half + 160.0),
                     (half - 160.0, 180.0), (half - 160.0, -180.0),
                     (-half + 160.0, 180.0), (-half + 160.0, -180.0)]:
        build_bollard(bt, cx + ox, cy + oy, pz)
    # name monolith at the street corner: the stone is turned so its broad
    # (140 cm) face fronts the street corner, and the name sits just off that face
    # (half-thickness 18 + 4 cm gap), facing out
    if corner == "SW":
        qx, qy, fyaw = sx0 + 250.0, sy0 + 250.0, 225.0
    elif corner == "SE":
        qx, qy, fyaw = sx1 - 250.0, sy0 + 250.0, 135.0
    elif corner == "NW":
        qx, qy, fyaw = sx0 + 250.0, sy1 - 250.0, 315.0
    else:
        qx, qy, fyaw = sx1 - 250.0, sy1 - 250.0, 45.0
    bt.box("sign_base", qx - 70.0, qx + 70.0, qy - 18.0, qy + 18.0, pz, pz + 100.0, M["stone"],
           yaw=(fyaw - 90.0) % 360.0)
    texts.append((qx + math.cos(math.radians(fyaw)) * 22.0, qy + math.sin(math.radians(fyaw)) * 22.0,
                  pz + 62.0, fyaw))
    clear.claim(sx0, sx1, sy0, sy1, foot, top)
    log("built %s %s (%s, lawn %.0f)" % (block, corner, feat, lawn))
    bump("parks")
    return True


def make_texts(texts, names):
    n = 0
    for k, (qx, qy, qz, fyaw) in enumerate(texts):
        name = names[k % len(names)]
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(qx, qy, qz),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=fyaw))
        c = a.text_render
        try:
            c.set_editor_property("text", name)
        except Exception:  # noqa: BLE001
            c.set_text(name)
        c.set_editor_property("world_size", 30.0)
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=244, b=224, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for sign %d: %s" % (k, e))
        a.set_actor_label("%ssign_%02d" % (P, k))
        a.set_folder_path(FOLDER)
        n += 1
    bump("signs", n)
    log("signs: %d" % n)


def run():
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
    log("removed old %s actors" % P)
    for key in sorted(M):
        if unreal.load_asset(M[key]) is None:
            raise RuntimeError("missing material: %s" % M[key])
    log("materials: all %d paths load" % len(M))
    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    texts = []
    idx = 0
    for district in ["lakeside", "campus", "estates", "fashion", "market", "music", "cinema",
                     "resort"]:
        for block in OP.district_blocks(district):
            try:
                for (sx0, sx1, sy0, sy1, corner) in corner_sites(block):
                    if build_park(bt, texts, clear, block, sx0, sx1, sy0, sy1, corner, idx):
                        idx += 1
            except Exception:
                log("ERROR block %s:\n%s" % (block, traceback.format_exc()))
    if texts:
        make_texts(texts, PARK_NAMES)
    ka, kn = bt.flush()
    log("instanced %d pieces in %d actors" % (kn, ka))
    log("counts: %s" % (counts,))


try:
    run()
except Exception:
    log("FATAL:\n%s" % traceback.format_exc())
with open(LOG_PATH, "w") as f:
    f.write("\n".join(L) + "\n")
print("\n".join(L))
