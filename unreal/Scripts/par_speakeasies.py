"""par_speakeasies: speakeasy bars behind shopfronts (job 755 of the office swarm).

SWARM.md job row 755, word for word:
"| 755 | `par_speakeasies` | Speakeasy bars behind shopfronts: a plain shopfront with a hidden door, "
"a dark lounge with a long bar inside | `pspkx_` | `City/Paradise/Speakeasies` |  | open |"

Governing text: the utopia rule (Dec 13) and the city build-out rules. Additions only; every spot
checked with Scripts/city_clear.py and claimed; stand on clear.ground(x, y), skip and log where that
finds nothing usable; stay inside the job's own places; invented names, no people, no real brands,
no browns. The only actors destroyed are this job's own pspkx_ prefix. Nothing is hidden.

What it builds (label prefix pspkx_, folder City/Paradise/Speakeasies): up to four speakeasy bars,
one per group tried in order: Old Town, downtown business side streets, Uptown, the Arts District.
Each is a complete little single-storey shop building of its own (own geometry, nothing cut into
another job's building): a plain stone shopfront with a big dim glass display window, black mullions
and a dull decoy fascia name; a flush panelled street door in the pier beside the glass, standing
half open with a brass peephole and no sign. Inside the glass: a dim, dusty display shop (counter,
shelves with jars and crates, framed prints). At the back of that shop a bookshelf door stands half
open into the real bar: a dark lounge (charcoal lining, low pendants, banquette booths, round
tables) with a 10 m long bar along one wall, back-bar shelves of lit bottles, five stools and a
brass foot rail, and the lounge's invented name in small brass letters over the back-bar. Warm
light is mostly emissive; at most three shadowless point lights per site.
Every spot is found at run time: five ground samples must hit, stay within a 250 cm spread, the
whole footprint must pass Clearance.is_clear, and it is claimed after. A group with no clear
candidate logs that and ends cleanly.

Meshes are generated here at run time (the chamfered-box MD recipe of city_rooftops.py /
wonder_speakeasies.py, assets SM_Pspkx_* in /Game/City/Paradise/Speakeasies) and placed by
instancing, one ISM actor per part across all sites. Materials are existing assets only, loaded
before anything is destroyed.

Run in the live editor (PC session only):
    py "Scripts/par_speakeasies.py"
Log: par_speakeasies.txt next to this script.
Model: Muse Ember 1.1 Free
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pspkx_"
FOLDER = "City/Paradise/Speakeasies"
ASSETS = "/Game/City/Paradise/Speakeasies"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"

# Existing materials only. Every path was checked against unreal/Content on this branch. A key with
# nothing loadable stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "pale": [SF + "MI_SF_PaleStone"],
    "black_stone": [SF + "MI_SF_BlackStone"],
    "int_dark": [SF + "MI_SF_IntDark"],
    "ceiling": [SF + "MI_SF_Ceiling"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "fabric": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_r": [LX + "M_Lifex_FlowerRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "bottle": [SF + "MI_SF_Bottle"],
}

# (decoy shop name on the fascia, hidden lounge name inside)
NAMES = [
    ("HARTLEY & SON — CLOCK REPAIR", "The Undertow"),
    ("M. VERLAIN — FRAMED PRINTS", "The Lantern Room"),
    ("DOSSETTI BROS — RADIO SERVICE", "Half Light"),
    ("THE MAP ROOM — OLD PRINTS & SEALS", "The Cinder Room"),
    ("A. QUILL — STATIONERY", "Mrs Marlowe's"),
]

# Groups tried in order, one speakeasy per group, up to four in all. Downtown blocks are the
# midrise/growth columns only: never a REAL_BUILDINGS tower, never the enterable towers (B-N1/B-S1),
# never the landmark (C-N1), never the conference-centre block (D-S2).
GROUPS = [
    ("oldtown", ["B-S7", "D-S7", "A-S8", "C-S8", "A-S7", "C-S7", "B-S8", "D-S8"]),
    ("business", ["D-N1", "D-S1", "D-N2", "D-S3"]),
    ("north", None),   # Uptown: OP.district_blocks("north"), sorted by OP.seed
    ("west", None),    # Arts District: OP.district_blocks("west"), sorted by OP.seed
]

INSET = 600.0          # facade centre this far inside the block edge (the stoop reaches 340 toward
                       # the street, so it stays inside the block line with room to spare)
MAX_SLOPE = 250.0      # ground samples across one site must lie within this, or the candidate is skipped
ROOM_TOP = 500.0       # clearance height above the deck (roof 436 + coping margin)
MAX_SITES = 4

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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


# ------------------------------------------------------------------ generated meshes (city_rooftops MD recipe)
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, 0.0))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data (copied from city_rooftops.py): every triangle keeps how it should face."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges catch a thin line of light)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def P(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([P(s * a, -B, -C), P(s * a, B, -C), P(s * a, B, C), P(s * a, -B, C)], face)
            self.quad([P(-A, s * b, -C), P(A, s * b, -C), P(A, s * b, C), P(-A, s * b, C)], face)
            self.quad([P(-A, -B, s * c), P(A, -B, s * c), P(A, B, s * c), P(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([P(s1 * a, s2 * B, -C), P(s1 * A, s2 * b, -C),
                           P(s1 * A, s2 * b, C), P(s1 * a, s2 * B, C)], face)
                self.quad([P(s1 * a, -B, s2 * C), P(s1 * A, -B, s2 * c),
                           P(s1 * A, B, s2 * c), P(A, s1 * B, s2 * c)], face)
                self.quad([P(-A, s1 * b, s2 * C), P(-A, s1 * B, s2 * c),
                           P(A, s1 * B, s2 * C), P(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(P(s1 * a, s2 * B, s3 * C)), self._vert(P(s1 * A, s2 * b, s3 * C)),
                         self._vert(P(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a cord)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False):
        """A smooth round wall through prof [(z, r)] bottom to top."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                     (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=16, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self


