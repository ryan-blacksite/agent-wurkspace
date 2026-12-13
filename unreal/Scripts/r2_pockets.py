"""r2_pockets (SWARM.md job 150): Ring 2 pocket parks on leftover corners.

Ryan's request, word for word (SWARM.md row 150):
"Ring 2 pocket parks on leftover corners: lawn, trees, benches, a small fountain or play area"

Governing text (SWARM.md, "Ring 2 life (143-150, Dec 13)"):
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's
script first (`r2_oldtown.py` etc.) and match its look; find its buildings at run time with
`city_clear.Clearance` and dress around them, never through them. Stand everything on
`clear.ground(x, y)`; stay off asphalt except parked and moving cars (149); keep kerbs, crossings and
building doors clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING2`
(149 and 150 cover all six). Invented names only, no real brands, no people, no browns on furniture.
Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

And (SWARM.md, "Ring 2: new districts (112-118)"): "The city's second ring, laid out in
`outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`, `RING2_CROSS_STREETS`,
`DISTRICTS_RING2`) ... Nobody has checked that the landscape reaches all of ring 2: where
`clear.ground(x, y)` finds nothing, or only water, skip that spot and log it. Every other rule of
34-39 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`,
`outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names."

What it builds (label prefix r2pk_, folder City/Ring2/Pockets; existing meshes and materials only,
nothing hidden, nothing removed except its own prefix):
- On the four 26 x 26 m corners of every ring 2 block (outskirts_plan.DISTRICTS_RING2, all six
  districts, 3 m inside the block line), wherever the whole site is clear: a walled pocket park.
- Each park: a lawn panel with a stone kerb ring (dropped at the four path mouths), pale-paver cross
  paths with a granite edging, meeting on a stone centre disc, four corner trees (real flare / trunk /
  limb meshes under leaf-cluster crowns in three greens and one flowering cluster), clipped flowering
  hedges along two inner edges, four slatted benches on the paths, four globe lamps ringing the
  centre, eight bollards with warm emissive collars at the path mouths, and a stone name monolith
  with a lit TextRender invented name facing the street corner.
- Centre feature, alternating per park: a square stone fountain (plinth, rim, coping, basin floor,
  water sheet, stepped pedestal, upper bowl with its lip and water, jet column and foam) or a play
  corner (two-tone rubber safety surface, steel A-frame swing set with two swings, a steel slide with
  ladder, deck and side rails, a low seat wall).
- Every site follows the traced ground (lawn top 12 cm over the highest ground under it, kerb and
  plinth down 40 cm under the lowest); sites with no ground, water under them, or ground spread over
  SLOPE_BUILD (2x on hillside, which terraces by design) are skipped and logged. Every site is
  checked with city_clear.Clearance before anything is placed and claimed after.

Run in the live editor (PC session only, after jobs 112-118 whose buildings it dresses around):
    py "Scripts/r2_pockets.py"
Log: r2_pockets.txt next to this script. Safe to re-run: it destroys every r2pk_ actor first.

Fix 155 (SWARM.md "Fix jobs"): (1) the slide line is offset 200 cm sideways of the swing line so the
chute cannot run through a swing seat; (2) the name monolith is turned broad-face to the street
corner with its text 4 cm off that face, facing out.

Photoreal pass (job 186 `pass_r2_pockets_r`, Dec 13). Brought to the photoreal bar, keeping every
piece where it was unless it was plainly wrong:
- Real meshes in place of primitive blobs: tree crowns are the project's leaf-cluster cards
  (SM_ParkX_LeafA/B) on real flare / trunk / limb meshes; benches are the composite seat slats
  (SM_ParkX_SlatSeat) on black steel bar frames (SM_ParkX_Bar); the play corner's pad is framed in
  real rubber (M_Rwx_Rubber) around its sage centre.
- Bug fixes: the swing seat was turned across its chains (now along them); the slide's ladder, deck
  and chute hung off the 240 cm safety surface (the deck moved 70 cm back along the swing line so
  the whole set stands on the rubber, as the old comment claimed); the chute ended 4 cm under the
  surface top (now on it); the deck was unrotated inside a rotated set; the seat wall was sunk into
  the surface; the tree-crown batch key ignored each tree's own leaf material, so every crown in
  the level came out the same green; the fountain's water floated over an open void (basin floor
  added); the kerb ring sealed every path mouth (dropped thresholds now) and the hedge overhung its
  mulch strip.
- Detail: granite path edging, globe park lamps with glass globes, bollard collars, chamfered
  fountain coping, swing chains in links, a stepped bowl and plinth on the fountain, a two-tone play
  pad with a flush frame, flowering hedge caps, a capped name stone.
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

P = "r2pk_"
FOLDER = "City/Ring2/Pockets"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PK = "/Game/Bay/ParkDetail/"
MESH = {
    "flare": PK + "SM_ParkX_Flare",
    "trunk": PK + "SM_ParkX_Trunk",
    "limb": PK + "SM_ParkX_Limb",
    "leaf_a": PK + "SM_ParkX_LeafA",
    "leaf_b": PK + "SM_ParkX_LeafB",
    "slat": PK + "SM_ParkX_SlatSeat",
    "bar": PK + "SM_ParkX_Bar",
}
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
    "rubber": "/Game/City/RiverWalk/Life/M_Rwx_Rubber",
    "bloom_p": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_bloomp",
    "bloom_w": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_bloomw",
    "bench_slat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "black_metal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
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
    """Queues instances by part key; flush() makes one ISM actor per key labelled <prefix><key>.

    The key must name the mesh and the material: two pieces that only share a shape (a tree crown in
    lime and one in plane) must not share a key, or the first material wins for both."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, pitch=0.0, shadow=True):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                         abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100,
                                         pitch=pitch), shadow)

    def cyl(self, key, x, y, z_bot, z_top, r, mat, shadow=True):
        h = z_top - z_bot
        if h <= 0 or r <= 0:
            return
        rr = r / 50.0
        self.add(key, CYL, [mat], xform(x, y, (z_bot + z_top) / 2, 0.0, rr, rr, h / 100.0), shadow)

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
    "Kestrel Court Green", "Bellwether Green", "Merrow Pocket Park", "Lantern Row Green",
    "Cinderbell Green", "Halloway Green", "Pemberton Green", "Sablefern Green",
    "Wrenfield Green", "Oakhollow Green", "Tansley Green", "Vellum Green",
    "Coppershade Green", "Larkspur Green", "Brindle Green", "Fenwick Green",
    "Aldermoor Green", "Cressida Green", "Dunmore Green", "Ellerby Green",
    "Foxglove Green", "Grimsdell Green", "Harlston Green", "Inkwell Green",
    "Jessamine Green", "Kingsfoil Green", "Locksley Green", "Marigold Green",
    "Nettlebed Green", "Owler Green", "Pippin Green", "Quillan Green",
    "Rowdell Green", "Sorrel Green", "Teazel Green", "Umber Green",
    "Vetch Green", "Wildemere Green", "Yarrow Green", "Zennor Green",
    "Ashcombe Green", "Barrowfield Green", "Cinderford Green", "Dapplemere Green",
    "Eldermere Green", "Fernhollow Green", "Goldcrest Green", "Heathermoor Green",
]

