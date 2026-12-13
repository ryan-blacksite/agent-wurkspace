"""amen_fashion_r: Fashion Row lofts and design hotel amenities (job 361 of the office swarm).

Photoreal pass (job 436 `pass_amen_fashion_r`, different family from the job 361 author): same prefix,
same folder, same placement; fixes stray world-space coordinates (sky-bar sign text, cabana festoon spans),
seats the trough water inside its trough, charred-black coals, bulbs tucked to the pergola slats, and no
emissive part casting shadows. Moves are logged in amen_fashion_r.txt.

SWARM.md job table, row 361, word for word:
"| 361 | `amen_fashion_r` | Apartment amenities (add-only): Fashion Row lofts and the design hotel: rooftop
infinity pools with glass edges, a sky bar, cabanas and fire pits | `amfsx_` | `City/Amenities/Fashion` |
194 (PC order) | open (re-issued Dec 13: the 11:04 claim never handed in) |"

Ryan's apartment request, word for word (SWARM.md, top of file, Dec 13): "Apartments can't be normal
apartments... they have to be fucking awesome to explore and have absurd amenities like lagunas/wave pools with
beaches and water parks (that the user can actually go on). all the ridiculous amenities of the top societies in
the world. And everything beautiful! LFG"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13)", word for word (the parts that bind this job):
- "Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything
  beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix,
  `Clearance`, no people, no real brands, logs, self-review passes, no final pass."
- "Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can see
  under the surface ... Never water hidden inside a solid deck."
- "The amenities of the richest places in the world: ... rooftop and cliff-edge infinity pools with glass edges,
  swim-up bars, sky gardens, cabanas, daybeds, fire pits, palms ..."
- "Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way `city_rooftops.py` finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."

Where: Fashion Row, ring 3 west-north (blocks J-K x N1-N7, `district_plan.theme_blocks("fashion")`), on the flat
free roofs r3_fashion.py (job 194, prefix fshx_) built: the flagship-store terraces, the design-hotel terraces,
the gallery-pavilion roofs and the hidden garage's rooftop terrace, whichever of them clear the 15 m minimum.
The whole district is the job's area; every checked box must lie inside one of its blocks.

What it builds (label prefix amfsx_, folder City/Amenities/Fashion, existing materials only, no new materials):
- Rooftop infinity pools (up to 4): a raised stone basin with the city's water over a pale tiled floor, wide white
  coping, three submerged entry steps and a bench ledge you can see under the surface, a dark waterline band, a
  spill lip and catch trough on the view side behind a full glass infinity edge (steel posts, brass cap),
  underwater lights, two loungers with a drinks table, an umbrella, planted palms/shrubs in stone planters, a
  lantern, festoon lights and a lit invented-name sign.
- Sky bars (up to 2): a slatted pergola with warm bulbs over a finned bar counter, a back-bar with lit bottle
  shelves and stools, a sofa and lounge chairs round a coffee table, planters, a lantern and a lit name sign.
- Cabana decks (up to 3): three curtained cabanas (black posts, a pale fabric roof and valance, pleated curtains
  with brass tie-backs, a daybed with cushions and a throw, a hanging lantern, a side table), festoon spans
  between their roofs, a pair of loungers facing them, planters and a lit name sign.
- Fire gardens (up to 3): a stone-ringed fire bowl with coals, logs and flame, four lounge chairs round it, side
  tables, planters, a lantern, a lit name sign and a warm light.
Each module stands on the traced roof height under it (never a guessed height), keeps 4 m from rooftop plant,
cores, cranes, hatches and masts, and is checked against city_clear.Clearance before anything is built and
claimed after. No slides or lazy rivers are built, so there are no Rides JSONs and no WurkRide actors.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amfsx_, and nothing else. It never
  moves, hides, re-materials or deletes anything it did not make; it hides nothing (this job lists none).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- Lights are few, warm and cast no shadows; bulbs, lanterns and flames are emissive.

Run in the live editor (PC session only, after job 194 r3_fashion):
    py "Scripts/amen_fashion_r.py"
Log: amen_fashion_r.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "amfsx_"
FOLDER = "City/Amenities/Fashion"
ASSETS = "/Game/City/Amenities/Fashion"
THEME = "fashion"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path here is under unreal/Content/ on main.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_mid": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "dark_stone": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "fabric": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "fabric_white": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "slate": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "glow": [LX + "M_Lifex_BulbWarm"],
    "flame": [LX + "M_Lifex_BulbAmber", "/Game/City/Signage/M_SGN_GlowWarm"],
    "coal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],  # charred coals, never brown soil
    "bottle": [SF + "MI_SF_Bottle", "/Game/City/Signage/M_SGN_GlowWarm"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "waterline": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": [SF + "MI_SF_Glass"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

NAMES = {
    "pool": ["VILLA BLEUE", "LA PISCINE D'OR", "COURT CELESTE", "LE MIROIR"],
    "sky": ["LE CIEL", "TERRASSE AMBRE", "THE GILDED VIEW", "NUIT BLANCHE"],
    "cabanas": ["LA RIVIERA", "CABANAS D'IVOIRE", "LE JARDIN PAUSE"],
    "fire": ["FEU DE SOIR", "LA BRAISE", "COUR D'ORAGE"],
}

# ------------------------------------------------------------------ roof scan settings
STEP = 600.0             # roof-scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above the block's street height (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # 4 m from rooftop plant, cores, cranes, hatches and masts
MARGIN_PLACE = 80.0      # clearance margin for a module's own footprint
MAX_LIGHTS = 24
MAX_SIGNS = 12
WATER_Z = -3750.0

# fshx_ parts that are a roof surface a module may stand on (r3_fashion's labels)
ROOF_WORDS = ("ter_deck", "ter_inlay", "gal_roof")
# labels that mean rooftop plant / core / crane / hatch / mast: keep 4 m clear of these
KEEPOUT_WORDS = ("plant", "core", "hatch", "mast", "crane", "heli", "antenna", "hvac", "duct", "tank",
                 "bulkhead", "stair")

# module footprints (cm) and heights: checked and claimed as one box
POOL_W, POOL_D, POOL_H = 1500.0, 1050.0, 330.0
SKYBAR_W, SKYBAR_D, SKYBAR_H = 1150.0, 950.0, 360.0
CABANA_W, CABANA_D, CABANA_H = 1250.0, 700.0, 300.0
FIRE_W, FIRE_D, FIRE_H = 800.0, 800.0, 330.0
MIN_ROOF = {"pool": (1500.0, 1500.0), "sky": (1200.0, 1000.0), "cabanas": (1300.0, 800.0),
            "fire": (900.0, 900.0)}
CAP = {"sky": 2, "pool": 4, "cabanas": 3, "fire": 3}

LOG = []
COUNT = {}
SKIPPED = []
MAT = {}
MESH_TRIS = {}
MESHES = {}
PARTS = {}
POOL_PARTS = {}
LIGHTS = [0]
SIGNS = [0]
BLOCKS = []      # (name, x0, x1, y0, y1) of Fashion Row
ROOFS = []       # roof clusters found at run time
_IGN = []
_REFS = {}
BATCH = None


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not unreal.EditorAssetLibrary.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                MAT[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(MAT)} existing assets loaded, none created")


# ================================================================== raw mesh kit
# The raw-mesh machinery of street_life.py / city_rooftops.py / hang_fashion.py, reused under this job's own
# prefix: every furniture piece is a real mesh built once from raw triangles (chamfered boxes, lathes, bars),
# each carrying one material; a piece is a few meshes placed with one transform. Local frame: base at z 0,
# centred on x 0, y 0; seating local forward is +x (the sitter faces +x, the backrest is on the -x side).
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
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data (street_life.py's recipe): each triangle keeps how it should face and build() turns it."""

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
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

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
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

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

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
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

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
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
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    name = "SM_Amfsx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


