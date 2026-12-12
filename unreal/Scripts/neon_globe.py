"""neon_globe: job 69 of the office swarm. The Neon District's glass club globe in its round palm plaza, on the east pad.

SWARM.md job 69, word for word:
    "**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in
    sent back.
    On the pad block nearest `district_plan.DISTRICTS["neon"]["centre"]` (log which): a glass globe about
    `NEON_GLOBE_D` (50 m) across, on a lit plinth in a round palm plaza beside the canal. A fine grid of glowing teal
    ribs over clear glass, and `NEON_GLOBE_FLOORS` club floors stacked inside, each with its own look (colour, bar,
    booths, a DJ riser, light rig) so you can see them from outside, and a label per floor naming its music (invented
    club names). A grand entrance at plaza level, lifts and a stair in the core. The plaza: palms in lit planters,
    benches, light in the paving."
Ryan on the district (SWARM.md theme): "a little bit sci-fi, but also still realistic ... globe in the middle with
multiple layers of like clubs".

Needs job 42 (bayx_east_blocks.json: the blocks, the levels and the canal corridor) and job 71 (the canal). The block
is chosen here from that file, nearest the district centre, and logged (a NOTE if the file's globe_block differs).

What it builds (label prefix nglx_, folder Bay/East/Globe, assets only under /Game/Bay/East/Globe):
- The venue, "THE ORRERY" (an invented name), a 50 m glass sphere whose centre stands 17 m over its plinth, so the
  sphere meets the plinth in a circle 36.7 m across and rises 42 m. The skin is a generated mesh of flat glass panels that
  meet exactly on a grid of 48 meridians and latitude rings every 7.5 degrees (every 3.75 degrees above 45, where the
  cells narrow), closed by a flat glass oculus at 78.75 degrees. A white steel rib runs on every grid line with a
  glowing teal LED strip on its outer face, centred on the panels' shared edge so the glass edges sit inside it (the
  latitude ribs 0.5 cm proud of the meridians at the nodes); a white ring beam stands where the sphere meets the
  plinth. The teal is job 43's neon hue; the rib and oculus strips glow at `RIB_GLOW` (20), a touch under the
  towers' neon edges (26), so the globe reads as part of the district without out-glowing it. The other teal lines
  stay softer (9 and 3).
- A round lit plinth: three 15 cm granite steps, each with a teal LED line under its nosing, and teal uplights on
  the top step washing the glass.
- The grand entrance at plaza level, on the side facing the canal: an opening four grid cells wide cut in the
  glass, a glass vestibule pushed out through it (the cut cells keep their glass outside the vestibule's side walls,
  so the skin closes on the vestibule, with a white jamb where they meet and the ring and base ring carried on to
  it), four 3.8 m glass doors with brass pulls, steps down to the plaza,
  a white cantilever canopy with a teal edge line, downlights and the venue name. Inside: the lobby on the plinth
  top, a host desk, rope stanchions, a lit directory of the five floors.
- The core: an open light well with a glass balustrade round each floor's opening, a helical stair of honed black
  stone treads round a white newel (36 treads a floor, a landing at every floor) and two glass lift shafts with lit
  cars.
- Five club floors at 6.5 m (NEON_GLOBE_FLOORS), each a generated ring slab inset from the glass with a glowing edge
  line in its own colour, and its own look, seen through the glass:
    1 PERIGEE, deep house: magenta. LED tile dance floor, laser fan.
    2 MIDNIGHT SATIN, nu-disco and funk: cobalt blue. LED tile dance floor, three mirror balls.
    3 AMBERFALL, afro and latin house: amber light, crimson velvet. A polished grey stone floor under a canopy of
      hanging warm bulbs.
    4 VERDANT STATIC, techno: green. A forest of vertical green LED tubes, laser fan.
    5 VIOLET ASCENT, trance and progressive: violet and white. A great halo of light hung under the dome.
  The names are invented and used nowhere else in the city (the venue's and job 43's included); no real names or
  brands. No browns anywhere (the city look): white steel, glass, greys, black, the club colours and brass-gold
  accents; no wood, no brown glass, no soil showing (the planters hold black gravel).
  Every floor also has a DJ riser (desk, decks, speaker stacks, LED wall), a curved bar with lit back bar, bottles
  and stools, four U-shaped booths with tables, a ring truss with moving-head lights (the halo on floor 5), downlights,
  coloured lights and two glowing labels (club name and music) facing the canal and Lumen Avenue.
- The plaza: the whole block in pavers, a round plaza of granite with charcoal bands and two teal rings and radial
  light lines set in the paving; twelve palms in square stone planters (a stone rim round black gravel) with a teal
  LED lip and a warm uplight each, eleven benches with white solid-surface slats, eleven slim lanterns at the plaza
  edge (the entrance axis kept clear), and a row of four palms and three benches on the forecourt by Harbour Light
  Drive.

Heights: off the block's lot top, measured by nine traces on the block (they must agree within 6 cm, and sit within
50 cm of bayx_east_blocks.json's lot top; a NOTE is logged past 3 cm). Block paving +1 cm over the lot (0.5 over the
sidewalk); plaza rings step up 0.5 cm each to +5; the plinth top is 45 cm over the plaza; pieces on the plaza stand on
the ring under them.

Clearance: one city_clear.Clearance(own_prefix="nglx_", allow_water=True: the whole east pad sits inside city_clear's
bay rectangle). The plaza circle must be clear or nothing is built; the block's paving goes down only if the whole
block is clear; the globe and its floors are built only when the globe's footprint is clear: the plinth's disc from
the lot up, the sphere's own disc in 3 m height bands out to its widest radius in each band plus the ribs (25.3 m at
the equator) and the entrance. Those are claimed before the plaza's palms, benches and lanterns, each checked before
it is placed: a palm's crown at the palm mesh's own radius, against everything but the globe's claim boxes (they cover
its disc a little over), and held off the ribs exactly instead. Nothing goes in the canal corridor.
Re-run: destroys only nglx_* actors, then rebuilds. No save step.

Run in the live editor (the PC session, after jobs 42 and 71):
    py "Scripts/neon_globe.py"
Log: neon_globe.txt next to this script.
"""
import json
import math
import os
import random
import sys
import traceback

try:
    import unreal
except ImportError:          # the offline layout check only
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import district_plan as DP  # noqa: E402

P = "nglx_"
FOLDER = "Bay/East/Globe"
ASSETS = "/Game/Bay/East/Globe"
MESHD = ASSETS + "/Meshes"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.environ.get("NGLX_BLOCKS") or os.path.join(HERE, "bayx_east_blocks.json")
CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"           # ~9.5 m palm, pivot at the base
POLE = "/Game/City/Traffic/SM_Traf_Pole"
FLIP = True                                          # triangle winding of generated meshes (city_grid.py's)

VENUE = "THE ORRERY"
R = DP.NEON_GLOBE_D / 2.0                            # 2500
ZC = 1700.0                                          # sphere centre over the plinth top
NFLOORS = DP.NEON_GLOBE_FLOORS                       # 5
FLOOR_H = 650.0
SLAB = 45.0
CORE_HOLE = 680.0                                    # floor slabs start here
LIFT_R, LIFT_AT = 115.0, 500.0                       # lift shafts: radius, distance from the axis (azimuths 0, 180)
NEWEL_R, TREAD_R0, TREAD_R1 = 45.0, 60.0, 330.0
TREADS_PER_FLOOR = 36
TREAD_DEG = 15.0
MER = 48                                             # meridians
E_CAP = 78.75
PLINTH = [(2150.0, 15.0), (2105.0, 30.0), (2060.0, 45.0)]   # step radius, top over the plaza
PLAZA_R = 3200.0
PLAZA_EDGE = 100.0                                   # plaza circle kept this far inside the block lines
RING_LEDS = (2800.0, 2400.0)                         # teal rings in the paving
TEAL = (0.0, 0.95, 0.85)                             # job 43's neon_teal hue, so the globe and the towers match
RIB_GLOW = 20.0                                      # rib strips: a touch under job 43's neon edges (26)
PALM_R, BENCH_R, LANTERN_R = 3000.0, 2600.0, 3080.0      # palms far enough out that their crowns clear the glass
PALM_CROWN, PALM_H = 475.0, 950.0                    # SM_ext_palm at scale 1 when its bounds can't be read
ENTRY_U0, ENTRY_U1 = 1500.0, 2460.0                  # the vestibule, out from the globe's axis
ENTRY_HW, ENTRY_CW = 420.0, 540.0                    # half widths: vestibule, canopy and steps
SIDE_AZ = {"S": -90.0, "N": 90.0, "E": 0.0, "W": 180.0}

# the five clubs, bottom to top: name, music, light colour, upholstery, dance floor, feature, bar top
CLUBS = [
    {"name": "PERIGEE", "music": "DEEP HOUSE", "rgb": (1.0, 0.08, 0.55), "velvet": (0.30, 0.03, 0.14),
     "floor": "dark", "feature": "tiles", "lasers": True, "bar_top": "black"},
    {"name": "MIDNIGHT SATIN", "music": "NU-DISCO & FUNK", "rgb": (0.10, 0.35, 1.0), "velvet": (0.03, 0.06, 0.24),
     "floor": "dark", "feature": "tiles", "mirror": True, "bar_top": "white"},
    {"name": "AMBERFALL", "music": "AFRO & LATIN HOUSE", "rgb": (1.0, 0.52, 0.10), "velvet": (0.42, 0.02, 0.03),
     "floor": "stone", "feature": "bulbs", "bar_top": "brass"},
    {"name": "VERDANT STATIC", "music": "TECHNO", "rgb": (0.15, 1.0, 0.35), "velvet": (0.06, 0.06, 0.065),
     "floor": "dark", "feature": "tubes", "lasers": True, "bar_top": "black"},
    {"name": "VIOLET ASCENT", "music": "TRANCE & PROGRESSIVE", "rgb": (0.62, 0.28, 1.0), "velvet": (0.80, 0.78, 0.74),
     "floor": "white", "feature": "halo", "bar_top": "white"},
]

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem) if unreal else None
L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print("NGLX", msg)


def count(k, n=1):
    COUNT[k] = COUNT.get(k, 0) + n


# ------------------------------------------------------------------ the plan (pure numbers)
def load_blocks():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_east_blocks.json is missing: job 42 (bayx_east_streets) must be merged and run first")
    with open(BLOCKS_JSON, encoding="utf-8") as f:
        return json.load(f)


def pick_block(data):
    cx, cy = DP.DISTRICTS["neon"]["centre"]
    best = min(data["blocks"], key=lambda b: math.hypot((b["x0"] + b["x1"]) / 2 - cx, (b["y0"] + b["y1"]) / 2 - cy))
    return best


