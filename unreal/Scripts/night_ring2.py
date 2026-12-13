"""night_ring2: night lights for ring 2 (job 337 of the office swarm).

SWARM.md job table, row 337, word for word:
"| 337 | `night_ring2` | Night lights for ring 2: string lights over patios, uplit palms and trees, lit pool
edges, lanterns, warm window glow on hangout spots | `nl337x_` | `City/Night/Ring2` |  | open |"

SWARM.md, "Wonders and night lights (327-338, Dec 13): add-only", the parts that bind this job, word for word:
"Same rules as every city job: add only (never tear out, move or re-material a built piece), every spot checked with
`Scripts/city_clear.py`, real-looking pieces only, no real brands, the self-review passes and a cross-check from
another AI family. No final pass."
"- **332-338 `night_<area>`:** lights for the hangout spots in that area: festoon strings between posts or buildings
over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and water features, lanterns on
paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Area = the districts in
`district_plan.DISTRICTS` named in the row (downtown = `business`; ring 2 = arts, northwest, uptown, neighborhoods,
oldtown, sports, gardens, techpark, hillside, wellness; ...). Lights cast no shadows, and each job places at most 150
real light actors; the rest is emissive."

What this builds, and where (label prefix nl337x_, folder City/Night/Ring2):
- In each of the ten districts the row names (arts, northwest, uptown, neighborhoods, oldtown, sports, gardens,
  techpark, hillside, wellness), up to MAX_PLACES places of night light, on top of what is already built:
  * festoon strings: a pair of slim dark posts, a sagging cable between them and warm glass bulbs every ~65 cm
    (no light actor of its own);
  * lanterns: slim dark posts with a caged warm-glass lantern head;
  * a warm spill light over each place (the "warm window glow", a shadowless point light);
  * uplights at the foot of palms and trees (a recessed steel-rimmed can with a lit lens, plus a shadowless spot);
  * lit pool edges: short recessed emissive strips on the coping beside nearby pool / water actors.
- Hangout spots are found at run time: the hangout layer's own actors (ring 1: hartx_, hnwx_, hupx_, hnbx_; ring 2:
  hotx_, hspx_, hgdx_, htpx_, hhlx_, hwlx_, from rows 272-281) give the places (their point lights and name signs
  carry real locations); the district centre and then block centres are fallbacks so a district with no hangout build
  yet still gets its plaza lit. Everything is checked with city_clear.Clearance before it is placed, skipped and
  logged when blocked, and every piece stays inside its district (on a block or its sidewalk, never in a traffic
  lane).

Photoreal pass (pass_night_ring2, job 449, Dec 13): same anchors, same places, same prefix and folder, same
clearance rules. Bugs fixed: `taken` now records every piece (a lantern could land inside a festoon post before);
a festoon's whole span is claimed, not just its two posts; one sag is shared by the span check and the build (they
could disagree); a pool-edge strip is clamped to the water edge and only sits on coping above the water surface
(a 180 cm strip overhung a short pool, and could sit on the water itself); the lantern head now sits 0.5 cm into its
post collar instead of on a coplanar face. Look: every fixture body is a real generated mesh in
/Game/City/Night/Ring2 (chamfered boxes, lathed metal and glass, round tubes), and only the cable between posts is
still a plain round cylinder (a cable is a tube): a tapered post on a bolted base plate with a steel collar and an
acorn cap (the glowing sphere on the festoon posts was plainly wrong and is gone), a caged lantern with warm panes,
an inner candle, a hipped roof with a closed underside and a steel finial, a pear-glass festoon bulb in a dark
socket, a recessed in-ground uplight (steel rim, black can, domed lens), and a recessed LED channel on pool copings
instead of a floating bar. Bulbs are 4.2 cm at 65 cm spacing (they were 7.5 cm at 2.2 m: sparse and chunky). All
glow is emissive except the budgeted shadowless lights.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with nl337x_, and nothing else. It hides
  nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales or re-materials another job's
  actor. It never loads, opens or saves the level.
- A small kit of real meshes is generated once in /Game/City/Night/Ring2 (the night job family's recipe, as
  night_downtown.py) and placed by instancing: one InstancedStaticMeshComponent actor per part across the whole job,
  plus the light actors. Materials are existing assets, loaded before anything is destroyed, so a missing one stops
  the run with the old build intact. No people, no real brands, no browns.
- Every real light casts no shadows; at most LIGHT_BUDGET (140, under the brief's 150) are placed. Bulbs, lantern
  glass, lenses and strips are emissive materials, not lights.

Run in the live editor (PC session only):
    py "Scripts/night_ring2.py"
Log: night_ring2.txt next to this script. Safe to re-run: destroys only its own nl337x_* actors first.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "nl337x_"
FOLDER = "City/Night/Ring2"
ASSETS = "/Game/City/Night/Ring2"
MAX_PLACES = 6           # lit places per district
MAX_ANCHORS = 10         # anchors tried per district
LIGHT_BUDGET = 140       # real light actors for the whole job (the brief caps it at 150)
DIST_LIGHT_CAP = 14      # real light actors per district
ATTACH = 414.0           # festoon cable height on a post (its finial tip)
LANTERN_Z = 251.5        # lantern head base above the ground (0.5 cm into its post collar, no coplanar faces)

# district_plan key, the hangout layer's label prefix (SWARM rows 272-281), outskirts_plan district key
DISTRICTS = [
    ("arts", "hartx_", "west"),
    ("northwest", "hnwx_", "northwest"),
    ("uptown", "hupx_", "north"),
    ("neighborhoods", "hnbx_", "southwest"),
    ("oldtown", "hotx_", "oldtown"),
    ("sports", "hspx_", "sports"),
    ("gardens", "hgdx_", "gardens"),
    ("techpark", "htpx_", "techpark"),
    ("hillside", "hhlx_", "hillside"),
    ("wellness", "hwlx_", "wellness"),
]

# Existing materials only. Every path was checked against unreal/Content on this branch; a missing one stops the
# run before anything is destroyed (RULES checklist item 8).
MATS = {
    "dark": ["/Game/City/StreetLife/M_Lifex_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "lens": ["/Game/City/StreetLife/M_Lifex_UplightLens"],
    "glow": ["/Game/City/Plazas/M_PLZ_Glow"],
    "strip": ["/Game/City/Storefronts/MI/MI_SF_WarmStrip", "/Game/City/Plazas/M_PLZ_Glow"],
}

SHAPES = {
    "cyl": "/Engine/BasicShapes/Cylinder",     # the only primitive kept: a cable is a round tube
}

LOG = []
COUNT = {}
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        for path in paths:
            mat = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
            if mat is not None:
                M[key] = mat
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ real fixture meshes
# The night kit's raw-triangle builder, as night_downtown.py / hang_rooftops.py: each part becomes a
# real StaticMesh (chamfered boxes, lathed metal and glass, round tubes) in ASSETS, once, reused on a
# re-run. One material per part, set on the ISM component.
FLIP = True      # triangle winding of the generated meshes (night_downtown.py's convention)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class MD:
    """Raw mesh data with a facing rule per triangle (night_downtown.py's MD): the final pass turns
    every triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def tri(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (0.5, 1.0)))]
        self.t.append((i[0], i[1], i[2], face))

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip, corner has its own vertices)."""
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
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * B, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n),
                                     cy + r * math.sin(2 * math.pi * j / n), z),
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
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n),
                           cy + r * math.sin(2 * math.pi * j / n), z)) for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (an uplight rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)],
                      ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)],
                      ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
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


MESH = {}     # part key -> generated StaticMesh
PARTS = {}    # part key -> (mesh key in MESH or engine shape key, material key)


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (night_downtown.py's mesh_asset)."""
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
    return sm


