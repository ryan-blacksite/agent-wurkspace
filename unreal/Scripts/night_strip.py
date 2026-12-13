"""night_strip: Night lights for the Strip and Neon District (job 334 of the office swarm).

SWARM.md job table, row 334, word for word:
"Night lights for the Strip and Neon District: string lights over patios, uplit palms and trees, lit pool
edges, lanterns, warm window glow on hangout spots" | label prefix `nl334x_` | folder `City/Night/Strip`.

SWARM.md, "Wonders and night lights (327-338, Dec 13): add-only", the part that binds this job, word for word:
"332-338 `night_<area>`: lights for the hangout spots in that area: festoon strings between posts or buildings
over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and water features,
lanterns on paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Area =
the districts in `district_plan.DISTRICTS` named in the row (downtown = `business`; ring 2 = arts, northwest,
uptown, neighborhoods, oldtown, sports, gardens, techpark, hillside, wellness; ring 3 = lakeside, campus,
estates, fashion, market, music, cinema, resort), plus the River Walk, marina and bay front, and the beach
clubs where the row says so. Lights cast no shadows, and each job places at most 150 real light actors; the
rest is emissive."

What it builds (label prefix nl334x_, folder City/Night/Strip; runtime-generated smooth meshes and existing
materials only, no text). Everything is found in the level at run time inside exactly two areas - the Strip
(outskirts_plan "south" district, cols A-D x rows S4-S6, boulevard centre y -48000) and the Neon District
(district_plan.NEON_PAD, x 24000..40000, y -10000..12000) - by scanning the instanced actors of the jobs that
built the hangout spots there (hang_strip hstx_, hang_neon hnex_, out_south osoux_, strip_life stl_,
bayx_east_towers bxet_). Nothing is copied from those scripts' coordinates, so a changed hangout layout is
picked up or safely skipped, never assumed:

- Festoon strings over patios and terraces: for every hangout deck found (hstx_/hnex_ deck instances), swags
  of warm bulbs (teal in the Neon District) between the deck's existing string-light poles where it has them,
  otherwise between new slim steel posts checked onto its corners. Each swag is built in thirds; a third that
  is not clear is skipped and logged, the rest still stand.
- Lanterns on paths: a line of dark bollard lanterns just outside the path-facing edge of each deck
  (toward the Strip boulevard / the Neon canal), spaced 2.7 m, each one ground-, water- and clearance-checked
  on its own. Where no deck edge faces the path, or the ground beside the deck is not the deck's own level
  (a roof edge, the canal bank), that bollard - or the whole line - is skipped and logged.
- Uplights at the foot of palms: one in-ground uplight puck (steel ring, emissive lens) beside every hangout
  planter palm on a hang_strip / hang_neon deck. The street and promenade palms of out_south, strip_life and
  bayx_east_life already have their own uplights, so they are deliberately not duplicated.
- Lit pool edges: emissive strips on the coping round every pool and fountain lake found (Strip fountain
  lakes and plaza/park fountains, hang_strip rooftop pools, bxet_ Neon hotel pools; short tangential blocks
  round round basins), segmented where a side is blocked.
- Warm window glow on hangout spots: a warm emissive LED strip tucked 1.2 cm under every back-bar shelf of
  the hangout bars (hang_strip / hang_neon), so the bottles read lit at night. The hotel and shop windows of
  the Strip and Neon District already carry lit panes from their own builders; those are not duplicated.
- Real light actors: shadowless warm point lights only where a deck, planter or pool has none within reach
  (checked against the level's existing PointLights), and never more than 120 in total - well under the
  150 cap. Everything else is emissive material. Where a hangout already lights itself (most do), this job
  adds no light actor at all.

Rules this script keeps:
- Additions only. It destroys only actors whose label starts with nl334x_, at the start of the run. It never
  moves, rotates, rescales, re-materials, hides or deletes any existing actor, and deletes no assets.
  Removes: nothing. Nothing is hidden, anywhere.
- Every piece is checked with city_clear.Clearance before it is placed (a tight box round the piece itself;
  margin 0 only for pieces that must sit against an existing surface - an under-shelf strip 1.2 cm below its
  shelf, a pool-edge strip on the coping - and a 35 cm exclusion margin for new festoon posts so a post never
  lands beside an existing pole, planter or palm), and claimed after. Anything not clear is skipped and
  logged. Every ground spot is also traced for open water and skipped when water is on top (the Neon pad's
  canal included; the pad sits inside city_clear's coarse bay-water rectangle, so the Clearance is made with
  allow_water=True as jobs 42-44 do, and the canal itself is kept out by the water trace and the ground-level
  guards), and everything stands on clear.ground(x, y), never on a guessed height. No two surfaces share a
  height over the same ground (strips sit on coping tops, pucks on decks, lenses on rings).
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part and material. No people, no
  real brands, no new names (this layer adds light, not signs), no browns (black steel, brushed steel, warm
  and teal emissive light).

Run in the live editor (PC session only, after jobs 36/88/268 on the Strip and 43/69/269 in the Neon District):
    py "Scripts/night_strip.py"
Log: night_strip.txt next to this script.

Photoreal pass (job 504, pass_night_strip): edits this script in place, same prefix nl334x_, same folder
City/Night/Strip. Every anchor, every piece's x/y and every real light actor stays where job 334 put it; only
the fixtures' detail and materials, the claim boxes, and the checks that kept a piece outside the job's area
change. Nothing hidden, no file moved, no people, no brands, no browns.
What changed:
  1. P1: three skip logs nested a single-quoted f-string inside a single-quoted f-string
     (f'... {p['bot']} ...'), which Unreal's Python 3.11 cannot parse, so the whole script failed before it
     ran. The values are hoisted out of the string (the planter, pool and fountain-lake ground guards).
  2. P1: materials and meshes are built before the old nl334x_ actors are destroyed, so a missing asset stops
     the run with the old build still standing (RULES checklist item 8).
  3. P1: festoon bulbs were bare spheres with no cable: string lights floating in the air. The sagging cable
     now runs anchor to anchor through the bulbs (still in the same clearance-checked thirds), and every bulb
     is a capped glass bulb in a steel socket. The swag's clearance box is its bulb span, not the anchors:
     with the anchor inside it, every swag between two newly built posts was blocked by this run's own post
     claims.
  4. P1: new pieces are now checked against the job's area rectangle itself (the 250 cm pad is gone), and the
     festoon post's claim covers its full base and finial (it was a 9 cm square round a 22 cm base).
  5. P2: the engine Cube, Cylinder and Sphere are gone. Every piece is a runtime-generated smooth mesh under
     /Game/City/Night/Strip (SM_NL334_*): a 24-side drum, a lathed sphere, a turned festoon post (bedded
     flange, tapered shaft, collar, finial), the festoon bulb, the bollard body, its glass head, its stepped
     cap, and unit profiles for the pool rail and the shelf channel.
  6. P2: the bollard lantern is a turned base and body, a glass head with a lit bulb inside and four cage bars,
     and a stepped drip cap; it was four stacked cylinders with a solid lit disc for a head.
  7. P2: the pool edge is an aluminium rail bedded on the coping with an inset lit strip (warm on the Strip,
     teal in the Neon District), butted round the basin; it was one glowing slab.
  8. P2: the shelf glow is a dark channel with an inset warm LED strip under the shelf; it was one glowing bar.
  9. P2: materials that read at night, all existing on main: M_Lifex_Wire for the cable, MI_SF_Glass for the
     lantern head, MI_SF_WarmStrip for the warm pool strip. None created.
 10. Cleanup: every ISM actor label carries its mesh name, so two parts with the same material can never
     share one label (Map Check duplicate-label warning), and actors are labelled before their instances are
     added, so a failure can never leave an unlabelled actor behind for the next run to miss.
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

P = "nl334x_"
FOLDER = "City/Night/Strip"
ASSETS = "/Game/City/Night/Strip"     # runtime-generated SM_NL334_* meshes (created in the editor, never saved here)

LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SFM = SF + "MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first (every path checked under unreal/Content on main). A key with
# no loadable path stops the run before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_b": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "lens": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_BulbWarm"],
    "pooledge_warm": [SFM + "MI_SF_WarmStrip", LX + "M_Lifex_BulbWarm"],
    "pooledge_teal": [SFM + "MI_SF_NeonCyan", SF + "M_SF_NeonCyan"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "black": [LX + "M_Lifex_Black", SFM + "MI_SF_Black"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "glass": [SFM + "MI_SF_Glass", RB + "M_RB_Glass", PL + "M_PLZ_Glow"],
}

# The two areas this job may build in (SWARM.md row 334): the Strip (south district) and the Neon District.
_south = OP.DISTRICTS["south"]
STRIP_RECT = (min(OP.ALL_COLS[c][0] for c in _south["cols"]), max(OP.ALL_COLS[c][1] for c in _south["cols"]),
              min(OP.ALL_ROWS[r][0] for r in _south["rows"]), max(OP.ALL_ROWS[r][1] for r in _south["rows"]))
NEON_RECT = tuple(float(v) for v in DP.NEON_PAD)
BLVD_Y = float(DP.DISTRICTS["strip"]["centre"][1])   # -48000, the Strip boulevard's centre line

LIGHT_MAX = 120        # real point-light actors this run may queue (the job cap is 150; most spots are emissive)
POST_H = 300.0         # new festoon post height
POST_EXCL = 35.0       # keep a new post this far clear of anything already standing (poles, planters, palms)
BULB_STEP = 48.0       # festoon bulb spacing along a swag
WIRE_R = 0.6           # festoon cable radius

LOG = []
COUNT = {}
M = {}
MESH = {}              # part key -> generated StaticMesh
PMESH = {}             # box size -> generated StaticMesh
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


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
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ runtime meshes (photoreal pass: no engine primitives)
FLIP = True      # triangle winding of the generated meshes (as hang_strip.py / street_life.py)


def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset ASSETS/name from raw triangles (street_life.py's recipe). Every triangle is turned to
    face away from centre_of(its centroid), and the caller need not care about winding."""
    path = ASSETS + "/" + name
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh " + path)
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
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar centred on the origin; rings [(z, radius)] bottom to top, seam vertices doubled for UVs,
    flat caps at both ends (street_life.py's)."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo) if zhi > zlo else 0.0))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]                       # top cap fan
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    zb, rb = rings[0]                        # bottom cap fan, reversed
    base = len(verts)
    verts.append((0.0, 0.0, zb - 0.02 * rb))
    uvs.append((0.5, 0.0))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rb * math.cos(a), rb * math.sin(a), zb))
        uvs.append((0.5 + 0.5 * math.cos(a), 0.0))
    for j in range(sides):
        tris.append((base, base + 1 + (j + 1) % sides, base + 1 + j))
    return verts, uvs, tris