def site(block, canal):
    """The globe's centre and the side it faces (the block side on the canal promenade, else the side nearest the
    canal corridor). The plaza circle sits PLAZA_EDGE inside that block line and centred the other way."""
    faces = block.get("faces", {})
    side = next((s for s, v in faces.items() if v == "canal_promenade"), None)
    if side is None:
        cy = (canal[2] + canal[3]) / 2
        side = "S" if (block["y0"] + block["y1"]) / 2 > cy else "N"
    x0, x1, y0, y1 = block["x0"], block["x1"], block["y0"], block["y1"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d = PLAZA_R + PLAZA_EDGE
    if side == "S":
        cy = y0 + d
    elif side == "N":
        cy = y1 - d
    elif side == "W":
        cx = x0 + d
    else:
        cx = x1 - d
    return cx, cy, side


def elevations():
    """Latitude lines (degrees) from the plinth circle up to the oculus."""
    e0 = math.degrees(math.asin(-ZC / R))
    out = [e0]
    e = -37.5
    while e <= 45.0 + 1e-6:
        out.append(e)
        e += 7.5
    e = 48.75
    while e <= E_CAP + 1e-6:
        out.append(e)
        e += 3.75
    return out


def sph(e, a, r=R):
    """A point on the sphere, relative to its centre: elevation e, azimuth a (degrees)."""
    er, ar = math.radians(e), math.radians(a)
    return (r * math.cos(er) * math.cos(ar), r * math.cos(er) * math.sin(ar), r * math.sin(er))


def glass_r(h):
    """The sphere's horizontal radius at height h over the plinth top."""
    dz = h - ZC
    return math.sqrt(max(0.0, R * R - dz * dz))


def entrance_cells(face_az):
    """Grid cells (meridian index, band index) cut out for the entrance: two cells either side of the entrance axis
    (15 degrees each way), the two lowest bands (up to the -30 degree ring, 4.5 m over the plinth). Also the
    meridians whose ribs go in the doorway (the three inside it)."""
    i = int(round((face_az % 360.0) / (360.0 / MER)))
    cells = {((i + d) % MER, b) for d in (-2, -1, 0, 1) for b in (0, 1)}
    return cells, {(i + d) % MER for d in (-1, 0, 1)}


def _across(face_az, p):
    """How far a point (round the globe's centre) stands across the entrance axis (+ to the left going out)."""
    f = math.radians(face_az)
    return -math.sin(f) * p[0] + math.cos(f) * p[1]


def _lerp(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def clip_out(pts, face_az, s, closed=True):
    """The part of a convex polygon (or, not closed, a segment) at least ENTRY_HW across the entrance axis on side s,
    and the points where it was cut (on the vestibule's side plane)."""
    def d(p):
        return s * _across(face_az, p) - ENTRY_HW
    out, cut = [], []
    n = len(pts)
    for k in range(n if closed else n - 1):
        a, b = pts[k], pts[(k + 1) % n]
        if d(a) >= 0.0:
            out.append(a)
        if (d(a) >= 0.0) != (d(b) >= 0.0):
            q = _lerp(a, b, d(a) / (d(a) - d(b)))
            out.append(q)
            cut.append(q)
    if not closed and d(pts[-1]) >= 0.0:
        out.append(pts[-1])
    return out, cut


def entrance_infill(face_az):
    """The glass that closes the skin on the vestibule: each cut cell's part more than ENTRY_HW across the entrance
    axis (where the vestibule's side glass stands), as flat polygons round the globe's centre with the cell's centre
    point; the jambs, where the side planes cut those panels (one segment a band, end to end); and the cells' foot
    chords where they fall in the infill (band 0's on the plinth, band 1's on the -37.5 degree ring), as
    (band, cell index, start, end)."""
    skip, _ = entrance_cells(face_az)
    es = elevations()
    da = 360.0 / MER
    panels, jambs, feet = [], [], []
    for i, b in sorted(skip):
        a0, a1 = i * da, (i + 1) * da
        mid = sph((es[b] + es[b + 1]) / 2, (a0 + a1) / 2)
        s = 1.0 if _across(face_az, mid) > 0.0 else -1.0
        poly, cut = clip_out([sph(es[b], a0), sph(es[b], a1), sph(es[b + 1], a1), sph(es[b + 1], a0)], face_az, s)
        if len(poly) < 3:
            continue
        panels.append((poly, mid))
        if len(cut) == 2:
            jambs.append(tuple(sorted(cut, key=lambda p: p[2])))
        foot, _c = clip_out([sph(es[b], a0), sph(es[b], a1)], face_az, s, closed=False)
        if len(foot) == 2:
            feet.append((b, i, foot[0], foot[1]))
    return panels, jambs, feet


def floors():
    """(index, top over the plinth top, outer slab radius) of each club floor."""
    out = []
    for k in range(NFLOORS):
        h = FLOOR_H * (k + 1)
        rf = min(glass_r(h), glass_r(h - SLAB)) - 80.0
        out.append((k, h, rf))
    return out


def dance_ring(rf):
    return 900.0, rf - 680.0


# ------------------------------------------------------------------ generated meshes (city_grid.py's builder, copied)
def build_mesh(name, verts, uvs, groups):
    """A static mesh asset in MESHD. A triangle faces the way (b - a) x (c - a) points."""
    tools = unreal.AssetToolsHelpers.get_asset_tools()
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
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Geo:
    """Indexed triangles. tri() orders each triangle so that it faces `want`; slots keep their first-use order."""

    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def tri(self, i, j, k, want, slot="m"):
        n = _cross(_sub(self.v[j], self.v[i]), _sub(self.v[k], self.v[i]))
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-8:
            return
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            j, k = k, j
        self.g.setdefault(slot, []).append((i, j, k))

    def quad(self, i, j, k, l_, want, slot="m"):
        self.tri(i, j, k, want, slot)
        self.tri(i, k, l_, want, slot)

    def ring_wall(self, r, z0, z1, seg, outward, slot):
        """A vertical cylinder wall, hard-edged per segment, facing out (or in)."""
        for s in range(seg):
            a0, a1 = 2 * math.pi * s / seg, 2 * math.pi * (s + 1) / seg
            p = [(r * math.cos(a0), r * math.sin(a0)), (r * math.cos(a1), r * math.sin(a1))]
            ids = [self.vert((p[0][0], p[0][1], z0), (s / seg * 8, z0 / 100)),
                   self.vert((p[1][0], p[1][1], z0), ((s + 1) / seg * 8, z0 / 100)),
                   self.vert((p[1][0], p[1][1], z1), ((s + 1) / seg * 8, z1 / 100)),
                   self.vert((p[0][0], p[0][1], z1), (s / seg * 8, z1 / 100))]
            am = (a0 + a1) / 2
            w = (math.cos(am), math.sin(am), 0.0)
            self.quad(*ids, want=w if outward else (-w[0], -w[1], 0.0), slot=slot)

    def annulus(self, r0, r1, z, seg, up, slot):
        """A flat ring (r0 may be 0: a disc) at height z, facing up (or down). UVs in metres."""
        for s in range(seg):
            a0, a1 = 2 * math.pi * s / seg, 2 * math.pi * (s + 1) / seg
            pts = [(r0, a0), (r1, a0), (r1, a1), (r0, a1)]
            ids = [self.vert((r * math.cos(a), r * math.sin(a), z), (r * math.cos(a) / 100, r * math.sin(a) / 100))
                   for r, a in pts]
            w = (0.0, 0.0, 1.0 if up else -1.0)
            if r0 < 0.01:
                self.tri(ids[0], ids[1], ids[2], w, slot)
            else:
                self.quad(*ids, want=w, slot=slot)

    def build(self, name):
        return build_mesh(name, self.v, self.uv, list(self.g.items()))


def mesh_glass(skip, face_az):
    """The sphere's glass skin around its centre: flat panels on the rib grid (each an isosceles trapezoid, so flat),
    hard-edged, minus the entrance cells but for their parts outside the vestibule (entrance_infill); the oculus a flat
    polygon."""
    g = Geo()
    es = elevations()
    da = 360.0 / MER
    n = 0
    for b in range(len(es) - 1):
        for i in range(MER):
            if (i, b) in skip:
                continue
            a0, a1 = i * da, (i + 1) * da
            pts = [sph(es[b], a0), sph(es[b], a1), sph(es[b + 1], a1), sph(es[b + 1], a0)]
            ids = [g.vert(p, (p[0] / 100, p[2] / 100)) for p in pts]
            c = sph((es[b] + es[b + 1]) / 2, (a0 + a1) / 2)
            g.quad(*ids, want=c, slot="glass")
            n += 1
    nin = 0
    for poly, mid in entrance_infill(face_az)[0]:
        ids = [g.vert(p, (p[0] / 100, p[2] / 100)) for p in poly]
        for k in range(1, len(ids) - 1):
            g.tri(ids[0], ids[k], ids[k + 1], mid, "glass")
        nin += 1
    top = sph(E_CAP, 0.0)[2]
    hub = g.vert((0.0, 0.0, top))
    rim = [g.vert(sph(E_CAP, i * da)) for i in range(MER)]
    for i in range(MER):
        g.tri(hub, rim[i], rim[(i + 1) % MER], (0.0, 0.0, 1.0), "glass")
    log("glass skin: %d panels, %d round the vestibule, and the oculus" % (n, nin))
    return g.build("SM_Nglx_GlassSkin")


def mesh_disc(sides=128, name="SM_Nglx_Disc"):
    """A unit cylinder, r 100, z 0..100 (scaled for discs, steps and columns; the 16-sided one for small parts)."""
    g = Geo()
    g.annulus(0.0, 100.0, 100.0, sides, True, "m")
    g.annulus(0.0, 100.0, 0.0, sides, False, "m")
    g.ring_wall(100.0, 0.0, 100.0, sides, True, "m")
    return g.build(name)


def mesh_tube():
    """A unit open tube, r 100, z 0..100, 96 sides, faced both ways (the lift shafts, the oculus ring)."""
    g = Geo()
    g.ring_wall(100.0, 0.0, 100.0, 96, True, "m")
    g.ring_wall(100.0, 0.0, 100.0, 96, False, "m")
    return g.build("SM_Nglx_Tube")


def mesh_plate(k, rf):
    """A club floor slab, top at z 0, SLAB thick, from CORE_HOLE to rf, with a glowing line round its edge."""
    g = Geo()
    seg = 160
    g.annulus(CORE_HOLE, rf, 0.0, seg, True, "top")
    g.annulus(CORE_HOLE, rf, -SLAB, seg, False, "edge")
    g.ring_wall(rf, -SLAB, 0.0, seg, True, "edge")
    g.ring_wall(CORE_HOLE, -SLAB, 0.0, seg, False, "edge")
    g.ring_wall(rf + 1.5, -26.0, -19.0, seg, True, "led")
    g.annulus(rf - 1.0, rf + 1.5, -19.0, seg, True, "led")
    g.annulus(rf - 1.0, rf + 1.5, -26.0, seg, False, "led")
    return g.build("SM_Nglx_Floor%d" % (k + 1))


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def _nm(o):
    if isinstance(o, (list, tuple)):
        return tuple(_nm(m) for m in o)
    if o is None or isinstance(o, str):
        return o
    return o.get_name() if hasattr(o, "get_name") else str(o)


# translucent parts drawn in a fixed order, so the glass doesn't pop as the camera moves (each glass actor is sorted
# by its own bounds' centre, and the skin's centre is the globe's): the skin over everything inside it, the vestibule's
# glass (mostly outside the skin) over the skin; the rest stays at 0
SORT_PRIORITY = {"glass_skin": 1, "entry_glass": 2, "entry_door": 2}


class Batch:
    """Instances queued by part key and by mesh and material: each becomes one actor with one
    InstancedStaticMeshComponent, labelled nglx_<key>, or nglx_<key>_<n> where one key has several materials
    (a club's colour, say). mats: one material, a list (one per slot) or None (keep the mesh's own)."""

    def __init__(self):
        self.q = {}
        self.small = {}          # mesh -> a lower-poly stand-in for thin cylinders (r under 30 cm)

    def add(self, key, mesh, mats, t, shadow=True):
        v = self.q.setdefault(key, {})
        v.setdefault((_nm(mesh), _nm(mats), bool(shadow)), (mesh, mats, [], shadow))[2].append(t)

    def items(self):
        """(label, mesh, mats, transforms, shadow) per actor to make."""
        for key in sorted(self.q):
            vs = self.q[key]
            for i, vk in enumerate(sorted(vs, key=str)):
                mesh, mats, ts, shadow = vs[vk]
                yield (key if len(vs) == 1 else "%s_%d" % (key, i + 1)), mesh, mats, ts, shadow

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def obox(self, key, mat, x, y, z, yaw, lx, ly, lz, shadow=True, pitch=0.0):
        """A box centred at x, y, z: lx along its yaw direction, ly across it, lz up."""
        if lx < 0.05 or ly < 0.05 or lz < 0.05:
            return
        self.add(key, CUBE, mat, xform(x, y, z, yaw, lx / 100.0, ly / 100.0, lz / 100.0, pitch), shadow)

    def cyl(self, key, mesh, mat, x, y, z0, z1, r, shadow=True):
        """A vertical cylinder (the unit disc mesh) or open tube from z0 to z1."""
        if z1 - z0 < 0.05:
            return
        if r < 30.0:
            mesh = self.small.get(mesh, mesh)
        self.add(key, mesh, mat, xform(x, y, z0, 0.0, r / 100.0, r / 100.0, (z1 - z0) / 100.0), shadow)

    def ball(self, key, mat, x, y, z, r, shadow=True):
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0), shadow)

    def beam(self, key, mat, p0, p1, w, h, shadow=True):
        """A cube beam from p0 to p1, w wide and h tall."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d))
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100.0, w / 100.0, h / 100.0, pitch=pitch), shadow)

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = na = 0
        for label, mesh, mats, ts, shadow in self.items():
            a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER)
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                    new_class=unreal.InstancedStaticMeshComponent,
                                                                    blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(unreal.load_asset(mesh) if isinstance(mesh, str) else mesh)
            if mats is not None:
                for i, m in enumerate(mats if isinstance(mats, (list, tuple)) else [mats]):
                    comp.set_material(i, m)
            comp.set_editor_property("cast_shadow", bool(shadow))
            if label in SORT_PRIORITY:
                try:
                    comp.set_editor_property("translucency_sort_priority", SORT_PRIORITY[label])
                except Exception as e:  # noqa: BLE001
                    log("%s: translucency sort priority not set (%s)" % (label, e))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
            for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
                if _m is not None:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            n += len(ts)
            na += 1
        log("instanced %d pieces in %d actors" % (n, na))
        self.q = {}


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """street_traffic.py's recipe under this job's folder: constant base colour, roughness, metallic, emissive."""
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", unreal.MaterialProperty.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def glass_material():
    """Clear two-sided glass with a faint teal tint: nearly clear face-on (the floors read through it), more
    reflective at grazing angles (Fresnel), like city_enterable.py's lobby glass but much clearer."""
    mel = unreal.MaterialEditingLibrary
    MP = unreal.MaterialProperty
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    name = "M_Nglx_Glass"
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    m = m or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("glass property %s not set: %s" % (prop, e))
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.10, 0.16, 0.17, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 4.0)
    lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    lo.set_editor_property("r", 0.10)
    hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    hi.set_editor_property("r", 0.55)
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(lo, "", lerp, "A")
    mel.connect_material_expressions(hi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.03, MP.MP_ROUGHNESS, 200), (0.2, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def text_material():
    """The engine's default text material, duplicated once with an emissive term (vertex colour x 8): glowing labels
    in each club's colour (street_storefronts.py's recipe)."""
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    name = "M_Nglx_Text"
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    src = unreal.load_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
    m = tools.duplicate_asset(name, ASSETS, src)
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 600)
    k.set_editor_property("r", 8.0)
    mel.connect_material_expressions(vc, "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


EXISTING = {"granite": "/Game/City/Grid/MI_Grid_Granite", "pavers": "/Game/City/Grid/MI_Grid_Pavers",
            "border": "/Game/City/StreetLife/M_Lifex_PaverBorder",
            "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
            "concrete": "/Game/City/StreetLife/M_Lifex_PlanterConcrete",
            "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
            "black": "/Game/City/StreetLife/M_Lifex_Black", "pole": "/Game/City/Traffic/M_Traf_Pole",
            "lens": "/Game/City/Traffic/M_Traf_Lens"}

NEW = {  # key: (asset, base colour, roughness, metallic, emissive)
    "white": ("M_Nglx_WhiteSteel", (0.86, 0.87, 0.86), 0.32, 0.25, None),
    "teal": ("M_Nglx_LedTeal", TEAL, 0.4, 0.0, 9.0),
    "teal_soft": ("M_Nglx_LedTealSoft", TEAL, 0.4, 0.0, 3.0),
    "teal_rib": ("M_Nglx_LedTealRib", TEAL, 0.4, 0.0, RIB_GLOW),
    "warm": ("M_Nglx_LedWarm", (1.0, 0.80, 0.58), 0.4, 0.0, 6.0),
    "dark_floor": ("M_Nglx_FloorDark", (0.025, 0.025, 0.03), 0.10, 0.0, None),
    "white_floor": ("M_Nglx_FloorWhite", (0.80, 0.80, 0.78), 0.12, 0.0, None),
    "stone_floor": ("M_Nglx_FloorStone", (0.42, 0.42, 0.43), 0.18, 0.0, None),    # polished grey stone
    "seat": ("M_Nglx_SeatWhite", (0.80, 0.81, 0.82), 0.30, 0.0, None),          # solid-surface bench slats
    "gravel": ("M_Nglx_Gravel", (0.035, 0.035, 0.037), 0.95, 0.0, None),        # black gravel in the planters
    "dark_stone": ("M_Nglx_DarkStone", (0.04, 0.04, 0.045), 0.25, 0.0, None),
    "brass": ("M_Nglx_Brass", (0.92, 0.77, 0.45), 0.25, 1.0, None),            # polished brass-gold, not bronze
    "chrome": ("M_Nglx_Chrome", (0.95, 0.95, 0.95), 0.04, 1.0, None),
    "green_glass": ("M_Nglx_BottleGreen", (0.08, 0.38, 0.14), 0.15, 0.0, 0.9),
    "clear_glass": ("M_Nglx_BottleClear", (0.62, 0.70, 0.66), 0.10, 0.0, 0.6),
    "screen": ("M_Nglx_ScreenWhite", (0.95, 0.93, 1.0), 0.4, 0.0, 5.0),
    "rope": ("M_Nglx_RopeVelvet", (0.28, 0.02, 0.10), 0.85, 0.0, None),
}


def load_materials():
    mats, missing = {}, []
    for k, p in EXISTING.items():
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        mats[k] = a
    for p in (PALM, POLE):
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            missing.append(p)
    if missing:
        raise RuntimeError("missing assets (all should be on main): " + ", ".join(missing))
    for k, (name, rgb, rough, metal, emit) in NEW.items():
        mats[k] = make_mat(name, rgb, rough, metal, emit)
    mats["glass"] = glass_material()
    for i, cl in enumerate(CLUBS):
        n = i + 1
        mats["c%d" % n] = make_mat("M_Nglx_Club%d_Led" % n, cl["rgb"], 0.4, 0.0, 8.0)
        mats["c%d_dim" % n] = make_mat("M_Nglx_Club%d_LedDim" % n, cl["rgb"], 0.4, 0.0, 1.6)
        mats["c%d_velvet" % n] = make_mat("M_Nglx_Club%d_Velvet" % n, cl["velvet"], 0.85, 0.0, None)
    try:
        mats["text"] = text_material()
    except Exception as e:  # noqa: BLE001
        mats["text"] = None
        log("emissive text material failed (%s): labels use the default text material" % e)
    log("materials: %d ready" % len(mats))
    return mats


# ------------------------------------------------------------------ builders
class Ctx:
    def __init__(self, B, clear, mats, meshes, gx, gy, face_az, z):
        self.B, self.clear, self.mat, self.m = B, clear, mats, meshes
        self.gx, self.gy, self.face = gx, gy, face_az
        self.z = z                       # heights: lot, field, plaza (inner top), pt (plinth top)
        self.lights = []                 # (kind, label, x, y, z, rgb, cd, radius, pitch, yaw)
        self.face2 = face_az + 90.0      # the second label side (set from the block's avenue side in run())
        self.texts = []                  # (label, text, x, y, z, yaw, size, rgb)
        self.globe = False               # the globe is built (its claims are in)
        self.crown, self.palm_h = palm_size()

    def at(self, r, az, z=0.0):
        a = math.radians(az)
        return (self.gx + r * math.cos(a), self.gy + r * math.sin(a), z)

    def ok(self, x0, x1, y0, y1, z0, z1, what, margin=5.0):
        return self.clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def palm_size():
    """SM_ext_palm's crown radius and height at scale 1, from its bounds (a fixed guess if they can't be read)."""
    try:
        bb = unreal.load_asset(PALM).get_bounding_box()
        r = max(abs(bb.min.x), abs(bb.max.x), abs(bb.min.y), abs(bb.max.y))
        if r > 50.0 and bb.max.z > 300.0:
            return r, bb.max.z
    except Exception as e:  # noqa: BLE001
        log("palm bounds not read (%s): crown %.0f, height %.0f assumed" % (e, PALM_CROWN, PALM_H))
    return PALM_CROWN, PALM_H


def plaza_rings(z):
    """The plaza from the outside in: (radius, material key, top). Each ring stands 0.5 cm over the one outside it."""
    spec = [(PLAZA_R, "border"), (PLAZA_R - 50.0, "granite"), (RING_LEDS[0] + 5.0, "teal"),
            (RING_LEDS[0] - 5.0, "border"), (RING_LEDS[0] - 55.0, "granite"), (RING_LEDS[1] + 5.0, "teal"),
            (RING_LEDS[1] - 5.0, "granite")]
    return [(r, k, z["field"] + 1.0 + 0.5 * i) for i, (r, k) in enumerate(spec)]


def build_paving(c, block, field_ok=True):
    B, z = c.B, c.z
    if field_ok:
        B.box("paving_field", c.mat["pavers"], block["x0"], block["x1"], block["y0"], block["y1"], z["lot"] - 1.0,
              z["field"])
    rings = plaza_rings(z)
    for r, k, top in rings:
        B.cyl("plaza_" + k, c.m["disc"], c.mat[k], c.gx, c.gy, z["lot"] - 1.0, top, r)
    # radial light lines between the plinth and the plaza edge, every 15 degrees, each piece 0.5 cm over its ring
    bands = [(rings[i + 1][0] if i + 1 < len(rings) else PLINTH[0][0], rings[i][0], rings[i][2])
             for i in range(len(rings))]
    n = 0
    for k in range(24):
        az = c.face + 7.5 + 15.0 * k
        for r0, r1, top in bands:
            r0 = max(r0, PLINTH[0][0] + 20.0)
            r1 = min(r1, PLAZA_R - 60.0)
            if r1 - r0 < 5.0:
                continue
            if abs(((az - c.face + 180.0) % 360.0) - 180.0) < 20.0 and r0 < ENTRY_U1 + 150.0:
                continue                                 # under the entrance steps
            x, y, _ = c.at((r0 + r1) / 2, az)
            B.obox("plaza_radial", c.mat["teal_soft"], x, y, top - 0.25, az, r1 - r0, 6.0, 1.5, shadow=False)
            n += 1
    log("plaza: block paved, %d rings, %d radial light pieces" % (len(rings), n))


def build_plinth(c):
    B, z = c.B, c.z
    for i, (r, h) in enumerate(PLINTH):
        top = z["plaza"] + h
        B.cyl("plinth_step", c.m["disc"], c.mat["granite"], c.gx, c.gy, z["plaza"] - 2.0, top, r)
        B.cyl("plinth_led", c.m["disc"], c.mat["teal"], c.gx, c.gy, top - 6.0, top - 3.0, r + 1.5, shadow=False)
    # uplights on the top step, washing the glass
    for k in range(32):
        az = c.face + 5.625 + 11.25 * k
        if abs(((az - c.face + 180.0) % 360.0) - 180.0) < 16.0:
            continue                                   # not in the entrance
        x, y, _ = c.at(1960.0, az)
        B.obox("plinth_uplight", c.mat["black"], x, y, z["pt"] + 6.0, az, 28.0, 18.0, 12.0)
        B.obox("plinth_uplight_lens", c.mat["teal"], x, y, z["pt"] + 12.25, az, 22.0, 13.0, 0.5, shadow=False)
    for k in range(8):
        az = c.face + 22.5 + 45.0 * k
        x, y, _ = c.at(1960.0, az)
        c.lights.append(("spot", "uplight%d" % k, x, y, z["pt"] + 20.0, TEAL, 400.0, 3200.0, 72.0,
                         az + 180.0))
    log("plinth: 3 lit steps, uplights")


def build_globe(c, skip, door_m):
    """The glass skin (one generated mesh), the ribs and their teal LED strips, the base ring beam and the oculus."""
    B, z = c.B, c.z
    zc = z["pt"] + ZC
    B.add("glass_skin", c.m["glass"], c.mat["glass"], xform(c.gx, c.gy, zc), shadow=False)
    es = elevations()
    da = 360.0 / MER
    ribs = 0

    def put(key, mat, e, a, off, lx, ly, lz, shadow=True, dz=0.0):
        p = sph(e, a)
        n = sph(e, a, 1.0)
        B.add(key, CUBE, mat, xform(c.gx + p[0] + n[0] * off, c.gy + p[1] + n[1] * off, zc + p[2] + n[2] * off + dz,
                                    a, lx / 100.0, ly / 100.0, lz / 100.0, pitch=e), shadow)

    def put_at(key, mat, m, e, a, off, lx, ly, lz, shadow=True):
        """A rib piece centred off out from the point m (round the globe's centre), turned like put's."""
        n = sph(e, a, 1.0)
        B.add(key, CUBE, mat, xform(c.gx + m[0] + n[0] * off, c.gy + m[1] + n[1] * off, zc + m[2] + n[2] * off,
                                    a, lx / 100.0, ly / 100.0, lz / 100.0, pitch=e), shadow)

    for i in range(MER):                                 # meridian ribs, one per band
        a = i * da
        for b in range(len(es) - 1):
            if i in door_m and b in (0, 1):
                continue                                 # the doorway
            ea, eb = es[b], es[b + 1]
            em = (ea + eb) / 2
            ln = 2 * R * math.sin(math.radians(eb - ea) / 2)
            cm = math.cos(math.radians(eb - ea) / 2)     # the chord's midpoint is cm * R from the centre
            off = R * (cm - 1.0)
            put("rib", c.mat["white"], em, a, off + 4.0, 24.0, 12.0, ln + 6.0)
            put("rib_led", c.mat["teal_rib"], em, a, off + 17.5, 3.0, 4.0, ln + 6.0, False)
            ribs += 1
    for b, e in enumerate(es[1:], start=1):              # latitude rings, one piece per cell
        for i in range(MER):
            if (i, b - 1) in skip and (i, b) in skip:
                continue                                 # inside the doorway
            am = (i + 0.5) * da
            rr = R * math.cos(math.radians(e))
            ln = 2 * rr * math.sin(math.radians(da) / 2)
            off = R * (math.cos(math.radians(da) / 2) - 1.0)    # the chord's midpoint, horizontally
            dz = R * math.sin(math.radians(e)) * (1.0 - math.cos(math.radians(da) / 2))   # and its height: the
            put("rib", c.mat["white"], e, am, off + 4.5, 24.0, ln + 6.0, 12.0, dz=dz)    # chord keeps the ring's,
            put("rib_led", c.mat["teal_rib"], e, am, off + 18.0, 3.0, ln + 6.0, 4.0, False, dz=dz)  # so the glass
            ribs += 1                                    # edge sits mid-rib; 0.5 cm proud of the meridians at nodes
    # base ring beam where the sphere meets the plinth (the doorway left open)
    r0 = glass_r(0.0)
    for i in range(MER):
        if (i, 0) in skip:
            continue
        am = (i + 0.5) * da
        ln = 2 * r0 * math.sin(math.radians(da) / 2)
        x, y, _ = c.at(r0 * math.cos(math.radians(da) / 2), am)
        lift = 0.5 * (i % 2)                             # neighbours overlap at their ends: tops 0.5 apart
        B.obox("base_ring", c.mat["white"], x, y, z["pt"] + 14.5 + lift / 2, am + 90.0, ln + 4.0, 40.0, 31.0 + lift)
    # the glass round the vestibule (part of the skin mesh): a white jamb where it meets the vestibule's side glass,
    # and the -37.5 degree ring and the base ring carried on to the jamb
    _panels, jambs, feet = entrance_infill(c.face)
    for p0, p1 in jambs:
        d = [p1[k] - p0[k] for k in range(3)]
        ln = math.sqrt(sum(v * v for v in d))
        q0 = [c.gx + p0[0] - d[0] / ln * 4.0, c.gy + p0[1] - d[1] / ln * 4.0, zc + p0[2] - d[2] / ln * 4.0]
        q1 = [c.gx + p1[0] + d[0] / ln * 4.0, c.gy + p1[1] + d[1] / ln * 4.0, zc + p1[2] + d[2] / ln * 4.0]
        B.beam("entry_jamb", c.mat["white"], q0, q1, 12.0, 24.0)
    for b, i, p0, p1 in feet:
        am = (i + 0.5) * da
        m = _lerp(p0, p1, 0.5)
        ln = math.dist(p0, p1)
        if b == 0:
            lift = 0.5 * (i % 2)
            B.obox("base_ring", c.mat["white"], c.gx + m[0], c.gy + m[1], z["pt"] + 14.5 + lift / 2, am + 90.0,
                   ln + 4.0, 40.0, 31.0 + lift)
        else:
            e = es[b]
            put_at("rib", c.mat["white"], m, e, am, 4.5, 24.0, ln + 6.0, 12.0)
            put_at("rib_led", c.mat["teal_rib"], m, e, am, 18.0, 3.0, ln + 6.0, 4.0, False)
            ribs += 1
    # the oculus: a white ring with a teal line, a little lantern over it
    top = zc + sph(E_CAP, 0.0)[2]
    ro = R * math.cos(math.radians(E_CAP))
    B.cyl("oculus_ring", c.m["tube"], c.mat["white"], c.gx, c.gy, top - 20.0, top + 12.0, ro + 6.0)
    B.cyl("oculus_led", c.m["tube"], c.mat["teal_rib"], c.gx, c.gy, top + 2.0, top + 6.0, ro + 7.0, False)
    B.cyl("crown_post", c.m["disc"], c.mat["white"], c.gx, c.gy, top - 1.0, top + 220.0, 18.0)
    B.cyl("crown_lamp", c.m["disc"], c.mat["teal"], c.gx, c.gy, top + 220.0, top + 260.0, 34.0, False)
    log("globe: %d rib pieces (each with its teal strip), glass skin, base ring, oculus" % ribs)


def build_entrance(c):
    """The glass vestibule pushed out through the sphere toward the canal, its steps, the canopy and the doors."""
    B, z, pt = c.B, c.z, c.z["pt"]
    f = math.radians(c.face)
    ux, uy = math.cos(f), math.sin(f)                    # outward
    vx, vy = -uy, ux                                     # across

    def p(u, v):
        return c.gx + ux * u + vx * v, c.gy + uy * u + vy * v

    def ob(key, mat, u0, u1, v0, v1, z0, z1, shadow=True):
        x, y = p((u0 + u1) / 2, (v0 + v1) / 2)
        B.obox(key, mat, x, y, (z0 + z1) / 2, c.face, u1 - u0, v1 - v0, z1 - z0, shadow)

    U0, U1, HW, CW = ENTRY_U0, ENTRY_U1, ENTRY_HW, ENTRY_CW
    # everything stays under the -30 degree ring (4.5 m over the plinth), the top of the opening cut in the glass
    ob("entry_mat", c.mat["border"], U0, U1, -HW, HW, pt - 46.0, pt + 0.5)
    for i in range(2):                                   # two steps, three 15 cm risers down to the plaza
        ob("entry_step", c.mat["granite"], U1 + 45.0 * i, U1 + 45.0 * (i + 1), -CW, CW, z["plaza"] - 2.0,
           pt - 15.0 * (i + 1))
        ob("entry_step_led", c.mat["teal"], U1 + 45.0 * (i + 1) - 2.0, U1 + 45.0 * (i + 1) + 1.0, -CW, CW,
           pt - 15.0 * (i + 1) - 6.0, pt - 15.0 * (i + 1) - 3.0, False)
    for s in (-1.0, 1.0):                                # side glass with white posts
        ob("entry_glass", c.mat["glass"], U0, U1, s * HW - 1.0, s * HW + 1.0, pt + 0.5, pt + 410.0, False)  # canopy
        for u in (U0 + 300.0, U0 + 640.0, U1 - 6.0):
            ob("entry_post", c.mat["white"], u - 6.0, u + 6.0, s * HW - 6.0, s * HW + 6.0, pt, pt + 410.0)
    ob("canopy", c.mat["white"], U0, U1 + 440.0, -CW, CW, pt + 410.0, pt + 440.0)
    for v0, v1, u0, u1 in ((-CW - 1.0, CW + 1.0, U1 + 439.0, U1 + 441.0), (-CW - 1.0, -CW + 1.0, U1, U1 + 439.0),
                           (CW - 1.0, CW + 1.0, U1, U1 + 439.0)):
        ob("canopy_led", c.mat["teal"], u0, u1, v0, v1, pt + 413.0, pt + 417.0, False)
    for u in (U1 + 110.0, U1 + 330.0):
        for v in (-360.0, 0.0, 360.0):
            x, y = p(u, v)
            B.cyl("canopy_downlight", c.m["disc"], c.mat["warm"], x, y, pt + 408.5, pt + 410.5, 16.0, False)
    ob("entry_ceiling", c.mat["warm"], U0 + 100.0, U1 - 60.0, -HW + 30.0, HW - 30.0, pt + 407.0, pt + 409.5, False)
    # four glass doors in a white frame, brass pulls on the middle pair
    ob("entry_door", c.mat["glass"], U1 - 6.0, U1 - 4.0, -HW + 8.0, HW - 8.0, pt + 0.5, pt + 377.0, False)
    ob("entry_frame", c.mat["white"], U1 - 9.0, U1 - 1.0, -HW, HW, pt + 378.0, pt + 409.0)
    for v in (-HW + 4.0, -HW / 2.0, 0.0, HW / 2.0, HW - 4.0):
        ob("entry_frame", c.mat["white"], U1 - 9.0, U1 - 1.0, v - 4.0, v + 4.0, pt + 0.5, pt + 378.0)
    for v in (-16.0, 16.0):
        x, y = p(U1 + 4.0, v)
        B.cyl("entry_pull", c.m["disc"], c.mat["brass"], x, y, pt + 80.0, pt + 260.0, 2.5)
    x, y = p(U1 + 441.0, 0.0)
    c.texts.append(("venue_name", VENUE, x, y, pt + 482.0, c.face, 70.0, TEAL))
    c.lights.append(("point", "entrance", *p(U1 + 200.0, 0.0), pt + 340.0, (1.0, 0.85, 0.66), 60.0, 1400.0, 0.0, 0.0))
    log("entrance: vestibule, 4 doors, steps, canopy facing azimuth %.0f" % c.face)


def build_lobby(c):
    B, pt = c.B, c.z["pt"]
    f = c.face
    # host desk on an arc beside the way in (the axis kept free)
    for k in range(4):
        az = f + 17.0 + 6.0 * k
        x, y, _ = c.at(1180.0, az)
        ln = 2 * 1180.0 * math.sin(math.radians(3.0)) + 2.0
        lift = 0.5 * (k % 2)                             # neighbours overlap at their ends: tops 0.5 apart
        B.obox("host_desk", c.mat["dark_stone"], x, y, pt + 52.5 + lift / 2, az + 90.0, ln, 60.0, 105.0 + lift)
        B.obox("host_desk_top", c.mat["brass"], x, y, pt + 107.0 + lift, az + 90.0, ln, 70.0, 4.0)
        xo, yo, _ = c.at(1211.0, az)
        B.obox("host_desk_led", c.mat["teal"], xo, yo, pt + 6.0 + lift, az + 90.0, ln, 2.0, 4.0, False)
    # rope stanchions from the vestibule to the desk
    for s in (-1.0, 1.0):
        prev = None
        for u in (1290.0, 1360.0, 1430.0, 1500.0):
            x, y, _ = c.at(u, f)
            x += s * 260.0 * -math.sin(math.radians(f))
            y += s * 260.0 * math.cos(math.radians(f))
            B.cyl("stanchion", c.m["disc"], c.mat["brass"], x, y, pt + 0.5, pt + 95.0, 3.0)
            B.cyl("stanchion_base", c.m["disc"], c.mat["brass"], x, y, pt + 0.5, pt + 3.0, 16.0)
            if prev:
                B.beam("rope", c.mat["rope"], (prev[0], prev[1], pt + 88.0), (x, y, pt + 88.0), 4.0, 4.0)
            prev = (x, y)
    # directory: a black panel with the five clubs, facing the doors
    x, y, _ = c.at(900.0, f)
    B.obox("directory", c.mat["black"], x, y, pt + 150.0, f, 20.0, 300.0, 300.0)
    xt, yt, _ = c.at(911.0, f)
    c.texts.append(("directory_title", VENUE, xt, yt, pt + 270.0, f, 34.0, TEAL))
    for i, cl in enumerate(CLUBS):
        c.texts.append(("directory_%d" % (i + 1), "%d  %s" % (i + 1, cl["name"]), xt, yt, pt + 225.0 - 34.0 * i, f,
                        20.0, cl["rgb"]))
    # downlights on the floor 1 slab's underside
    under = pt + FLOOR_H - SLAB - 0.5
    for rr, nn in ((1100.0, 12), (1600.0, 18)):
        for k in range(nn):
            x, y, _ = c.at(rr, f + 360.0 * (k + 0.5) / nn)
            B.cyl("downlight", c.m["disc"], c.mat["warm"], x, y, under - 2.0, under, 11.0, False)
    for k in range(3):
        c.lights.append(("point", "lobby%d" % k, *c.at(1400.0, f + 120.0 * k)[:2], pt + 420.0, (1.0, 0.86, 0.70),
                         50.0, 1500.0, 0.0, 0.0))
    log("lobby: host desk, stanchions, directory, downlights")


def build_core(c, fl):
    B, pt = c.B, c.z["pt"]
    top = pt + fl[-1][1] + 350.0
    B.cyl("newel", c.m["disc"], c.mat["white"], c.gx, c.gy, pt, top, NEWEL_R)
    B.cyl("newel_cap", c.m["disc"], c.mat["teal"], c.gx, c.gy, top, top + 4.0, NEWEL_R + 3.0, False)
    # the core is an open light well: a glass balustrade round each floor's opening, open where the stair lands
    for m, (_k, h, _rf) in enumerate(fl, start=1):
        land = 90.0 + TREAD_DEG * (TREADS_PER_FLOOR * m - 1)
        for s in range(72):
            az = 2.5 + 5.0 * s
            if abs(((az - land + 180.0) % 360.0) - 180.0) < 12.0:
                continue
            seg = 2 * (CORE_HOLE + 8.0) * math.sin(math.radians(2.5))
            x, y, _ = c.at(CORE_HOLE + 8.0, az)
            B.obox("core_rail_glass", c.mat["glass"], x, y, pt + h + 53.0, az + 90.0, seg - 1.0, 2.0, 100.0, False)
            B.obox("core_rail", c.mat["steel"], x, y, pt + h + 105.5, az + 90.0, seg - 0.5, 6.0, 5.0)
    rise = FLOOR_H / TREADS_PER_FLOOR
    nt = TREADS_PER_FLOOR * len(fl)
    landings = 0
    prev = None
    for k in range(nt):
        th = 90.0 + TREAD_DEG * k
        zt = pt + rise * (k + 1)
        if (k + 1) % TREADS_PER_FLOOR == 0:              # a landing at the floor, out to the slab
            x, y, _ = c.at((TREAD_R0 + CORE_HOLE) / 2, th)
            B.obox("stair_landing", c.mat["dark_floor"], x, y, zt - 15.25, th, CORE_HOLE - TREAD_R0, 170.0, 29.5)
            # (its top 0.5 under the slab's: its outer corners reach under the slab edge, no shared face to flicker)
            landings += 1
        else:
            x, y, _ = c.at((TREAD_R0 + TREAD_R1) / 2, th)
            B.obox("stair_tread", c.mat["dark_stone"], x, y, zt - 3.0, th, TREAD_R1 - TREAD_R0, 62.0, 6.0)
        o = c.at(TREAD_R1 + 6.0, th, zt - 14.0)
        if prev:
            B.beam("stair_stringer", c.mat["white"], prev, o, 8.0, 24.0)
            B.beam("stair_rail", c.mat["steel"], (prev[0], prev[1], prev[2] + 104.0), (o[0], o[1], o[2] + 104.0), 5.0, 5.0)
        prev = o
    # two glass lifts in the core, lit cars at different floors
    for j, az in enumerate((0.0, 180.0)):
        x, y, _ = c.at(LIFT_AT, az)
        B.cyl("lift_shaft", c.m["tube"], c.mat["glass"], x, y, pt, top - 10.0, LIFT_R, False)
        B.cyl("lift_cap", c.m["disc"], c.mat["white"], x, y, top - 10.0, top + 20.0, LIFT_R + 8.0)
        B.cyl("lift_cap_led", c.m["disc"], c.mat["teal"], x, y, top - 14.0, top - 10.0, LIFT_R + 9.5, False)
        for k in range(4):
            px, py, _ = c.at(LIFT_R + 3.0, az + 45.0 + 90.0 * k)
            px, py = px - c.gx + x, py - c.gy + y
            B.box("lift_guide", c.mat["white"], px - 4, px + 4, py - 4, py + 4, pt, top - 14.5)
        zc = pt + (fl[1][1] if j == 0 else 0.0)
        B.obox("lift_car_floor", c.mat["dark_stone"], x, y, zc + 4.0, az, 150.0, 150.0, 8.0)
        B.obox("lift_car_glass", c.mat["glass"], x, y, zc + 120.0, az, 150.0, 150.0, 224.0, False)
        B.obox("lift_car_roof", c.mat["white"], x, y, zc + 240.0, az, 152.0, 152.0, 8.0)
        B.obox("lift_car_light", c.mat["warm"], x, y, zc + 235.5, az, 120.0, 120.0, 1.0, False)
    log("core: open light well with glass balustrades, helical stair (%d treads, %d landings), two glass lifts"
        % (nt - landings, landings))


def build_club(c, k, h, rf, plate, rf_next):
    """One club floor: slab, DJ riser, bar, booths, dance floor feature, light rig, lights and labels."""
    cl = CLUBS[k]
    n = k + 1
    B, ft = c.B, c.z["pt"] + h
    led, dim, velvet = c.mat["c%d" % n], c.mat["c%d_dim" % n], c.mat["c%d_velvet" % n]
    top_mat = {"dark": c.mat["dark_floor"], "stone": c.mat["stone_floor"], "white": c.mat["white_floor"]}[cl["floor"]]
    B.add("floor%d" % n, plate, [top_mat, c.mat["white"], led], xform(c.gx, c.gy, ft))
    back = c.face + 180.0                                # the DJ faces the canal, at the back
    d0, d1 = dance_ring(rf)
    rng = random.Random(69 + n)

    def r_ok(zrel):                                      # the furthest out a piece this tall may reach (glass - 50)
        return glass_r(h + zrel) - 50.0

    wall_r = min(rf - 130.0, r_ok(400.0) - 8.0)
    rd = wall_r - 200.0
    rbb = min(rf - 140.0, r_ok(230.0) - 22.0)
    rb = rbb - 220.0
    rbooth = min(rf - 300.0, r_ok(105.0) - 85.0)
    # --- DJ riser, desk, decks, speakers and the LED wall behind
    x, y, _ = c.at(rd, back)
    B.obox("dj_riser", c.mat["black"], x, y, ft + 30.0, back, 300.0, 560.0, 60.0)
    xr, yr, _ = c.at(rd - 151.0, back)
    B.obox("dj_riser_led", led, xr, yr, ft + 55.0, back, 2.0, 560.0, 4.0, False)
    xd, yd, _ = c.at(rd - 70.0, back)
    B.obox("dj_desk", c.mat["black"], xd, yd, ft + 60.0 + 50.0, back, 75.0, 240.0, 100.0)
    xf, yf, _ = c.at(rd - 108.0, back)
    B.obox("dj_desk_front", led, xf, yf, ft + 60.0 + 50.0, back, 1.0, 230.0, 80.0, False)
    for s in (-1.0, 1.0):
        xs, ys = xd + s * 70.0 * -math.sin(math.radians(back)), yd + s * 70.0 * math.cos(math.radians(back))
        B.obox("dj_deck", c.mat["dark_stone"], xs, ys, ft + 162.0, back, 40.0, 32.0, 4.0)
        B.cyl("dj_platter", c.m["disc"], c.mat["steel"], xs, ys, ft + 164.0, ft + 165.0, 13.0)
    for s in (-1.0, 1.0):
        ang = back + s * math.degrees(360.0 / rd)
        xs, ys, _ = c.at(rd, ang)
        B.obox("speaker", c.mat["black"], xs, ys, ft + 115.0, back, 90.0, 90.0, 230.0)
        xg, yg, _ = c.at(rd - 46.0, ang)
        for zz in (70.0, 150.0, 205.0):
            B.obox("speaker_cone", c.mat["dark_stone"], xg, yg, ft + zz, back, 2.0, 60.0, 50.0 if zz < 200 else 22.0)
    for s in range(-3, 4):                               # LED wall: seven slats, bright and dim in turn
        ang = back + s * math.degrees(100.0 / wall_r)
        xs, ys, _ = c.at(wall_r, ang)
        B.obox("dj_wall", led if s % 2 == 0 else dim, xs, ys, ft + 240.0, back, 14.0, 96.0, 320.0, False)
    # --- bar on an arc to one side, back bar with lit shelves and bottles, stools in front
    bar_mat = {"black": c.mat["black"], "white": c.mat["white_floor"], "brass": c.mat["brass"]}[cl["bar_top"]]
    nseg = 8
    for s in range(nseg):
        az = back + 90.0 - 30.0 + 60.0 * (s + 0.5) / nseg
        seg = 2 * rb * math.sin(math.radians(60.0 / nseg / 2)) + 2.0
        x, y, _ = c.at(rb, az)
        lift = 0.5 * (s % 2)                             # neighbours overlap at their ends: tops 0.5 apart
        B.obox("bar", c.mat["dark_stone"], x, y, ft + 55.0 + lift / 2, az + 90.0, seg, 65.0, 110.0 + lift)
        B.obox("bar_top", bar_mat, x, y, ft + 112.0 + lift, az + 90.0, seg, 75.0, 4.0)
        xl, yl, _ = c.at(rb - 33.5, az)
        B.obox("bar_led", led, xl, yl, ft + 104.0 + lift, az + 90.0, seg, 2.0, 3.0, False)
        segb = 2 * rbb * math.sin(math.radians(60.0 / nseg / 2)) + 2.0
        x, y, _ = c.at(rbb, az)
        B.obox("backbar", c.mat["dark_stone"], x, y, ft + 115.0 + lift / 2, az + 90.0, segb, 40.0, 230.0 + lift)
        for zz in (95.0, 140.0, 185.0):                  # backlit shelves on the back bar's face, bottles on them
            xs, ys, _ = c.at(rbb - 29.0, az)
            B.obox("backbar_shelf", c.mat["warm"], xs, ys, ft + zz, az + 90.0, segb - 6.0, 18.0, 2.0, False)
            for b in range(5):
                along = (b - 2) * segb / 5.5
                bx = xs + along * -math.sin(math.radians(az))
                by = ys + along * math.cos(math.radians(az))
                bm = c.mat["green_glass"] if rng.random() < 0.55 else c.mat["clear_glass"]
                B.cyl("bottle", c.m["disc"], bm, bx, by, ft + zz + 1.0, ft + zz + 27.0 + rng.uniform(0, 6), 3.6)
        x, y, _ = c.at(rb - 85.0, az)
        B.cyl("stool_seat", c.m["disc"], velvet, x, y, ft + 72.0, ft + 78.0, 19.0)
        B.cyl("stool_pole", c.m["disc"], c.mat["steel"], x, y, ft, ft + 72.0, 3.0)
        B.cyl("stool_base", c.m["disc"], c.mat["steel"], x, y, ft, ft + 2.0, 20.0)
    # --- four U-shaped booths on the other side, a table with a glowing rim in each
    for s in range(4):
        az = back - 90.0 - 27.0 + 18.0 * s
        x, y, _ = c.at(rbooth, az)
        t = az + 90.0                                    # along the arc
        ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        B.obox("booth_back", velvet, x + 70.0 * ca, y + 70.0 * sa, ft + 52.5, t, 260.0, 25.0, 105.0)
        B.obox("booth_seat", velvet, x + 35.0 * ca, y + 35.0 * sa, ft + 22.5, t, 230.0, 50.0, 45.0)
        for sd in (-1.0, 1.0):
            ox, oy = 117.5 * -sa * sd, 117.5 * ca * sd
            B.obox("booth_arm", velvet, x + ox - 5.0 * ca, y + oy - 5.0 * sa, ft + 40.0, az, 140.0, 25.0, 80.0)
            B.obox("booth_seat", velvet, x + ox * 0.82 - 30.0 * ca, y + oy * 0.82 - 30.0 * sa, ft + 22.0, az,
                   70.0, 40.0, 44.0)
        tx, ty = x - 25.0 * ca, y - 25.0 * sa
        B.cyl("booth_table", c.m["disc"], c.mat["dark_stone"], tx, ty, ft + 70.0, ft + 73.0, 45.0)
        B.cyl("booth_table_rim", c.m["disc"], led, tx, ty, ft + 69.0, ft + 70.0, 46.5, False)
        B.cyl("booth_table_leg", c.m["disc"], c.mat["steel"], tx, ty, ft, ft + 68.5, 5.0)
    # --- the floor's feature
    feat = cl["feature"]
    if feat == "tiles":
        nt = 0
        for i in range(-int(d1 / 100) - 1, int(d1 / 100) + 2):
            for j in range(-int(d1 / 100) - 1, int(d1 / 100) + 2):
                cx_, cy_ = i * 100.0 + 50.0, j * 100.0 + 50.0
                rr = math.hypot(cx_, cy_)
                if rr - 70.0 < d0 or rr + 70.0 > d1:
                    continue
                B.box("dance_tile", led if (i + j) % 2 == 0 else dim, c.gx + cx_ - 47.5, c.gx + cx_ + 47.5,
                      c.gy + cy_ - 47.5, c.gy + cy_ + 47.5, ft - 0.5, ft + 1.5, shadow=False)
                nt += 1
        count("dance tiles", nt)
    elif feat == "bulbs":
        under = ft + FLOOR_H - SLAB
        nb = 0
        for i in range(-int(d1 / 110) - 1, int(d1 / 110) + 2):
            for j in range(-int(d1 / 110) - 1, int(d1 / 110) + 2):
                bx, by = i * 110.0 + rng.uniform(-25, 25), j * 110.0 + rng.uniform(-25, 25)
                if not (d0 + 40.0 < math.hypot(bx, by) < d1 + 120.0) or abs(math.hypot(bx, by) - (d0 + d1) / 2) < 30.0:
                    continue                             # (and clear of the light truss)
                bz = ft + rng.uniform(330.0, 480.0)
                B.box("bulb_cable", c.mat["black"], c.gx + bx - 0.4, c.gx + bx + 0.4, c.gy + by - 0.4, c.gy + by + 0.4,
                      bz + 6.0, under, shadow=False)
                B.ball("bulb", c.mat["c3"], c.gx + bx, c.gy + by, bz, 6.5, shadow=False)
                nb += 1
        count("hanging bulbs", nb)
    elif feat == "tubes":
        ntb = 0
        for rr in (d0, d1):
            m = int(2 * math.pi * rr / 70.0)
            for s in range(m):
                x, y, _ = c.at(rr, 360.0 * s / m)
                B.cyl("led_tube", c.m["disc"], led, x, y, ft, ft + FLOOR_H - SLAB, 3.5, False)
                ntb += 1
        count("led tubes", ntb)
    elif feat == "halo":
        hz = ft + 600.0
        hr = min((d0 + d1) / 2 + 150.0, glass_r(h + 600.0) - 200.0)
        m = 96
        for s in range(m):
            p0, p1 = c.at(hr, 360.0 * s / m, hz), c.at(hr, 360.0 * (s + 1) / m, hz)
            B.beam("halo", led, p0, p1, 18.0, 18.0, False)
            q0, q1 = c.at(hr - 40.0, 360.0 * s / m, hz - 30.0), c.at(hr - 40.0, 360.0 * (s + 1) / m, hz - 30.0)
            B.beam("halo_inner", c.mat["screen"], q0, q1, 6.0, 6.0, False)
        zt = c.z["pt"] + ZC + math.sqrt(max(0.0, (R - 7.0) ** 2 - hr * hr))   # just under the glass
        for s in range(8):                               # cables up to clamps on the dome
            x, y, _ = c.at(hr, 22.5 + 45.0 * s)
            B.box("halo_cable", c.mat["steel"], x - 0.6, x + 0.6, y - 0.6, y + 0.6, hz + 9.0, zt - 6.0, shadow=False)
            B.box("halo_clamp", c.mat["white"], x - 6.0, x + 6.0, y - 6.0, y + 6.0, zt - 6.0, zt)
    if cl.get("mirror"):
        for s in range(3):
            x, y, _ = c.at((d0 + d1) / 2, back + 120.0 * s + 60.0)
            B.ball("mirror_ball", c.mat["chrome"], x, y, ft + 470.0, 42.0)
            B.box("mirror_cable", c.mat["black"], x - 0.5, x + 0.5, y - 0.5, y + 0.5, ft + 512.0,
                  ft + FLOOR_H - SLAB, shadow=False)
    # --- ring truss with moving heads (not under the halo)
    if feat != "halo":
        tr, tz = (d0 + d1) / 2, ft + 520.0
        m = 48
        for s in range(m):
            for dz in (0.0, 40.0):
                p0, p1 = c.at(tr, 360.0 * s / m, tz + dz), c.at(tr, 360.0 * (s + 1) / m, tz + dz)
                B.beam("truss", c.mat["steel"], p0, p1, 5.0, 5.0)
            x, y, _ = c.at(tr, 360.0 * s / m)
            B.box("truss", c.mat["steel"], x - 2.5, x + 2.5, y - 2.5, y + 2.5, tz, tz + 40.0)
        for s in range(12):
            x, y, _ = c.at(tr, 15.0 + 30.0 * s)
            B.obox("moving_head", c.mat["black"], x, y, tz - 22.0, 15.0 + 30.0 * s, 26.0, 26.0, 36.0)
            B.cyl("moving_head_lens", c.m["disc"], led, x, y, tz - 41.0, tz - 40.0, 10.0, False)
        for s in range(4):                               # hangers up to the slab above
            x, y, _ = c.at(tr, 45.0 + 90.0 * s)
            B.box("truss_hanger", c.mat["steel"], x - 0.6, x + 0.6, y - 0.6, y + 0.6, tz + 42.0, ft + FLOOR_H - SLAB,
                  shadow=False)
    if cl.get("lasers"):                                 # a fan of beams from the top of the LED wall over the floor
        src = c.at(wall_r - 20.0, back, ft + 395.0)
        for s in range(9):
            dst = c.at(d0 + 60.0, back + (s - 4) * 14.0, ft + 230.0 + 20.0 * (s % 3))
            B.beam("laser", led, src, dst, 1.2, 1.2, False)
    # --- downlights under the next slab (or nothing under the dome), lights, labels
    if k < NFLOORS - 1:
        under = ft + FLOOR_H - SLAB - 0.5
        for rr, nn in ((min(rf, rf_next) - 200.0, 24),):
            for s in range(nn):
                x, y, _ = c.at(rr, 360.0 * (s + 0.5) / nn)
                B.cyl("downlight", c.m["disc"], c.mat["warm"], x, y, under - 2.0, under, 9.0, False)
    for s in range(3):
        x, y, _ = c.at((d0 + d1) / 2, back + 60.0 + 120.0 * s)
        c.lights.append(("point", "club%d_%d" % (n, s), x, y, ft + 420.0, cl["rgb"], 90.0, 1800.0, 0.0, 0.0))
    x, y, _ = c.at(rd - 150.0, back)
    c.lights.append(("point", "club%d_dj" % n, x, y, ft + 300.0, cl["rgb"], 60.0, 1200.0, 0.0, 0.0))
    text = "%s  /  %s" % (cl["name"], cl["music"])
    lz = 300.0
    size = min(62.0, 0.9 * 2 * (rf - 40.0) * math.sin(math.radians(25.0)) / (len(text) * 0.62))
    half = len(text) * 0.62 * size / 2.0                 # a flat label: its ends stand out from the circle
    rl = min(rf - 40.0, math.sqrt(max(0.0, (glass_r(h + lz + size) - 40.0) ** 2 - half * half)))
    for j, az in enumerate((c.face, c.face2)):
        x, y, _ = c.at(rl, az)
        c.texts.append(("label%d_%d" % (n, j), text, x, y, ft + lz, az, size, cl["rgb"]))
    log("floor %d %s (%s): slab r %.0f at +%.0f, feature %s" % (n, cl["name"], cl["music"], rf, h, feat))


def build_plaza_life(c, block, side):
    B, z = c.B, c.z
    rng = random.Random(6969)
    placed = {"palms": 0, "benches": 0, "lanterns": 0}

    def crown_ok(x, y, rc, z0, z1, what):
        """A palm's crown: a box rc either side against everything but this run's own claims (the globe's boxes
        cover its disc a little over), and held 10 cm off the ribs exactly when the globe is built. Another tree or
        palm counts crown to crown (a turned palm's bounding box is up to 1.4 times its crown): its crown radius is
        taken as the least its box allows, so crowns may touch but never grow into each other."""
        if c.globe:
            hz = min(z1 - z["pt"], ZC)
            if math.hypot(x - c.gx, y - c.gy) - rc < glass_r(hz) + GLOBE_OUT + 10.0:
                c.clear.skipped += 1
                log("skip %s (crown): within 10 cm of the globe's ribs" % what)
                return False
        for i in c.clear._hits((x - rc, x + rc, y - rc, y + rc, z0, z1), 10.0):
            bx, who = c.clear.boxes[i]
            if who == P + "(this run)":
                continue
            if c.clear._is_veg(i):
                ro = min(bx[1] - bx[0], bx[3] - bx[2]) / 2.0 / math.sqrt(2.0)
                if math.hypot(x - (bx[0] + bx[1]) / 2.0, y - (bx[2] + bx[3]) / 2.0) >= rc + ro:
                    continue
            c.clear.skipped += 1
            log("skip %s (crown): blocked by %s" % (what, who))
            return False
        return True

    def palm_in_planter(x, y, yaw, base, what):
        half = 105.0                                     # the planter's footprint, turned to any yaw
        turn, sc = rng.uniform(0, 360), rng.uniform(0.95, 1.1)
        if not (c.ok(x - half, x + half, y - half, y + half, base + 0.5, base + 500.0, what, margin=10.0)
                and crown_ok(x, y, c.crown * sc, base + 500.0, base + 48.0 + c.palm_h * sc, what)):
            return False
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for sx, sy, lx, ly in ((1, 0, 10.0, 170.0), (-1, 0, 10.0, 170.0), (0, 1, 150.0, 10.0), (0, -1, 150.0, 10.0)):
            ox, oy = 80.0 * (sx * ca - sy * sa), 80.0 * (sx * sa + sy * ca)     # a stone rim 10 cm thick
            B.obox("planter", c.mat["planter"], x + ox, y + oy, base + 26.5, yaw, lx, ly, 57.0)
        B.obox("planter_gravel", c.mat["gravel"], x, y, base + 24.0, yaw, 149.0, 149.0, 52.0)   # top 5 cm under the rim
        for sx, sy, lx, ly in ((1, 0, 2.0, 172.0), (-1, 0, 2.0, 172.0), (0, 1, 168.0, 2.0), (0, -1, 168.0, 2.0)):
            ox, oy = 86.0 * (sx * ca - sy * sa), 86.0 * (sx * sa + sy * ca)
            B.obox("planter_led", c.mat["teal"], x + ox, y + oy, base + 47.0, yaw, lx, ly, 3.0, False)
        B.obox("planter_uplight", c.mat["warm"], x + 40.0 * ca, y + 40.0 * sa, base + 50.5, yaw, 14.0, 14.0, 1.0, False)
        B.add("palm", PALM, None, xform(x, y, base + 48.0, turn, sc))
        c.lights.append(("spot", "palm_%d" % len(c.lights), x + 40.0 * ca, y + 40.0 * sa, base + 55.0, (1.0, 0.86, 0.68),
                         150.0, 1300.0, 85.0, yaw))
        placed["palms"] += 1
        return True

    def bench(x, y, yaw, base, what):
        if not c.ok(x - 130, x + 130, y - 130, y + 130, base + 0.5, base + 50.0, what, margin=10.0):
            return
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for s in (-1.0, 1.0):
            B.obox("bench_plinth", c.mat["concrete"], x + s * 90.0 * ca, y + s * 90.0 * sa, base + 20.0, yaw, 22.0, 46.0,
                   41.0)
        for j in range(5):
            o = (j - 2) * 10.0
            B.obox("bench_slat", c.mat["seat"], x - o * sa, y + o * ca, base + 42.5, yaw, 240.0, 8.0, 4.0)
        placed["benches"] += 1

    def lantern(x, y, base, what):
        if not c.ok(x - 25, x + 25, y - 25, y + 25, base + 0.5, base + 470.0, what, margin=10.0):
            return
        topz = base + 420.0
        B.box("lantern_plinth", c.mat["pole"], x - 18, x + 18, y - 18, y + 18, base - 1.0, base + 6.0)
        B.add("lantern_pole", POLE, c.mat["pole"], xform(x, y, (base + 6.0 + topz) / 2.0, 0.0, 8.0 / 50.0, 8.0 / 50.0,
                                                          (topz - base - 6.0) / 100.0))
        B.cyl("lantern_cap", c.m["disc"], c.mat["pole"], x, y, topz + 12.0, topz + 18.0, 30.0)
        B.cyl("lantern_neck", c.m["disc"], c.mat["pole"], x, y, topz - 2.0, topz + 13.0, 4.0)
        B.cyl("lantern_lens", c.m["disc"], c.mat["lens"], x, y, topz + 10.5, topz + 12.0, 26.0, False)
        B.cyl("lantern_led", c.m["disc"], c.mat["teal"], x, y, base + 250.0, base + 254.0, 8.5, False)
        placed["lanterns"] += 1

    def surface(r):                                      # the highest ring top under a piece whose inner edge is r
        return max(top for rr, _k, top in plaza_rings(z) if rr >= r)

    f = c.face
    for k in range(12):                                  # palms either side of every 30 degrees, entrance axis free
        az = f + 15.0 + 30.0 * k
        x, y, _ = c.at(PALM_R, az)
        palm_in_planter(x, y, az, surface(PALM_R - 110.0), "palm at %.0f deg" % az)
    for k in range(1, 12):                               # benches between them, none on the entrance axis
        az = f + 30.0 * k
        x, y, _ = c.at(BENCH_R, az)
        bench(x, y, az + 90.0, surface(BENCH_R - 30.0), "bench at %.0f deg" % az)
    for k in range(1, 12):
        az = f + 30.0 * k
        x, y, _ = c.at(LANTERN_R, az)
        lantern(x, y, surface(LANTERN_R - 20.0), "lantern at %.0f deg" % az)
    # the forecourt on the far side from the canal: a row of palms and benches 3.5 m in from the block line
    far = {"S": "N", "N": "S", "E": "W", "W": "E"}[side]
    x0, x1, y0, y1 = block["x0"], block["x1"], block["y0"], block["y1"]
    if far in ("N", "S"):
        yy = y1 - 350.0 if far == "N" else y0 + 350.0
        clear_band = (yy > c.gy + PLAZA_R + 250.0) if far == "N" else (yy < c.gy - PLAZA_R - 250.0)
        pts = [(x0 + (x1 - x0) * (i + 0.5) / 4, yy) for i in range(4)] if clear_band else []
        yaw = 90.0
    else:
        xx = x1 - 350.0 if far == "E" else x0 + 350.0
        clear_band = (xx > c.gx + PLAZA_R + 250.0) if far == "E" else (xx < c.gx - PLAZA_R - 250.0)
        pts = [(xx, y0 + (y1 - y0) * (i + 0.5) / 4) for i in range(4)] if clear_band else []
        yaw = 0.0
    for i, (x, y) in enumerate(pts):
        palm_in_planter(x, y, yaw, z["base"], "forecourt palm %d" % i)
    for i in range(len(pts) - 1):
        bench((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2, yaw + 90.0, z["base"],
              "forecourt bench %d" % i)
    log("plaza life: %(palms)d palms in lit planters, %(benches)d benches, %(lanterns)d lanterns" % placed)


# ------------------------------------------------------------------ lights and labels (their own actors)
def spawn_lights(c):
    n = 0
    for kind, label, x, y, zz, rgb, cd, radius, pitch, lyaw in c.lights:
        try:
            if kind == "spot":
                a = EAS.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, zz),
                                               unreal.Rotator(roll=0.0, pitch=pitch, yaw=lyaw))
                comp = a.spot_light_component
                comp.set_editor_property("outer_cone_angle", 24.0)
                comp.set_editor_property("inner_cone_angle", 10.0)
            else:
                a = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, zz))
                comp = a.point_light_component
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            comp.set_editor_property("intensity", float(cd))
            comp.set_editor_property("attenuation_radius", float(radius))
            comp.set_editor_property("light_color", unreal.Color(r=int(255 * min(1.0, rgb[0])),
                                                                 g=int(255 * min(1.0, rgb[1])),
                                                                 b=int(255 * min(1.0, rgb[2])), a=255))
            comp.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + "light_" + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s failed: %s" % (label, e))
    log("lights: %d (movable, no shadows)" % n)