def _spheroid(md, cx, cy, cz, rx, rz, n=14, steps=6):
    prof = []
    for i in range(steps + 1):
        t = -1.0 + 2.0 * i / steps
        prof.append((cz + rz * t, max(0.8, rx * math.sqrt(max(0.0, 1.0 - t * t)))))
    return md.lathe(cx, cy, prof, n, top=True, bottom=True)


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its rule says."""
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


MESHES = {}


def mesh_asset(key, md, mk):
    """The static mesh asset ASSETS/SM_Pspkx_<key> from an MD (one material slot)."""
    name = "SM_Pspkx_" + key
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
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESHES[key] = (sm, mk)
    return sm


def build_meshes():
    """Every speakeasy mesh, built once (SM_Pspkx_*). Local frame: +x faces the street, facade front
    at x 0, the building runs back to x -2150, width y -800..800, base at z 0."""
    # foundation slab: 2540 x 1700, top at z 0, 72 deep so it closes to lower ground
    t = MD()
    t.box(-2200, 340, -850, 850, -72, 0, 2)
    mesh_asset("slab", t, "stone")
    # stoop in front of the street door (door opening y 210..320): top 1 cm proud of the slab
    t = MD()
    t.box(0, 340, 150, 380, -4, 1, 1.5)
    mesh_asset("stoop", t, "pale")
    # facade pieces round the shopfront glass (y -720..180, z 55..330) and the door (y 210..320, z 0..230)
    t = MD()
    t.box(-40, 0, -800, -720, 0, 420, 2)
    mesh_asset("pier_l", t, "stone")
    t = MD()
    t.box(-40, 0, 320, 800, 0, 420, 2)
    mesh_asset("pier_r", t, "stone")
    t = MD()
    t.box(-40, 0, 180, 210, 0, 420, 2)
    mesh_asset("pier_mid", t, "stone")
    t = MD()
    t.box(-40, 0, 210, 320, 230, 420, 2)
    mesh_asset("door_head", t, "stone")
    t = MD()
    t.box(-40, 0, -720, 180, 330, 420, 2)
    mesh_asset("glass_head", t, "pale")
    t = MD()
    t.box(-40, 0, -720, 180, 0, 55, 2)
    mesh_asset("glass_sill", t, "stone")
    # shopfront glass, recessed 14 cm behind the facade front; black mullions proud of it
    t = MD()
    t.box(-18, -14, -716, 176, 59, 326, 0.8)
    mesh_asset("shop_glass", t, "glass")
    t = MD()
    for my in (-720, -540, -360, -180, 0, 180):
        t.box(-6, 4, my - 5, my + 5, 52, 330, 0.8)
    t.box(-6, 4, -720, 180, 296, 306, 0.8)
    t.box(-6, 4, -720, 180, 52, 62, 0.8)
    mesh_asset("shop_mullions", t, "dark_metal")
    # decoy fascia board over the glass (700 x 46) with a brass bottom edge, centred y -270
    t = MD()
    t.box(-2, 6, -620, 80, 352, 398, 1.5)
    mesh_asset("fascia_board", t, "black")
    t = MD()
    t.box(-0.5, 6.5, -620, 80, 352, 358, 0.8)
    mesh_asset("fascia_brass", t, "brass")
    # side and back walls (40 thick, z 0..420)
    t = MD()
    t.box(-2150, -40, 760, 800, 0, 420, 2)
    mesh_asset("wall_side_p", t, "stone")
    t = MD()
    t.box(-2150, -40, -800, -760, 0, 420, 2)
    mesh_asset("wall_side_m", t, "stone")
    t = MD()
    t.box(-2150, -2110, -800, 800, 0, 420, 2)
    mesh_asset("wall_back", t, "stone")
    # small frosted side windows, proud of the side walls: glass pane + perimeter frame bars
    t = MD()
    t.box(-80, 80, -2, 2, -40, 40, 0.8)
    mesh_asset("sidewin_glass", t, "glass")
    t = MD()
    t.box(-86, 86, -4, 4, 40, 48, 0.8)
    t.box(-86, 86, -4, 4, -48, -40, 0.8)
    t.box(-86, -78, -4, 4, -40, 40, 0.8)
    t.box(78, 86, -4, 4, -40, 40, 0.8)
    mesh_asset("sidewin_frame", t, "dark_metal")
    # plain locked rear door slab on the back face (no opening: it reads as a service door)
    t = MD()
    t.box(-12, 0, -50, 50, 0, 220, 1.2)
    mesh_asset("rear_door", t, "black")
    t = MD()
    t.box(-46, -8, -80, 80, -4, 1, 1.5)
    mesh_asset("rear_step", t, "pale")
    # dividing wall between the decoy shop and the lounge (x -640..-600), door opening y 280..390, z 0..230
    t = MD()
    t.box(-640, -600, -760, 280, 0, 380, 2)
    mesh_asset("div_l", t, "stone")
    t = MD()
    t.box(-640, -600, 390, 760, 0, 380, 2)
    mesh_asset("div_r", t, "stone")
    t = MD()
    t.box(-640, -600, 280, 390, 230, 380, 2)
    mesh_asset("div_head", t, "stone")
    # ceiling (whole building) and roof slab with a pale coping ring
    t = MD()
    t.box(-2150, -38, -800, 800, 380, 392, 2)
    mesh_asset("ceiling", t, "ceiling")
    t = MD()
    t.box(-2190, 44, -844, 844, 420, 436, 2)
    mesh_asset("roof", t, "black_stone")
    t = MD()
    t.box(24, 50, -848, 848, 436, 450, 2)          # front strip
    t.box(-2196, -2170, -848, 848, 436, 450, 2)    # back strip
    t.box(-2170, 24, 822, 848, 436, 450, 2)        # side strips butt between front and back
    t.box(-2170, 24, -848, -822, 436, 450, 2)
    mesh_asset("coping", t, "pale")
    # interior linings in the lounge only: charcoal panels 8 proud of the walls
    t = MD()
    t.box(-2110, -640, 752, 760, 2, 370, 1.0)
    mesh_asset("lining_p", t, "int_dark")
    t = MD()
    t.box(-2110, -640, -760, -752, 2, 370, 1.0)
    mesh_asset("lining_m", t, "int_dark")
    t = MD()
    t.box(-2110, -2102, -760, 760, 2, 370, 1.0)
    mesh_asset("lining_back", t, "int_dark")
    # floor finishes, 1.2 proud of the slab so nothing is coplanar
    t = MD()
    t.box(-640, -40, -760, 760, 0, 1.2, 0.5)
    mesh_asset("floor_shop", t, "int_dark")
    t = MD()
    t.box(-2110, -640, -760, 760, 0, 1.2, 0.5)
    mesh_asset("floor_lounge", t, "black_stone")
    # street door leaf, hinged at local y 0, spans y 0..100; molding, kick plate, peephole ride on it
    t = MD()
    t.box(-3, 3, 0, 100, 0, 228, 1)
    mesh_asset("door_leaf", t, "black")
    t = MD()
    t.box(3.5, 5.5, 12, 88, 40, 190, 0.8)
    t.box(3.5, 5.5, 12, 88, 14, 26, 0.8)
    mesh_asset("door_molding", t, "dark_metal")
    t = MD()
    t.box(3, 7, 20, 80, 8, 20, 0.6)
    mesh_asset("door_kick", t, "brass")
    t = MD()
    t.box(-2, 2, -6, 6, -6, 6, 0.8)
    mesh_asset("peephole_brass", t, "brass")
    t = MD()
    t.box(-2.6, 2.6, -3.5, 3.5, -3.5, 3.5, 0.5)
    mesh_asset("peephole_glass", t, "black")
    # bookshelf hidden door: tall dark frame with three shelves, books ride on its shop face (+x)
    t = MD()
    t.box(-6, 6, 0, 110, 0, 228, 1.2)
    t.box(2, 34, 3, 107, 20, 24, 0.8)
    t.box(2, 34, 3, 107, 96, 100, 0.8)
    t.box(2, 34, 3, 107, 172, 176, 0.8)
    mesh_asset("shelf_door", t, "dark_metal")
    book_h = (52, 62, 48, 66, 55, 60, 44, 63, 58, 50, 64, 46, 57, 61)
    for bi, bmat in enumerate(("fabric", "black", "pale")):
        t = MD()
        for shelf_z in (24, 100, 176):
            yy = 7.0
            for i in range(9):
                fw = 7.0 + (i * 3 + bi) % 4
                bh = book_h[(i * 2 + bi) % len(book_h)]
                if shelf_z == 176:
                    bh = min(bh, 50.0)   # top-shelf books stay under the leaf top (z 228)
                if i % 3 == bi:
                    t.box(8, 27, yy - fw, yy, shelf_z, shelf_z + bh, 0.6)
                yy += fw + 2.5
        mesh_asset(f"book_row_{bi}", t, bmat)
    # decoy shop dressing: display counter (700 long), wall shelves, crates, jars, framed prints
    t = MD()
    t.box(-32, 32, -350, 350, 0, 96, 2)
    mesh_asset("display_body", t, "dark_metal")
    t = MD()
    t.box(-42, 42, -365, 365, 96, 104, 2)
    mesh_asset("display_top", t, "table_top")
    t = MD()
    t.box(-14, 14, -220, 220, 0, 240, 1.5)
    for zz in (70, 140, 210):
        t.box(10, 26, -210, 210, zz, zz + 4, 0.8)
    mesh_asset("shop_shelves", t, "dark_metal")
    t = MD()
    t.box(-45, 45, -45, 45, 0, 90, 2)
    mesh_asset("crate", t, "planter")
    t = MD()
    t.lathe(0, 0, [(0, 8), (16, 9), (22, 6), (28, 6)], 14, top=True, bottom=True)
    mesh_asset("jar", t, "glass")
    t = MD()
    t.box(-3, 3, -55, 55, -70, 70, 1.2)
    mesh_asset("print_board", t, "pale")
    t = MD()
    t.box(-5, -3, -45, 45, -60, 60, 0.8)
    mesh_asset("print_face", t, "int_dark")
    # long bar (canonical: length along y, front +x; placed turned so the length runs along the
    # lounge's side wall and the front faces the room)
    t = MD()
    t.box(-35, 35, -500, 500, 0, 100, 2)
    mesh_asset("bar_body", t, "black_stone")
    t = MD()
    t.box(-47, 47, -520, 520, 99, 107, 2)
    mesh_asset("bar_top", t, "table_top")
    t = MD()
    t.box(31, 36, -470, 470, 12, 92, 1.0)
    y = -390.0
    while y <= 395.0:
        t.box(33, 36.5, y - 4, y + 4, 18, 90, 0.8)
        y += 130.0
    mesh_asset("bar_front", t, "dark_metal")
    t = MD()
    t.bar((52, -470, 22), (52, 470, 22), 3.5)
    for yy in (-235.0, 0.0, 235.0):
        t.bar((35, yy, 22), (52, yy, 22), 2.5)
    mesh_asset("bar_rail", t, "brass")
    # back-bar for the long bar: dark uprights and back panel, brass cornice (920 long)
    t = MD()
    for sy in (-460.0, 460.0):
        t.box(-18, 18, sy - 6, sy + 6, 0, 286, 1.5)
    t.box(-20, -16, -466, 466, 20, 286, 1.0)
    t.box(-24, 24, -474, 474, 282, 294, 2)
    mesh_asset("backbar_dark", t, "dark_metal")
    t = MD()
    for z in (60, 120, 180, 240):
        t.box(-16, 18, -450, 450, z, z + 4, 1.0)
    mesh_asset("backbar_shelf", t, "table_top")
    # bottle: small dark bottle (placed on back-bar shelves and tables)
    t = MD()
    t.lathe(0, 0, [(0, 4.2), (15, 4.2), (19, 3.4), (25, 1.4), (28, 1.4)], 12, top=True, bottom=True)
    mesh_asset("bottle", t, "bottle")
    # glow strip, 100 cm along y, scaled by instances
    t = MD()
    t.box(-2, 2, -50, 50, -1, 1, 0.4)
    mesh_asset("strip_glow", t, "bulb_warm")
    # backless bar stool: round fabric seat, splayed dark legs, foot ring
    t = MD()
    t.lathe(0, 0, [(58, 20), (64, 21), (68, 18)], 18, top=True, bottom=True)
    mesh_asset("stool_seat", t, "fabric")
    t = MD()
    for sx, sy in ((-13, -13), (-13, 13), (13, -13), (13, 13)):
        t.bar((sx * 1.45, sy * 1.45, 0), (sx, sy, 60), 3.0)
    for yy in (-15, 0, 15):
        t.bar((-19, yy, 24), (19, yy, 24), 2.0)
    mesh_asset("stool_frame", t, "dark_metal")
    # banquette booth bench facing +x: seat, high back, top rail (600 long along y)
    t = MD()
    t.box(-30, 48, -300, 300, 0, 44, 2)
    t.box(-48, -28, -300, 300, 44, 122, 2)
    t.box(-52, -24, -300, 300, 122, 132, 2)
    mesh_asset("banquette", t, "fabric")
    t = MD()
    t.box(-48, -44, -300, 300, 44, 122, 1.0)
    mesh_asset("banquette_pad", t, "black")
    # round low table: pale disc top on a turned dark pedestal
    t = MD()
    t.lathe(0, 0, [(62, 44), (68, 47), (72, 48)], 24, top=True, bottom=True)
    mesh_asset("round_table_top", t, "table_top")
    t = MD()
    t.lathe(0, 0, [(0, 26), (5, 26), (10, 10), (58, 8), (63, 16)], 18, top=True, bottom=True)
    mesh_asset("round_table_base", t, "dark_metal")
    # club chair facing +x: dark frame, grey seat and back pads
    t = MD()
    t.box(-20, 20, -19, 19, 44, 48, 1.5)
    for sx, sy in ((-17, -16), (-17, 16), (17, -16), (17, 16)):
        top = (-19, sy, 86) if sx < 0 else (15, sy, 46)
        t.bar((sx, sy, 0), top, 3.0)
    t.box(-22, -19, -17, 17, 62, 72, 1.0)
    t.box(-22, -19, -17, 17, 76, 86, 1.0)
    mesh_asset("chair_frame", t, "dark_metal")
    t = MD()
    t.box(-17, 17, -16, 16, 47, 51, 1.5)
    t.box(-19, -15, -14, 14, 60, 78, 2)
    mesh_asset("chair_pad", t, "fabric")
    # pendant over the bar: dark cord, small cap shade, warm bulb
    t = MD()
    t.bar((0, 0, 0), (0, 0, 74), 1.6)
    mesh_asset("pendant_cord", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(74, 3), (86, 12), (92, 16)], 16, top=True, bottom=True)
    mesh_asset("pendant_shade", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(68, 5.5), (74, 5.0)], 12, top=True, bottom=True)
    mesh_asset("pendant_bulb", t, "bulb_warm")
    # rug for the lounge floor (scaled by instances), goblet for the tables
    t = MD()
    t.box(-200, 200, -350, 350, 0, 0.6, 0.3)
    mesh_asset("rug", t, "fabric")
    t = MD()
    t.lathe(0, 0, [(0, 3.6), (2, 3.6), (4, 1.2), (10, 1.2), (13, 2.2), (24, 4.8)], 14, top=True, bottom=True)
    mesh_asset("goblet", t, "glass")
    # street pot with a clipped shrub, flanking the shopfront
    t = MD()
    t.box(-45, 45, -45, 45, 0, 52, 2)
    t.box(-50, 50, -50, 50, 50, 60, 2)
    mesh_asset("pot_stone", t, "planter")
    t = MD()
    t.box(-40, 40, -40, 40, 52, 57, 1)
    mesh_asset("pot_soil", t, "soil")
    t = MD()
    _spheroid(t, 0, 0, 84, 34, 30)
    _spheroid(t, 18, 14, 74, 24, 22)
    _spheroid(t, -18, -14, 74, 24, 22)
    mesh_asset("pot_shrub", t, "leaf")
    t = MD()
    for (x, y, z) in ((24, 20, 104), (-20, 14, 108), (6, -26, 106)):
        _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
    mesh_asset("pot_flower_w", t, "flower_w")
    t = MD()
    for (x, y, z) in ((-24, -16, 102), (20, -14, 108), (-6, 26, 104)):
        _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
    mesh_asset("pot_flower_r", t, "flower_r")
    log(f"meshes: {len(MESHES)} built in {ASSETS} (SM_Pspkx_*)")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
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


NO_SHADOW = ("glow", "glass", "bulb", "lantern", "flower")


class Batch:
    """Queues instances of the generated meshes, plus the text signs and point lights. flush() makes
    one ISM actor per part across all sites."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in MESHES:
            raise KeyError(f"mesh key {key!r} was not built")
        sm, mk = MESHES[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(label, mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_TEXT_N = [0]
_LIGHT_N = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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
    """A local frame: lx forward, ly left, z up from oz (the deck top). Parts are placed by mesh origin."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def mesh(self, key, lx, ly, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        _TEXT_N[0] += 1
        self.b.text(f"sign_{_TEXT_N[0]}_{label}", text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
        x, y = self.world(lx, ly)
        _LIGHT_N[0] += 1
        self.b.light(f"light_{_LIGHT_N[0]}", x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def put_all(f, keys, lx=0.0, ly=0.0, z=0.0, yaw=0.0):
    """Place every mesh of a multi-material piece at one spot."""
    for k in keys:
        f.mesh(k, lx, ly, z, yaw)


STREET_DOOR_OPEN = 35.0    # the street leaf stands this far off closed, swinging into the shop
SHELF_DOOR_OPEN = 50.0     # the bookshelf door stands this far off closed, swinging into the lounge


def build_site(b, fx, fy, yaw, deck, decoy_name, lounge_name, rng):
    """One speakeasy: plain shopfront, dim decoy shop, bookshelf hidden door, dark lounge with a
    long bar. Frame +x faces the street; the building runs back to local x -2150."""
    f = Frame(b, fx, fy, deck, yaw)
    put_all(f, ("slab", "stoop"))
    put_all(f, ("pier_l", "pier_r", "pier_mid", "door_head", "glass_head", "glass_sill"))
    put_all(f, ("shop_glass", "shop_mullions"))
    put_all(f, ("wall_side_p", "wall_side_m", "wall_back"))
    put_all(f, ("ceiling", "roof", "coping"))
    put_all(f, ("div_l", "div_r", "div_head"))
    put_all(f, ("floor_shop", "floor_lounge"))
    # frosted side windows high on both side walls, and the plain rear door
    for sx in (-1700.0, -1000.0):
        put_all(f, ("sidewin_glass", "sidewin_frame"), sx, 802, 290)
        put_all(f, ("sidewin_glass", "sidewin_frame"), sx, -802, 290)
    put_all(f, ("rear_door", "rear_step"), -2150, 0, 0)
    # decoy fascia: dull board, brass edge, dim cream lettering (no glow: it must not draw the eye)
    put_all(f, ("fascia_board", "fascia_brass"))
    f.text("decoy_name", decoy_name, 9, -270, 375, 24, (185, 165, 135))
    # street door half open on its hinge, with molding, kick plate and peephole riding on it
    hinge = f.sub(-20, 210, STREET_DOOR_OPEN, 0)
    put_all(hinge, ("door_leaf", "door_molding", "door_kick"))
    px, py = hinge.world(0, 50)
    b.mesh("peephole_brass", px, py, deck + 150, yaw + STREET_DOOR_OPEN)
    b.mesh("peephole_glass", px, py, deck + 150, yaw + STREET_DOOR_OPEN)
    bump("street doors")
    # pots flanking the shopfront glass
    for sy in (-640.0, 470.0):
        pf = f.sub(150, sy, rng.uniform(-8, 8))
        put_all(pf, ("pot_stone", "pot_soil", "pot_shrub", "pot_flower_w", "pot_flower_r"))
    bump("pots", 2)
    # --- the decoy shop: dim counter, shelves with jars, crates, framed prints against the glass
    cf = f.sub(-380, -250, 0.0)
    put_all(cf, ("display_body", "display_top"))
    sh = f.sub(-340, -740, 90.0)
    put_all(sh, ("shop_shelves",))
    for sj in (74, 144, 214):
        for i in range(5):
            jy = -160 + i * 80 + rng.uniform(-10, 10)
            sh.mesh("jar", 18, jy, sj, yaw=rng.uniform(0, 360))
    bump("jars", 15)
    for (cx_, cy_, cz, cyw) in ((-480, 520, 0, 10), (-480, 520, 90, -6), (-480, 330, 0, 22), (-300, 560, 0, -14)):
        f.mesh("crate", cx_, cy_, cz, yaw=cyw)
    bump("crates", 4)
    for pyy in (-480.0, -180.0):
        pf2 = f.sub(-110, pyy, 180.0, z=72.0)
        put_all(pf2, ("print_board", "print_face"))
    bump("prints", 2)
    # --- the bookshelf hidden door in the dividing wall, half open into the lounge, books on its
    # shop face, warm glow spilling from the lounge side
    shelf_hinge = f.sub(-620, 280, SHELF_DOOR_OPEN, 0)
    put_all(shelf_hinge, ("shelf_door", "book_row_0", "book_row_1", "book_row_2"))
    bump("hidden doors")
    f.light(-520, 330, 240, 35, 450)      # the clue: a whisper of warm light deep in the dark shop
    # --- the lounge: charcoal lining, dark floor, the long bar along the +y wall
    put_all(f, ("lining_p", "lining_m", "lining_back"))
    bar_f = f.sub(-1450, 620, -90.0)
    put_all(bar_f, ("bar_body", "bar_top", "bar_front", "bar_rail"))
    bb = f.sub(-1450, 705, -90.0)
    put_all(bb, ("backbar_dark", "backbar_shelf"))
    for shelf_top in (64, 124, 184, 244):
        for i in range(11):
            by = -400 + i * 80 + rng.uniform(-9, 9)
            bb.mesh("bottle", 0, by, shelf_top, yaw=rng.uniform(0, 360))
        bb.mesh("strip_glow", -2, 0, shelf_top - 7, yaw=0.0, sy=8.0)
    bump("bottles", 44)
    bb.text("lounge_name", lounge_name, 28, 0, 287, 15, (255, 214, 160))
    for sx in (-1050.0, -1250.0, -1450.0, -1650.0, -1850.0):
        sf = f.sub(sx, 505, rng.uniform(-10, 10))
        put_all(sf, ("stool_seat", "stool_frame"))
    bump("stools", 5)
    # banquette booths along the -y wall, facing into the room
    for bx in (-1050.0, -1750.0):
        bq = f.sub(bx, -700, 90.0)
        put_all(bq, ("banquette", "banquette_pad"))
    bump("banquettes", 2)
    # two round tables with facing chairs, a bottle and goblets on each
    for (tx, ty) in ((-1100.0, -100.0), (-1800.0, 150.0)):
        tf = f.sub(tx, ty, rng.uniform(0, 360))
        put_all(tf, ("round_table_top", "round_table_base"))
        tf.mesh("bottle", 14, -12, 72, yaw=rng.uniform(0, 360))
        tf.mesh("goblet", -16, 14, 72)
        tf.mesh("goblet", 20, 16, 72)
        for a in (30.0, 210.0):
            cf2 = tf.sub(78 * math.cos(math.radians(a)), 78 * math.sin(math.radians(a)), a + 180.0)
            put_all(cf2, ("chair_frame", "chair_pad"))
        bump("round tables")
    # pendants over the bar (cords from the ceiling underside at z 380), rug, lights
    for px in (-1150.0, -1450.0, -1750.0):
        put_all(f, ("pendant_cord",), px, 620, 306)
        put_all(f, ("pendant_shade", "pendant_bulb"), px, 620, 218)
    bump("pendants", 3)
    f.mesh("rug", -1450, -50, 1.2, sx=2.6, sy=1.7)
    f.light(-1450, 200, 290, 110, 950)    # lounge centre, low and warm
    f.light(-1450, 620, 270, 90, 800)     # over the bar
    bump("sites")


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def candidates_for(rect):
    """Six facade spots inside a block, each facing the street across the sidewalk: the middle of
    every edge plus an offset spare on the long sides."""
    x0, x1, y0, y1 = rect
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [
        (cx, y0 + INSET, -90.0),
        (cx, y1 - INSET, 90.0),
        (x1 - INSET, cy, 0.0),
        (x0 + INSET, cy, 180.0),
        (cx - 2200.0, y0 + INSET, -90.0),
        (cx + 2200.0, y1 - INSET, 90.0),
    ]


FOOT = (-2200.0, 420.0, -850.0, 850.0)  # local (lx0, lx1, ly0, ly1) covered by one site


def footprint_world(fx, fy, yaw):
    corners = [rel(fx, fy, yaw, lx, ly) for lx, ly in
               ((FOOT[0], FOOT[2]), (FOOT[1], FOOT[2]), (FOOT[1], FOOT[3]), (FOOT[0], FOOT[3]))]
    return min(p[0] for p in corners), max(p[0] for p in corners), \
        min(p[1] for p in corners), max(p[1] for p in corners)


def sample_points(fx, fy, yaw):
    """Five ground probes across one site: both facade corners, the centre and both back corners."""
    return [rel(fx, fy, yaw, lx, ly) for lx, ly in
            ((0.0, -700.0), (0.0, 700.0), (-1100.0, 0.0), (-2100.0, -700.0), (-2100.0, 700.0))]


def block_rect(block):
    """(x0, x1, y0, y1) of any block, downtown or outskirts (OP.block covers both)."""
    return OP.block(block)


def run():
    load_materials()
    # destroy only our own prefix, then build again (idempotent re-run)
    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log(f"removed {len(own)} existing {P}* actors")
    build_meshes()
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    rng = random.Random(755)
    name_i = 0
    for group, blocks in GROUPS:
        if len(PLACES) >= MAX_SITES:
            break
        if blocks is None:
            try:
                blocks = sorted(OP.district_blocks(group), key=OP.seed)
            except Exception as e:  # noqa: BLE001
                SKIPPED.append(f"{group}: no blocks ({e})")
                log(f"skip {group}: no blocks ({e})")
                continue
        placed_here = False
        for block in blocks:
            if len(PLACES) >= MAX_SITES:
                break
            try:
                rect = block_rect(block)
            except Exception as e:  # noqa: BLE001
                SKIPPED.append(f"{block} ({group}): no block rect ({e})")
                log(f"skip {block} ({group}): no block rect ({e})")
                continue
            decoy_name, lounge_name = NAMES[name_i % len(NAMES)]
            name_i += 1
            done = False
            for i, (fx, fy, yaw) in enumerate(candidates_for(rect)):
                tag = f"{block} cand {i} ({lounge_name})"
                fx0, fx1, fy0, fy1 = footprint_world(fx, fy, yaw)
                if any(keepout(qx, qy) for qx, qy in
                       ((fx, fy), (fx0, fy0), (fx0, fy1), (fx1, fy0), (fx1, fy1))):
                    SKIPPED.append(f"{tag}: River Walk keep-out")
                    log(f"skip {tag}: River Walk keep-out")
                    continue
                grounds = [clear.ground(x, y) for x, y in sample_points(fx, fy, yaw)]
                if any(g is None for g in grounds):
                    SKIPPED.append(f"{tag}: no ground")
                    log(f"skip {tag}: no ground")
                    continue
                if max(grounds) - min(grounds) > MAX_SLOPE:
                    SKIPPED.append(f"{tag}: slope {max(grounds) - min(grounds):.0f} cm")
                    log(f"skip {tag}: slope {max(grounds) - min(grounds):.0f} cm")
                    continue
                deck = max(grounds) + 2.0
                if not clear.is_clear(fx0, fx1, fy0, fy1, min(grounds) - 60.0, deck + ROOM_TOP, what=tag):
                    continue
                build_site(b, fx, fy, yaw, deck, decoy_name, lounge_name, rng)
                clear.claim(fx0, fx1, fy0, fy1, min(grounds) - 60.0, deck + ROOM_TOP)
                PLACES.append(f"{lounge_name} (as \"{decoy_name}\") on {block}/{group} "
                              f"at ({fx:.0f}, {fy:.0f}) yaw {yaw:.0f}")
                log(f"placed {lounge_name} on {block} ({group}) at ({fx:.0f}, {fy:.0f}) yaw {yaw:.0f}")
                done = True
                break
            if done:
                placed_here = True
                break
        if not placed_here and len(PLACES) < MAX_SITES:
            SKIPPED.append(f"{group}: no clear candidate")
            log(f"skip {group}: no clear candidate")
    n = b.flush()
    log(f"sites: {len(PLACES)} placed, {len(SKIPPED)} skipped; {n} instanced pieces")
    for p in PLACES:
        log(f"  place: {p}")
    for s in SKIPPED:
        log(f"  skipped: {s}")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        LOG.append(traceback.format_exc())
        print(traceback.format_exc())
    finally:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write(f"counts: {COUNT}\n")


if __name__ == "__main__":
    main()