SITE = 2600.0       # corner site square, 26 m
INSET = 300.0       # 3 m inside the block line
LAWN_UP = 12.0      # lawn top above the highest ground under the site
FOOT_DN = 40.0      # kerb / plinth footing below the lowest ground
PATH_W = 240.0      # cross path width
KERB_W = 30.0       # kerb ring width
SLIDE_OFF = 190.0   # fix 155: slide line sits this far sideways (local +y) of the swing
                    # line: the A-frame legs span 140 cm, so the chute and rails (120 cm
                    # clear of them) never cross a swing seat, and the deck (235) stays
                    # inside the 240 cm safety pad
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
    """Lowest and highest ground under a site: a 3 x 3 grid, so a mound between the corners counts."""
    zs = []
    for fx in (0.0, 0.5, 1.0):
        for fy in (0.0, 0.5, 1.0):
            z = clear.ground(sx0 + (sx1 - sx0) * fx, sy0 + (sy1 - sy0) * fy)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def build_tree(bt, cx, cy, gz, rng, leaves):
    """A street-scale tree: real flare, trunk and limb meshes under a crown of leaf-cluster cards in
    three greens and one flowering cluster."""
    hs = rng.uniform(0.9, 1.1)
    k = rng.uniform(0.9, 1.15)
    yaw0 = rng.uniform(0.0, 360.0)
    th = 300.0 * hs
    r = 0.30 * k
    bt.add("tree_flare", MESH["flare"], [M["bark"]],
           xform(cx, cy, gz + 15.0, yaw0, 0.34 * k, 0.34 * k, 0.30))
    bt.add("tree_trunk", MESH["trunk"], [M["bark"]],
           xform(cx, cy, gz + th / 2.0, yaw0 + 90.0, r, r, th / 100.0))
    for i in range(3):
        a = yaw0 + i * 120.0 + rng.uniform(-18.0, 18.0)
        tilt = math.radians(rng.uniform(26.0, 38.0))
        ln = rng.uniform(150.0, 190.0)
        ar = math.radians(a)
        bt.add("tree_limb", MESH["limb"], [M["bark"]],
               xform(cx + math.cos(ar) * ln * 0.5 * math.sin(tilt),
                     cy + math.sin(ar) * ln * 0.5 * math.sin(tilt),
                     gz + th + ln * 0.5 * math.cos(tilt),
                     a, 0.24 * k, 0.24 * k, ln / 100.0, pitch=-math.degrees(tilt)))
    top = gz + th + 70.0 * hs
    crown = [(0.0, 0.0, 30.0, 1.20), (105.0, 25.0, 0.0, 0.85), (-95.0, 55.0, 20.0, 0.80),
             (25.0, -105.0, 10.0, 0.90), (-35.0, 95.0, -15.0, 0.78), (15.0, 10.0, 135.0, 0.70),
             (-85.0, -75.0, 75.0, 0.65)]
    for i, (ox, oy, oz, s) in enumerate(crown):
        w = s * k * 2.0
        mat = leaves[i % len(leaves)]
        bt.add("leaf_" + mat.rsplit("/", 1)[-1], MESH["leaf_a" if i % 2 else "leaf_b"], [mat],
               xform(cx + ox, cy + oy, top + oz, rng.uniform(0.0, 360.0), w, w, w * 0.82))
    bump("trees")