# ---- fixture meshes (local frame: base at z 0, centred x/y; bulb origin at its socket top)
def m_festoon_post():
    """A 4.14 m tapered post: bolted base plate, flared foot, slim shaft and an acorn cap with a finial tip."""
    m = MD()
    m.lathe(0.0, 0.0, [(0.0, 16.0), (1.5, 16.0), (3.0, 13.5), (5.0, 11.0), (6.0, 10.0)], 20, top=True)
    for bx in (-9.0, 9.0):
        for by in (-9.0, 9.0):
            m.lathe(bx, by, [(6.0, 1.1), (6.6, 1.1), (7.2, 0.7)], 8, top=True)     # anchor bolts
    m.lathe(0.0, 0.0, [(4.0, 5.8), (140.0, 5.2), (280.0, 4.6), (380.0, 4.0), (400.0, 3.6)], 14, top=False)
    m.lathe(0.0, 0.0, [(400.0, 3.6), (402.0, 4.8), (406.0, 4.4), (409.0, 2.6), (412.0, 1.2), (414.0, 0.2)],
            14, top=True)
    return [("festoon_post", m, "dark")]


def m_post_collar():
    """The brushed-steel band round the post under the cap."""
    m = MD()
    m.lathe(0.0, 0.0, [(386.0, 3.9), (388.0, 5.2), (398.0, 5.2), (400.0, 3.8)], 14, top=False)
    return [("post_collar", m, "steel")]