# ================================================================== actors and batching
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, no_shadow=False):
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
    if mat is not None:
        comp.set_material(0, mat)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    if mat is not None:
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None:  # Map Check: ISM use flagged on the base material
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW_MATS = ("glass", "glow", "flame", "coal", "bulb", "bottle", "water", "waterline",
                    "light", "strip", "cap")


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        # the material is part of the queue key: the same mesh in three bottle colours stays three queues
        ent = self.q.setdefault((key, sm, id(mat)), (mat, []))
        ent[1].append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            if k in self.q:
                self.q[k][1].extend(ts)
            else:
                self.q[k] = (mat, list(ts))
        self.texts += other.texts
        self.lights += other.lights

    def text(self, label, text, x, y, z, yaw, size, rgb):
        if SIGNS[0] >= MAX_SIGNS:
            return
        SIGNS[0] += 1
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if LIGHTS[0] >= MAX_LIGHTS:
            return
        LIGHTS[0] += 1
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (key, sm, _mid), (mat, ts) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            no_shadow = mat is not None and any(w in key for w in NO_SHADOW_MATS)
            ism_actor(key, sm, mat, ts, no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        k = len(self.q)
        self.q, self.texts, self.lights = {}, [], []
        log(f"instanced {n} pieces in {k} actors")
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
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
    """A local frame: lx forward, ly left, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def mesh_part(self, piece, lx, ly, z, yaw=0.0, s=1.0):
        """Place a registered furniture piece or a pool part at a local offset in this frame."""
        x, y = self.world(lx, ly)
        items = PARTS.get(piece)
        if items is None:
            sm, mk = POOL_PARTS[piece]
            items = [(piece, sm, mk)]
        for key, sm, mk in items:
            self.b.mesh(key, sm, MAT[mk] if mk else None, x, y, self.oz + z, self.yaw + yaw, sx=s, sy=s, sz=s)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ================================================================== furniture pieces
# Each returns a list of (part key, MD, material key or None).
def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black_metal")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), "bottle")]


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric_white")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"),
            ("planter_soil", soil, "soil")]


def m_fire_pit():
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False, bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    ring = MD().tube(0.0, 0.0, 0.0, 14.0, 76.0, 58.0, 28)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "steel"), ("fire_coal", coals, "coal"),
            ("fire_logs", logs, "dark_stone"), ("fire_flame", flame, "flame"), ("fire_ring", ring, "stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_sign(ln=420):
    posts = MD()
    for sy in (-1.0, 1.0):
        posts.cyl(0.0, sy * (ln / 2 - 30), 0, 172, 4, 12)
    blade = MD().box(-4, 4, -ln / 2, ln / 2, 170, 255, 0.8)
    cap = MD().box(-6, 6, -ln / 2 - 4, ln / 2 + 4, 255, 261, 0.6)
    return [("sign_posts", posts, "brass"), ("sign_blade", blade, "dark_stone"), ("sign_cap", cap, "glow")]


def m_lantern():
    pole = MD().cyl(0.0, 0.0, 0, 38, 16, 16).cyl(0.0, 0.0, 38, 250, 5, 12).cyl(0.0, 0.0, 244, 262, 8, 12)
    glass = MD().box(-15, 15, -15, 15, 262, 302, 0.5)
    cap = MD().box(-24, 24, -24, 24, 302, 314, 0.5)
    return [("lantern_pole", pole, "black_metal"), ("lantern_glass", glass, "glow"), ("lantern_cap", cap, "black_metal")]


def m_lounger():
    frame = MD()
    for dx in (-70.0, 70.0):
        for dy in (-25.0, 25.0):
            frame.box(dx - 3, dx + 3, dy - 3, dy + 3, 0, 22, 0.5)
    frame.box(-78, 78, -28, 28, 22, 28, 0.8)
    pad = MD().box(-78, 18, -26, 26, 28, 40, 2.0)
    back = MD()
    back.add(tilted_box(56, 52, 12), (34, 0, 60), pitch=-34.0)
    back.add(tilted_box(30, 40, 8), (48, 0, 78), pitch=-34.0)
    wheel = MD()
    for dy in (-24.0, 24.0):
        wheel.cyl(-70.0, dy, 0, 12, 6, 12)
    return [("lng_frame", frame, "black_metal"), ("lng_pad", pad, "fabric_white"),
            ("lng_back", back, "fabric_white"), ("lng_wheel", wheel, "steel")]


def m_daybed():
    frame = MD()
    for dx in (-80.0, 80.0):
        for dy in (-42.0, 42.0):
            frame.box(dx - 4, dx + 4, dy - 4, dy + 4, 0, 26, 0.6)
    frame.box(-92, 92, -50, 50, 26, 36, 1.0)
    frame.box(-96, -88, -50, 50, 36, 100, 1.0)
    pad = MD().box(-86, 88, -48, 48, 36, 50, 2.5)
    cush = MD()
    cush.add(tilted_box(10, 34, 18), (-72, -24, 60), pitch=-18.0)
    cush.add(tilted_box(10, 34, 18), (-72, 24, 60), pitch=-18.0)
    throw = MD().box(20, 80, -46, 46, 50, 53, 1.0)
    return [("day_frame", frame, "black_metal"), ("day_pad", pad, "fabric_white"),
            ("day_cush", cush, "fabric"), ("day_throw", throw, "slate")]


def m_cab_post():
    return [("cab_post", MD().cyl(0.0, 0.0, -2.0, 246.0, 6.0, 14), "black_metal")]


def m_cab_beam():
    return [("cab_beam", MD().box(-6, 6, -120, 120, 0, 12, 0.8), "black_metal")]


def m_cab_roof():
    roof = MD().box(-132, 132, -150, 150, 0, 8, 1.2)
    ridge = MD().box(-80, 80, -90, 90, 8, 14, 0.8)
    return [("cab_roof", roof, "white"), ("cab_ridge", ridge, "fabric")]


def m_cab_valance():
    val = MD()
    for sy in (-1.0, 1.0):
        val.box(-134, 134, sy * 150 - 2, sy * 150 + 2, -30, 2, 0.4)
    for sx in (-1.0, 1.0):
        val.box(sx * 132 - 2, sx * 132 + 2, -150, 150, -30, 2, 0.4)
    return [("cab_valance", val, "fabric")]


def m_cab_curtain():
    panel = MD()
    n = 7
    for i in range(n):
        y0 = -105.0 + 210.0 * i / n
        x = 2.0 if i % 2 else -2.0
        panel.box(x - 2, x + 2, y0, y0 + 210.0 / n - 1.0, 2, 250, 0.3)
    tie = MD().box(-5, 5, -105, 105, 110, 118, 0.5)
    return [("cab_curt_panel", panel, "fabric"), ("cab_curt_tie", tie, "brass")]


def m_cab_lantern():
    chain = MD().cyl(0.0, 0.0, 0, 34, 1.2, 8)
    glass = MD().lathe(0.0, 0.0, [(34.0, 12.0), (44.0, 15.0), (62.0, 12.0), (70.0, 6.0)], 12, top=False)
    cap = MD().box(-12, 12, -12, 12, 70, 76, 0.4)
    return [("cab_lan_chain", chain, "brass"), ("cab_lan_glass", glass, "glow"), ("cab_lan_cap", cap, "black_metal")]


# ---- pool structural parts: fixed dimensions, so each mesh is built once and instanced everywhere.
# Values are (mesh, material key). The basin outer edge is x -400..400, y -200..200; water x -378..378, y -176..176.
def build_pool_parts():
    spec = {
        "pool_floor": (MD().box(-380, 380, -180, 180, 0, 8, 1.5), "stone"),
        "pool_wall_ns": (MD().box(-400, 400, -10, 10, 0, 95, 1.2), "stone_mid"),
        "pool_wall_w": (MD().box(-10, 10, -180, 180, 0, 95, 1.2), "stone_mid"),
        "pool_wall_e": (MD().box(-10, 10, -180, 180, 0, 84, 1.2), "stone_mid"),
        "pool_lip": (MD().box(-12, 13, -180, 180, 0, 3, 0.3), "white"),
        "pool_cope_ns": (MD().box(-420, 420, -22.5, 22.5, 0, 10, 1.5), "white"),
        "pool_cope_w": (MD().box(-22.5, 22.5, -180, 180, 0, 10, 1.5), "white"),
        "pool_step1": (MD().box(-27.5, 27.5, -180, 180, 0, 24, 1.0), "stone"),
        "pool_step2": (MD().box(-27.5, 27.5, -180, 180, 0, 40, 1.0), "stone"),
        "pool_step3": (MD().box(-27.5, 27.5, -180, 180, 0, 56, 1.0), "stone"),
        "pool_bench": (MD().box(-300, 300, -40, 40, 0, 24, 1.0), "stone"),
        "pool_water": (MD().box(-378, 378, -176, 176, 0, 5, 0.2), "water"),
        "pool_trough": (MD().box(-25, 25, -200, 200, 0, 6, 0.8), "stone_mid"),
        "pool_trough_water": (MD().box(-21, 21, -196, 196, 1, 6, 0.2), "water"),
        "pool_glass": (MD().box(-1.5, 1.5, -190, 190, 0, 128, 0.2), "glass"),
        "pool_post": (MD().box(-3, 3, -3, 3, 0, 132, 0.4), "steel"),
        "pool_rail": (MD().box(-4, 4, -192, 192, 128, 134, 0.6), "brass"),
        "pool_uw_light": (MD().box(-8, 8, -1.5, 1.5, -4, 4, 0.2), "glow"),
        "pool_gap_ns": (MD().box(-410, 410, -6, 6, 0, 8, 0.3), "dark_stone"),
        "pool_gap_w": (MD().box(-6, 6, -200, 200, 0, 8, 0.3), "dark_stone"),
        "pool_reveal_ns": (MD().box(-400, 400, -1, 1, 0, 2, 0.2), "dark_stone"),
        "pool_reveal_w": (MD().box(-1, 1, -180, 180, 0, 2, 0.2), "dark_stone"),
        "pool_waterline_ns": (MD().box(-378, 378, -1, 1, 0, 6, 0.2), "waterline"),
        "pool_waterline_w": (MD().box(-1, 1, -176, 176, 0, 6, 0.2), "waterline"),
    }
    for key, (md, mk) in spec.items():
        POOL_PARTS[key] = (mesh_of(key, md), mk)


# ================================================================== registry
def build_pieces():
    specs = {
        "sofa": m_sofa(),
        "lounge_chair": m_lounge_chair(),
        "coffee_table": m_coffee_table(),
        "side_table": m_side_table(),
        "stool": m_stool(),
        "bar": m_bar_counter(600.0),
        "backbar": m_back_bar(600.0),
        "bottle": m_bottle(),
        "pergola": m_pergola(420.0, 620.0),
        "umbrella": m_umbrella(),
        "planter_box": m_planter_box(),
        "planter_long": m_planter_long(240.0),
        "fire_pit": m_fire_pit(),
        "festoon_pole": m_festoon_pole(),
        "bulb": m_bulb(),
        "sign": m_sign(),
        "lantern": m_lantern(),
        "lounger": m_lounger(),
        "daybed": m_daybed(),
        "cab_post": m_cab_post(),
        "cab_beam": m_cab_beam(),
        "cab_roof": m_cab_roof(),
        "cab_valance": m_cab_valance(),
        "cab_curtain": m_cab_curtain(),
        "cab_lantern": m_cab_lantern(),
        "wire": [("festoon_wire", MD().box(-50, 50, -0.4, 0.4, -0.4, 0.4, 0.1), "black_metal")],
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(key, mesh_of(key, md), mk) for key, md, mk in parts]
    build_pool_parts()
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, MAT[mk] if mk else None, x, y, z, yaw, sx=s, sy=s, sz=s)
    bump(piece)


PALM_SM = [None]
SHRUB_SM = [None]


def planted_planter(b, x, y, z, rng, palm=False):
    place(b, "planter_box", x, y, z)
    if palm and PALM_SM[0] is not None:
        b.mesh("palm", PALM_SM[0], None, x, y, z + 54.0, rng.uniform(0, 360), sx=0.5, sy=0.5, sz=0.5)
    elif SHRUB_SM[0] is not None:
        b.mesh("shrub", SHRUB_SM[0], None, x, y, z + 54.0, rng.uniform(0, 360), sx=0.55, sy=0.55, sz=0.55)


def festoon_line(b, p0, p1, sag=45.0, step=60.0):
    """A sagging wire of warm bulbs between two (x, y, z) points: the wire is a unit bar scaled to each span."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(3, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        ln3 = math.sqrt(hl * hl + dz * dz)
        b.mesh("festoon_wire", WIRE_SM[0], MAT["black_metal"], (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
               (a[2] + c[2]) / 2.0, yaw=math.degrees(math.atan2(dy, dx)),
               pitch=math.degrees(math.atan2(dz, hl)), sx=ln3 / 100.0)
    for p in pts[1:-1]:
        place(b, "bulb", p[0], p[1], p[2] - 8.0)


WIRE_SM = [None]


# ================================================================== the four amenity modules
def build_pool(f, name, rng):
    """A rooftop infinity pool on an existing terrace deck: raised stone basin, water over a pale floor,
    submerged steps and bench, dark waterline, spill lip and trough behind a glass infinity edge, underwater
    lights, loungers with a drinks table, umbrella, planted planters, a lantern, festoon lights and a name sign."""
    f.mesh_part("pool_floor", 0.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):
        f.mesh_part("pool_wall_ns", 0.0, sy * 190.0, 0.0)
        f.mesh_part("pool_waterline_ns", 0.0, sy * 179.0, 82.0)
        f.mesh_part("pool_cope_ns", 0.0, sy * 202.5, 95.0)
        f.mesh_part("pool_gap_ns", 0.0, sy * 206.0, 0.0)
        f.mesh_part("pool_reveal_ns", 0.0, sy * 201.0, 44.0)
    f.mesh_part("pool_wall_w", -390.0, 0.0, 0.0)
    f.mesh_part("pool_waterline_w", -379.0, 0.0, 82.0)
    f.mesh_part("pool_cope_w", -422.5, 0.0, 95.0)
    f.mesh_part("pool_gap_w", -406.0, 0.0, 0.0)
    f.mesh_part("pool_reveal_w", -401.0, 0.0, 44.0)
    f.mesh_part("pool_wall_e", 390.0, 0.0, 0.0)
    f.mesh_part("pool_lip", 393.0, 0.0, 84.0)
    f.mesh_part("pool_trough", 430.0, 0.0, 0.0)
    f.mesh_part("pool_trough_water", 430.0, 0.0, 0.0)
    f.mesh_part("pool_water", 0.0, 0.0, 83.0)
    for x, piece in ((-352.5, "pool_step3"), (-297.5, "pool_step2"), (-242.5, "pool_step1")):
        f.mesh_part(piece, x, 0.0, 8.0)
    f.mesh_part("pool_bench", 0.0, -130.0, 8.0)
    for x in (-250.0, 0.0, 250.0):
        f.mesh_part("pool_uw_light", x, -178.0, 30.0)
    f.mesh_part("pool_glass", 470.0, 0.0, 0.0)
    for i in range(5):
        f.mesh_part("pool_post", 470.0, -190.0 + i * 95.0, 0.0)
    f.mesh_part("pool_rail", 470.0, 0.0, 128.0)
    for i, x in enumerate((-100.0, 100.0)):
        place(f.b, "lounger", f.ox + x, f.oy + 330.0, f.oz, 90.0)
        if i == 0:
            place(f.b, "side_table", f.ox, f.oy + 240.0, f.oz)
    place(f.b, "umbrella", f.ox + 350.0, f.oy + 340.0, f.oz)
    planted_planter(f.b, f.ox - 600.0, f.oy - 430.0, f.oz, rng, palm=True)
    planted_planter(f.b, f.ox + 600.0, f.oy - 430.0, f.oz, rng)
    place(f.b, "lantern", f.ox - 700.0, f.oy + 250.0, f.oz)
    place(f.b, "sign", f.ox - 700.0, f.oy - 150.0, f.oz, 0.0)
    f.b.text("pool_sign", name, f.ox - 692.0, f.oy - 150.0, f.oz + 212.0, 0.0, 36.0, (255, 236, 205))
    f.light("pool_light", 0.0, 0.0, 150.0, 600.0, 900.0, (210, 235, 255))
    for (px, py) in ((f.ox - 600.0, f.oy + 430.0), (f.ox + 600.0, f.oy + 430.0)):
        place(f.b, "festoon_pole", px, py, f.oz)
    festoon_line(f.b, (f.ox - 600.0, f.oy + 430.0, f.oz + 312.0), (f.ox + 600.0, f.oy + 430.0, f.oz + 312.0))
    bump("infinity pools")


def build_skybar(f, name, rng):
    """A sky bar: slatted pergola with warm bulbs over a finned bar counter, a back-bar with lit bottle
    shelves and stools, a sofa and lounge chairs round a coffee table, planters, a lantern and a name sign."""
    f.mesh_part("bar", 0.0, -240.0, 0.0, yaw=90.0)
    f.mesh_part("backbar", 0.0, -380.0, 0.0, yaw=90.0)
    for i in range(4):
        f.mesh_part("stool", -195.0 + i * 130.0, -165.0, 0.0, yaw=-90.0)
    for sz in (58.0, 108.0, 158.0):
        for i in range(9):
            f.mesh_part("bottle", -260.0 + i * 65.0, -378.0, sz + 4.0)
    f.mesh_part("pergola", 0.0, -80.0, 0.0)
    for i in range(10):
        f.mesh_part("bulb", -280.0 + i * 62.0, -80.0, 277.0)  # tucked to the slat undersides (290), no floating bulbs
    f.mesh_part("sofa", 0.0, 360.0, 0.0, yaw=-90.0)
    f.mesh_part("coffee_table", 0.0, 250.0, 0.0)
    f.mesh_part("lounge_chair", -300.0, 250.0, 0.0, yaw=0.0)
    f.mesh_part("lounge_chair", 300.0, 250.0, 0.0, yaw=180.0)
    f.mesh_part("side_table", -300.0, 380.0, 0.0)
    f.mesh_part("planter_long", -440.0, -380.0, 0.0)
    f.mesh_part("planter_long", 440.0, -380.0, 0.0)
    f.mesh_part("lantern", 470.0, 330.0, 0.0)
    f.mesh_part("sign", -470.0, 250.0, 0.0)
    f.b.text("sky_sign", name, f.ox - 462.0, f.oy + 250.0, f.oz + 212.0, 0.0, 36.0, (255, 236, 205))
    f.light("skybar_light", 0.0, -120.0, 270.0, 800.0, 1100.0)
    bump("sky bars")


def build_cabanas(f, name, rng):
    """Three curtained cabanas in a row (roof, valance, pleated curtains, daybed, hanging lantern, side table),
    festoon spans between their roofs, two loungers facing them, planters and a name sign."""
    for i, cx in enumerate((-420.0, 0.0, 420.0)):
        for dx in (-105.0, 105.0):
            for dy in (-125.0, 125.0):
                f.mesh_part("cab_post", cx + dx, 120.0 + dy, 0.0)
        for dy in (-125.0, 125.0):
            f.mesh_part("cab_beam", cx, 120.0 + dy, 246.0, yaw=90.0)
        f.mesh_part("cab_roof", cx, 120.0, 258.0)
        f.mesh_part("cab_valance", cx, 120.0, 258.0)
        f.mesh_part("cab_curtain", cx - 98.0, 120.0, 0.0, yaw=0.0)
        f.mesh_part("cab_curtain", cx, 120.0 - 118.0, 0.0, yaw=90.0)
        f.mesh_part("cab_curtain", cx, 120.0 + 118.0, 0.0, yaw=90.0)
        f.mesh_part("daybed", cx + 10.0, 120.0, 0.0)
        f.mesh_part("side_table", cx + 70.0, 210.0, 0.0)
        f.mesh_part("cab_lantern", cx + 80.0, 120.0, 182.0)
        if i:
            festoon_line(f.b, (f.ox + cx - 420.0 + 132.0, f.oy + 120.0, f.oz + 268.0),
                          (f.ox + cx - 132.0, f.oy + 120.0, f.oz + 268.0), sag=30.0, step=55.0)
    for x in (-300.0, 300.0):
        f.mesh_part("lounger", x, -180.0, 0.0, yaw=-90.0)
    f.mesh_part("planter_box", -560.0, 260.0, 0.0)
    f.mesh_part("planter_box", 560.0, 260.0, 0.0)
    f.mesh_part("sign", 0.0, -320.0, 0.0, yaw=90.0)
    f.b.text("cabana_sign", name, f.ox, f.oy - 312.0, f.oz + 212.0, 90.0, 36.0, (255, 236, 205))
    f.light("cabana_light", 0.0, 120.0, 220.0, 700.0, 950.0)
    bump("cabana decks")


def build_fire(f, name, rng):
    """A fire garden: a stone-ringed fire bowl with coals, logs and flame, four lounge chairs round it,
    side tables, planters, lanterns and a warm light."""
    f.mesh_part("fire_pit", 0.0, 0.0, 0.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        x, y = rel(0.0, 0.0, a, 190.0, 0.0)
        f.mesh_part("lounge_chair", x, y, 0.0, yaw=a + 180.0)
    for a in (0.0, 180.0):
        x, y = rel(0.0, 0.0, a, 210.0, 0.0)
        f.mesh_part("side_table", x, y, 0.0)
    f.mesh_part("planter_box", -330.0, 330.0, 0.0)
    f.mesh_part("planter_box", 330.0, 330.0, 0.0)
    f.mesh_part("lantern", -330.0, -330.0, 0.0)
    f.mesh_part("sign", 0.0, -350.0, 0.0, yaw=90.0)
    f.b.text("fire_sign", name, f.ox, f.oy - 342.0, f.oz + 212.0, 90.0, 36.0, (255, 236, 205))
    f.light("fire_light", 0.0, 0.0, 120.0, 500.0, 800.0, (255, 185, 120))
    bump("fire gardens")


# ================================================================== roof finding
def block_of(x, y):
    for name, x0, x1, y0, y1 in BLOCKS:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return name
    return None


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden. Ours are destroyed first."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_down(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and the hidden
    actors in _IGN (the way city_rooftops.py traces). Our own pieces are destroyed before the scan."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_roof_label(label):
    return label.startswith("fshx_") and any(w in label for w in ROOF_WORDS)


def is_water_z(z):
    return z is None or abs(z - WATER_Z) <= 5.0


def street_ref(clear, block):
    """The block's street height: the highest traced ground just inside its block line (cached per block)."""
    if block in _REFS:
        return _REFS[block]
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (x1 - x0) / 2.0 - 700.0, (y1 - y0) / 2.0 - 700.0
    zs = []
    for (lx, ly) in ((hx, hy), (-hx, hy), (hx, -hy), (-hx, -hy), (hx, 0.0), (-hx, 0.0), (0.0, hy), (0.0, -hy)):
        z = clear.ground(cx + lx, cy + ly)
        if not is_water_z(z):
            zs.append(z)
    ref = max(zs) if len(zs) >= 3 else None
    _REFS[block] = ref
    log(f"  {block}: street reference height {ref if ref is None else round(ref)} "
        f"from {len(zs)} samples just inside the block line")
    return ref


def scan_roofs(clear):
    """Flat fshx_ roof points inside the Fashion Row blocks, clustered by (block, height). Returns clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    clusters = {}
    x_lo = min(b[1] for b in BLOCKS)
    x_hi = max(b[2] for b in BLOCKS)
    y_lo = min(b[3] for b in BLOCKS)
    y_hi = max(b[4] for b in BLOCKS)
    nx = int((x_hi - x_lo) / STEP)
    ny = int((y_hi - y_lo) / STEP)
    for i in range(nx):
        x = x_lo + (i + 0.5) * STEP
        for j in range(ny):
            y = y_lo + (j + 0.5) * STEP
            blk = block_of(x, y)
            if blk is None:
                continue
            ref = street_ref(clear, blk)
            if ref is None:
                continue
            z, who = trace_down(clear, x, y)
            if z is None or z < ref + ROOF_MIN or not is_roof_label(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                xn, yn = x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a)
                zn, wn = trace_down(clear, xn, yn)
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_label(wn) and block_of(xn, yn) == blk:
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (blk, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"block": blk, "label": who, "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        # expand the traced area from a few flat seeds: the flat test proves only FLAT_R around a point
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        seeds = [min(c["pts"], key=lambda p: math.hypot(p[0] - mx, p[1] - my)),
                 (min(xs), ys[xs.index(min(xs))]), (max(xs), ys[xs.index(max(xs))])]
        rects = [expand_rect(clear, c["z"], sx, sy) for sx, sy in seeds]
        c["bbox"] = (min([min(xs) - STEP] + [r[0] for r in rects]),
                     max([max(xs) + STEP] + [r[1] for r in rects]),
                     min([min(ys) - STEP] + [r[2] for r in rects]),
                     max([max(ys) + STEP] + [r[3] for r in rects]))
        c["area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        c["npts"] = len(c["pts"])
        out.append(c)
    out.sort(key=lambda c: (-c["area"], -c["z"], c["block"]))
    log(f"roof clusters: {len(out)} flat fshx_ roof planes at least 15 m over their block's street height")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof on {c['block']} [{c['label']}] z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def agree(clear, z, x, y):
    """True when the trace at (x, y) lands on a roof surface at the same height z."""
    zz, lb = trace_down(clear, x, y)
    return zz is not None and abs(zz - z) <= FLAT_TOL and is_roof_label(lb)


def expand_rect(clear, z, sx, sy):
    """Grow a roof rectangle from a flat seed point while the traces agree (the way amen_uptown finds roofs):
    the flat test alone only proves 320 cm around a point, and a lattice can put a single column on a 16 m roof."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(30):
        if agree(clear, z, x1 + 200.0, (y0 + y1) / 2.0):
            x1 += 200.0
        else:
            break
    for _ in range(30):
        if agree(clear, z, x0 - 200.0, (y0 + y1) / 2.0):
            x0 -= 200.0
        else:
            break
    for _ in range(30):
        if agree(clear, z, (x0 + x1) / 2.0, y1 + 200.0):
            y1 += 200.0
        else:
            break
    for _ in range(30):
        if agree(clear, z, (x0 + x1) / 2.0, y0 - 200.0):
            y0 -= 200.0
        else:
            break
    return x0, x1, y0, y1


def support_ok(clear, blk, cx, cy, z, w, d):
    """Dense trace grid over the module and its perimeter: every sample must land on an fshx_ roof surface in
    the same block at the one height, so the module stands wholly on that flat roof."""
    pts = []
    xs = []
    x = cx - w / 2 + 75.0
    while x <= cx + w / 2 - 74.0:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75.0
    while y <= cy + d / 2 - 74.0:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - w / 2 + 20.0 + (w - 40.0) * i / nxx, cy - d / 2 + 20.0))
        pts.append((cx - w / 2 + 20.0 + (w - 40.0) * i / nxx, cy + d / 2 - 20.0))
    for j in range(nyy + 1):
        pts.append((cx - w / 2 + 20.0, cy - d / 2 + 20.0 + (d - 40.0) * j / nyy))
        pts.append((cx + w / 2 - 20.0, cy - d / 2 + 20.0 + (d - 40.0) * j / nyy))
    for (gx, gy) in pts:
        zn, who = trace_down(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not is_roof_label(who) or block_of(gx, gy) != blk:
            return False
    return True


def in_district(x0, x1, y0, y1):
    """The whole box lies inside one Fashion Row block."""
    blk = block_of((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    if blk is None:
        return False
    _n, bx0, bx1, by0, by1 = next(b for b in BLOCKS if b[0] == blk)
    return x0 >= bx0 and x1 <= bx1 and y0 >= by0 and y1 <= by1


def keepout_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, core, crane, hatch or mast within MARGIN of the box (low rails, bars, planters and
    terraces may sit closer). Own claims are skipped."""
    q = (x0, x1, y0, y1, z + 1.0, z + h)
    for i in clear._hits(q, MARGIN):
        lb = clear.boxes[i][1]
        if lb.startswith(P) or "planter" in lb.lower():
            continue
        if lb.startswith("rtopx_") or any(w in lb.lower() for w in KEEPOUT_WORDS):
            return lb
    return None


# ================================================================== placement
MODULES = {}   # kind -> (w, d, h, builder)


def roofs_for(kind):
    """Roofs in the order this kind should try them. The roof label is the terrace deck's, not the
    building's, so the order goes by height and area: the tallest roofs are the design hotels (the sky
    bars), the biggest are the flagship terraces (the pools and cabana decks)."""
    rs = list(ROOFS)
    if kind == "sky":
        rs.sort(key=lambda r: (-r["z"], -r["area"]))
    else:
        rs.sort(key=lambda r: (-r["area"], -r["z"]))
    return rs


def try_place(clear, cluster, kind, name):
    """First clear flat module-sized spot on this roof: district guard, Clearance check, 4 m plant keep-out,
    dense support grid; then build and claim. False when it does not fit."""
    w, d, h, builder = MODULES[kind]
    bb = cluster["bbox"]
    mw, md = MIN_ROOF[kind]
    if bb[1] - bb[0] < max(mw, w + 200.0) or bb[3] - bb[2] < max(md, d + 200.0):
        log(f"skip {kind} '{name}' on {cluster['block']}: roof too small ({(bb[1] - bb[0]) / 100:.0f} x "
            f"{(bb[3] - bb[2]) / 100:.0f} m)")
        SKIPPED.append(name)
        return False
    cands = []
    gx = bb[0] + w / 2.0
    while gx <= bb[1] - w / 2.0 + 1.0:
        gy = bb[2] + d / 2.0
        while gy <= bb[3] - d / 2.0 + 1.0:
            near = min(math.hypot(gx - px, gy - py) for (px, py) in cluster["pts"])
            cands.append((near, gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    for _dist, gx, gy in cands[:60]:
        x0, x1, y0, y1 = gx - w / 2.0, gx + w / 2.0, gy - d / 2.0, gy + d / 2.0
        if not in_district(x0, x1, y0, y1):
            continue
        if not clear.is_clear(x0, x1, y0, y1, cluster["z"] + 1.0, cluster["z"] + h, margin=MARGIN_PLACE,
                              what=f"{kind} on {cluster['block']}"):
            continue
        blocker = keepout_blocked(clear, x0, x1, y0, y1, cluster["z"], h)
        if blocker is not None:
            log(f"skip {kind} '{name}' on {cluster['block']}: roof plant within 4 m ({blocker})")
            continue
        if not support_ok(clear, cluster["block"], gx, gy, cluster["z"], w, d):
            continue
        sub = Batch()
        f = Frame(sub, gx, gy, cluster["z"])
        builder(f, name, random.Random(OP.seed(f"{kind}-{cluster['block']}-{int(gx)}-{int(gy)}")))
        if not clear.claim(x0, x1, y0, y1, cluster["z"] + 1.0, cluster["z"] + h):
            log(f"skip {kind} '{name}' on {cluster['block']}: its vegetation could not be cleared")
            SKIPPED.append(name)
            return False
        BATCH.merge(sub)
        log(f"place '{name}' ({kind}) on the {cluster['block']} roof [{cluster['label']}] at "
            f"({gx:.0f},{gy:.0f},{cluster['z']:.0f})")
        return True
    log(f"skip {kind} '{name}' on {cluster['block']}: no clear flat {w:.0f} x {d:.0f} spot")
    SKIPPED.append(name)
    return False


# ================================================================== run
def run():
    global BATCH
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()          # before anything is destroyed: a missing material stops the run with the old build intact
    build_pieces()            # the meshes too: they are reused across runs, and a failure keeps the old build
    WIRE_SM[0] = PARTS["wire"][0][1]
    PALM_SM[0] = unreal.load_asset(PALM) if unreal.EditorAssetLibrary.does_asset_exist(PALM) else None
    SHRUB_SM[0] = unreal.load_asset(SHRUB) if unreal.EditorAssetLibrary.does_asset_exist(SHRUB) else None
    if PALM_SM[0] is None:
        log(f"{PALM} not found: planters get shrubs only")
    if SHRUB_SM[0] is None:
        log(f"{SHRUB} not found: planters get soil only")
    MODULES.update({
        "sky": (SKYBAR_W, SKYBAR_D, SKYBAR_H, build_skybar),
        "pool": (POOL_W, POOL_D, POOL_H, build_pool),
        "cabanas": (CABANA_W, CABANA_D, CABANA_H, build_cabanas),
        "fire": (FIRE_W, FIRE_D, FIRE_H, build_fire),
    })

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    BLOCKS[:] = [(name,) + OP.block(name) for name in DP.theme_blocks(THEME)]
    log(f"Fashion Row blocks: {', '.join(b[0] for b in BLOCKS)}")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    ROOFS[:] = scan_roofs(clear)
    if not ROOFS:
        log("no flat Fashion Row roofs in the level (job 194 may not be run yet): nothing built")
        return

    BATCH = Batch()
    per_roof = {}
    placed = {}
    for kind in ("sky", "pool", "cabanas", "fire"):
        names = list(NAMES[kind])
        for cluster in roofs_for(kind):
            if placed.get(kind, 0) >= CAP[kind] or not names:
                break
            cid = id(cluster)
            # a big roof carries three modules (a pool, a cabana deck, a fire garden); smaller ones two
            roof_cap = 3 if cluster["area"] >= 4000000.0 else 2
            if per_roof.get(cid, 0) >= roof_cap:
                continue
            try:
                ok = try_place(clear, cluster, kind, names[0])
            except Exception as e:  # noqa: BLE001
                log(f"FAILED {kind} on {cluster['block']}, nothing from it merged: {e}\n"
                    f"{traceback.format_exc()[-1500:]}")
                ok = False
            if ok:
                names.pop(0)
                placed[kind] = placed.get(kind, 0) + 1
                per_roof[cid] = per_roof.get(cid, 0) + 1
    BATCH.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("modules: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "none"))
    if SKIPPED:
        log(f"skipped: {SKIPPED}")
    log(f"lights used: {LIGHTS[0]} of {MAX_LIGHTS}; signs: {SIGNS[0]} of {MAX_SIGNS}; spots not clear: {clear.skipped}")
    log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