def build_bench(bt, cx, cy, yaw, gz):
    """A slatted park bench, its seat long axis along `yaw`: composite slats on black steel frames."""
    r = math.radians(yaw)
    ax, ay = math.cos(r), math.sin(r)        # along the seat
    px, py = -ay, ax                        # across it

    def at(lx, ly, z):
        return (cx + ax * lx + px * ly, cy + ay * lx + py * ly, z)

    for i in range(5):
        x, y, z = at(0.0, -21.0 + i * 10.5, gz + 46.0)
        bt.add("bench_seat", MESH["slat"], [M["bench_slat"]], xform(x, y, z, yaw - 90.0))
    for sg in (-1.0, 1.0):
        x, y, z = at(sg * 72.0, 0.0, gz + 22.0)
        bt.add("bench_frame", MESH["bar"], [M["black_metal"]], xform(x, y, z, yaw, 0.06, 0.44, 0.44))
        x, y, z = at(sg * 72.0, 0.0, gz + 2.0)
        bt.add("bench_foot", MESH["bar"], [M["black_metal"]], xform(x, y, z, yaw, 0.16, 0.50, 0.04))
    x, y, z = at(0.0, 0.0, gz + 12.0)
    bt.add("bench_stretcher", MESH["bar"], [M["black_metal"]], xform(x, y, z, yaw, 1.44, 0.05, 0.05))


def build_bollard(bt, cx, cy, gz):
    bt.cyl("bollard", cx, cy, gz, gz + 68.0, 9.0, M["dark_metal"])
    bt.cyl("bollard_collar", cx, cy, gz + 52.0, gz + 58.0, 9.6, M["bulb"], shadow=False)
    bt.cyl("bollard_cap", cx, cy, gz + 68.0, gz + 72.0, 10.0, M["brushed"])