def m_lantern_post():
    """The 2.52 m post under a lantern head."""
    m = MD()
    m.lathe(0.0, 0.0, [(0.0, 15.0), (1.5, 15.0), (3.0, 12.5), (5.0, 10.2), (6.0, 9.4)], 20, top=True)
    for bx in (-8.5, 8.5):
        for by in (-8.5, 8.5):
            m.lathe(bx, by, [(6.0, 1.0), (6.55, 1.0), (7.1, 0.65)], 8, top=True)   # anchor bolts
    m.lathe(0.0, 0.0, [(4.0, 5.4), (100.0, 4.8), (200.0, 4.2), (250.0, 3.8)], 14, top=False)
    m.lathe(0.0, 0.0, [(238.0, 4.0), (240.0, 5.6), (250.0, 5.6), (252.0, 4.0)], 14, top=False)
    return [("lantern_post", m, "dark")]


def m_lantern_frame():
    """The lantern's dark metal: bottom and top plates, four corner posts, a hipped roof, a door bar."""
    m = MD()
    m.box(-10.2, 10.2, -10.2, 10.2, 0.0, 1.8, 0.5)
    m.box(-10.8, 10.8, -10.8, 10.8, 25.4, 27.0, 0.5)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x0, x1 = sorted((sx * 8.8, sx * 10.0))
            y0, y1 = sorted((sy * 8.8, sy * 10.0))
            m.box(x0, x1, y0, y1, 1.6, 25.6, 0.3)        # 0.2 cm into both plates, no coplanar faces
    apex = (0.0, 0.0, 33.6)
    rim = [(-12.8, -12.8), (12.8, -12.8), (12.8, 12.8), (-12.8, 12.8)]
    for k in range(4):
        a, c = rim[k], rim[(k + 1) % 4]
        m.tri([(a[0], a[1], 27.0), (c[0], c[1], 27.0), apex], ("away", (0.0, 0.0, 27.0)))
    m.box(-12.8, 12.8, -12.8, 12.8, 26.4, 26.8, 0.4)        # the overhang's underside, seen from below
    m.box(-0.4, 0.4, -10.4, -9.9, 3.0, 24.5, 0.15)          # door upright
    m.box(-3.2, 3.2, -10.4, -10.0, 13.4, 14.0, 0.15)        # latch bar
    return [("lantern_frame", m, "dark")]


def m_lantern_glass():
    """Four warm glass panes inside the frame."""
    m = MD()
    for sy in (-1.0, 1.0):
        m.box(-8.4, 8.4, sy * 8.7 - 0.25, sy * 8.7 + 0.25, 2.2, 25.0, 0.12)
    for sx in (-1.0, 1.0):
        m.box(sx * 8.7 - 0.25, sx * 8.7 + 0.25, -8.4, 8.4, 2.2, 25.0, 0.12)
    return [("lantern_glass", m, "lantern")]


def m_lantern_glow():
    """The candle inside the glass."""
    m = MD()
    m.lathe(0.0, 0.0, [(3.0, 0.8), (5.0, 2.2), (10.0, 2.6), (20.0, 2.4), (24.0, 1.0)], 12, top=True)
    return [("lantern_glow", m, "glow")]


def m_lantern_finial():
    """The steel finial above the roof."""
    m = MD()
    m.lathe(0.0, 0.0, [(33.2, 0.8), (34.2, 1.8), (35.4, 1.3), (36.4, 0.2)], 10, top=True)
    return [("lantern_finial", m, "steel")]


def m_bulb():
    """A pear glass festoon bulb with a dark socket: 4.2 cm across, 7 cm of glass (an S14)."""
    glass = MD()
    glass.lathe(0.0, 0.0, [(-7.0, 0.3), (-6.6, 0.8), (-5.8, 1.4), (-4.7, 1.9), (-3.4, 2.1), (-2.5, 1.8),
                           (-2.0, 1.3)], 10, top=True, bottom=True)
    sock = MD()
    sock.lathe(0.0, 0.0, [(-2.2, 1.3), (-1.9, 1.8), (0.0, 1.8), (0.45, 1.4)], 10, top=True)
    return [("bulb", glass, "bulb"), ("bulb_socket", sock, "dark")]


def m_uplight():
    """An in-ground uplight: steel rim, black can below grade, domed lens."""
    rim = MD()
    rim.tube(0.0, 0.0, -1.6, 0.0, 9.2, 7.4, 20)
    can = MD()
    can.lathe(0.0, 0.0, [(-9.0, 7.25), (0.0, 7.25)], 16, top=False, bottom=False)
    lens = MD()
    lens.lathe(0.0, 0.0, [(-0.3, 7.2), (0.5, 6.3), (1.2, 4.6), (1.8, 2.4), (2.0, 0.2)], 16, top=True)
    return [("uplight_can", can, "dark"), ("uplight_rim", rim, "steel"), ("uplight_lens", lens, "lens")]


def m_pool_strip():
    """A recessed LED channel: dark rail half sunk in the coping, warm strip proud of it."""
    rail = MD()
    rail.box(-50.0, 50.0, -3.2, 3.2, -2.4, 0.2, 0.5)
    glow = MD()
    glow.box(-48.0, 48.0, -1.8, 1.8, -0.8, 0.8, 0.3)
    return [("pool_rail", rail, "dark"), ("pool_glow", glow, "strip")]


def fixture_specs():
    """Every fixture part as (key, mesh data, material key), one material per part."""
    return (m_festoon_post() + m_post_collar() + m_lantern_post() + m_lantern_frame() + m_lantern_glass()
            + m_lantern_glow() + m_lantern_finial() + m_bulb() + m_uplight() + m_pool_strip())


def build_meshes():
    """Generate the fixture meshes once in ASSETS (reused on a re-run). Runs after the own-prefix cleanup,
    so a re-run never rebuilds a mesh its own old actors are still using."""
    if not unreal.EditorAssetLibrary.does_directory_exist(ASSETS):
        unreal.EditorAssetLibrary.make_directory(ASSETS)
    tris = 0
    for key, md, mk in fixture_specs():
        name = "SM_Nl337x_" + "".join(w.capitalize() for w in key.split("_"))
        MESH[key] = mesh_asset(name, md)
        PARTS[key] = (key, mk)
        tris += len(md.t)
    PARTS["wire"] = ("cyl", "wire")
    log(f"meshes: {len(MESH)} real fixture pieces, {tris} triangles, in {ASSETS} (reused on a re-run)")


# ------------------------------------------------------------------ instancing
_SDS = [None]
_FLAGGED = set()
_SHAPE_MESH = {}


def shape_mesh(path):
    if path not in _SHAPE_MESH:
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"engine shape missing: {path}")
        _SHAPE_MESH[path] = sm
    return _SHAPE_MESH[path]


def part_mesh(key):
    name = PARTS[key][0]
    return MESH[name] if name in MESH else shape_mesh(SHAPES[name])


def _flag_ism(mat):
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is None or base.get_path_name() in _FLAGGED:
        return
    _FLAGGED.add(base.get_path_name())
    try:
        unreal.MaterialEditingLibrary.set_base_material_usage(
            base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _SDS[0] is None:
        _SDS[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _SDS[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                           new_class=unreal.InstancedStaticMeshComponent,
                                                           blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    _flag_ism(mat)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "lantern_glass", "lantern_glow", "uplight_lens", "pool_glow", "wire")


def spawn_light(kind, label, x, y, z, cd, radius, rgb, yaw=0.0, cone=0.0, pitch=76.0):
    """A shadowless light actor. kind 'point' (spill / window glow) or 'spot' (uplight, aimed up a trunk)."""
    if kind == "spot":
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.5)
    else:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


# ------------------------------------------------------------------ transforms
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Batch:
    """Queues instances of the parts (key -> transforms) and the light actors; flush() makes one ISM actor per
    part across the whole job and spawns the lights."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in PARTS:
            raise KeyError(f"part {key!r} is not in PARTS")
        self.q.setdefault(key, []).append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def seg(self, p0, p1, r):
        """A thin cylinder stretched between two world points (the festoon cable)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r <= 0.0:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.mesh("wire", (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                  yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0)

    def light(self, kind, label, x, y, z, cd, radius, rgb, yaw=0.0, cone=0.0, pitch=76.0):
        self.lights.append((kind, label, x, y, z, cd, radius, rgb, yaw, cone, pitch))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights += other.lights

    def flush(self):
        n = 0
        for key in sorted(self.q):
            _name, mk = PARTS[key]
            ts = self.q[key]
            ism_actor(key, part_mesh(key), M[mk], ts, key not in NO_SHADOW)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} ISM actors")
        for light in self.lights:
            spawn_light(*light)
        log(f"spawned {len(self.lights)} light actors")
        self.q, self.lights = {}, []


class Budget:
    """Real light actors: the job's cap and a per-district cap."""

    def __init__(self):
        self.used = 0
        self.dist = 0

    def new_district(self):
        self.dist = 0

    def take(self):
        if self.used >= LIGHT_BUDGET or self.dist >= DIST_LIGHT_CAP:
            return False
        self.used += 1
        self.dist += 1
        return True


# ------------------------------------------------------------------ areas and anchors
BLOCKS = []      # the current district's block rects, set in run()


def inside(rect, x, y, m=0.0):
    return rect[0] + m <= x <= rect[1] - m and rect[2] + m <= y <= rect[3] - m


def near_block(x, y, keep=500.0):
    """True on a block or its sidewalk (5 m), False in the street's carriageway or a junction: a post never
    stands in a traffic lane (roads are surfaces, so Clearance alone would not stop it)."""
    return any(b[0] - keep <= x <= b[1] + keep and b[2] - keep <= y <= b[3] + keep for b in BLOCKS)


OP_KEY = {"arts": "west", "northwest": "northwest", "uptown": "north", "neighborhoods": "southwest",
          "oldtown": "oldtown", "sports": "sports", "gardens": "gardens", "techpark": "techpark",
          "hillside": "hillside", "wellness": "wellness"}


def district_rect(opkey):
    blocks = [OP.block(bl) for bl in OP.district_blocks(opkey)]
    return (min(b[0] for b in blocks), max(b[1] for b in blocks),
            min(b[2] for b in blocks), max(b[3] for b in blocks))


def cluster(pts, radius):
    """Greedy clusters of 2D points; returns their centres, sorted for a deterministic run."""
    out = []
    for x, y in sorted(pts):
        for c in out:
            if math.hypot(x - c[0], y - c[1]) < radius:
                c[2] += 1
                c[0] += (x - c[0]) / c[2]
                c[1] += (y - c[1]) / c[2]
                break
        else:
            out.append([x, y, 1])
    out.sort(key=lambda c: (round(c[1]), round(c[0])))
    return [(c[0], c[1]) for c in out]


def hang_points():
    """Where the hangout layer's actors really stand, per prefix: point lights and name signs carry real
    locations; ISM holders sit at the origin (their instances hold the pieces) and are ignored."""
    out = {}
    prefixes = {prefix for _k, prefix, _o in DISTRICTS}
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        pre = next((p for p in prefixes if lab.startswith(p)), None)
        if pre is None:
            continue
        loc = a.get_actor_location()
        if abs(loc.x) < 200.0 and abs(loc.y) < 200.0 and abs(loc.z) < 200.0:
            continue
        out.setdefault(pre, []).append((loc.x, loc.y))
    return out


def anchors_for(key, prefix, hang):
    """Hangout places first, then the district centre; block centres only when a district has no hangout build
    yet, so a lit post never lands in a random empty lot."""
    centre = DP.DISTRICTS[key]["centre"]
    out = cluster(hang.get(prefix, []), 2500.0)
    has_hang = bool(out)
    if all(math.hypot(x - centre[0], y - centre[1]) > 3000.0 for x, y in out):
        out.append(centre)
    if has_hang:
        return out[:MAX_ANCHORS]
    for bl in sorted(OP.district_blocks(OP_KEY[key]), key=OP.seed):
        if len(out) >= MAX_ANCHORS:
            break
        x0, x1, y0, y1 = OP.block(bl)
        bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if all(math.hypot(bx - x, by - y) > 4500.0 for x, y in out):
            out.append((bx, by))
    return out[:MAX_ANCHORS]


# ------------------------------------------------------------------ what is already there (read only)
def vegetation(clear):
    """Every vegetation instance box the clearance scan collected, as (cx, cy, bottom z), clustered ~2 m so one
    plant is one point. Read only: nothing is touched."""
    pts = []
    for i, ref in enumerate(clear.refs):
        if ref is None or len(ref) < 4 or not ref[3]:
            continue
        box = clear.boxes[i][0]
        if box is None:
            continue
        pts.append(((box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0, box[4]))
    out = []
    for x, y, z in sorted(pts):
        for c in out:
            if math.hypot(x - c[0], y - c[1]) < 220.0:
                c[2] = min(c[2], z)
                break
        else:
            out.append([x, y, z])
    return out


WATER_WORDS = ("water", "pool", "lagoon", "pond", "fountain", "river", "lake", "bath", "canal")


def water_boxes():
    """Thin boxes of water-material meshes across the level (pools, ponds, lagoons, fountains). Read only."""
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label().lower()
        if not any(w in lab for w in WATER_WORDS):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            if not _is_water(lab, c):
                continue
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                           max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                    if box[5] - box[4] <= 150.0:
                        out.append(box)
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                if box[5] - box[4] <= 150.0:
                    out.append(box)
    return out


def _is_water(lab, comp):
    if "water" in lab:
        return True
    try:
        m = comp.get_material(0)
    except Exception:  # noqa: BLE001
        return False
    return m is not None and "water" in m.get_name().lower()


# ------------------------------------------------------------------ the light pieces
def add_post(b, x, y, z):
    """A slim tapered festoon post on a bolted plate, with a steel collar and an acorn cap."""
    b.mesh("festoon_post", x, y, z)
    b.mesh("post_collar", x, y, z)
    bump("festoon posts")


def add_lantern(b, x, y, z):
    """A slim dark post with a caged warm-glass lantern, hipped roof and steel finial."""
    b.mesh("lantern_post", x, y, z)
    for key in ("lantern_frame", "lantern_glass", "lantern_glow", "lantern_finial"):
        b.mesh(key, x, y, z + LANTERN_Z)
    bump("lanterns")


def add_uplight(b, x, y, z):
    """A recessed in-ground can: steel rim, black body, domed lit lens."""
    for key in ("uplight_can", "uplight_rim", "uplight_lens"):
        b.mesh(key, x, y, z)
    bump("uplights")


def add_strip(b, x, y, z, yaw, length=180.0):
    """A recessed LED channel on a coping: dark rail half sunk, warm strip proud of it."""
    ln = max(40.0, min(length, 180.0))
    b.mesh("pool_rail", x, y, z, yaw=yaw, sx=ln / 100.0)
    b.mesh("pool_glow", x, y, z, yaw=yaw, sx=ln / 100.0)
    bump("glow strips")


def add_festoon(b, p0, p1, sag, step=65.0):
    """A sagging cable between two attach points with warm glass bulbs every ~65 cm."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t,
                    p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.seg(a, c, 0.35)
    for p in pts[1:-1]:
        b.mesh("bulb", p[0], p[1], p[2])
        b.mesh("bulb_socket", p[0], p[1], p[2])
    bump("festoon bulbs", max(0, len(pts) - 2))
    bump("festoon spans")


# ------------------------------------------------------------------ placement checks
def post_spot(clear, x, y, what):
    if not near_block(x, y):
        return None
    z = clear.ground(x, y)
    if z is None:
        return None
    if not clear.is_clear(x - 18.0, x + 18.0, y - 18.0, y + 18.0, z + 2.0, z + 420.0, what=what):
        return None
    return z


def span_ok(clear, p0, p1, sag):
    """The hanging cable's corridor (bulbs under it) is clear along the whole span."""
    n = 8
    for i in range(1, n):
        t = i / float(n)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)
        if not clear.is_clear(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z - 35.0, z + 12.0, margin=25.0):
            return False
    return True


# ------------------------------------------------------------------ sub-kits (each fills a local Batch or nothing)
def try_festoon(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    for radius in (650.0, 850.0):
        for k in range(8):
            ang = k * 45.0
            x1, y1 = rel(ax, ay, ang, radius, 0.0)
            x2, y2 = rel(ax, ay, ang + 90.0, radius, 0.0)
            if not (inside(rect, x1, y1, 100.0) and inside(rect, x2, y2, 100.0)):
                continue
            if any(math.hypot(x1 - tx, y1 - ty) < 150.0 or math.hypot(x2 - tx, y2 - ty) < 150.0
                   for tx, ty in taken):
                continue
            z1 = post_spot(clear, x1, y1, f"festoon post at {slug}")
            if z1 is None:
                continue
            z2 = post_spot(clear, x2, y2, f"festoon post at {slug}")
            if z2 is None or abs(z1 - z2) > 150.0:
                continue
            span = math.hypot(x2 - x1, y2 - y1)
            sag = min(70.0, span * 0.05)       # one sag for the check and the build
            p0, p1 = (x1, y1, z1 + ATTACH), (x2, y2, z2 + ATTACH)
            if not span_ok(clear, p0, p1, sag):
                continue
            add_post(b, x1, y1, z1)
            add_post(b, x2, y2, z2)
            add_festoon(b, p0, p1, sag)
            clear.claim(x1 - 20.0, x1 + 20.0, y1 - 20.0, y1 + 20.0, z1, z1 + 420.0)
            clear.claim(x2 - 20.0, x2 + 20.0, y2 - 20.0, y2 + 20.0, z2, z2 + 420.0)
            clear.claim(min(x1, x2) - 25.0, max(x1, x2) + 25.0, min(y1, y2) - 25.0, max(y1, y2) + 25.0,
                        min(z1, z2) + ATTACH - sag - 40.0, max(z1, z2) + ATTACH + 15.0)
            taken.extend([(x1, y1), (x2, y2)])
            log(f"  festoon string at {slug}: 2 posts, span {span:.0f} cm, sag {sag:.0f} cm")
            return 1
    return 0


def try_lanterns(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    placed = 0
    for k in range(8):
        if placed >= 2:
            break
        ang = k * 45.0
        for radius in (350.0, 550.0, 800.0):
            x, y = rel(ax, ay, ang, radius, 0.0)
            if not inside(rect, x, y, 100.0) or not near_block(x, y):
                continue
            if any(math.hypot(x - tx, y - ty) < 150.0 for tx, ty in taken):
                continue
            z = clear.ground(x, y)
            if z is None:
                continue
            if not clear.is_clear(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z + 2.0, z + 300.0,
                                 margin=30.0, what=f"lantern at {slug}"):
                continue
            add_lantern(b, x, y, z)
            clear.claim(x - 20.0, x + 20.0, y - 20.0, y + 20.0, z, z + 300.0)
            taken.append((x, y))
            placed += 1
            break
    return placed


def try_spill(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """The warm window-glow over the place: one shadowless point light at 3.3 m."""
    spots = [(ax, ay)]
    for radius in (350.0, 650.0):
        for k in range(8):
            spots.append(rel(ax, ay, k * 45.0, radius, 0.0))
    for x, y in spots:
        if not inside(rect, x, y, 100.0) or not near_block(x, y):
            continue
        z = clear.ground(x, y)
        if z is None:
            continue
        if not clear.is_clear(x - 25.0, x + 25.0, y - 25.0, y + 25.0, z + 280.0, z + 380.0,
                             margin=30.0, what=f"spill light at {slug}"):
            continue
        if not budget.take():
            return 0
        b.light("point", f"spill_{slug}_{budget.used}", x, y, z + 330.0, 90.0, 1000.0, (255, 205, 152))
        return 1
    return 0


def try_uplight(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    near = sorted((math.hypot(vx - ax, vy - ay), vx, vy) for vx, vy, _vz in veg if inside(rect, vx, vy))
    for dist, tx, ty in near[:3]:
        if dist > 1600.0:
            break
        for k in range(8):
            ang = k * 45.0
            for radius in (70.0, 110.0, 170.0, 260.0):
                x, y = rel(tx, ty, ang, radius, 0.0)
                if not inside(rect, x, y, 100.0) or not near_block(x, y):
                    continue
                if any(math.hypot(x - dx, y - dy) < 140.0 for dx, dy in taken):
                    continue
                z = clear.ground(x, y)
                if z is None:
                    continue
                if not clear.is_clear(x - 10.0, x + 10.0, y - 10.0, y + 10.0, z + 2.0, z + 35.0,
                                     margin=25.0, what=f"uplight at {slug}"):
                    continue
                add_uplight(b, x, y, z)
                if budget.take():
                    d = math.hypot(tx - x, ty - y)
                    b.light("spot", f"up_{slug}_{budget.used}", x, y, z + 18.0, 110.0, 700.0,
                            (255, 196, 130), yaw=math.degrees(math.atan2(ty - y, tx - x)), cone=24.0,
                            pitch=math.degrees(math.atan2(350.0, max(d, 1.0))))
                clear.claim(x - 10.0, x + 10.0, y - 10.0, y + 10.0, z, z + 4.0)
                taken.append((x, y))
                return 1
    return 0


def try_pool_edges(b, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """Short recessed LED strips on the coping beside a pool / water feature near the place."""
    placed = 0
    for w in waters:
        if placed >= 4:
            break
        cx, cy = (w[0] + w[1]) / 2.0, (w[2] + w[3]) / 2.0
        if not inside(rect, cx, cy) or math.hypot(cx - ax, cy - ay) > 4000.0:
            continue
        top = w[5]
        along_x = (w[1] - w[0]) >= (w[3] - w[2])
        edge = (w[1] - w[0]) if along_x else (w[3] - w[2])
        if edge < 300.0:
            continue
        seg = min(180.0, edge * 0.22)
        for side in (-1.0, 1.0):
            for f in (0.25, 0.5, 0.75):
                if placed >= 4:
                    break
                if along_x:
                    x, y = w[0] + (w[1] - w[0]) * f, (w[3] + 45.0) if side > 0 else (w[2] - 45.0)
                else:
                    x, y = (w[1] + 45.0) if side > 0 else (w[0] - 45.0), w[2] + (w[3] - w[2]) * f
                if not inside(rect, x, y, 100.0) or not near_block(x, y, 800.0):
                    continue
                if any(math.hypot(x - dx, y - dy) < 120.0 for dx, dy in taken):
                    continue
                z = clear.ground(x, y)
                if z is None or z <= top + 0.5 or z > top + 120.0:
                    continue          # the coping, never the water surface or below it
                if along_x:
                    ok = clear.is_clear(x - seg / 2.0, x + seg / 2.0, y - 4.0, y + 4.0, z + 0.2, z + 2.0,
                                        margin=10.0, what=f"pool edge at {slug}")
                else:
                    ok = clear.is_clear(x - 4.0, x + 4.0, y - seg / 2.0, y + seg / 2.0, z + 0.2, z + 2.0,
                                        margin=10.0, what=f"pool edge at {slug}")
                if not ok:
                    continue
                add_strip(b, x, y, z, 0.0 if along_x else 90.0, seg)
                if along_x:
                    clear.claim(x - seg / 2.0, x + seg / 2.0, y - 4.0, y + 4.0, z, z + 2.0)
                else:
                    clear.claim(x - 4.0, x + 4.0, y - seg / 2.0, y + seg / 2.0, z, z + 2.0)
                taken.append((x, y))
                placed += 1
    return placed


# ------------------------------------------------------------------ one place
def kit_at(main, clear, rect, ax, ay, slug, veg, waters, budget, taken):
    """Every kind of night light at one place; each sub-kit is atomic (merged only when it placed something)."""
    if clear.ground(ax, ay) is None:
        log(f"  skip {slug}: no ground at the anchor")
        return False
    n = 0
    subs = (("festoon", try_festoon), ("lanterns", try_lanterns), ("spill", try_spill),
            ("uplight", try_uplight), ("pool edge", try_pool_edges))
    for name, fn in subs:
        lb = Batch()
        try:
            got = fn(lb, clear, rect, ax, ay, slug, veg, waters, budget, taken)
        except Exception as e:  # noqa: BLE001
            log(f"  FAILED {name} at {slug}: {e}\n{traceback.format_exc()[-600:]}")
            got = 0
        if got:
            main.merge(lb)
            n += got
    if n:
        PLACES.append(f"{slug} at ({ax:.0f}, {ay:.0f}): {n} pieces")
    else:
        log(f"  nothing clear at {slug}")
    return n > 0


# ------------------------------------------------------------------ run
def run():
    load_materials()          # a missing existing material stops the run before anything is destroyed
    log(f"prefix {P}, folder {FOLDER}; districts: {', '.join(d[0] for d in DISTRICTS)}")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    build_meshes()            # after the cleanup: never rebuild a mesh the old actors still use

    clear = CC.Clearance(own_prefix=P, log=log)
    hang = hang_points()
    waters = sorted(water_boxes())
    veg_all = vegetation(clear)
    log("hangout anchors found: " + (", ".join(f"{k} {len(v)}" for k, v in sorted(hang.items())) or "none"))
    log(f"water boxes: {len(waters)}; plant clusters: {len(veg_all)}")

    b = Batch()
    budget = Budget()
    for key, prefix, opkey in DISTRICTS:
        rect = district_rect(opkey)
        BLOCKS[:] = [OP.block(bl) for bl in OP.district_blocks(opkey)]
        budget.new_district()
        anchors = anchors_for(key, prefix, hang)
        veg = [v for v in veg_all if inside(rect, v[0], v[1])]
        taken = []
        placed = 0
        for i, (ax, ay) in enumerate(anchors):
            if placed >= MAX_PLACES:
                break
            if kit_at(b, clear, rect, ax, ay, f"{key}_{i}", veg, waters, budget, taken):
                placed += 1
        log(f"{key}: {placed} lit places of {len(anchors)} anchors tried; lights so far {budget.used}")
    b.flush()
    log("places: " + ("; ".join(PLACES) or "none"))
    log("pieces: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"real light actors: {budget.used} (cap {LIGHT_BUDGET}); clearance skips: {clear.skipped}")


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