def chamfer_box_data(sx, sy, sz, e):
    """A box sx x sy x sz centred on the origin with every edge chamfered by e (street_life.py's)."""
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e
    verts, uvs, tris = [], [], []

    def quad(ps):
        i = len(verts)
        verts.extend(ps)
        uvs.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
        tris.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    for s in (-1.0, 1.0):
        quad([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        quad([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        quad([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            quad([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])
            quad([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])
            quad([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                i = len(verts)
                verts.extend([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
                uvs.extend([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
                tris.append((i, i + 1, i + 2))
    return verts, uvs, tris


def box_mesh(sx, sy, sz):
    """The chamfered box at its real size, cached by rounded size: a unit profile stretched along one axis keeps
    its cross-section detail, while a 100 cm cube stretched to a 13 m deck would smear its edges."""
    e = min(2.2, 0.10 * min(sx, sy, sz))
    e = max(0.2, min(e, 0.45 * min(sx, sy, sz)))
    rx, ry, rz = max(1, round(sx)), max(1, round(sy)), max(1, round(sz))
    key = "b_%d_%d_%d" % (rx, ry, rz)
    if key not in PMESH:
        vs, uvs, ts = chamfer_box_data(rx, ry, rz, round(e, 1))
        PMESH[key] = build_mesh("SM_NL334_" + key, vs, uvs, ts, lambda c: (0.0, 0.0, 0.0))
        bump("custom_meshes")
    return PMESH[key]


def build_meshes():
    """Every fixture mesh, built once before the old actors are destroyed. Local units are centimetres."""
    zaxis = lambda c: (0.0, 0.0, c[2])          # noqa: E731
    MESH["drum"] = build_mesh("SM_NL334_Drum", *taper_data([(-50.0, 50.0), (50.0, 50.0)], 24), centre_of=zaxis)
    MESH["sphere"] = build_mesh("SM_NL334_Sphere", *taper_data(
        [(-50.0, 1.0), (-42.0, 26.0), (-28.0, 41.0), (-12.0, 49.0), (0.0, 50.0), (12.0, 49.0), (28.0, 41.0),
         (42.0, 26.0), (50.0, 1.0)], 20), centre_of=zaxis)
    MESH["post"] = build_mesh("SM_NL334_Post", *taper_data([
        (0.0, 11.0), (1.6, 11.0), (2.6, 8.0), (4.0, 5.2), (8.0, 4.2), (150.0, 3.6), (280.0, 3.2),
        (288.0, 3.0), (290.0, 4.8), (294.0, 4.2), (297.0, 2.4), (300.0, 1.2)], 16), centre_of=zaxis)
    MESH["bulb"] = build_mesh("SM_NL334_Bulb", *taper_data([
        (-9.0, 0.5), (-8.2, 1.8), (-6.6, 2.5), (-4.2, 2.6), (-1.8, 1.6), (-0.5, 0.9)], 12), centre_of=zaxis)
    MESH["boll_body"] = build_mesh("SM_NL334_BollardBody", *taper_data([
        (0.0, 8.0), (0.6, 10.0), (1.8, 10.0), (2.6, 8.2), (4.0, 5.6), (8.0, 4.8), (70.0, 4.4),
        (72.0, 5.6), (78.0, 6.0)], 16), centre_of=zaxis)
    MESH["boll_head"] = build_mesh("SM_NL334_BollardHead", *taper_data([
        (0.0, 6.2), (1.5, 7.0), (10.0, 7.0), (12.5, 6.2), (14.0, 5.0)], 16), centre_of=zaxis)
    MESH["boll_cap"] = build_mesh("SM_NL334_BollardCap", *taper_data([
        (0.0, 8.4), (1.0, 8.6), (2.6, 6.4), (3.6, 3.0), (4.0, 1.2)], 16), centre_of=zaxis)
    MESH["pool_rail"] = box_mesh(100.0, 10.0, 2.0)
    MESH["pool_glow"] = box_mesh(100.0, 5.0, 1.0)
    MESH["shelf_rail"] = box_mesh(100.0, 3.0, 1.0)
    MESH["shelf_glow"] = box_mesh(100.0, 2.0, 1.0)
    log("meshes: " + ", ".join(sorted(MESH)) + f" (+{len(PMESH)} chamfered box sizes)")


# ------------------------------------------------------------------ transforms and instancing (hang_strip pattern)
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    if mesh is None:
        raise RuntimeError("missing mesh for " + label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves an nl334x_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    try:
        base = mat.get_base_material()
        if base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "lens", "glass", "shelfglow", "pooledge", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus shadowless point lights. Sizes in cm."""

    def __init__(self):
        self.q = {}
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def part(self, label, mesh_key, mk, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0, pitch=0.0, roll=0.0):
        if mesh_key not in MESH:
            raise KeyError(f"mesh key {mesh_key!r} is not built")
        self._put(label, MESH[mesh_key], mk, xform(x, y, z, yaw, sx, sy, sz, pitch, roll))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A smooth drum centred on (x, y, z), `length` tall, radius `r` (the centred engine cylinder's place)."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, MESH["drum"], mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, MESH["sphere"], mk, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def wire(self, label, p0, p1, mk="wire", r=WIRE_R):
        """A straight cable segment from p0 to p1 (a drum turned onto the segment)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.cyl(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 ln, r, yaw=yaw, pitch=pitch)

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        """Queue a shadowless point light, unless the run's light budget is spent. Returns True if queued."""
        if len(self.lights) >= LIGHT_MAX:
            log(f"light budget reached ({LIGHT_MAX}): {label} stays emissive only")
            return False
        self.lights.append((label, x, y, z, intensity, radius, rgb))
        return True

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][2], kv[0][1].get_name())):
            ism_actor(f"{label}_{mk}_{mesh.get_name()}", mesh, M[mk], ts,
                      shadow=not any(w in mk for w in NO_SHADOW))
            n += len(ts)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} shadowless point lights queued")
        self.q, self.lights = {}, []


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


# ------------------------------------------------------------------ reading what is already built (read-only)
def rect_of(t, bb):
    """Footprint rect of one instance: centre, unit axes ex/ey, half extents hx/hy, bottom/top z.

    Corners are transformed the way city_clear.py does it. Pitched or sheared pieces return None (the
    decks, shelves, planters and pools this job attaches to are all flat)."""
    pts = []
    for ix, lx in enumerate((bb.min.x, bb.max.x)):
        for iy, ly in enumerate((bb.min.y, bb.max.y)):
            for iz, lz in enumerate((bb.min.z, bb.max.z)):
                p = t.transform_location(unreal.Vector(lx, ly, lz))
                pts.append(((ix, iy, iz), p))
    cx = sum(p.x for _, p in pts) / 8.0
    cy = sum(p.y for _, p in pts) / 8.0

    def avg(sel):
        q = [p for tag, p in pts if sel(tag)]
        return (sum(p.x for p in q) / len(q), sum(p.y for p in q) / len(q), sum(p.z for p in q) / len(q))

    ax0, ax1 = avg(lambda t: t[0] == 0), avg(lambda t: t[0] == 1)
    ay0, ay1 = avg(lambda t: t[1] == 0), avg(lambda t: t[1] == 1)
    vx = (ax1[0] - ax0[0], ax1[1] - ax0[1], ax1[2] - ax0[2])
    vy = (ay1[0] - ay0[0], ay1[1] - ay0[1], ay1[2] - ay0[2])
    lx = math.hypot(vx[0], vx[1])
    ly = math.hypot(vy[0], vy[1])
    if lx < 1.0 or ly < 1.0 or abs(vx[2]) > 0.04 * lx or abs(vy[2]) > 0.04 * ly:
        return None
    ex = (vx[0] / lx, vx[1] / lx)
    ey = (vy[0] / ly, vy[1] / ly)
    if abs(ex[0] * ey[0] + ex[1] * ey[1]) > 0.05:
        return None
    bot = min(p.z for _, p in pts)
    top = max(p.z for _, p in pts)
    if top - bot < 0.5:
        return None
    return {"cx": cx, "cy": cy, "ex": ex, "ey": ey, "hx": lx / 2.0, "hy": ly / 2.0, "bot": bot, "top": top}


def collect(prefixes, pred):
    """Every ISM instance whose actor label starts with one of `prefixes` and whose lower-cased label
    passes `pred`, as rects. Read-only: nothing in the level is touched."""
    out = []
    for a in ea.get_all_level_actors():
        lbl = a.get_actor_label()
        if not any(lbl.startswith(p) for p in prefixes):
            continue
        low = lbl.lower()
        if not pred(low):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            for i in range(c.get_instance_count()):
                r = rect_of(c.get_instance_transform(i, True), bb)
                if r is not None:
                    r["label"] = lbl
                    r["mesh"] = sm.get_name() or ""
                    out.append(r)
    return out


def dedupe(rects, centre_dist, top_diff):
    """Keep one rect per spot: largest first wins, a later rect at (nearly) the same centre and level loses."""
    keep = []
    for r in sorted(rects, key=lambda q: (-(q["hx"] * q["hy"]), q["cx"], q["cy"])):
        if any(math.hypot(r["cx"] - k["cx"], r["cy"] - k["cy"]) < centre_dist and abs(r["top"] - k["top"]) < top_diff
               for k in keep):
            continue
        keep.append(r)
    return sorted(keep, key=lambda q: (q["cx"], q["cy"]))


def existing_lights():
    """(x, y, z, label) of every PointLight already in the level, taken before this run builds anything."""
    out = []
    for a in ea.get_all_level_actors():
        if a.get_class().get_name() != "PointLight":
            continue
        p = a.get_actor_location()
        out.append((p.x, p.y, p.z, a.get_actor_label()))
    return out


# ------------------------------------------------------------------ small geometry / clearance helpers
def in_rect(x, y, rect, pad=0.0):
    return rect[0] - pad <= x <= rect[1] + pad and rect[2] - pad <= y <= rect[3] + pad


def in_area(x, y, pad=0.0):
    return in_rect(x, y, STRIP_RECT, pad) or in_rect(x, y, NEON_RECT, pad)


def is_neon(x, y, pad=0.0):
    return in_rect(x, y, NEON_RECT, pad)


def local_xy(r, x, y):
    dx, dy = x - r["cx"], y - r["cy"]
    return dx * r["ex"][0] + dy * r["ex"][1], dx * r["ey"][0] + dy * r["ey"][1]


def in_rect_lr(r, x, y, pad):
    du, dv = local_xy(r, x, y)
    return abs(du) <= r["hx"] + pad and abs(dv) <= r["hy"] + pad


def has_light_in(r, lights, pad, z0, z1):
    return any(z0 <= z <= z1 and in_rect_lr(r, x, y, pad) for x, y, z, _ in lights)


def aabb_half(ex, ey, hx, hy):
    return (abs(ex[0]) * hx + abs(ey[0]) * hy, abs(ex[1]) * hx + abs(ey[1]) * hy)


def clear_rot(clear, cx, cy, ex, ey, hx, hy, z0, z1, margin, what):
    ahx, ahy = aabb_half(ex, ey, hx, hy)
    return clear.is_clear(cx - ahx, cx + ahx, cy - ahy, cy + ahy, z0, z1, margin=margin, what=what)


def claim_rot(clear, cx, cy, ex, ey, hx, hy, z0, z1):
    ahx, ahy = aabb_half(ex, ey, hx, hy)
    clear.claim(cx - ahx, cx + ahx, cy - ahy, cy + ahy, z0, z1)


def no_open_water(clear, x, y, gz, what):
    """Reject a spot whose top surface is open water. The trace starts just above the local ground, never
    from the sky, and passes [] for actors to ignore (RULES.md checklist item 3)."""
    r = unreal.SystemLibrary.line_trace_single(
        clear.world, unreal.Vector(x, y, gz + 1200.0), unreal.Vector(x, y, gz - 600.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return True
    t = h.to_tuple()
    if not t[0]:
        return True
    a = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else None
    lbl = (a.get_actor_label() if a is not None else "").lower()
    if "water" in lbl:
        log(f"skip {what}: open water under the spot ({lbl})")
        return False
    return True


# ------------------------------------------------------------------ festoon strings over the hangout decks
def swag(b, clear, anchors, tag, neon):
    """Bulbs on a sagging line between two anchor tops, in three clearance-checked thirds.

    Photoreal pass: the cable itself is built through the bulbs (it was missing, so the bulbs floated),
    and each bulb is a capped glass bulb in a steel socket. Every bulb keeps its place."""
    (x0, y0, z0), (x1, y1, z1) = anchors
    dist = math.hypot(x1 - x0, y1 - y0)
    nb = max(2, int(dist / BULB_STEP))
    sag_max = min(90.0, dist * 0.045)
    chunks = [[], [], []]
    for i in range(1, nb):
        t = i / float(nb)
        sag = math.sin(math.pi * t) * sag_max
        chunks[min(2, int(t * 3.0))].append((i, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag))
    built = 0
    prev = (x0, y0, z0)
    for ci, chunk in enumerate(chunks):
        if not chunk:
            continue
        pts = [(p[1], p[2], p[3]) for p in chunk]
        path = ([prev] if prev is not None else []) + pts + ([(x1, y1, z1)] if ci == 2 else [])
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        zs = [q[2] for q in pts]
        what = f"{tag} festoon swag at ({(x0 + x1) / 2.0:.0f},{(y0 + y1) / 2.0:.0f})"
        # The anchors themselves are left out of the box: a post or pole is already there (and claimed), and
        # the short lead from it to the first bulb ties onto it by design. Before this pass the anchor was in
        # the box, so every swag between two newly built posts was blocked by the run's own post claims.
        if not clear.is_clear(min(xs) - 9.5, max(xs) + 9.5, min(ys) - 9.5, max(ys) + 9.5,
                               min(zs) - 9.5, max(zs) + 9.5, margin=6.0, what=what):
            prev = None
            continue
        for q0, q1 in zip(path[:-1], path[1:]):
            b.wire("festoon_wire", q0, q1)
        for i, px, py, pz in chunk:
            mk = "pooledge_teal" if neon else ("bulb_b" if i % 3 == 0 else "bulb")
            b.part("festoon_bulb", "bulb", mk, px, py, pz)
            b.cyl("festoon_socket", "black", px, py, pz + 1.4, 4.0, 1.5)
            bump("festoon bulbs")
        clear.claim(min(xs) - 9.5, max(xs) + 9.5, min(ys) - 9.5, max(ys) + 9.5, min(zs) - 9.5, max(zs) + 9.5)
        prev = pts[-1]
        built += 1
    if built:
        bump("festoon swags")
    return built


def bollard(b, clear, x, y, gz, what):
    """One dark bollard lantern: turned base and body, glass head with a lit bulb and cage bars, stepped cap.
    Checked and claimed as one piece."""
    if not clear.is_clear(x - 10.0, x + 10.0, y - 10.0, y + 10.0, gz, gz + 96.0, margin=10.0, what=what):
        return False
    b.part("bollard_body", "boll_body", "black", x, y, gz)
    b.part("bollard_head", "boll_head", "glass", x, y, gz + 77.9)
    b.ell("bollard_bulb", "lens", x, y, gz + 85.0, 2.2, 2.2, 2.6)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        b.cyl("bollard_cage", "steel", x + 8.0 * math.cos(a), y + 8.0 * math.sin(a), gz + 85.0, 13.0, 0.5)
    b.part("bollard_cap", "boll_cap", "steel", x, y, gz + 91.8)
    clear.claim(x - 10.0, x + 10.0, y - 10.0, y + 10.0, gz, gz + 96.0)
    bump("bollard lanterns")
    return True


def build_decks(b, clear, lights):
    decks = [r for r in collect(("hstx_", "hnex_"), lambda l: "deck" in l)
             if min(r["hx"], r["hy"]) >= 280.0 and max(r["hx"], r["hy"]) >= 550.0
             and r["top"] - r["bot"] <= 30.0 and in_area(r["cx"], r["cy"])]
    # A deck and its own edge strip (job 269's deck_edge) share a centre: keep the higher top, the real deck.
    kept = []
    for r in sorted(decks, key=lambda q: (-q["top"], -(q["hx"] * q["hy"]))):
        if any(math.hypot(r["cx"] - k["cx"], r["cy"] - k["cy"]) < 150.0 and abs(r["top"] - k["top"]) < 40.0
               for k in kept):
            continue
        kept.append(r)
    decks = sorted(kept, key=lambda q: (q["cx"], q["cy"]))
    poles = [r for r in collect(("hstx_",), lambda l: "lightpole" in l)
             if r["top"] - r["bot"] >= 180.0 and max(r["hx"], r["hy"]) <= 20.0]
    log(f"hangout decks found: {len(decks)}; existing string-light poles: {len(poles)}")
    bump("decks found", len(decks))

    for idx, d in enumerate(decks):
        tag = f"deck{idx}"
        cx, cy, top = d["cx"], d["cy"], d["top"]
        ex, ey, hx, hy = d["ex"], d["ey"], d["hx"], d["hy"]
        neon = is_neon(cx, cy)

        # Anchors: this deck's own string-light poles if it has them, else new posts on its corners.
        anchors = []
        for pl in poles:
            if in_rect_lr(d, pl["cx"], pl["cy"], 90.0) and 180.0 <= pl["top"] - top <= 520.0:
                if all(math.hypot(pl["cx"] - ax, pl["cy"] - ay) >= 70.0 for ax, ay, _ in anchors):
                    anchors.append((pl["cx"], pl["cy"], pl["top"] - 12.0))
        if len(anchors) < 2:
            for sx in (1.0, -1.0):
                for sy in (1.0, -1.0):
                    px = cx + ex[0] * sx * (hx - 55.0) + ey[0] * sy * (hy - 55.0)
                    py = cy + ex[1] * sx * (hx - 55.0) + ey[1] * sy * (hy - 55.0)
                    what = f"{tag} festoon post at ({px:.0f},{py:.0f})"
                    if not in_area(px, py):
                        log(f"skip {what}: outside the job's area")
                        continue
                    gz = clear.ground(px, py)
                    if gz is None:
                        log(f"skip {what}: no ground")
                        continue
                    if abs(gz - top) > 25.0:
                        log(f"skip {what}: ground at {gz:.0f}, deck top {top:.0f}")
                        continue
                    if not no_open_water(clear, px, py, gz, what):
                        continue
                    if not clear.is_clear(px - 9.0, px + 9.0, py - 9.0, py + 9.0, gz, gz + POST_H + 4.0,
                                           margin=POST_EXCL, what=what):
                        continue
                    b.part("festoon_post", "post", "steel", px, py, gz)
                    b.ell("festoon_finial", "lens", px, py, gz + POST_H + 1.0, 2.2, 2.2, 2.2)
                    clear.claim(px - 11.0, px + 11.0, py - 11.0, py + 11.0, gz, gz + POST_H + 4.0)
                    anchors.append((px, py, gz + POST_H))
                    bump("festoon posts")
        if len(anchors) >= 2:
            anchors.sort(key=lambda a: math.atan2(a[1] - cy, a[0] - cx))
            pairs = [(anchors[i], anchors[(i + 1) % len(anchors)]) for i in range(len(anchors))]
            if len(anchors) == 2:
                pairs = [(anchors[0], anchors[1])]
            got = 0
            for a0, a1 in pairs:
                dist = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
                if dist < 350.0 or dist > 2400.0:
                    log(f"skip {tag} festoon swag: anchors {dist:.0f} cm apart (outside 350..2400)")
                    continue
                got += swag(b, clear, (a0, a1), tag, neon)
            if got:
                bump("decks with festoon")

        # Bollard lanterns along the deck edge that faces the path (the boulevard / the canal).
        if neon:
            tdir = (0.0, -1.0) if cy > 0.0 else (0.0, 1.0)   # toward the canal centre line y=0
        else:
            tdir = (0.0, -1.0) if cy > BLVD_Y else (0.0, 1.0)
        edges = [(ex, hx, ey, hy), ((-ex[0], -ex[1]), hx, (-ey[0], -ey[1]), hy),
                 (ey, hy, ex, hx), ((-ey[0], -ey[1]), hy, (-ex[0], -ex[1]), hx)]
        normal, off_half, axis, line_half = max(edges, key=lambda e: e[0][0] * tdir[0] + e[0][1] * tdir[1])
        facing = normal[0] * tdir[0] + normal[1] * tdir[1]
        if facing < 0.7:
            log(f"{tag}: no deck edge faces the path (best {facing:.2f}): bollard lanterns skipped")
        else:
            lx = cx + normal[0] * (off_half + 75.0)
            ly = cy + normal[1] * (off_half + 75.0)
            s = -(line_half - 90.0)
            while s <= line_half - 90.0 + 1.0:
                px, py = lx + axis[0] * s, ly + axis[1] * s
                what = f"{tag} bollard lantern at ({px:.0f},{py:.0f})"
                if not in_area(px, py):
                    log(f"skip {what}: outside the job's area")
                else:
                    gz = clear.ground(px, py)
                    if gz is None:
                        log(f"skip {what}: no ground")
                    elif abs(gz - top) > 90.0:
                        log(f"skip {what}: ground at {gz:.0f}, {abs(gz - top):.0f} cm off the deck top {top:.0f}")
                    elif no_open_water(clear, px, py, gz, what):
                        bollard(b, clear, px, py, gz, what)
                s += 270.0

        # One warm light for the deck itself, only if the hangout builder left it dark.
        if not has_light_in(d, lights, 150.0, top - 100.0, top + 700.0):
            if b.light(f"{tag}_warm", cx, cy, top + 280.0, 1700.0, 1500.0):
                bump("deck lights")
        log(f"deck {tag} at ({cx:.0f},{cy:.0f}) top {top:.0f}: {len(anchors)} festoon anchors")


# ------------------------------------------------------------------ uplights at the hangout planter palms
def build_uplights(b, clear, lights):
    planters = [r for r in collect(("hstx_", "hnex_"), lambda l: "planter" in l)
                if r["top"] - r["bot"] >= 25.0 and 28.0 <= r["hx"] <= 95.0 and 28.0 <= r["hy"] <= 95.0
                and in_area(r["cx"], r["cy"])]
    planters = dedupe(planters, 60.0, 40.0)
    log(f"hangout planter palms found: {len(planters)}")
    corners = ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0))
    for i, p in enumerate(planters):
        sx, sy = corners[i % 4]
        px = p["cx"] + p["ex"][0] * sx * (p["hx"] + 27.0) + p["ey"][0] * sy * (p["hy"] + 27.0)
        py = p["cy"] + p["ex"][1] * sx * (p["hx"] + 27.0) + p["ey"][1] * sy * (p["hy"] + 27.0)
        what = f"palm uplight at ({px:.0f},{py:.0f})"
        if not in_area(px, py):
            log(f"skip {what}: outside the job's area")
            continue
        gz = clear.ground(px, py)
        if gz is None:
            log(f"skip {what}: no ground")
            continue
        if abs(gz - p["bot"]) > 50.0:
            log(f"skip {what}: ground at {gz:.0f}, planter base {p['bot']:.0f}")
            continue
        if not no_open_water(clear, px, py, gz, what):
            continue
        if not clear.is_clear(px - 15.0, px + 15.0, py - 15.0, py + 15.0, gz, gz + 6.0,
                               margin=0.0, what=what):
            continue
        b.cyl("uplight_rim", "steel", px, py, gz + 1.2, 2.4, 14.0)
        b.ell("uplight_lens", "lens", px, py, gz + 2.0, 11.0, 11.0, 1.5)
        clear.claim(px - 15.0, px + 15.0, py - 15.0, py + 15.0, gz, gz + 6.0)
        bump("palm uplights")
        if i % 4 == 0 and not any(math.hypot(p["cx"] - lx, p["cy"] - ly) < 260.0 and abs(lz - (p["bot"] + 130.0)) < 400.0
                                  for lx, ly, lz, _ in lights):
            if b.light(f"palmup{i}", p["cx"], p["cy"], p["bot"] + 130.0, 320.0, 650.0):
                bump("uplight lights")


# ------------------------------------------------------------------ lit edges on pools and fountain lakes
def build_pools(b, clear, lights):
    pools = [r for r in collect(("osoux_", "stl_", "hstx_", "bxet_"),
                                lambda l: "water" in l and ("pool" in l or "lake" in l or "_pf_" in l or "_fb_" in l))
             if min(r["hx"], r["hy"]) >= 65.0 and max(r["hx"], r["hy"]) <= 4200.0
             and r["top"] - r["bot"] <= 70.0 and in_area(r["cx"], r["cy"])]
    pools = dedupe(pools, 90.0, 40.0)
    log(f"pools and fountain lakes found: {len(pools)}")
    bump("pools found", len(pools))

    for idx, p in enumerate(pools):
        tag = f"pool{idx}"
        cx, cy, ex, ey, hx, hy = p["cx"], p["cy"], p["ex"], p["ey"], p["hx"], p["hy"]
        mk = "pooledge_teal" if is_neon(cx, cy) else "pooledge_warm"
        round_pool = "cyl" in p["mesh"].lower() and abs(hx - hy) <= max(20.0, 0.08 * max(hx, hy))
        if round_pool:
            r = (hx + hy) / 2.0
            for k in range(8):
                a = math.radians(22.5 + 45.0 * k)
                px, py = cx + (r + 20.0) * math.cos(a), cy + (r + 20.0) * math.sin(a)
                what = f"{tag} pool edge block at ({px:.0f},{py:.0f})"
                if not in_area(px, py):
                    log(f"skip {what}: outside the job's area")
                    continue
                gz = clear.ground(px, py)
                if gz is None:
                    log(f"skip {what}: no ground")
                    continue
                if abs(gz - p["bot"]) > 140.0:
                    log(f"skip {what}: ground at {gz:.0f}, pool base {p['bot']:.0f}")
                    continue
                if not no_open_water(clear, px, py, gz, what):
                    continue
                if not clear.is_clear(px - 26.0, px + 26.0, py - 26.0, py + 26.0, gz, gz + 3.0,
                                       margin=0.0, what=what):
                    continue
                yaw = math.degrees(a) + 90.0
                b.part("pool_edge_rail", "pool_rail", "black", px, py, gz + 1.0, yaw=yaw, sx=0.46)
                b.part("pool_edge_glow", "pool_glow", mk, px, py, gz + 1.8, yaw=yaw, sx=0.42)
                clear.claim(px - 26.0, px + 26.0, py - 26.0, py + 26.0, gz, gz + 3.0)
                bump("pool edge blocks")
        else:
            sides = []
            for sgn in (1.0, -1.0):
                sides.append((ex, (cx + ey[0] * sgn * (hy + 22.0), cy + ey[1] * sgn * (hy + 22.0)),
                              ey, 2.0 * hx - 24.0))
                sides.append((ey, (cx + ex[0] * sgn * (hx + 22.0), cy + ex[1] * sgn * (hx + 22.0)),
                              ex, 2.0 * hy - 24.0))
            for axis, (mx, my), perp, length in sides:
                if length < 120.0:
                    continue
                what = f"{tag} pool edge strip at ({mx:.0f},{my:.0f})"
                if not in_area(mx, my):
                    log(f"skip {what}: outside the job's area")
                    continue
                gz = clear.ground(mx, my)
                if gz is None:
                    log(f"skip {what}: no ground")
                    continue
                if abs(gz - p["top"]) > 160.0:
                    log(f"skip {what}: ground at {gz:.0f}, water top {p['top']:.0f}")
                    continue
                flat = True
                for tt in (-0.25, 0.25):
                    gq = clear.ground(mx + axis[0] * tt * length, my + axis[1] * tt * length)
                    if gq is None or abs(gq - gz) > 15.0:
                        flat = False
                if not flat:
                    log(f"skip {what}: the coping beside the water is not level along this side")
                    continue
                if length > 2400.0:
                    segs = [(-length / 4.0, (length - 4.0) / 2.0), (length / 4.0, (length - 4.0) / 2.0)]
                else:
                    segs = [(0.0, length)]
                yaw = math.degrees(math.atan2(axis[1], axis[0]))
                for off, seglen in segs:
                    px, py = mx + axis[0] * off, my + axis[1] * off
                    if not in_area(px, py):
                        log(f"skip {what}: outside the job's area")
                        continue
                    if not no_open_water(clear, px, py, gz, what):
                        continue
                    if not clear_rot(clear, px, py, axis, perp, seglen / 2.0, 5.0, gz, gz + 2.5, 0.0, what):
                        continue
                    b.part("pool_edge_rail", "pool_rail", "black", px, py, gz + 1.0, yaw=yaw, sx=seglen / 100.0)
                    b.part("pool_edge_glow", "pool_glow", mk, px, py, gz + 1.8, yaw=yaw,
                           sx=max(0.02, (seglen - 4.0) / 100.0))
                    claim_rot(clear, px, py, axis, perp, seglen / 2.0, 5.0, gz, gz + 2.5)
                    bump("pool edge strips")

        if not has_light_in(p, lights, 150.0, p["bot"] - 100.0, p["top"] + 900.0):
            if b.light(f"{tag}_cool", cx, cy, p["top"] + 160.0, 650.0, 1150.0, (195, 228, 255)):
                bump("pool lights")
        log(f"pool {tag} ({p['label']}) at ({cx:.0f},{cy:.0f}) water top {p['top']:.0f}")


# ------------------------------------------------------------------ warm glow under the hangout back bars
def build_shelves(b, clear):
    shelves = [r for r in collect(("hstx_", "hnex_"), lambda l: "shelf" in l)
               if max(r["hx"], r["hy"]) >= 140.0 and 7.0 <= min(r["hx"], r["hy"]) <= 45.0
               and r["top"] - r["bot"] <= 8.0 and in_area(r["cx"], r["cy"])]
    shelves = dedupe(shelves, 40.0, 25.0)
    log(f"back-bar shelves found: {len(shelves)}")
    for s in shelves:
        length = 2.0 * s["hx"] - 24.0            # the shelf's long axis is its local x (ex)
        if length < 60.0:
            log(f"skip shelf glow strip at ({s['cx']:.0f},{s['cy']:.0f}): shelf is not long in its local x")
            continue
        width = max(2.0, min(6.0, 2.0 * s["hy"] * 0.28))
        what = f"shelf glow strip at ({s['cx']:.0f},{s['cy']:.0f})"
        if not clear_rot(clear, s["cx"], s["cy"], s["ex"], s["ey"], length / 2.0, width / 2.0,
                         s["bot"] - 3.0, s["bot"] - 1.2, 0.0, what):
            continue
        yaw = math.degrees(math.atan2(s["ex"][1], s["ex"][0]))
        b.part("shelf_rail", "shelf_rail", "black", s["cx"], s["cy"], s["bot"] - 1.8, yaw=yaw,
               sx=length / 100.0, sy=width / 3.0)
        b.part("shelf_glow", "shelf_glow", "shelfglow", s["cx"], s["cy"], s["bot"] - 2.5, yaw=yaw,
               sx=length / 100.0, sy=width / 3.0)
        claim_rot(clear, s["cx"], s["cy"], s["ex"], s["ey"], length / 2.0, width / 2.0,
                  s["bot"] - 3.0, s["bot"] - 1.2)
        bump("shelf glow strips")


# ------------------------------------------------------------------ run
def phase(name, fn):
    try:
        fn()
    except Exception as ex:  # noqa: BLE001
        log(f"FAILED phase {name}: {ex}\n{traceback.format_exc()[-1200:]}")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    build_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    log(f"areas: Strip {STRIP_RECT}, Neon District {NEON_RECT} (boulevard centre y {BLVD_Y:.0f})")

    # allow_water=True: the whole Neon pad stands inside city_clear's coarse bay-water rectangle (jobs
    # 42-44 do the same); the canal and every real water surface are still kept out by the per-spot
    # water trace and ground-level guards in the builders above.
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    lights = existing_lights()
    log(f"existing point lights in the level: {len(lights)}")

    b = Batch()
    phase("decks", lambda: build_decks(b, clear, lights))
    phase("uplights", lambda: build_uplights(b, clear, lights))
    phase("pools", lambda: build_pools(b, clear, lights))
    phase("shelves", lambda: build_shelves(b, clear))

    n_lights = len(b.lights)
    b.flush()
    log(f"point lights placed by this run: {n_lights} (cap {LIGHT_MAX} of the 150 the job allows); "
        f"spots skipped by the clear check: {clear.skipped}")
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