def build_lamp(bt, cx, cy, gz):
    """A modern globe park lamp: cast base, slim black post, warm glass globe under a cap."""
    bt.cyl("lamp_base", cx, cy, gz, gz + 40.0, 16.0, M["pole"])
    bt.cyl("lamp_base_cap", cx, cy, gz + 40.0, gz + 46.0, 13.0, M["brushed"])
    bt.cyl("lamp_pole", cx, cy, gz + 46.0, gz + 330.0, 6.0, M["pole"])
    bt.cyl("lamp_head", cx, cy, gz + 330.0, gz + 344.0, 12.0, M["pole"])
    bt.sph("lamp_glass", cx, cy, gz + 362.0, 16.0, 16.0, 18.0, M["bulb"], shadow=False)
    bt.cyl("lamp_cap", cx, cy, gz + 380.0, gz + 388.0, 13.0, M["pole"])


def build_fountain(bt, cx, cy, gz):
    """A square stone fountain: plinth, rim, chamfered coping, basin floor, water sheet, pedestal,
    upper bowl with its lip and water, jet column and foam."""
    s = 300.0
    rim_t, rim_h = 40.0, 64.0
    # skirt plinth, 5 cm proud of the rim
    bt.box("fountain_plinth_n", cx - s - 5.0, cx + s + 5.0, cy + s - rim_t - 5.0, cy + s + 5.0, gz, gz + 12.0,
           M["stone_dark"])
    bt.box("fountain_plinth_s", cx - s - 5.0, cx + s + 5.0, cy - s - 5.0, cy - s + rim_t + 5.0, gz, gz + 12.0,
           M["stone_dark"])
    bt.box("fountain_plinth_e", cx + s - rim_t - 5.0, cx + s + 5.0, cy - s + rim_t + 5.0, cy + s - rim_t - 5.0,
           gz, gz + 12.0, M["stone_dark"])
    bt.box("fountain_plinth_w", cx - s - 5.0, cx - s + rim_t + 5.0, cy - s + rim_t + 5.0, cy + s - rim_t - 5.0,
           gz, gz + 12.0, M["stone_dark"])
    # rim walls and basin floor
    bt.box("fountain_rim_n", cx - s, cx + s, cy + s - rim_t, cy + s, gz + 12.0, gz + rim_h, M["stone"])
    bt.box("fountain_rim_s", cx - s, cx + s, cy - s, cy - s + rim_t, gz + 12.0, gz + rim_h, M["stone"])
    bt.box("fountain_rim_e", cx + s - rim_t, cx + s, cy - s + rim_t, cy + s - rim_t, gz + 12.0, gz + rim_h,
           M["stone"])
    bt.box("fountain_rim_w", cx - s, cx - s + rim_t, cy - s + rim_t, cy + s - rim_t, gz + 12.0, gz + rim_h,
           M["stone"])
    bt.box("fountain_floor", cx - s + rim_t, cx + s - rim_t, cy - s + rim_t, cy + s - rim_t, gz + 12.0,
           gz + 26.0, M["concrete"])
    # coping with a chamfer above it
    for (x0, x1, y0, y1) in ((cx - s - 6.0, cx + s + 6.0, cy + s - rim_t - 6.0, cy + s + 6.0),
                            (cx - s - 6.0, cx + s + 6.0, cy - s - 6.0, cy - s + rim_t + 6.0),
                            (cx + s - rim_t - 6.0, cx + s + 6.0, cy - s + rim_t + 6.0, cy + s - rim_t - 6.0),
                            (cx - s - 6.0, cx - s + rim_t + 6.0, cy - s + rim_t + 6.0, cy + s - rim_t - 6.0)):
        bt.box("fountain_coping", x0, x1, y0, y1, gz + rim_h, gz + rim_h + 6.0, M["white"])
    for (x0, x1, y0, y1) in ((cx - s - 3.0, cx + s + 3.0, cy + s - rim_t - 3.0, cy + s + 3.0),
                            (cx - s - 3.0, cx + s + 3.0, cy - s - 3.0, cy - s + rim_t + 3.0),
                            (cx + s - rim_t - 3.0, cx + s + 3.0, cy - s + rim_t + 3.0, cy + s - rim_t - 3.0),
                            (cx - s - 3.0, cx - s + rim_t + 3.0, cy - s + rim_t + 3.0, cy + s - rim_t - 3.0)):
        bt.box("fountain_chamfer", x0, x1, y0, y1, gz + rim_h + 6.0, gz + rim_h + 8.0, M["white"])
    bt.box("fountain_water", cx - s + rim_t, cx + s - rim_t, cy - s + rim_t, cy + s - rim_t,
           gz + 48.0, gz + 52.0, M["water"], shadow=False)
    # pedestal: plinth, shaft; bowl: stepped underside, body, lip, water
    bt.cyl("fountain_ped_base", cx, cy, gz + 26.0, gz + 38.0, 44.0, M["stone_dark"])
    bt.cyl("fountain_pedestal", cx, cy, gz + 38.0, gz + 130.0, 30.0, M["stone"])
    bt.cyl("fountain_bowl_lo", cx, cy, gz + 130.0, gz + 138.0, 52.0, M["white"])
    bt.cyl("fountain_bowl_mid", cx, cy, gz + 138.0, gz + 146.0, 86.0, M["white"])
    bt.cyl("fountain_bowl", cx, cy, gz + 146.0, gz + 160.0, 118.0, M["white"])
    bt.cyl("fountain_bowl_water", cx, cy, gz + 160.0, gz + 163.0, 110.0, M["water"], shadow=False)
    bt.cyl("fountain_jet", cx, cy, gz + 163.0, gz + 316.0, 8.0, M["jet"], shadow=False)
    bt.cyl("fountain_foam", cx, cy, gz + 314.0, gz + 322.0, 30.0, M["white"], shadow=False)
    for i in range(6):
        a = math.radians(i * 60.0)
        rr = 11.0 + (i % 3) * 2.0
        bt.sph("fountain_spray", cx + math.cos(a) * rr, cy + math.sin(a) * rr,
               gz + 302.0 + i * 2.0, 7.0 + (i % 2), 7.0 + (i % 3), 5.0 + (i % 2), M["white"],
               shadow=False)
    bump("fountains")


def build_play(bt, cx, cy, gz, yaw, half_s=240.0):
    """A small play corner: two-tone rubber surface, swing set, slide, seat wall. No people.

    Everything stands on the rubber: the slide line sits SLIDE_OFF to one side of the swing line and
    its deck is 70 cm back along that line, so the chute and ladder stay inside the pad."""
    s = half_s
    inner = s - 30.0
    z8 = gz + 8.0
    bt.box("play_pad", cx - inner, cx + inner, cy - inner, cy + inner, gz, z8, M["play"], shadow=False)
    bt.box("play_frame_pad", cx - s, cx + s, cy + inner, cy + s, gz, z8, M["rubber"])
    bt.box("play_frame_pad", cx - s, cx + s, cy - s, cy - inner, gz, z8, M["rubber"])
    bt.box("play_frame_pad", cx + inner, cx + s, cy - inner, cy + inner, gz, z8, M["rubber"])
    bt.box("play_frame_pad", cx - s, cx - inner, cy - inner, cy + inner, gz, z8, M["rubber"])
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    top_z = z8 + 250.0
    for sgn in (-1.0, 1.0):
        ex, ey = cx + dx * 180.0 * sgn, cy + dy * 180.0 * sgn
        for w in (-70.0, 70.0):
            bt.seg("play_frame", (ex + px * w, ey + py * w, z8), (ex, ey, top_z), 4.0, M["dark_metal"])
        bt.sph("play_joint", ex, ey, top_z, 6.5, 6.5, 6.5, M["black"])
    bt.seg("play_frame", (cx - dx * 180.0, cy - dy * 180.0, top_z),
           (cx + dx * 180.0, cy + dy * 180.0, top_z), 4.0, M["dark_metal"])
    for sgn in (-0.5, 0.5):
        sx, sy = cx + dx * 180.0 * sgn, cy + dy * 180.0 * sgn
        seat_z = z8 + 62.0
        for w in (-24.0, 24.0):
            wx, wy = sx + px * w, sy + py * w
            n = 4
            for k in range(n):
                za = seat_z + (top_z - 4.0 - seat_z) * k / n
                zb = seat_z + (top_z - 4.0 - seat_z) * (k + 1) / n
                off = 1.2 if k % 2 else -1.2
                bt.seg("play_chain", (wx + px * off, wy + py * off, za),
                       (wx - px * off, wy - py * off, zb), 0.8, M["brushed"], shadow=False)
        # the seat hangs along the chain pair (local +y), not across it
        bt.box("play_seat", sx - 26.0, sx + 26.0, sy - 13.0, sy + 13.0, seat_z - 6.0, seat_z,
               M["black"], yaw=yaw + 90.0)
    # slide: deck and ladder at local x -180, chute running out to local x +70
    bx, by = cx - dx * 180.0 + px * SLIDE_OFF, cy - dy * 180.0 + py * SLIDE_OFF
    plat_z = z8 + 150.0
    for w in (-28.0, 28.0):
        bt.seg("play_post", (bx + px * w, by + py * w, z8), (bx + px * w, by + py * w, plat_z + 70.0),
               2.5, M["steel"])
    for i in range(5):
        z = z8 + 24.0 + i * 30.0
        bt.seg("play_rung", (bx - px * 28.0, by - py * 28.0, z), (bx + px * 28.0, by + py * 28.0, z),
               1.6, M["brushed"])
    bt.box("play_deck", bx - 45.0, bx + 45.0, by - 45.0, by + 45.0, plat_z - 8.0, plat_z, M["brushed"],
           yaw=yaw)
    for w in (-45.0, 45.0):
        bt.seg("play_guard", (bx + px * w, by + py * w, plat_z), (bx + px * w, by + py * w, plat_z + 70.0),
               1.8, M["brushed"])
    ex, ey = bx + dx * 250.0, by + dy * 250.0
    z_end = z8 + 2.0
    ln = math.hypot(250.0, plat_z - z_end)
    ang = math.degrees(math.asin((plat_z - z_end) / ln))
    mx, my = (bx + ex) / 2.0, (by + ey) / 2.0
    mz = (plat_z + z_end) / 2.0
    bt.add("play_chute", CUBE, [M["brushed"]],
           xform(mx, my, mz, yaw=yaw, sx=ln / 100.0, sy=0.54, sz=0.05, pitch=-ang))
    for w in (-28.0, 28.0):
        bt.add("play_chute_rail", CUBE, [M["dark_metal"]],
               xform(mx + px * w, my + py * w, mz + 20.0, yaw=yaw, sx=ln * 0.9 / 100.0, sy=0.05, sz=0.40,
                     pitch=-ang))
    # low seat wall on the play corner's outer side, standing on the pad, its long axis across
    # the set (local +y) so it stays on the rubber
    wmx, wmy = cx - dx * (s - 26.0), cy - dy * (s - 26.0)
    bt.box("play_seatwall", wmx - 20.0, wmx + 20.0, wmy - 110.0, wmy + 110.0, z8, z8 + 44.0,
           M["stone"], yaw=yaw)
    bt.box("play_seatwall_cap", wmx - 24.0, wmx + 24.0, wmy - 114.0, wmy + 114.0, z8 + 44.0, z8 + 50.0,
           M["white"], yaw=yaw)
    bump("plays")


def build_park(bt, texts, clear, block, sx0, sx1, sy0, sy1, corner, idx, district):
    seed = OP.seed(block) * 1000 + {"SW": 11, "SE": 22, "NW": 33, "NE": 44}[corner] + idx
    rng = random.Random(seed)
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    mm = sample_grounds(clear, sx0, sx1, sy0, sy1)
    if mm is None:
        log("skip %s %s: no ground (landscape does not reach it)" % (block, corner))
        return False
    glo, ghi = mm
    limit = OP.SLOPE_BUILD * (2.0 if district == "hillside" else 1.0)
    if ghi - glo > limit:
        log("skip %s %s: ground spread %.0f over limit %.0f" % (block, corner, ghi - glo, limit))
        return False
    lawn = ghi + LAWN_UP
    foot = glo - FOOT_DN
    top = lawn + 1200.0
    if not clear.is_clear(sx0, sx1, sy0, sy1, foot, top, what="%s %s park" % (block, corner)):
        return False
    yaw = rng.choice([0.0, 90.0, 180.0, 270.0])
    half = abs(sx1 - sx0) / 2.0
    # lawn body and grass cap
    bt.box("lawn", sx0 + KERB_W, sx1 - KERB_W, sy0 + KERB_W, sy1 - KERB_W, foot, lawn, M["soil"])
    bt.box("lawn_grass", sx0 + KERB_W, sx1 - KERB_W, sy0 + KERB_W, sy1 - KERB_W, lawn, lawn + 6.0,
           M["lawn"], shadow=False)
    # kerb ring, dropped at the four path mouths so a path meets the street flush
    g = PATH_W / 2.0
    kz1 = lawn + 25.0
    for (ya, yb) in ((sy1 - KERB_W, sy1), (sy0, sy0 + KERB_W)):
        bt.box("kerb", sx0 + KERB_W, cx - g, ya, yb, foot, kz1, M["kerb"])
        bt.box("kerb", cx + g, sx1 - KERB_W, ya, yb, foot, kz1, M["kerb"])
        bt.box("kerb_drop", cx - g, cx + g, ya, yb, foot, lawn + 12.0, M["kerb"])
    for (xa, xb) in ((sx1 - KERB_W, sx1), (sx0, sx0 + KERB_W)):
        bt.box("kerb", xa, xb, sy0, cy - g, foot, kz1, M["kerb"])
        bt.box("kerb", xa, xb, cy + g, sy1, foot, kz1, M["kerb"])
        bt.box("kerb_drop", xa, xb, cy - g, cy + g, foot, lawn + 12.0, M["kerb"])
    # cross paths with a granite edging, and the centre disc
    pz = lawn + 6.0
    bt.box("path_ns", cx - g, cx + g, sy0 + KERB_W, sy1 - KERB_W, pz, pz + 6.0, M["pave"], shadow=False)
    for (xa, xb) in ((sx0 + KERB_W, cx - g), (cx + g, sx1 - KERB_W)):   # split at the crossing
        bt.box("path_ew", xa, xb, cy - g, cy + g, pz, pz + 6.0, M["pave"], shadow=False)
    for sg in (-1.0, 1.0):
        for (ya, yb) in ((sy0 + KERB_W, cy - g), (cy + g, sy1 - KERB_W)):
            bt.box("path_edge", cx + sg * g, cx + sg * (g + 8.0), ya, yb, pz, pz + 6.0,
                   M["stone_dark"], shadow=False)
        for (xa, xb) in ((sx0 + KERB_W, cx - g - 8.0), (cx + g + 8.0, sx1 - KERB_W)):
            bt.box("path_edge", xa, xb, cy + sg * g, cy + sg * (g + 8.0), pz, pz + 6.0,
                   M["stone_dark"], shadow=False)
    bt.cyl("plaza", cx, cy, pz, pz + 12.0, 330.0, M["stone"], shadow=False)
    gz = pz + 12.0
    # centre feature: fountain on even parks, play corner on odd
    if idx % 2 == 0:
        build_fountain(bt, cx, cy, gz)
        feat = "fountain"
    else:
        build_play(bt, cx + 480.0, cy - 560.0, pz, yaw, half_s=240.0)
        feat = "play"
    # trees in the four lawn quadrants
    greens = [M["leaf_a"], M["leaf_b"], M["leaf_c"]]
    for k, (ox, oy) in enumerate(TREES):
        rot = (k + idx) % 3
        build_tree(bt, cx + ox, cy + oy, pz, rng, greens[rot:] + greens[:rot] + [M["bloom_w"]])
    # clipped flowering hedges on the north and east inner edges (clear of trees and paths)
    for (hx0, hx1) in [(sx0 + 640.0, cx - 260.0), (cx + 260.0, sx1 - 640.0)]:
        ht = pz + 68.0 + rng.uniform(-6.0, 6.0)
        bt.box("hedge_soil", hx0, hx1, sy1 - 380.0, sy1 - 180.0, pz, pz + 10.0, M["soil"], shadow=False)
        bt.box("hedge", hx0 + 10.0, hx1 - 10.0, sy1 - 370.0, sy1 - 190.0, pz + 10.0, ht, M["shrub"])
        bt.box("hedge_bloom", hx0 + 15.0, hx1 - 15.0, sy1 - 365.0, sy1 - 195.0, ht, ht + 8.0,
               M["bloom_p"])
    for (hy0, hy1) in [(sy0 + 640.0, cy - 260.0), (cy + 260.0, sy1 - 640.0)]:
        ht = pz + 68.0 + rng.uniform(-6.0, 6.0)
        bt.box("hedge_soil", sx1 - 380.0, sx1 - 180.0, hy0, hy1, pz, pz + 10.0, M["soil"], shadow=False)
        bt.box("hedge", sx1 - 370.0, sx1 - 190.0, hy0 + 10.0, hy1 - 10.0, pz + 10.0, ht, M["shrub"])
        bt.box("hedge_bloom", sx1 - 365.0, sx1 - 195.0, hy0 + 15.0, hy1 - 15.0, ht, ht + 8.0,
               M["bloom_w"])
    # benches on the paths (seat along the path), bollards flanking the path mouths on the grass
    for (ox, oy, bwy) in [(-560.0, 0.0, 180.0), (560.0, 0.0, 0.0), (0.0, -560.0, 90.0),
                         (0.0, 560.0, 270.0)]:
        build_bench(bt, cx + ox, cy + oy, (bwy + yaw) % 360.0, pz + 6.0)
        bump("benches")
    for (ox, oy) in [(180.0, half - 160.0), (-180.0, half - 160.0),
                     (180.0, -half + 160.0), (-180.0, -half + 160.0),
                     (half - 160.0, 180.0), (half - 160.0, -180.0),
                     (-half + 160.0, 180.0), (-half + 160.0, -180.0)]:
        build_bollard(bt, cx + ox, cy + oy, pz)
        bump("bollards")
    # globe lamps ringing the centre disc, on the diagonals between the paths, just off the plaza
    for (ox, oy) in [(255.0, 255.0), (-255.0, 255.0), (255.0, -255.0), (-255.0, -255.0)]:
        build_lamp(bt, cx + ox, cy + oy, pz)
        bump("lamps")
    # name monolith at the street corner, text facing the corner diagonal
    if corner == "SW":
        qx, qy, fyaw = sx0 + 250.0, sy0 + 250.0, 225.0
    elif corner == "SE":
        qx, qy, fyaw = sx1 - 250.0, sy0 + 250.0, 135.0
    elif corner == "NW":
        qx, qy, fyaw = sx0 + 250.0, sy1 - 250.0, 315.0
    else:
        qx, qy, fyaw = sx1 - 250.0, sy1 - 250.0, 45.0
    # the stone is turned so its broad (200 cm) face fronts the street corner, and the name sits
    # just off that face (half-thickness 16 + 4 cm gap), facing out (fix 155)
    bt.box("sign_base", qx - 100.0, qx + 100.0, qy - 16.0, qy + 16.0, pz, pz + 100.0, M["stone"],
           yaw=(fyaw - 90.0) % 360.0)
    bt.box("sign_cap", qx - 96.0, qx + 96.0, qy - 13.0, qy + 13.0, pz + 100.0, pz + 104.0, M["white"],
           yaw=(fyaw - 90.0) % 360.0)
    bt.box("sign_plinth", qx - 106.0, qx + 106.0, qy - 22.0, qy + 22.0, pz, pz + 10.0, M["stone_dark"],
           yaw=(fyaw - 90.0) % 360.0)
    bx, by = qx + math.cos(math.radians(fyaw)) * 17.5, qy + math.sin(math.radians(fyaw)) * 17.5
    bt.box("sign_light", bx - 40.0, bx + 40.0, by - 1.5, by + 1.5, pz + 24.0, pz + 26.0, M["bulb"],
           yaw=(fyaw - 90.0) % 360.0, shadow=False)
    texts.append((qx + math.cos(math.radians(fyaw)) * 20.0, qy + math.sin(math.radians(fyaw)) * 20.0,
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
        c.set_editor_property("world_size", 11.0)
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
    gone = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            gone += 1
    log("removed %d old %s actors" % (gone, P))
    for key in sorted(M):
        if unreal.load_asset(M[key]) is None:
            raise RuntimeError("missing material: %s" % M[key])
    for key in sorted(MESH):
        if unreal.load_asset(MESH[key]) is None:
            raise RuntimeError("missing mesh: %s" % MESH[key])
    log("materials: all %d paths load; meshes: all %d paths load" % (len(M), len(MESH)))
    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    texts = []
    idx = 0
    for district in OP.DISTRICTS_RING2:
        for block in OP.district_blocks(district):
            try:
                for (sx0, sx1, sy0, sy1, corner) in corner_sites(block):
                    if build_park(bt, texts, clear, block, sx0, sx1, sy0, sy1, corner, idx,
                                  district):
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