def spawn_texts(c):
    n = 0
    for label, text, x, y, zz, yaw, size, rgb in c.texts:
        a = EAS.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, zz),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))   # a TextRender faces +X at yaw 0
        comp = a.text_render
        for prop, val in (("text", text), ("world_size", float(size)),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER),
                          ("text_render_color", unreal.Color(r=int(255 * min(1.0, rgb[0])),
                                                             g=int(255 * min(1.0, rgb[1])),
                                                             b=int(255 * min(1.0, rgb[2])), a=255))):
            try:
                comp.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                log("text %s: %s not set (%s)" % (label, prop, e))
        if c.mat.get("text") is not None:
            comp.set_editor_property("text_material", c.mat["text"])
        comp.set_editor_property("cast_shadow", False)
        a.set_actor_label(P + "text_" + label)
        a.set_folder_path(FOLDER + "/Text")
        n += 1
    log("labels: %d" % n)


# ------------------------------------------------------------------ run
def measure_lot(clear, block, gx, gy):
    pts = [(gx, gy)] + [(gx + 2900.0 * math.cos(math.radians(a)), gy + 2900.0 * math.sin(math.radians(a)))
                        for a in range(0, 360, 45)]
    zs = [clear.ground(x, y) for x, y in pts]
    good = [z for z in zs if z is not None]
    if len(good) < 7:
        raise RuntimeError("only %d of 9 ground traces on the globe block hit anything" % len(good))
    good.sort()
    zm = good[len(good) // 2]
    if abs(zm - block["z"]) > 50.0:
        raise RuntimeError("the globe block's ground is z %.1f, but bayx_east_blocks.json says %.1f: has job 42 run?"
                           % (zm, block["z"]))
    if abs(zm - block["z"]) > 3.0:
        log("NOTE: the block's ground (z %.1f) is %.1f cm off bayx_east_blocks.json's %.1f (the plan's nominal "
            "heights; job 42's live run rewrites them): building on the measured ground" % (zm, zm - block["z"],
                                                                                           block["z"]))
    if good[-1] - good[0] > 6.0:
        raise RuntimeError("the globe block is not flat (traces %.1f..%.1f): not building on it"
                           % (good[0], good[-1]))
    log("block ground z %.2f (json %.2f; traces %s)" % (zm, block["z"], ", ".join("%.1f" % z for z in good)))
    return zm


def disc_strips(gx, gy, r, n=16):
    """Boxes (x0, x1, y0, y1) that together cover a disc, a little over (for checks and claims)."""
    out = []
    for i in range(n):
        y0, y1 = gy - r + 2 * r * i / n, gy - r + 2 * r * (i + 1) / n
        dy = min(abs(y0 - gy), abs(y1 - gy)) if not (y0 <= gy <= y1) else 0.0
        hw = math.sqrt(max(0.0, r * r - dy * dy))
        out.append((gx - hw, gx + hw, y0, y1))
    return out


def entry_box(gx, gy, face):
    """The vestibule, its steps and canopy, as an axis-aligned box (the entrance faces a compass side)."""
    f = math.radians(face)
    ux, uy = round(math.cos(f)), round(math.sin(f))
    u0, u1, hw = ENTRY_U0, ENTRY_U1 + 445.0, ENTRY_CW + 10.0
    xs = [gx + ux * u + -uy * v for u in (u0, u1) for v in (-hw, hw)]
    ys = [gy + uy * u + ux * v for u in (u0, u1) for v in (-hw, hw)]
    return min(xs), max(xs), min(ys), max(ys)


GLOBE_OUT = 30.0                                     # the ribs and their LED strips stand out to R + 20


def globe_boxes(gx, gy, face, lot, pt):
    """Boxes (x0, x1, y0, y1, z0, z1) the globe takes, to check and then claim: the plinth's strips (to the plinth's
    edge, from the lot to the top, as before); the sphere's own strips in 3 m height bands, each to the sphere's widest
    radius in that band plus the ribs (R + 30 at the equator, so nothing elevated out to 25 m slips under the plinth's
    radius), from the band where the sphere first passes the plinth's edge up over the crown lantern; and the
    entrance."""
    top = pt + ZC + R + 300.0
    out = [b + (lot + 0.5, top) for b in disc_strips(gx, gy, PLINTH[0][0] + 20.0, 32)]
    h = 0.0
    while h < ZC + R + 300.0:
        h1 = h + 300.0
        hz = min(max(ZC, h), h1)                         # the widest height in this band
        r = glass_r(hz) + GLOBE_OUT if hz <= ZC + R else 0.0
        if r > PLINTH[0][0] + 20.0:
            out += [b + (pt + h, pt + h1) for b in disc_strips(gx, gy, r, 32)]
        h = h1
    out.append(entry_box(gx, gy, face) + (lot + 0.5, pt + 500.0))   # the vestibule and canopy (the bands cover above)
    return out


def run():
    data = load_blocks()
    block = pick_block(data)
    log("globe block: %s (x %.0f..%.0f, y %.0f..%.0f), nearest the Neon District centre %s; json globe_block %s"
        % (block["name"], block["x0"], block["x1"], block["y0"], block["y1"], DP.DISTRICTS["neon"]["centre"],
           data.get("globe_block")))
    if data.get("globe_block") not in (None, block["name"]):
        log("NOTE: bayx_east_blocks.json names %s as the globe block; building on %s (nearest the centre, as job 69 "
            "says)" % (data.get("globe_block"), block["name"]))
    canal = data["canal"]["corridor"]
    gx, gy, side = site(block, canal)
    face = SIDE_AZ[side]
    if not (gy - PLAZA_R >= canal[3] or gy + PLAZA_R <= canal[2]):
        raise RuntimeError("the plaza circle would reach into the canal corridor: stopping")
    log("globe centre (%.0f, %.0f); plaza r %.0f, %.0f cm inside the %s block line on the canal side; entrance "
        "faces azimuth %.0f" % (gx, gy, PLAZA_R, PLAZA_EDGE, side, face))

    import city_clear as CC
    mine = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(mine), P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    lot = measure_lot(clear, block, gx, gy)
    sw = data["levels"]["sidewalk_top"] + (lot - block["z"])
    z = {"lot": lot, "field": max(lot + 1.0, sw + 0.5)}
    z["plaza"] = plaza_rings(z)[-1][2]
    z["pt"] = z["plaza"] + PLINTH[-1][1]
    log("heights: lot %.2f, paving %.2f, plaza %.2f, plinth top %.2f, globe centre %.2f, top %.2f"
        % (z["lot"], z["field"], z["plaza"], z["pt"], z["pt"] + ZC, z["pt"] + ZC + R))

    for i, (x0, x1, y0, y1) in enumerate(disc_strips(gx, gy, PLAZA_R)):
        if not clear.is_clear(x0, x1, y0, y1, lot + 0.5, lot + 400.0, margin=0.0, what="plaza strip %d" % i):
            raise RuntimeError("the plaza circle is not clear (see the skip line): nothing built")
    # the block's paving is a 1 cm layer: a tree or palm by the block line (its crown's box reaching over it, down to
    # the ground) doesn't stop it, so a re-run after the street life still paves the block
    why = clear.blocked_by(block["x0"], block["x1"], block["y0"], block["y1"], lot + 0.5, lot + 40.0, margin=0.0,
                           veg_ok=True)
    field_ok = why is None
    if not field_ok:
        clear.skipped += 1
        log("skip block paving (only the plaza is paved): blocked by %s" % why)
    z["base"] = z["field"] if field_ok else lot          # what the forecourt pieces stand on
    boxes = globe_boxes(gx, gy, face, lot, z["pt"])
    globe_ok = all(clear.is_clear(*b, margin=20.0, what="the globe") for b in boxes)
    mats = load_materials()
    skip, door_m = entrance_cells(face)
    meshes = {"disc": mesh_disc(), "tube": mesh_tube()}
    c = Ctx(Batch(), clear, mats, meshes, gx, gy, face, z)
    c.B.small[meshes["disc"]] = mesh_disc(16, "SM_Nglx_Disc16")
    side2 = next((sd for sd, v in sorted(block.get("faces", {}).items()) if "Avenue" in str(v) and sd != side), None)
    c.face2 = SIDE_AZ[side2] if side2 else face + 90.0
    if globe_ok:                                         # claimed first, so the plaza's palms keep off it
        for b in boxes:
            clear.claim(*b)
        c.globe = True
    build_paving(c, block, field_ok)
    build_plaza_life(c, block, side)
    if globe_ok:
        meshes["glass"] = mesh_glass(skip, face)
        fl = floors()
        build_plinth(c)
        build_globe(c, skip, door_m)
        build_entrance(c)
        build_lobby(c)
        build_core(c, fl)
        for k, h, rf in fl:
            rf_next = fl[k + 1][2] if k + 1 < len(fl) else rf
            build_club(c, k, h, rf, mesh_plate(k, rf), rf_next)
    else:
        log("the globe was NOT built (its footprint is blocked, see the skip line above); the plaza was")
    c.B.flush()
    spawn_lights(c)
    spawn_texts(c)
    if COUNT:
        log("counts: " + ", ".join("%s %d" % kv for kv in sorted(COUNT.items())))
    log("skipped %d spots that were not clear" % clear.skipped)


if unreal is not None:
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass
