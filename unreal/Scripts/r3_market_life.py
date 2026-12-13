"""r3_market_life: Night Market street life, ring 3 west south (job 353 of the office swarm).

SWARM.md job table, row 353, word for word:
"| 353 | `r3_market_life` | Night Market street life: lantern strings over the lanes, stall carts, shared tables,
neon menu boards, scooters | `mktl_` | `City/Ring3/Market/Life` | 195 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13): add-only", word for word (the parts that bind this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings 190-198 put
up, loaded with places to hang out (Ryan's utopia rule). Read that district's script first (`r3_lakeside.py` etc.) and
match its look; find its buildings at run time with `city_clear.Clearance` and dress around them, never through them.
Stand everything on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it (ring 3's
landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs, crossings and building doors
clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3` (357-359 cover all of ring 3). Invented
names only, no real brands, no people, no browns on furniture. 359 `r3_seams` works like 187 `r2_seams`: new pieces
only, matching `ring3_roads_r.py`/`ring2_roads.py`. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family)."

What it builds (label prefix mktl_, folder City/Ring3/Market/Life, generated project meshes and existing materials only):
- The Night Market district is blocks J-K x S1-S4 (outskirts_plan.DISTRICTS_RING3["market"],
  district_plan.THEMES["market"]), already built by r3_market.py (prefix mktx_, job 195), with the hangout layer
  hang_market.py (hmkx_) on part of it. This script finds all of that at run time with city_clear.Clearance and
  dresses the 15 m band inside every block line:
  * lantern strings over the lanes: slim black poles with brass collars on both sides of the walk, a sagging cable
    between them, glowing paper lanterns hung along it with warm bulbs between.
  * stall carts: wheeled market carts with a counter, a striped canopy with a scalloped valance and bulbs, goods on
    the counter, a warm stove, a hanging invented name board.
  * shared tables: long communal tables with bench seats, a lit table lantern and a tray of bowls.
  * neon menu boards: a standing black board in a brass frame with a glowing border and two coloured text lines
    (invented food words, no brands).
  * scooters: rows of three parked delivery scooters (different paints, delivery box, mirrors, warm headlight and
    red tail light).
- Every piece stands on clear.ground(x, y), is checked with Clearance.is_clear() over its whole footprint and full
  height and claimed after; on a slope it gets a level stone pad from under the lowest to above the highest ground
  so nothing floats. Anything not clear (or with no land, water, or too steep) is skipped and logged.

Photoreal pass (job 457, edits this script in place, same prefix mktl_ and folder; placements, RNG seeds and
counts unchanged unless a piece was plainly wrong, logged here):
- No engine primitives: boxes, cylinders, cones and spheres are now generated chamfered/lathe meshes
  (SM_Mktl_* built once at run start, the street_life/par_sky_pools recipe), and the wheels are the Traffic
  kit's real SM_Traf_Tyre_std / SM_Traf_Rim_std meshes at raw scale.
- Bug fixes found in pass 1: (a) the paper-lantern drop/cap/foot cylinders passed an absolute z as their
  length, so r6 columns ran hundreds of cm up through the cable; lengths are now the real 24/8/8 cm and
  the lantern is a ribbed lathe mesh. (b) scooter_row passed 62 degrees as the sub-frame yaw (its third
  argument), turning every scooter 57-67 degrees across the row; it is now a +/-5 degree stagger.
  (c) shared tables on the north/south sides were built at world yaw 0, running across the lane; they
  now take the side's yaw like every other piece. (d) the solid white steam ball on the cart pot is gone
  (lidded lathe pot with a knob now); (e) scooter grips were vertical pucks on the bar ends, now rods
  along the bar; (f) the cart sign rod ended in air 4 cm in front of the canopy edge, now tied to it by a
  bracket arm; (g) coplanar faces fixed where a brass seat strip and the cart kick plate sat flush in the
  surface under them (now 0.5-0.6 cm proud/embedded).
- Photoreal pass 2: cart canopies are striped (cream + red/teal/navy slats, striped front valance with
  scallops, was one solid slab); bench slats are pale stone (was BenchWood, a brown); table bowls are open
  lathe bowls with a pale rice mound on a steel tray (was solid white cylinders); the crate is a slatted
  open crate; the table lantern is lit glass (MI_SF_Glass shell over a warm emissive core, lathe cap);
  lantern poles are lathe base/tapered shaft/collar/finial; long cart names shrink to fit their board.
- Log of moves: none. The table-yaw and scooter-yaw fixes above correct a piece's facing in its own
  checked pad; no piece moved to a new spot.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with mktl_, and nothing else. It never
  moves, hides or deletes anything it did not make; it hides nothing (this job lists no hide-not-delete actors).
- Every piece stays inside the Night Market district's blocks (a block guard on every checked box).
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
- Real point lights are few, warm and cast no shadows; lanterns and bulbs are emissive.

Run in the live editor (PC session only, after job 195 r3_market):
    py "Scripts/r3_market_life.py"
Log: r3_market_life.txt next to this script.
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

P = "mktl_"
FOLDER = "City/Ring3/Market/Life"
THEME = "market"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed
# (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "bench_stone": [SF + "MI_SF_PaleStone", LX + "M_Lifex_TableTop"],   # pale stone seats, no brown wood
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_red": [SF + "MI_SF_AwningRed"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_AwningGreen"],
    "lit_glass": [SF + "MI_SF_Glass", RB + "M_RB_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", RB + "M_RB_DownlightDim"],
    "neon_pink": [SF + "MI_SF_NeonPink", "/Game/City/Signage/M_SGN_GlowWhite"],
    "neon_cyan": [SF + "MI_SF_NeonCyan", "/Game/City/Signage/M_SGN_GlowWhite"],
    "neon_amber": [SF + "MI_SF_NeonAmber", "/Game/City/Signage/M_SGN_GlowWhite"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim_std": [TR + "M_Traf_Rim_std"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

# Invented names only (never a real business). Carts take them in order, per run.
CART_NAMES = [
    "The Ember Cart", "Mooncart Noodles", "The Paper Crane Cart", "Cinder & Clay", "Little Lantern Cart",
    "The Brass Skewer", "Nightbloom Tea", "The Copper Ladle", "Anise & Ash", "The Midnight Bun",
    "Pomelo Cart", "The Gilded Spoon", "Salt & Ember", "The Jade Cup", "Lychee Cart",
    "The Velvet Ladle", "Golden Bowl", "The Hungry Fox", "Pepper & Plum", "The Sizzle Cart",
]
# Menu board lines: invented food words and a colour each (a neon tube reads by its colour).
MENU_LINES = [
    ("NOODLES", "hand pulled", (255, 86, 168)),
    ("BAO", "steamed", (86, 220, 255)),
    ("SKEWERS", "charred", (255, 176, 84)),
    ("TEA", "jasmine", (140, 255, 190)),
    ("HOT POT", "spicy", (255, 120, 96)),
    ("DUMPLINGS", "six kinds", (255, 214, 120)),
    ("CONGEE", "midnight", (190, 160, 255)),
    ("SESAME", "sweet", (255, 236, 160)),
    ("WONTON", "in broth", (120, 220, 255)),
    ("RICE", "clay pot", (230, 255, 170)),
    ("PLUM", "iced", (255, 160, 200)),
    ("MANGO", "sticky", (255, 220, 120)),
]

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# Photoreal pass: no engine primitives. Boxes/cylinders/cones/spheres below are these generated meshes
# (built once in build_meshes(), before anything is destroyed), and the wheels are the Traffic kit's real
# tyre/rim meshes (100 cm bounding box at scale 1, axle along local y: raw scales, as in r2_techpark_life).
ASSETS = "/Game/City/Ring3/Market/Life"
TYRE = TR + "SM_Traf_Tyre_std"
RIM = TR + "SM_Traf_Rim_std"
MESH = {}             # mesh key -> asset path, filled by build_meshes()

HALF = 3000.0          # the district's buildable half square: 90 m block less EDGE_KEEP (15 m) each side
BAND_IN = HALF + 480.0    # inner furniture line: 3.3 m off a building's plinth face, the walking lane stays clear
BAND_MID = HALF + 650.0
BAND_OUT = HALF + 1260.0  # outer furniture line, short of the kerb-side planter beds r3_market lays
H_IN, H_OUT = 470.0, 500.0    # lantern pole heights
LANTERN_SAG = 55.0
MAX_SPANS = 40
MAX_CARTS = 20
MAX_TABLES = 24
MAX_BOARDS = 20
MAX_SCOOT_ROWS = 12
MAX_SIGNS = 70
MAX_LIGHTS = 26
BLOCKS = []           # (block name, (x0, x1, y0, y1)), set in run()
SIGNS = [0]
LIGHTS = [0]
NAME_I = [0]
USED_NAMES = set()
MENU_I = [0]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


def next_cart_name():
    while NAME_I[0] < len(CART_NAMES):
        n = CART_NAMES[NAME_I[0]]
        NAME_I[0] += 1
        if n not in USED_NAMES:
            USED_NAMES.add(n)
            return n
    n = f"The Lantern Cart {NAME_I[0] + 1}"
    NAME_I[0] += 1
    USED_NAMES.add(n)
    return n


def next_menu():
    line = MENU_LINES[MENU_I[0] % len(MENU_LINES)]
    MENU_I[0] += 1
    return line


# ------------------------------------------------------------------ generated meshes (the pass)
# The raw-mesh machinery of street_life.py / par_sky_pools.py, copied here (nothing is imported across
# jobs): every visible piece is a real mesh with a profile and thickness, built once from raw triangles.
# Local frames are stated per builder; chamfered boxes and the round/cone/sphere bars are centred on the
# origin and 100 cm across, so Batch scales them exactly as it scaled the engine shapes they replace.
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out"/"in",
    axis point) for walls round a vertical axis, ("dir", vector) for flat faces. oriented() turns every
    triangle to match, so the builders need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)   # along z
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)   # along y
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)   # along x
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the
        wall faces the axis (a bowl's inside)."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                     (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b-a, c-a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (street_life.build_mesh's recipe). Created in the PC
    session's project on first run (never committed as a .uasset, never deleted); rebuilt if it exists."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):   # no empty slot (Map Check)
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _bowl_md():
    """An open bowl, foot at z 0, rim r 9.5 at z 11: outer wall, inner wall, flat rim ring and inner floor."""
    md = MD()
    md.lathe(0.0, 0.0, [(0.0, 4.6), (0.8, 4.9), (2.5, 6.8), (6.0, 8.6), (10.0, 9.4), (11.0, 9.5)], 20,
             top=False, bottom=True)
    md.lathe(0.0, 0.0, [(3.2, 3.2), (5.0, 5.8), (8.0, 7.8), (10.6, 8.6)], 20, top=False, inner=True)
    md.disc(0.0, 0.0, 3.2, 3.2, 20, up=1.0)
    for j in range(20):
        a0, a1 = 2 * math.pi * j / 20, 2 * math.pi * (j + 1) / 20
        md.quad([(8.6 * math.cos(a0), 8.6 * math.sin(a0), 10.6), (9.5 * math.cos(a0), 9.5 * math.sin(a0), 11.0),
                 (9.5 * math.cos(a1), 9.5 * math.sin(a1), 11.0), (8.6 * math.cos(a1), 8.6 * math.sin(a1), 10.6)],
                ("dir", (0.0, 0.0, 1.0)))
    return md


def _crate_md():
    """A slatted market crate, 44 x 40, 18.5 tall, foot at z 0: bottom, corner posts, two slats and a top
    rail a side, open top (the buns heaped in it show above the rail)."""
    md = MD()
    md.box(-22, 22, -20, 20, 0.0, 2.0, 0.4)
    for cx in (-20.5, 19.0):
        for cy in (-18.5, 15.5):
            md.box(cx, cx + 3.0, cy, cy + 3.0, 0.0, 18.5, 0.4)
    for z0, z1 in ((3.0, 8.0), (10.5, 16.0), (16.5, 18.5)):
        md.box(-20, 20, 18.0, 20.0, z0, z1, 0.4)   # short walls butt between the long ones: no corner overlap
        md.box(-20, 20, -20.0, -18.0, z0, z1, 0.4)
        md.box(20.0, 22.0, -20, 20, z0, z1, 0.4)
        md.box(-22.0, -20.0, -20, 20, z0, z1, 0.4)
    return md


def build_meshes():
    """Every generated mesh, built once before anything is destroyed (a failure leaves the old build intact).
    Centred 100 cm meshes: chamfer_box (e 1.5), soft_box (e 7, seats), round_bar, taper_bar, cone, sphere.
    Foot-at-z0 meshes: lantern (ribbed, centred z -26..26), bulb (centred), bowl, pot (lidded), lamp_glass,
    lant_cap, pole_base, pole_shaft (0..100, scale z), pole_collar, finial, crate."""
    specs = {
        "chamfer_box": MD().box(-50, 50, -50, 50, -50, 50, 1.5),
        "soft_box": MD().box(-50, 50, -50, 50, -50, 50, 7.0),
        "round_bar": MD().lathe(0.0, 0.0, [(-50.0, 50.0), (50.0, 50.0)], 20, top=True, bottom=True),
        "taper_bar": MD().lathe(0.0, 0.0, [(-50.0, 50.0), (50.0, 32.0)], 20, top=True, bottom=True),
        "cone": MD().lathe(0.0, 0.0, [(-50.0, 50.0), (50.0, 1.0)], 20, top=True, bottom=True),
        "sphere": MD().lathe(0.0, 0.0, [(-50.0, 0.6), (-40.0, 30.0), (-25.0, 43.3), (-10.0, 49.0), (0.0, 50.0),
                                        (10.0, 49.0), (25.0, 43.3), (40.0, 30.0), (50.0, 0.6)], 20,
                             top=True, bottom=True),
        "lantern": MD().lathe(0.0, 0.0, [(-26.0, 3.0), (-24.0, 10.0), (-22.0, 13.2), (-20.0, 16.8),
                                         (-18.0, 18.2), (-16.0, 19.4), (-13.0, 20.1), (-10.0, 20.5),
                                         (-7.0, 20.7), (-4.0, 20.8), (0.0, 20.8), (4.0, 20.8), (7.0, 20.7),
                                         (10.0, 20.5), (13.0, 20.1), (16.0, 19.4), (18.0, 18.2), (20.0, 16.8),
                                         (22.0, 13.2), (24.0, 10.0), (26.0, 3.0)], 24, top=True, bottom=True),
        "bulb": MD().lathe(0.0, 0.0, [(-5.5, 0.6), (-4.0, 2.6), (-1.5, 3.4), (1.0, 3.2), (3.5, 2.2),
                                      (5.0, 1.0), (5.8, 0.5)], 16, top=True, bottom=True),
        "bowl": _bowl_md(),
        "pot": MD().lathe(0.0, 0.0, [(0.0, 11.0), (1.0, 13.6), (3.0, 15.4), (10.0, 16.2), (18.0, 16.2),
                                     (20.5, 15.8), (22.0, 14.0), (23.0, 10.5), (24.0, 5.0), (24.6, 0.8)], 24,
                          top=True, bottom=False),
        "lamp_glass": MD().lathe(0.0, 0.0, [(0.0, 3.6), (1.5, 4.8), (4.0, 5.1), (16.0, 5.1), (18.5, 4.8),
                                            (20.0, 3.6)], 20, top=True, bottom=True),
        "lant_cap": MD().lathe(0.0, 0.0, [(0.0, 8.2), (1.5, 7.8), (5.0, 4.5), (8.0, 1.8), (9.0, 0.8)], 20,
                               top=True),
        "pole_base": MD().lathe(0.0, 0.0, [(0.0, 15.0), (1.5, 14.2), (5.0, 11.5), (9.0, 10.2), (20.0, 9.2),
                                           (32.0, 8.6), (40.0, 8.4)], 20, top=False, bottom=False),
        "pole_shaft": MD().lathe(0.0, 0.0, [(0.0, 4.9), (50.0, 4.1), (100.0, 3.3)], 16, top=False, bottom=False),
        "pole_collar": MD().lathe(0.0, 0.0, [(0.0, 5.6), (1.5, 6.9), (6.5, 6.9), (8.0, 5.6)], 16,
                                 top=False, bottom=False),
        "finial": MD().lathe(0.0, 0.0, [(0.0, 1.8), (2.0, 4.6), (6.0, 5.3), (10.0, 4.6), (13.0, 2.6),
                                        (15.0, 0.8)], 16, top=True),
        "crate": _crate_md(),
    }
    for key, md in specs.items():
        MESH[key] = f"{ASSETS}/SM_Mktl_" + "".join(w.capitalize() for w in key.split("_"))
        mesh_asset(MESH[key].rsplit("/", 1)[-1], md)
    log(f"meshes: {len(MESH)} generated in {ASSETS}")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "neon", "head_lamp", "tail_lamp")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, soft=False):
        """A chamfered box mesh (100 cm at scale 1, centred) scaled to sx x sy x sz; soft = the e7 box (seats)."""
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, MESH["soft_box" if soft else "chamfer_box"], mk,
                  xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A tapered round bar centred on x, y, z, its axis along local z before the turn (top r 0.64x)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, MESH["taper_bar"], mk,
                  xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, MESH["cone"], mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        """A generated sphere mesh scaled to radii rx, ry, rz (buns, mirror heads, rounded bodywork)."""
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, MESH["sphere"], mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a generated (MESH key) or existing project mesh at raw scales (wheels, lanterns)."""
        path = MESH.get(mesh, mesh)
        if not path.startswith("/"):
            raise KeyError(f"mesh {mesh!r} is not a generated mesh key or an asset path")
        self._put(label, path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def seg(self, label, mk, p0, p1, r):
        """A round bar mesh stretched from world point p0 to world point p1 (a real cable, not a box)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, MESH["round_bar"], mk,
                  xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((f"{label}_{len(self.texts)}", text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((f"{label}_{len(self.lights)}", x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for t in other.texts:
            self.texts.append((f"{t[0]}_m{len(self.texts)}",) + t[1:])
        for li in other.lights:
            self.lights.append((f"{li[0]}_m{len(self.lights)}",) + li[1:])

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, soft=False):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll, soft)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, soft=False):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll, soft)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """A generated/existing mesh instance at (lx, ly, zc) in this frame, raw scales (see Batch.mesh)."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rod_to(f, label, mk, x0, y0, z0, x1, y1, z1, r):
    """A cylinder from one local point to another (in f's frame), r its radius."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.6:
        return
    hl = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(-hl, dz))   # the cylinder's z axis maps to (-sin p, 0, cos p): see RULES.md
    f.rod(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, ln, r, yaw=yaw, pitch=pitch)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ ground and block guard
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 3 has not all been checked for land)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


def block_at(x0, x1, y0, y1):
    """The Night Market block a box is fully inside, or None (never a street or another district)."""
    for name, (bx0, bx1, by0, by1) in BLOCKS:
        if x0 >= bx0 and x1 <= bx1 and y0 >= by0 and y1 <= by1:
            return name
    return None


def place_pad(b, clear, f, lx, ly, yaw, hx, hy, h, what, max_slope=45.0, pad_mk="pavers"):
    """Ground under a footprint at f(lx, ly) turned yaw, when it is flat enough, inside the district and clear up
    to h above it (checked and claimed). Builds a level stone pad over the slope and returns a Frame on its top,
    or None (logged)."""
    wx, wy = f.world(lx, ly)
    zs = []
    for ox, oy in ((0.0, 0.0), (-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = land(clear, x, y)
        if z is None:
            log(f"skip {what}: no land")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    mn, mx = min(zs), max(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2.0 * hx + 16.0, 2.0 * hy + 16.0, yaw)
    if block_at(x0, x1, y0, y1) is None:
        log(f"skip {what}: outside the Night Market blocks")
        return None
    if not clear.is_clear(x0, x1, y0, y1, mn - 10.0, mx + h + 5.0, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, mn - 10.0, mx + h + 5.0)
    top = mx
    if span > 1.0:
        b.box(f"pad_{pad_mk}", pad_mk, wx, wy, (mn - 6.0 + mx + 2.0) / 2.0,
              2.0 * hx + 12.0, 2.0 * hy + 12.0, mx + 2.0 - (mn - 6.0), yaw)
        top = mx + 2.0
    return Frame(b, wx, wy, top, yaw)


def add_text(fr, label, text, lx, ly, zc, size, rgb, yaw=0.0):
    """A sign line, under the district's text budget (TextRender actors are one actor each)."""
    if SIGNS[0] >= MAX_SIGNS:
        return False
    SIGNS[0] += 1
    fr.text(label, text, lx, ly, zc, size, rgb, yaw)
    return True


def maybe_light(b, x, y, z, intensity=260.0, radius=800.0, rgb=(255, 190, 130)):
    if LIGHTS[0] >= MAX_LIGHTS:
        return False
    LIGHTS[0] += 1
    b.light("warm_light", x, y, z, intensity, radius, rgb)
    return True


# ================================================================== props
def lantern_pole(ff, h, base_bottom=-2.0):
    """A slim black lantern pole as lathe pieces: foot flare, tapered shaft, brass collar, glowing finial.
    base_bottom is the base's underside in the frame (lower on sloping ground, so a base never floats)."""
    ff.mesh("lp_base", "pole_base", "black", 0.0, 0.0, base_bottom)
    ff.mesh("lp_shaft", "pole_shaft", "black", 0.0, 0.0, 38.0, sz=(h - 18.0 - 38.0) / 100.0)
    ff.mesh("lp_collar", "pole_collar", "brass", 0.0, 0.0, h - 20.0)
    ff.mesh("lp_finial", "finial", "bulb_amber", 0.0, 0.0, h - 12.5)
    bump("lantern poles")


def paper_lantern_run(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=240.0, every=2):
    """A sagging cable between two world points, glowing paper lanterns along it and warm bulbs between."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.seg("pl_wire", "wire", a, c, 0.45)
    for i, p in enumerate(pts[1:-1]):
        if i % every == 0:
            # Batch.cyl takes (centre z, length): the draft passed an absolute z as the length, so these
            # ran hundreds of cm up through the cable. Real lengths: drop 24 (cable-30..-6), collar 8, foot 8.
            b.cyl("pl_drop", "black", p[0], p[1], p[2] - 18.0, 24.0, 1.2)
            b.mesh("pl_cap", "pole_collar", "brass", p[0], p[1], p[2] - 36.0)
            b.mesh("pl_lantern", "lantern", "bulb_amber" if i % 4 else "bulb_warm", p[0], p[1], p[2] - 58.0)
            b.cyl("pl_foot", "brass", p[0], p[1], p[2] - 86.0, 8.0, 5.5)
            bump("paper lanterns")
        else:
            b.mesh("pl_bulb", "bulb", "bulb_warm", p[0], p[1], p[2] - 6.5)


def pole_spot(clear, f, lx, ly):
    """(world x, world y, ground z at the centre, lowest ground under the 50 x 50 pole box) or None."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        return None
    zs = [z]
    for ox, oy in ((-25.0, -25.0), (25.0, -25.0), (25.0, 25.0), (-25.0, 25.0)):
        zz = land(clear, wx + ox, wy + oy)
        if zz is None:
            return None
        zs.append(zz)
    return (wx, wy, z, min(zs))


def lantern_span(b, clear, f, u, what):
    """Two poles in the inner strip, 14 m apart along the lane, with a lantern string between them. Both poles
    and the cable's air box are checked before anything is built or claimed, so a rejected span leaves no orphan
    pole. The string runs along the walk (not across it): the band's tree crowns and kerb-side beds leave that
    line free, and the lanterns hang over the walking lane where they belong."""
    if COUNT.get("lantern spans", 0) >= MAX_SPANS:
        return False
    for du in (0.0, -350.0, 350.0, -700.0, 700.0):
        uu = u + du
        a = pole_spot(clear, f, BAND_IN, uu - 700.0)
        c = pole_spot(clear, f, BAND_IN + 80.0, uu + 700.0)
        if a is None or c is None or abs(a[2] - c[2]) > 150.0:
            continue
        ba = rect_bounds(a[0], a[1], 50.0, 50.0, f.yaw)
        bc = rect_bounds(c[0], c[1], 50.0, 50.0, f.yaw)
        if block_at(*ba) is None or block_at(*bc) is None:
            continue
        if clear.blocked_by(*ba, a[3] - 10.0, a[2] + H_IN + 30.0):
            continue
        if clear.blocked_by(*bc, c[3] - 10.0, c[2] + H_OUT + 30.0):
            continue
        za, zc = a[2] + H_IN, c[2] + H_OUT
        wx0, wx1 = min(a[0], c[0]) - 20.0, max(a[0], c[0]) + 20.0
        wy0, wy1 = min(a[1], c[1]) - 20.0, max(a[1], c[1]) + 20.0
        if block_at(wx0, wx1, wy0, wy1) is None:
            continue
        if clear.blocked_by(wx0, wx1, wy0, wy1, min(za, zc) - LANTERN_SAG - 110.0, max(za, zc) + 20.0,
                            margin=0.0):
            continue
        clear.claim(*ba, a[3] - 10.0, a[2] + H_IN + 30.0)
        clear.claim(*bc, c[3] - 10.0, c[2] + H_OUT + 30.0)
        lantern_pole(Frame(b, a[0], a[1], a[2], f.yaw), H_IN, base_bottom=a[3] - a[2] - 2.0)
        lantern_pole(Frame(b, c[0], c[1], c[2], f.yaw), H_OUT, base_bottom=c[3] - c[2] - 2.0)
        paper_lantern_run(b, a[0], a[1], za, c[0], c[1], zc, sag=LANTERN_SAG, step=190,
                          every=1 if COUNT.get("lantern spans", 0) % 2 == 0 else 2)
        maybe_light(b, (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (za + zc) / 2.0 - 60.0, 240.0, 780.0)
        bump("lantern spans")
        return True
    return False


def shared_table(b, clear, f, lx, ly, yaw, what):
    """A long communal table with two bench seats, a lit table lantern and a tray of bowls."""
    if COUNT.get("shared tables", 0) >= MAX_TABLES:
        return False
    for dx, dy in ((0.0, 0.0), (0.0, -190.0), (0.0, 190.0), (130.0, 0.0), (-130.0, 0.0)):
        tf = place_pad(b, clear, f, lx + dx, ly + dy, yaw, 105.0, 180.0, 130.0, what)
        if tf is None:
            continue
        for sy in (-130.0, 130.0):
            tf.box("st_leg", "black", 0.0, sy, 0.0, 74.5, 8.0, 10.0)
            tf.box("st_foot", "black", 0.0, sy, 0.0, 6.0, 66.0, 12.0)
        tf.box("st_top", "table_top", 0.0, 0.0, 74.0, 79.0, 82.0, 344.0)
        tf.box("st_edge", "brass", 0.0, 0.0, 71.0, 74.5, 88.0, 350.0)
        for sx in (-1.0, 1.0):
            for k in range(3):
                tf.box("st_bench", "bench_stone", sx * (52.0 + k * 10.0), 0.0, 43.0, 47.0, 8.0, 310.0)
            for sy in (-120.0, 120.0):
                tf.box("st_bench_leg", "black", sx * 62.0, sy, 0.0, 43.5, 6.0, 24.0)
        tf.box("st_runner", "black", 0.0, 0.0, 78.5, 79.6, 30.0, 330.0)
        tf.cyl("st_lant_base", "brass", 0.0, 0.0, 78.5, 82.0, 7.0)
        tf.cyl("st_lant_core", "bulb_warm", 0.0, 0.0, 84.0, 98.0, 2.2)   # emissive core inside the glass
        tf.mesh("st_lant_glass", "lamp_glass", "lit_glass", 0.0, 0.0, 81.5)
        tf.mesh("st_lant_cap", "lant_cap", "black", 0.0, 0.0, 101.0)
        tf.box("st_tray", "steel", 0.0, 45.0, 79.5, 81.5, 26.0, 80.0)
        for k in range(3):
            tf.mesh("st_bowl", "bowl", "flower_white", 0.0, 20.0 + k * 25.0, 81.0)
            tf.ell("st_bowl_rice", "fruit_yellow", 0.0, 20.0 + k * 25.0, 89.8, 7.6, 7.6, 2.2)
        bump("shared tables")
        return True
    return False


def stall_cart(b, clear, f, lx, ly, yaw, what):
    """A wheeled market cart: counter, striped canopy with scalloped valance and bulbs, goods, name board."""
    if COUNT.get("stall carts", 0) >= MAX_CARTS:
        return False
    for dx, dy in ((0.0, 0.0), (-170.0, 0.0), (170.0, 0.0), (0.0, -180.0), (0.0, 180.0)):
        cf = place_pad(b, clear, f, lx + dx, ly + dy, yaw, 118.0, 95.0, 300.0, what)
        if cf is None:
            continue
        name = next_cart_name()
        canopy = ("awning_red", "awning_teal", "awning_navy")[COUNT.get("stall carts", 0) % 3]
        for sy in (-56.0, 56.0):
            # real Traffic-kit wheels at raw scale (60 cm across, 8 cm wide), bottoms on the pad like the
            # old rod discs; rim centred in the tyre as the kit's car wheels are
            cf.mesh("cart_tyre", TYRE, "tyre", -20.0, sy, 30.0, sx=0.60, sy=0.08, sz=0.60)
            cf.mesh("cart_rim", RIM, "rim_std", -20.0, sy, 30.0, sx=0.60, sy=0.08, sz=0.60)
        for sy in (-40.0, 40.0):
            cf.mesh("cart_castor", TYRE, "tyre", 52.0, sy, 9.0, sx=0.18, sy=0.10, sz=0.18)
            for side in (-1.0, 1.0):   # yoke plates either side of the castor wheel, bridge over its top
                cf.box("cart_castor_fork", "black", 52.0, sy + side * 6.0, 9.0, 27.0, 12.0, 1.5)
            cf.box("cart_castor_top", "black", 52.0, sy, 26.5, 30.0, 12.0, 13.5)
        cf.box("cart_body", "dark_metal", 0.0, 0.0, 34.0, 112.0, 150.0, 104.0)
        cf.box("cart_panel", "steel", 76.0, 0.0, 40.0, 106.0, 3.0, 92.0)
        cf.box("cart_glow", "soffit_glow", 77.5, 0.0, 96.0, 100.0, 1.5, 80.0)
        cf.box("cart_shelf", "steel", 0.0, 0.0, 28.0, 34.5, 158.0, 112.0)
        cf.box("cart_kick", "black", 0.0, 0.0, 27.5, 34.5, 152.0, 106.0)   # top 0.5 into the body, never flush
        cf.box("cart_top", "table_top", 0.0, 0.0, 111.5, 117.0, 168.0, 122.0)
        for sy in (-50.0, 50.0):
            cf.cyl("cart_handle", "black", -78.0, sy, 100.0, 152.0, 3.5)
        cf.rod("cart_grip", "brass", -78.0, 0.0, 152.0, 116.0, 3.0, roll=90.0)
        for sx in (-70.0, 70.0):
            for sy in (-52.0, 52.0):
                cf.cyl("cart_post", "dark_metal", sx, sy, 116.5, 260.0, 3.5)
        for k in range(8):   # striped canopy: cream and colour slats across the same 160 x 150 footprint
            mk = "awning_cream" if k % 2 == 0 else canopy
            cf.boxc("cart_canopy", mk, 0.0, -75.0 + 18.75 * (k + 0.5), 260.5, 160.0, 18.35, 2.5)
        cf.box("cart_ridge", "brass", 0.0, 0.0, 261.5, 266.0, 6.0, 150.0)
        for k in range(9):   # front valance striped to match, scallops under its bottom edge
            mk = "awning_cream" if k % 2 == 0 else canopy
            cf.box("cart_valance", mk, 79.0, -68.0 + k * 17.0, 237.0, 259.5, 2.5, 16.6)
        for sy in (-1.0, 1.0):
            cf.box("cart_valance_side", canopy, 0.0, sy * 75.0, 237.0, 259.5, 152.0, 2.5)
        for k in range(9):
            cf.ell("cart_scallop", canopy if k % 2 else "awning_cream", 81.0, -64.0 + k * 16.0, 235.0, 1.2, 8.0, 6.0)
            cf.ell("cart_bulb", "bulb_amber" if k % 2 else "bulb_warm", 80.5, -64.0 + k * 16.0, 233.5, 3.0, 3.0, 4.0)
        cf.box("cart_sign", "black", 84.0, 0.0, 186.0, 230.0, 4.0, 96.0)
        cf.box("cart_sign_edge", "brass", 82.0, 0.0, 185.5, 189.0, 6.0, 98.0)
        cf.cyl("cart_sign_rod", "black", 84.0, 0.0, 229.5, 260.6, 1.2)   # pin head 0.6 proud of the arm
        cf.box("cart_sign_arm", "black", 82.0, 0.0, 256.0, 260.0, 8.0, 3.0)   # ties the rod to the canopy edge
        sign_size = max(5.5, min(9.0, 88.0 / (len(name) * 0.58)))   # long names fit the 96 cm board
        add_text(cf, "cart_sign_text", name, 87.0, 0.0, 208.0, sign_size, (255, 226, 186))
        cf.mesh("cart_pot", "pot", "steel", -20.0, -30.0, 116.5)
        cf.ell("cart_pot_knob", "black", -20.0, -30.0, 141.8, 3.0, 3.0, 2.6)
        cf.mesh("cart_crate", "crate", "table_top", 20.0, 25.0, 116.5)
        for k in range(4):
            cf.ell("cart_bun", "table_top", 20.0, 12.0 + k * 8.0, 139.5, 8.0, 7.0, 5.0)
        cf.box("cart_stove", "black", 30.0, -35.0, 116.5, 121.0, 40.0, 34.0)
        cf.box("cart_stove_glow", "soffit_glow", 30.0, -35.0, 120.5, 122.0, 36.0, 30.0)
        bump("stall carts")
        return True
    return False


def menu_board(b, clear, f, lx, ly, yaw, what):
    """A standing neon menu board: black board in a brass frame, glowing border, two coloured text lines."""
    if COUNT.get("menu boards", 0) >= MAX_BOARDS:
        return False
    for dx, dy in ((0.0, 0.0), (0.0, -160.0), (0.0, 160.0), (-140.0, 0.0)):
        bf = place_pad(b, clear, f, lx + dx, ly + dy, yaw, 40.0, 85.0, 240.0, what)
        if bf is None:
            continue
        main, sub, rgb = next_menu()
        neon = ("neon_pink", "neon_cyan", "neon_amber")[(MENU_I[0] - 1) % 3]
        for sy in (-52.0, 52.0):
            bf.box("mb_foot", "black", 0.0, sy, 0.0, 10.0, 54.0, 10.0)
            bf.box("mb_post", "black", -6.0, sy, 9.0, 46.0, 8.0, 8.0)
        bf.box("mb_board", "black", 0.0, 0.0, 40.0, 212.0, 14.0, 132.0)
        bf.box("mb_frame_top", "brass", 7.5, 0.0, 208.0, 214.0, 4.0, 127.0)   # butts between the side strips
        bf.box("mb_frame_bot", "brass", 7.5, 0.0, 38.0, 44.0, 4.0, 127.0)
        for sy in (-1.0, 1.0):
            bf.box("mb_frame_side", "brass", 7.5, sy * 66.0, 38.0, 214.0, 4.0, 5.0)
        bf.box("mb_glow_top", neon, 7.4, 0.0, 200.0, 203.0, 1.2, 115.5)   # 0.2 into the board, butts the sides
        bf.box("mb_glow_bot", neon, 7.4, 0.0, 47.0, 50.0, 1.2, 115.5)
        for sy in (-1.0, 1.0):
            bf.box("mb_glow_side", neon, 7.4, sy * 59.0, 50.0, 200.0, 1.2, 2.5)
        add_text(bf, "mb_text_main", main, 9.0, 0.0, 150.0, 13.0, rgb)
        add_text(bf, "mb_text_sub", sub, 9.0, 0.0, 100.0, 8.0, (235, 235, 235))
        add_text(bf, "mb_text_small", "OPEN LATE", 9.0, 0.0, 66.0, 6.0, (255, 190, 120))
        maybe_light(b, *bf.world(20.0, 0.0), bf.oz + 160.0, 90.0, 380.0, rgb)
        bump("menu boards")
        return True
    return False


def scooter(sf, paint):
    """A delivery scooter standing on its kickstand, front toward sf's +x."""
    for dx in (-58.0, 58.0):
        # real Traffic-kit wheels at raw scale (48 cm across, 9 cm wide), axle heights unchanged
        sf.mesh("sc_tyre", TYRE, "tyre", dx, 0.0, 24.0, sx=0.48, sy=0.09, sz=0.48)
        sf.mesh("sc_rim", RIM, "rim_std", dx, 0.0, 24.0, sx=0.48, sy=0.09, sz=0.48)
    sf.box("sc_floor", "dark_metal", 10.0, 0.0, 16.0, 22.0, 60.0, 34.0)
    sf.box("sc_floor_top", "steel", 10.0, 0.0, 21.0, 23.0, 54.0, 28.0)
    sf.boxc("sc_shield", paint, 30.0, 0.0, 76.0, 9.0, 42.0, 56.0, pitch=14.0)
    sf.box("sc_shield_trim", "steel", 29.0, 0.0, 100.0, 104.0, 7.0, 40.0)   # on the shield's top front corner
    sf.box("sc_fender", paint, 58.0, 0.0, 42.0, 50.0, 26.0, 12.0)
    sf.box("sc_body", paint, -30.0, 0.0, 21.5, 58.0, 62.0, 38.0)
    sf.ell("sc_body_round", paint, -62.0, 0.0, 42.0, 18.0, 19.0, 20.0)
    sf.box("sc_seat", "black", -30.0, 0.0, 57.5, 68.0, 48.0, 30.0, soft=True)
    sf.box("sc_seat_edge", "brass", -8.0, 0.0, 55.5, 58.6, 4.0, 30.0)   # 0.6 proud of the body top, never flush
    rod_to(sf, "sc_fork", "steel", 58.0, 0.0, 24.0, 34.0, 0.0, 108.0, 2.5)
    sf.cyl("sc_stem", "steel", 34.0, 0.0, 103.5, 120.0, 3.0)
    sf.rod("sc_bar", "black", 34.0, 0.0, 120.0, 52.0, 2.5, roll=90.0)
    for sy in (-1.0, 1.0):
        sf.rod("sc_grip", "black", 34.0, sy * 20.0, 120.0, 11.0, 3.2, roll=90.0)   # along the bar, not vertical
        sf.cyl("sc_mirror_stem", "steel", 34.0, sy * 22.0, 120.0, 136.0, 1.2)
        sf.ell("sc_mirror", "car_glass", 34.0, sy * 24.0, 138.0, 4.0, 6.0, 3.0)
    sf.ell("sc_head", "head_lamp", 36.0, 0.0, 90.0, 6.0, 8.0, 7.0)
    sf.box("sc_tail", "tail_lamp", -80.5, 0.0, 50.0, 56.0, 2.0, 14.0)
    sf.box("sc_rack", "black", -48.0, 0.0, 58.0, 62.0, 22.0, 32.0)
    sf.box("sc_box", "dark_metal", -48.0, 0.0, 61.5, 100.0, 34.0, 36.0)
    sf.box("sc_box_lid", "black", -48.0, 0.0, 99.5, 102.0, 36.0, 38.0)
    sf.box("sc_box_glow", "crown_glow", -65.5, 0.0, 72.0, 86.0, 2.0, 24.0)
    rod_to(sf, "sc_stand", "black", -16.0, 10.0, 20.0, -28.0, 20.0, 0.5, 2.2)
    bump("scooters")


def scooter_row(b, clear, f, lx, ly, yaw, what):
    """Three parked delivery scooters on one checked pad, each turned a little differently."""
    if COUNT.get("scooter rows", 0) >= MAX_SCOOT_ROWS:
        return False
    for dx, dy in ((0.0, 0.0), (0.0, -220.0), (0.0, 220.0), (-170.0, 0.0)):
        pf = place_pad(b, clear, f, lx + dx, ly + dy, yaw, 175.0, 255.0, 145.0, what, max_slope=35.0)
        if pf is None:
            continue
        paints = ("paint_nero", "paint_perla", "paint_argento")
        for i in range(3):
            # sub's third argument is yaw: a +/-5 degree stagger (the draft's 62 degrees turned every
            # scooter across the row; as a height it would have floated them 62 cm up)
            scooter(pf.sub(0.0, -160.0 + i * 160.0, (i - 1) * 5.0), paints[i % 3])
        bump("scooter rows")
        return True
    return False


# ================================================================== uses and dressing
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def side_yaws(fy):
    return {"front": fy, "left": fy + 90.0, "back": fy + 180.0, "right": fy - 90.0}


def assign_uses(blocks, centre):
    """The same whole-block use split r3_market.py makes (same seeds), so this script knows which block is what."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    anchor = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                  block_inner(bl)[1] - centre[1]))
    if out.get(anchor) != "food_hall":
        other = next(bl for bl in out if out[bl] == "food_hall")
        out[anchor], out[other] = out[other], out[anchor]
    return out


# What each side of a block tries, as a share of its 640 cm steps (the rest is left open).
PLANS = {
    "night_market": {"span": 0.30, "table": 0.13, "cart": 0.17, "board": 0.11, "scoot": 0.09},
    "food_hall": {"span": 0.18, "table": 0.19, "cart": 0.11, "board": 0.19, "scoot": 0.07},
    "street_food_lane": {"span": 0.28, "table": 0.11, "cart": 0.21, "board": 0.15, "scoot": 0.04},
    "market_lofts": {"span": 0.18, "table": 0.19, "cart": 0.10, "board": 0.09, "scoot": 0.13},
    "park": {"span": 0.30, "table": 0.17, "cart": 0.04, "board": 0.02, "scoot": 0.04},
    "parking": {"span": 0.12, "table": 0.04, "cart": 0.04, "board": 0.06, "scoot": 0.24},
}


def dress_side(b, clear, rng, block, side, yaw, use):
    """One side's band: walk it in steps and try one piece per step, in the block's mix."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    plan = PLANS.get(use, PLANS["night_market"])
    span = plan["span"]
    table = span + plan["table"]
    cart = table + plan["cart"]
    board = cart + plan["board"]
    scoot = board + plan["scoot"]
    u = -4000.0
    while u <= 4000.0:
        r = rng.random()
        if r < span:
            lantern_span(b, clear, f, u, f"lantern span {side} {block}")
        elif r < table:
            shared_table(b, clear, f, BAND_MID, u, f.yaw, f"shared table {side} {block}")   # along the lane
        elif r < cart:
            stall_cart(b, clear, f, 3800.0, u, f.yaw, f"stall cart {side} {block}")
        elif r < board:
            menu_board(b, clear, f, 3520.0, u, f.yaw, f"menu board {side} {block}")
        elif r < scoot:
            scooter_row(b, clear, f, BAND_OUT - 80.0, u, f.yaw, f"scooter row {side} {block}")
        u += 640.0


def dress_block(b, clear, rng, block, use):
    fy = front_yaw(block)
    for side, yaw in side_yaws(fy).items():
        dress_side(b, clear, rng, block, side, yaw, use)


# ------------------------------------------------------------------ run
def run():
    global BLOCKS
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    for path in (TYRE, RIM):    # the real wheel meshes must exist too, or the run stops with the old build intact
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"missing existing wheel mesh {path}")
    build_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    BLOCKS = [(bl, OP.block(bl)) for bl in blocks]
    rs = [r for _, r in BLOCKS]
    log(f"Night Market district: {len(blocks)} blocks, bounds "
        f"({min(r[0] for r in rs):.0f}, {max(r[1] for r in rs):.0f}, "
        f"{min(r[2] for r in rs):.0f}, {max(r[3] for r in rs):.0f})")

    clear = CC.Clearance(own_prefix=P, log=log)
    uses = assign_uses(blocks, DP.DISTRICTS[THEME]["centre"])
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed(block) + 353)
        local = Batch()
        try:
            dress_block(local, clear, rng, block, uses[block])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{uses[block]} {block} (error)")
            continue
        batch.merge(local)
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
