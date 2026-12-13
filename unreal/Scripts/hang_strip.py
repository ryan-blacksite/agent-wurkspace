"""hang_strip: The Strip nightlife (Vegas) hangout layer (job 268 of the office swarm).

SWARM.md job table, row 268, word for word:
"Hangout layer (add-only): The Strip nightlife (Vegas): club entries with rope lines, neon bar fronts, rooftop pool clubs on the hotels, lounge patios"

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", word for word (the part that binds this job):
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn out.
Rules for every hangout job: Additions only. Destroy only your own prefix first. Never destroy, move or hide another
job's actors. Find space with city_clear.Clearance(own_prefix="<prefix>"): empty lots, plaza edges, wide sidewalks
(keep at least 3 m of clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the
tram line and the River Walk walkways. A district with no room logs that and ends cleanly. Each place is somewhere
you'd want to sit and talk: seating clusters (lounge sofas, bar stools at a counter, dining tables), a bar with a
back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits), shade (umbrellas, pergolas,
awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit name sign with an invented
name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no people, no real brands,
no browns on facades. Roofs (Athens-style views): find them with a downward trace the way city_rooftops.py does. Use
a flat free roof at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (rtopx_), cranes, helipads and
hatches, and put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area). Mix the
looks by district theme: Dubai (gold, glass, infinity edges), Vegas (neon, marquees, pool clubs), Miami (pastel,
palms, cabanas), upscale Chicago (dark glass, brass, lounges), Rodeo Drive (palm boutiques), Hawaii (thatch, tiki
torches, sand). Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a
water or skyline view."

What it builds (label prefix hstx_, folder City/Hangout/Strip; runtime-generated chamfered boxes and
tapered rounds (SM_HSTX_* meshes in /Game/City/Hangout/Strip, built the street_life.py / city_rooftops.py
way) with existing materials only, nothing hidden, nothing removed but its own hstx_ actors).
All inside the south district (outskirts_plan "south": cols
A-D, rows S4/S5), on the boulevard frontages (the cross street between S4 and S5,
y -49500..-46500), never on the arena blocks (D-S4, D-S5) or the theater block (B-S5):
- Ground places (7 candidates): two club entries with rope lines and stanchions, three
  neon bar fronts with patio seating, two lounge patios with fire pits and pergolas. Each
  stands on its own stone deck on a forecourt inside the block line (never on the road,
  never on a crossing, 2200 cm clear of every avenue junction), keeping the sidewalks'
  walking width untouched.
- Roof places (2): rooftop pool clubs on two osoux_ hotel roofs (Vegas pool clubs: a
  rimmed pool with coping, a deck bar, daybeds and cabanas, palms in
  planters, a glass rail round the deck edge, a lit name sign). Roofs are found at run
  time with a downward trace the way city_rooftops.py does: a flat osoux_ slab at least
  12 m x 12 m and at least 15 m above the street, 4 m clear of rtopx_ plant, cranes,
  helipads and hatches (checked through Clearance at roof level with a 4 m margin).

Rules this script keeps:
- Additions only. Destroys only actors whose label starts with hstx_, and nothing else.
  It never moves, hides, rescales, re-materials or edits any existing actor, and deletes
  no assets. Removes: nothing. Nothing is hidden.
- Every footprint is checked with city_clear.Clearance before anything is placed and
  claimed after; a spot that is not clear is skipped and logged. Open water (fountain
  lakes, pools) reads as ground to Clearance, so every ground spot is also traced for a
  water-labelled surface and skipped when one is on top. Everything stands on
  clear.ground(x, y), never on a guessed height. No two surfaces share a height over the
  same ground (deck tops sit above the ground, water below coping, trims above paving).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part). Point
  lights are few (one per place at most), warm, and never cast shadows. Invented names
  only, no real brands, no people. No browns on facades (whites, pale stone, black metal,
  brass, glass, neon glow).

Run in the live editor (PC session only, after jobs 34 out_roads, 36 out_south and 88
strip_life):
    py "Scripts/hang_strip.py"
Log: hang_strip.txt next to this script.

Photoreal pass 481 (Dec 13, a different-family worker; edits this script in place, same hstx_ prefix,
same folder, same places found the same way): every engine cube, cylinder and sphere is now a
runtime-generated mesh at its real size (chamfered boxes cached by size; 24-sided drums and cones and a
20-sided sphere with both end caps, centred where the engine shapes were centred), so nothing stretches a
100 cm primitive; glass no longer casts shadows; each place builds into its own Batch, merged only when
it succeeds. Fixes for pieces that were plainly floating or wrong, all logged in the hand-in: the lounge
wall sign and the roof-club sign hung in air with their lettering below the panel (both now on posts,
lettering on the panel face, neon strip moved to the panel's top edge); the club ENTRY lettering hung
below its lintel (now on a sign panel carried by the portal posts); bar stools floated 1 cm under their
seats and dining-chair backs stood on the table side of the seat (now outward, on legs); the north-side
neon bar had its back-bar on the street side and its stools behind the counter (bar_counter now mirrors
by face); festoon bulbs and the rope queue floated as dotted bead chains with no wire/rope between them
(now pitched segments along the sag curve, meeting the bulbs); the roof daybeds floated 4 cm and their
cabana posts 20 cm (both now stand on the deck) and a festoon pole speared the west daybed (the roof
strings now stand at hy 600, clear of the daybeds, pool coping and sign); the pool's east/west walls and
copings overlapped the north/south ones at the corners with coplanar tops (now butted edge to edge); the glass rail's corner
posts were doubled by two sides and its top rails crossed at the corners (posts deduped, tops butted,
rail inset 10 cm onto the deck); neon strips floated 1 cm off the pylon faces (now butted, moved to the
panel edges, lettering fitted to the panel width and set 1.5 cm off the face); the flat disc umbrella
canopies are now cones, the box bottles are round with necks, the bar fronts carry steel fins and a lit
strip, the planters stone cap strips, and the bar, dining and coffee tables carry glassware. Moves, logged: in the lounge patios one planter shifts west clear of the pergola post and the
other shifts east clear of the new sign posts; the roof-flat recheck now tests the deck's real rectangle
(900 x 700 half-extents, not a 900 square) at 25 cm tolerance. No browns, no people.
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

P = "hstx_"
FOLDER = "City/Hangout/Strip"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "deck": [PL + "M_PLZ_Concrete", SF + "MI_SF_Concrete"],
    "trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "dark": [PL + "M_PLZ_Black", SF + "MI_SF_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_Black"],
    "steel": [PL + "M_PLZ_Steel", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold", SG + "M_SGN_GlowWarm"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "warmglass": [SH + "M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "cabinet": [SG + "M_SGN_PanelWhite", SG + "M_SGN_Panel"],
    "screen": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "bark": [LX + "M_Lifex_Bark", SH + "M_SHOP_Trunk"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "leaf_b": [LX + "M_Lifex_LeafB", SH + "M_SHOP_LeafA"],
    "soil": [SH + "M_SHOP_Soil"],
    "awning": [SF + "MI_SF_AwningRed", SF + "MI_SF_AwningTerra"],
    "awning_b": [SF + "MI_SF_AwningCream", SF + "MI_SF_AwningTerra"],
    "cloth": [SF + "MI_SF_ClothA", SF + "MI_SF_ClothB"],
    "cloth_b": [SF + "MI_SF_ClothC", SF + "MI_SF_ClothD"],
    "fire": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbAmber"],
}

# Invented names only (never a real business). Fresh names, not job 36's or 88's.
NAMES = {
    "club_n": "VELVET MIRAGE",
    "club_s": "NOCTURNE PALMS",
    "bar_n": "The Gilded Flamingo",
    "bar_s": "Neon Oasis",
    "bar_a": "Casa Noche",
    "lounge_n": "Solstice Terrace",
    "lounge_s": "The Brass Moon",
    "roof_a": "LUMIERE SKY POOL",
    "roof_b": "Club Azure Sky",
}

LOG = []
COUNT = {}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

ASSETS = "/Game/City/Hangout/Strip"      # runtime-generated SM_HSTX_* meshes live here (created in the editor, never saved by this script)

BLVD_Y0, BLVD_Y1 = OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0]  # -49500..-46500
AVE_X = [(-19330.0, -16330.0), (-31330.0, -28330.0),
         (-43330.0, -40330.0), (-55330.0, -52330.0)]  # avenue x-ranges, carried south
JX_KEEP = 1500.0            # nothing within this of an avenue edge (junctions stay clear)
GRADE = 60.0                # most ground rise under one place, or it is skipped
MARGIN = 50.0
ROOF_MARGIN = 400.0         # 4 m clear of roof plant, cranes, helipads, hatches
ROOF_MIN_UP = 1500.0        # roof at least 15 m above the street
FACE_YAW = {1: 90.0, -1: -90.0}  # TextRender yaw facing +y / -y (its front is local +x)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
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


# ------------------------------------------------------------------ runtime meshes (photoreal pass: no engine primitives)
FLIP = True
PMESH = {}          # rounded box size -> chamfered box mesh at its real size
MESH = {}           # "drum" / "cone" / "sphere": centred tapered rounds, 100 cm across and tall


def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset ASSETS/name from raw triangles (street_life.py's recipe). Every triangle is turned to
    face away from centre_of(its centroid), and the caller need not care about winding."""
    path = ASSETS + "/" + name
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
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
            quad([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * c)])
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
    """The chamfered box at its real size, cached by rounded size: a 100 cm cube stretched to a 13 m deck would
    smear its edges and its material. Sizes round to whole centimetres (under half a centimetre of edge shift)."""
    e = min(2.2, 0.10 * min(sx, sy, sz))
    e = max(0.2, min(e, 0.45 * min(sx, sy, sz)))
    rx, ry, rz = max(1, round(sx)), max(1, round(sy)), max(1, round(sz))
    key = "b_%d_%d_%d" % (rx, ry, rz)
    if key not in PMESH:
        vs, uvs, ts = chamfer_box_data(rx, ry, rz, round(e, 1))
        PMESH[key] = build_mesh("SM_HSTX_" + key, vs, uvs, ts, lambda c: (0.0, 0.0, 0.0))
        bump("custom_meshes")
    return PMESH[key]


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar centred on the origin; rings [(z, radius)] bottom to top, seam vertices doubled for UVs,
    flat caps at both ends (street_life.py's, caps both sides so rod ends are never open)."""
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


def make_meshes():
    """The three centred rounds every cylinder, rod, cone and ellipsoid instance scales (100 cm across, 100 tall,
    centred on the origin exactly where the engine shapes were centred, so no placement moves). Built once,
    before anything is destroyed: a failure here stops the run with the old build intact."""
    axis = lambda c: (0.0, 0.0, c[2])          # noqa: E731
    MESH["drum"] = build_mesh("SM_HSTX_Drum", *taper_data([(-50.0, 50.0), (50.0, 50.0)], 24), centre_of=axis)
    MESH["cone"] = build_mesh("SM_HSTX_Cone", *taper_data([(-50.0, 50.0), (50.0, 1.0)], 24), centre_of=axis)
    MESH["sphere"] = build_mesh("SM_HSTX_Sphere", *taper_data(
        [(-50.0, 1.0), (-42.0, 26.0), (-28.0, 41.0), (-12.0, 49.0), (0.0, 50.0), (12.0, 49.0), (28.0, 41.0),
         (42.0, 26.0), (50.0, 1.0)], 20), centre_of=axis)
    bump("custom_meshes", 3)
    log("custom meshes: drum, cone and sphere built in " + ASSETS + " (chamfered boxes are cached by size as they queue)")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_text_n = [0]
_light_n = [0]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError("missing mesh for " + label)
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
    try:
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
            _flagged.add(base.get_path_name())
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage not flagged on {label}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "neon", "screen", "uplight", "jet", "water", "fire", "glass", "warmglass")
# material keys that never cast shadows (photoreal pass: lit glass and glows cast none)


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A chamfered box mesh at its real size (photoreal pass), centred on x, y, z. No engine cube."""
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, box_mesh(sx, sy, sz), mk, xform(x, y, z, yaw, 1.0, 1.0, 1.0, pitch, roll))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A 24-sided drum centred on x, y, z, its axis along local z before the turn (the centred engine cylinder's place)."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, MESH["drum"], mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, MESH["cone"], mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, MESH["sphere"], mk, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2], str(kv[0][1]))):
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk}_{mname}", mesh, M[mk], ts, shadow=not any(w in mk for w in NO_SHADOW))
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front is local +x)."""
    _text_n[0] += 1
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            if prop == "text":
                c.set_text(text)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    _light_n[0] += 1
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


def flat_enough(clear, cx, cy, hx, hy, what):
    zs = []
    for dx in (-hx, 0.0, hx):
        for dy in (-hy, 0.0, hy):
            z = clear.ground(cx + dx, cy + dy)
            if z is None:
                log(f"skip {what}: no ground under footprint")
                return None
            zs.append(z)
    if max(zs) - min(zs) > GRADE:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the footprint")
        return None
    return sum(zs) / len(zs)


def clear_of_junctions(cx, hw, what):
    for (ax0, ax1) in AVE_X:
        if cx + hw + JX_KEEP > ax0 and ax1 > cx - hw - JX_KEEP:
            log(f"skip {what}: too close to an avenue junction")
            return False
    return True


WATER_WORDS = ("lake", "pool", "water", "fountain", "pond", "jet", "foam")


def no_open_water(clear, cx, cy, hx, hy, gz, what):
    """Reject a spot whose top surface is open water: the fountain lakes' 2 cm water sheet
    counts as ground in Clearance (it is thinner than SURFACE_H), so a deck would otherwise
    be queued over a lake or pool. Traces just past head height down past the deck level."""
    for dx in (-hx, 0.0, hx):
        for dy in (-hy, 0.0, hy):
            r = unreal.SystemLibrary.line_trace_single(
                clear.world, unreal.Vector(cx + dx, cy + dy, gz + 1500.0),
                unreal.Vector(cx + dx, cy + dy, gz - 500.0),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                continue
            t = h.to_tuple()
            if not t[0]:
                continue
            a = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else None
            lbl = (a.get_actor_label() if a is not None else "").lower()
            if any(w in lbl for w in WATER_WORDS):
                log(f"skip {what}: open water under footprint ({lbl or 'unknown actor'})")
                return False
    return True


def fit_size(text, panel_w, want):
    """Largest lettering size that fits a panel panel_w cm wide (photoreal pass: long names used to
    overhang their sign cabinets into the air). Glyph advance is about 0.58 of the world size."""
    return max(18.0, min(float(want), panel_w * 0.92 / (0.58 * max(1, len(text)))))


# ------------------------------------------------------------------ shared piece builders (world axes)
def deck(b, cx, cy, z, hx, hy, tag):
    """A stone deck slab whose top sits 8 cm above the ground (never coplanar: no flicker),
    with a 1.2 cm proud stone border butted flush to its sides (no overhang, no gap)."""
    b.box(f"{tag}_deck", "deck", cx, cy, z + 4.0, hx * 2.0, hy * 2.0, 8.0)
    b.box(f"{tag}_rim_n", "stone", cx, cy + hy - 12.0, z + 4.6, hx * 2.0, 24.0, 9.2)
    b.box(f"{tag}_rim_s", "stone", cx, cy - hy + 12.0, z + 4.6, hx * 2.0, 24.0, 9.2)
    b.box(f"{tag}_rim_e", "stone", cx + hx - 12.0, cy, z + 4.6, 24.0, hy * 2.0 - 48.0, 9.2)
    b.box(f"{tag}_rim_w", "stone", cx - hx + 12.0, cy, z + 4.6, 24.0, hy * 2.0 - 48.0, 9.2)


def glass_rail(b, cx, cy, z, hx, hy, tag, gaps=()):
    """A 110 cm glass rail inset 10 cm on a deck edge, in post-broken panels. gaps: sides to skip.
    Photoreal pass: posts deduped at the corners (two sides used to place each corner post twice,
    exactly overlapping), top rails butted at the corners instead of crossing, and the rail stands
    on the deck instead of straddling its edge line."""
    ix, iy = hx - 10.0, hy - 10.0
    sides = []
    if "N" not in gaps:
        sides.append((cx - ix, cy + iy, cx + ix, cy + iy, False))
    if "S" not in gaps:
        sides.append((cx - ix, cy - iy, cx + ix, cy - iy, False))
    if "E" not in gaps:
        sides.append((cx + ix, cy - iy, cx + ix, cy + iy, True))
    if "W" not in gaps:
        sides.append((cx - ix, cy - iy, cx - ix, cy + iy, True))
    seen = set()
    for (x0, y0, x1, y1, along_y) in sides:
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(ln // 220.0))
        for i in range(n + 1):
            t = i / float(n)
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            key = (round(px), round(py))
            if key in seen:
                continue
            seen.add(key)
            b.box(f"{tag}_railpost", "steel", px, py, z + 55.0, 6.0, 6.0, 110.0)
        for i in range(n):
            t = (i + 0.5) / float(n)
            mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            seg = ln / n - 10.0
            if along_y:
                b.box(f"{tag}_railglass", "glass", mx, my, z + 60.0, 2.0, seg, 96.0)
            else:
                b.box(f"{tag}_railglass", "glass", mx, my, z + 60.0, seg, 2.0, 96.0)
        if along_y:      # shorten the side tops by the north/south top width so corners butt, not cross
            b.box(f"{tag}_railtop", "steel", (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + 112.0, 8.0, ln - 16.0, 4.0)
        else:
            b.box(f"{tag}_railtop", "steel", (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + 112.0, ln, 8.0, 4.0)


def bar_counter(b, cx, cy, z, tag, length=520.0, face=1):
    """A bar counter (runs along x) with a back-bar shelf wall and lit bottle rows behind it.
    face is the way the place fronts (+y / -y): the back-bar stands on the -face side and the
    stools on the +face side, so a north-side bar (face -1) is not mirrored wrong (photoreal fix:
    the old fixed offsets, back-bar 170 cm toward -y and stools 80 cm toward +y, put bar_n's
    back-bar on the street side of its counter and its stools behind it)."""
    b.box(f"{tag}_bar", "dark", cx, cy, z + 55.0, length, 70.0, 110.0)
    b.box(f"{tag}_bartop", "stone", cx, cy, z + 111.0, length + 20.0, 90.0, 4.0)   # top at z+113, embedded 1 into the body
    # steel fins and a lit strip on the patron face (photoreal pass: the counter front was a plain dark slab)
    nfin = max(3, int(length // 65.0))
    for i in range(nfin):
        fx = cx - length / 2.0 + 40.0 + (length - 80.0) * i / max(1, nfin - 1)
        b.box(f"{tag}_barfin", "steel", fx, cy + face * 36.5, z + 55.0, 6.0, 3.0, 84.0)
    b.box(f"{tag}_barglow", "bulb", cx, cy + face * 36.0, z + 104.0, length - 40.0, 2.0, 5.0)
    bx, by = cx, cy - face * 170.0
    b.box(f"{tag}_backbar", "dark", bx, by, z + 110.0, length * 0.9, 30.0, 220.0)
    for shelf in (60.0, 120.0, 180.0):
        b.box(f"{tag}_shelf", "steel", bx, by + face * 18.0, z + shelf, length * 0.86, 24.0, 3.0)
    b.box(f"{tag}_backlight", "bulb", bx, by + face * 16.0, z + 208.0, length * 0.86, 2.0, 3.0)
    rng = random.Random(sum(ord(c) for c in tag) & 0xFFFFFFFF)
    for i in range(14):
        t = (i - 6.5) / 6.5
        shelf = (60.0, 120.0, 180.0)[i % 3]
        glow = ("bulb", "fire", "neon_amber")[i % 3]
        # round bottles with necks (photoreal pass: the old rows were 7 cm glowing boxes)
        b.cyl(f"{tag}_bottle", glow, bx + t * length * 0.40, by + face * 18.0, z + shelf + 12.0, 24.0, 3.5)
        b.cyl(f"{tag}_bottleneck", glow, bx + t * length * 0.40, by + face * 18.0, z + shelf + 28.0, 8.0, 1.3)
        if rng.random() < 0.3:
            b.cyl(f"{tag}_bottle", "screen", bx + t * length * 0.40 + 12.0, by + face * 18.0,
                  z + shelf + 10.0, 20.0, 3.0)
            b.cyl(f"{tag}_bottleneck", "screen", bx + t * length * 0.40 + 12.0, by + face * 18.0,
                  z + shelf + 24.0, 8.0, 1.1)
    for i in range(5):
        sx = cx + (i - 2.0) * 90.0
        b.cyl(f"{tag}_stoolseat", "cloth", sx, cy + face * 80.0, z + 66.0, 10.0, 22.0)
        b.cyl(f"{tag}_stoolleg", "steel", sx, cy + face * 80.0, z + 31.0, 62.0, 3.0)   # top embedded in the seat (was a 1 cm float)
        b.cyl(f"{tag}_stoolbase", "steel", sx, cy + face * 80.0, z + 1.5, 3.0, 16.0)
    # glassware and working bottles on the counter top (top at z+113)
    for frac in (-0.30, -0.10, 0.15, 0.32):
        b.cyl(f"{tag}_tumbler", "glass", cx + frac * length, cy + face * 22.0, z + 117.5, 9.0, 3.0)
    for frac in (-0.22, 0.22):
        b.cyl(f"{tag}_bartopbottle", "bulb", cx + frac * length, cy - face * 18.0, z + 125.0, 24.0, 3.5)
        b.cyl(f"{tag}_bartopneck", "bulb", cx + frac * length, cy - face * 18.0, z + 141.0, 8.0, 1.3)


def lounge_set(b, cx, cy, z, tag):
    """Two lounge sofas facing each other over a low table, on a rug 0.6 cm proud."""
    b.box(f"{tag}_rug", "cloth", cx, cy, z + 0.3, 420.0, 320.0, 1.2)
    for s in (-1.0, 1.0):
        sy = cy + s * 110.0
        b.box(f"{tag}_sofa", "cloth_b", cx, sy, z + 21.0, 220.0, 80.0, 42.0)
        b.box(f"{tag}_sofaback", "cloth_b", cx, sy + s * 28.0, z + 64.0, 220.0, 24.0, 44.0)
        # seat cushion between the arms, back edge to the backrest's inner face, embedded 0.5 in the base top
        b.box(f"{tag}_cushion", "cloth", cx, sy - s * 10.0, z + 44.5, 160.0, 52.0, 6.0)
        # throw pillow standing on the cushion against the backrest, clear of the west arm
        b.box(f"{tag}_pillow", "awning_b", cx - 56.0, sy + s * 9.0, z + 64.5, 36.0, 14.0, 36.0)
        for e in (-96.0, 96.0):
            b.box(f"{tag}_arm", "cloth_b", cx + e, sy, z + 56.0, 28.0, 80.0, 28.0)
    b.box(f"{tag}_table", "dark", cx, cy, z + 22.0, 120.0, 60.0, 8.0)
    for dx, dy in ((-50, -20), (50, -20), (-50, 20), (50, 20)):
        b.box(f"{tag}_tableleg", "steel", cx + dx, cy + dy, z + 9.0, 5.0, 5.0, 18.0)
    for dx in (-30.0, 30.0):      # tumblers on the coffee table (top at z+26)
        b.cyl(f"{tag}_tumbler", "glass", cx + dx, cy, z + 30.5, 9.0, 3.0)


def dining_set(b, cx, cy, z, tag):
    """A dining table with four chairs and an umbrella over it."""
    b.cyl(f"{tag}_dtable", "stone", cx, cy, z + 40.0, 6.0, 70.0)
    b.cyl(f"{tag}_dped", "steel", cx, cy, z + 19.0, 38.0, 5.0)
    b.cyl(f"{tag}_dbase", "steel", cx, cy, z + 2.0, 4.0, 26.0)
    for dx, dy in ((26.0, 14.0), (-24.0, -16.0)):      # tumblers on the table top (top at z+43), clear of the pole
        b.cyl(f"{tag}_tumbler", "glass", cx + dx, cy + dy, z + 47.5, 9.0, 3.2)
    for k in range(4):
        a = math.radians(90 * k)
        px, py = cx + 110.0 * math.cos(a), cy + 110.0 * math.sin(a)
        # four legs under the seat (photoreal pass: the old solid 40 cm block base), tops embedded in the seat
        for ox in (-15.0, 15.0):
            for oy in (-15.0, 15.0):
                lx = px + ox * math.cos(a) - oy * math.sin(a)
                ly = py + ox * math.sin(a) + oy * math.cos(a)
                b.box(f"{tag}_dchairleg", "dark", lx, ly, z + 11.5, 4.0, 4.0, 23.0, yaw=math.degrees(a))
        b.box(f"{tag}_dchair", "cloth", px, py, z + 26.0, 44.0, 44.0, 8.0, yaw=math.degrees(a))
        # backrest on the outward edge of the seat (photoreal fix: it stood 24 cm toward the table,
        # i.e. in front of the sitter, and would have met the table edge)
        b.box(f"{tag}_dchairback", "cloth", px + 20.0 * math.cos(a), py + 20.0 * math.sin(a),
              z + 52.0, 6.0, 44.0, 52.0, yaw=math.degrees(a))
    b.cyl(f"{tag}_umbpole", "steel", cx, cy, z + 140.0, 280.0, 3.5)
    b.cone(f"{tag}_umbcan", "awning", cx, cy, z + 272.0, 26.0, 150.0)   # cone canopy (was a flat cylinder disc)
    b.cyl(f"{tag}_umbtip", "brass", cx, cy, z + 292.0, 14.0, 4.0)


def pergola(b, cx, cy, z, tag, hx=320.0, hy=260.0, h=280.0):
    """Four posts and an open slat roof (shade that still reads light)."""
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            b.box(f"{tag}_pergpost", "steel", cx + sx, cy + sy, z + h / 2.0, 12.0, 12.0, h)
    for sx in (-hx, hx):      # beams on the post tops carrying the slats (photoreal pass: slats rested on post ends only)
        b.box(f"{tag}_pergbeam", "steel", cx + sx, cy, z + h - 4.0, 14.0, hy * 2.0 + 20.0, 8.0)
    n = max(2, int((hx * 2.0) // 60.0))
    for i in range(n + 1):
        lx = -hx + (hx * 2.0) * i / n
        b.box(f"{tag}_pergslat", "steel", cx + lx, cy, z + h + 4.0, 10.0, hy * 2.0 + 20.0, 8.0)


def string_lights(b, cx, cy, z, tag, hx=520.0, hy=360.0, h=320.0):
    """Four corner poles with catenary bulb strings across both diagonals."""
    tops = []
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            px, py = cx + sx, cy + sy
            b.cyl(f"{tag}_lightpole", "steel", px, py, z + h / 2.0, h, 4.0)
            b.ell(f"{tag}_polecap", "uplight", px, py, z + h + 4.0, 6.0, 6.0, 6.0)
            tops.append((px, py))
    for di, ((x0, y0), (x1, y1)) in enumerate(((tops[0], tops[3]), (tops[1], tops[2]))):
        pts = [(x0, y0, z + h)]
        for i in range(7):
            t = (i + 1) / 8.0
            sag = math.sin(math.pi * t) * 55.0
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z + h - sag))
        pts.append((x1, y1, z + h))
        # pitched wire segments along the sag curve, pole top to pole top (photoreal fix: the bulbs
        # floated in a dotted chain with nothing between them; positive pitch raises local +x)
        for i in range(len(pts) - 1):
            ax, ay, az = pts[i]
            bx, by, bz = pts[i + 1]
            plan = math.hypot(bx - ax, by - ay)
            seg = math.hypot(plan, bz - az)
            b.box(f"{tag}_festoonwire", "black", (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0,
                  seg + 2.0, 1.6, 1.6, yaw=math.degrees(math.atan2(by - ay, bx - ax)),
                  pitch=math.degrees(math.atan2(bz - az, plan)))
        for i, (px, py, pz) in enumerate(pts[1:-1]):
            if di == 1 and i == 3:
                continue       # both diagonals cross at the centre bulb; place it once
            b.ell(f"{tag}_festoon", "bulb", px, py, pz, 4.5, 4.5, 4.5)


def fire_pit(b, cx, cy, z, tag):
    """A round stone fire bowl with a dark coal bed, glowing coals and a flame cone, ringed by four stools."""
    b.cyl(f"{tag}_firebowl", "stone", cx, cy, z + 12.0, 24.0, 44.0)
    b.cyl(f"{tag}_firebowl", "stone", cx, cy, z + 34.0, 20.0, 55.0)
    b.cyl(f"{tag}_firebed", "dark", cx, cy, z + 42.5, 5.0, 46.0)
    for dx, dy in ((21.0, 0.0), (-15.0, 15.0), (-18.0, -12.0), (6.0, -20.0)):
        b.ell(f"{tag}_firecoal", "fire", cx + dx, cy + dy, z + 46.0, 10.0, 8.0, 5.0)
    b.cone(f"{tag}_flame", "fire", cx, cy, z + 64.0, 38.0, 17.0)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        b.cyl(f"{tag}_fstool", "cloth_b", cx + 130.0 * math.cos(a), cy + 130.0 * math.sin(a), z + 20.0, 40.0, 26.0)
        b.cyl(f"{tag}_fstooltop", "cloth", cx + 130.0 * math.cos(a), cy + 130.0 * math.sin(a), z + 41.0, 6.0, 27.0)


def planter_palm(b, cx, cy, z, tag, s=1.0):
    """A square planter with a small palm: stacked trunk with a collar ring, six two-part fronds, crown."""
    b.box(f"{tag}_planter", "stone", cx, cy, z + 30.0 * s, 90.0 * s, 90.0 * s, 60.0 * s)
    b.box(f"{tag}_psoil", "soil", cx, cy, z + 60.0 * s, 78.0 * s, 78.0 * s, 3.0 * s)
    for sy in (-40.0, 40.0):      # stone cap strips round the planter top (photoreal pass: a bare box rim)
        b.box(f"{tag}_plantercap", "stone", cx, cy + sy * s, z + 62.0 * s, 90.0 * s, 10.0 * s, 4.0 * s)
    for sx in (-40.0, 40.0):
        b.box(f"{tag}_plantercap", "stone", cx + sx * s, cy, z + 62.0 * s, 10.0 * s, 70.0 * s, 4.0 * s)
    th = 300.0 * s
    b.cyl(f"{tag}_trunklo", "bark", cx, cy, z + 60.0 * s + th * 0.25, th * 0.5, 11.0 * s)
    b.cyl(f"{tag}_trunkhi", "bark", cx, cy, z + 60.0 * s + th * 0.75, th * 0.5, 8.0 * s)
    b.cyl(f"{tag}_trunkring", "bark", cx, cy, z + 60.0 * s + th * 0.5, 6.0 * s, 12.0 * s)
    crown_z = z + 60.0 * s + th
    for k in range(6):
        a = math.radians(60 * k + 15.0)
        mk = "leaf" if k % 2 == 0 else "leaf_b"
        yaw = math.degrees(a)
        # two segments per frond, narrowing and drooping (photoreal pass: one 34 cm plank per frond,
        # its inner end crossing the crown and poking above it)
        b.box(f"{tag}_frond", mk, cx + 40.0 * s * math.cos(a), cy + 40.0 * s * math.sin(a),
              crown_z + 8.0 * s, 84.0 * s, 27.0 * s, 2.5 * s, yaw=yaw, pitch=-10.0)
        b.box(f"{tag}_frondtip", mk, cx + 108.0 * s * math.cos(a), cy + 108.0 * s * math.sin(a),
              crown_z - 12.0 * s, 56.0 * s, 18.0 * s, 2.0 * s, yaw=yaw, pitch=-30.0)
    b.ell(f"{tag}_crown", "leaf_b", cx, cy, crown_z + 10.0 * s, 26.0 * s, 26.0 * s, 20.0 * s)


def sign_pylon(b, cx, cy, z, face, tag, name, neon):
    """A twin-post neon pylon on the boulevard edge: glowing cabinet, neon strips, name both faces."""
    for s in (-90.0, 90.0):
        b.box(f"{tag}_pylon", "steel", cx + s, cy, z + 150.0, 14.0, 14.0, 300.0)
    b.box(f"{tag}_signbase", "stone", cx, cy, z + 20.0, 480.0, 80.0, 40.0)
    b.box(f"{tag}_signcab", "cabinet", cx, cy, z + 300.0, 420.0, 30.0, 120.0)
    # neon strips butted to each face at the panel's top and bottom edges (photoreal pass: they
    # floated 1 cm off the faces through the middle of the lettering, and the lettering hung 10 cm
    # off the face at a size long names overhung the 420 cm cabinet)
    for f2 in (face, -face):
        for off in (-48.0, 48.0):
            b.box(f"{tag}_signneon", neon, cx, cy + f2 * 16.0, z + 300.0 + off, 420.0, 2.0, 6.0)
    size = fit_size(name, 420.0, 64.0)
    b.text(f"{tag}_sign", name, cx, cy + face * 16.5, z + 300.0, FACE_YAW[face], size, (255, 240, 220))
    b.text(f"{tag}_sign_b", name, cx, cy - face * 16.5, z + 300.0, FACE_YAW[-face], size, (255, 240, 220))
    b.light(f"{tag}_glow", cx, cy, z + 330.0, 2200.0, 1400.0)


def rope_line(b, cx, cy, z, tag, length=640.0):
    """Brass stanchions with a sagging rope queue line and a host stand at its head."""
    n = 5
    xs = [cx + (i - (n - 1) / 2.0) * (length / (n - 1)) for i in range(n)]
    for px in xs:
        b.cyl(f"{tag}_stanch", "brass", px, cy, z + 48.0, 96.0, 4.0)
        b.ell(f"{tag}_stanchball", "brass", px, cy, z + 100.0, 6.0, 6.0, 6.0)
        b.cyl(f"{tag}_stanchbase", "brass", px, cy, z + 2.0, 4.0, 16.0)
    # pitched red-velvet rope segments along the sag between stanchion shafts (photoreal fix: the
    # rope was a chain of floating 10 cm beads with air between them; positive pitch raises +x)
    for i in range(n - 1):
        x0, step = xs[i], length / (n - 1)
        pts = [(x0 + step * k / 6.0, z + 90.0 - math.sin(math.pi * k / 6.0) * 22.0) for k in range(7)]
        for k in range(6):
            ax, az = pts[k]
            bx, bz = pts[k + 1]
            seg = math.hypot(bx - ax, bz - az)
            b.box(f"{tag}_rope", "awning", (ax + bx) / 2.0, cy, (az + bz) / 2.0,
                  seg + 2.0, 4.5, 4.5, pitch=math.degrees(math.atan2(bz - az, bx - ax)))
    b.box(f"{tag}_host", "dark", cx + length / 2.0 + 120.0, cy, z + 55.0, 60.0, 60.0, 110.0)
    b.box(f"{tag}_hosttop", "brass", cx + length / 2.0 + 120.0, cy, z + 112.0, 66.0, 66.0, 4.0)
    # lit menu panel on the host stand's west face, toward the queue (photoreal pass detail)
    b.box(f"{tag}_hostpanel", "cabinet", cx + length / 2.0 + 88.5, cy, z + 62.0, 3.0, 44.0, 60.0)


# ------------------------------------------------------------------ the three ground place kinds
HX, HY, PH = 650.0, 400.0, 420.0  # deck half-extents and check height of every ground place


def build_club_entry(b, clear, cx, cy, face, tag, name, neon):
    """A club forecourt: deck, rope queue, host stand, pylon sign on the boulevard edge, palms."""
    what = f"{tag} club entry {name} at ({cx:.0f},{cy:.0f})"
    if not clear_of_junctions(cx, HX, what):
        return False
    gz = flat_enough(clear, cx, cy, HX, HY, what)
    if gz is None:
        return False
    if not no_open_water(clear, cx, cy, HX, HY, gz, what):
        return False
    why = clear.blocked_by(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH, MARGIN)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    deck(b, cx, cy, gz, HX, HY, tag)
    z = gz + 8.0
    rope_line(b, cx - 40.0, cy + face * 60.0, z, tag)
    sign_pylon(b, cx, cy + face * (HY - 60.0), z, face, tag, name, neon)
    planter_palm(b, cx - 520.0, cy - face * 260.0, z, f"{tag}_pa")
    planter_palm(b, cx + 520.0, cy - face * 260.0, z, f"{tag}_pb")
    b.box(f"{tag}_carpet", "cloth", cx - 40.0, cy + face * 60.0, z + 0.3, 300.0, 200.0, 1.2)
    ex, ey = cx + 260.0, cy - face * 200.0
    for s in (-60.0, 60.0):
        b.box(f"{tag}_entrypost", "steel", ex + s, ey, z + 140.0, 10.0, 10.0, 280.0)
    # sign panel carried by the portal posts, lettering on its face (photoreal fix: the ENTRY text
    # hung 12 cm in front of and below a thin lintel, and its glow strip floated 2 cm off it)
    b.box(f"{tag}_entryhead", "dark", ex, ey, z + 266.0, 170.0, 12.0, 52.0)
    b.box(f"{tag}_entryglow", "uplight", ex, ey + face * 7.0, z + 288.0, 170.0, 2.0, 4.0)
    b.text(f"{tag}_door", "ENTRY", ex, ey + face * 7.5, z + 266.0, FACE_YAW[face],
           fit_size("ENTRY", 170.0, 40.0), (255, 220, 180))
    clear.claim(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH)
    bump("places")
    log(f"built {what}")
    return True


def build_neon_bar(b, clear, cx, cy, face, tag, name, neon):
    """A neon bar front: counter and back-bar, dining sets with umbrellas, pylon sign, strings."""
    what = f"{tag} neon bar {name} at ({cx:.0f},{cy:.0f})"
    if not clear_of_junctions(cx, HX, what):
        return False
    gz = flat_enough(clear, cx, cy, HX, HY, what)
    if gz is None:
        return False
    if not no_open_water(clear, cx, cy, HX, HY, gz, what):
        return False
    why = clear.blocked_by(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH, MARGIN)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    deck(b, cx, cy, gz, HX, HY, tag)
    z = gz + 8.0
    bar_counter(b, cx, cy - face * 180.0, z, tag, face=face)
    dining_set(b, cx - 380.0, cy + face * 170.0, z, f"{tag}_d0")
    dining_set(b, cx - 60.0, cy + face * 180.0, z, f"{tag}_d1")
    dining_set(b, cx + 280.0, cy + face * 170.0, z, f"{tag}_d2")
    sign_pylon(b, cx + 80.0, cy + face * (HY - 60.0), z, face, tag, name, neon)
    planter_palm(b, cx - 540.0, cy - face * 260.0, z, f"{tag}_pa")
    planter_palm(b, cx + 540.0, cy - face * 260.0, z, f"{tag}_pb")
    string_lights(b, cx, cy, z, tag, hx=560.0, hy=330.0)
    clear.claim(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH)
    bump("places")
    log(f"built {what}")
    return True


def build_lounge_patio(b, clear, cx, cy, face, tag, name, neon):
    """A lounge patio: pergola over sofas, fire pit, dining set, palms, lit wall sign, strings."""
    what = f"{tag} lounge patio {name} at ({cx:.0f},{cy:.0f})"
    if not clear_of_junctions(cx, HX, what):
        return False
    gz = flat_enough(clear, cx, cy, HX, HY, what)
    if gz is None:
        return False
    if not no_open_water(clear, cx, cy, HX, HY, gz, what):
        return False
    why = clear.blocked_by(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH, MARGIN)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    deck(b, cx, cy, gz, HX, HY, tag)
    z = gz + 8.0
    pergola(b, cx - 120.0, cy, z, tag)
    lounge_set(b, cx - 120.0, cy, z, tag)
    fire_pit(b, cx + 330.0, cy + face * 130.0, z, tag)
    dining_set(b, cx + 330.0, cy - face * 190.0, z, f"{tag}_d0")
    # photoreal moves: the west planter embedded in the pergola's west post and the east one sat where
    # the wall sign's new support post lands; both shift clear (see the sign posts below)
    planter_palm(b, cx - 565.0, cy - face * 255.0, z, f"{tag}_pa")
    planter_palm(b, cx + 120.0, cy - face * 275.0, z, f"{tag}_pb")
    for s in (-150.0, 150.0):
        b.box(f"{tag}_wallsignpost", "steel", cx - 120.0 + s, cy - face * 300.0, z + 100.0, 10.0, 10.0, 200.0)
    b.box(f"{tag}_wallcab", "cabinet", cx - 120.0, cy - face * 300.0, z + 240.0, 360.0, 24.0, 90.0)
    b.box(f"{tag}_wallneon", neon, cx - 120.0, cy - face * 287.0, z + 280.0, 360.0, 2.0, 6.0)
    b.text(f"{tag}_sign", name, cx - 120.0, cy - face * 286.5, z + 240.0, FACE_YAW[face],
           fit_size(name, 360.0, 56.0), (255, 240, 220))
    string_lights(b, cx, cy, z, tag, hx=560.0, hy=330.0, h=300.0)
    b.light(f"{tag}_warm", cx + 330.0, cy + face * 130.0, z + 220.0, 1800.0, 1200.0)
    clear.claim(cx - HX, cx + HX, cy - HY, cy + HY, gz, gz + PH)
    bump("places")
    log(f"built {what}")
    return True


# ------------------------------------------------------------------ rooftop pool clubs
def roof_scan(clear):
    """Flat free osoux_ roof slabs: downward traces on a lattice over the hotel rows."""
    cands = []
    for y0, y1 in ((OP.ROWS_OUT["S4"][0], OP.ROWS_OUT["S4"][1]),
                   (OP.ROWS_OUT["S5"][0], OP.ROWS_OUT["S5"][1])):
        for x in range(-52330, -7330, 1500):
            for y in range(int(y0 + 1500), int(y1 - 1000), 1500):
                r = unreal.SystemLibrary.line_trace_single(
                    clear.world, unreal.Vector(float(x), float(y), 60000.0),
                    unreal.Vector(float(x), float(y), -20000.0),
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                    unreal.DrawDebugTrace.NONE, True)
                h = CC.hit_of(r)
                if h is None:
                    continue
                t = h.to_tuple()
                if not t[0]:
                    continue
                a = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else None
                if a is None:
                    continue
                label = a.get_actor_label()
                if not label.startswith("osoux_"):
                    continue
                z = t[5].z
                street = clear.ground(float(x), float(y))
                if street is None or z - street < ROOF_MIN_UP:
                    continue
                cands.append((z, float(x), float(y), label))
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"roof candidates: {len(cands)} osoux_ hits at least 15 m up")
    return cands


def roof_flat(clear, x, y, z, hx, hy):
    """True when the deck rectangle (hx x hy half-extents) is one flat osoux_ slab at z.
    Photoreal pass: the old check tested a 900 cm square for a 900 x 700 deck and allowed 60 cm
    of height variation under an 8 cm deck; it now tests the real rectangle at 25 cm."""
    for dx, dy in ((-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy),
                   (0.0, 0.0), (-hx, 0.0), (hx, 0.0), (0.0, -hy), (0.0, hy)):
        r = unreal.SystemLibrary.line_trace_single(
            clear.world, unreal.Vector(x + dx, y + dy, z + 2000.0),
            unreal.Vector(x + dx, y + dy, z - 2000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return False
        t = h.to_tuple()
        if not t[0] or abs(t[5].z - z) > 25.0:
            return False
        a = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else None
        if a is None or not a.get_actor_label().startswith("osoux_"):
            return False
    return True


def build_roof_club(b, clear, x, y, z, tag, name, neon):
    """A rooftop pool club: rimmed pool with coping, deck bar, daybeds and cabanas,
    palms, string lights, glass rail round the deck edge, lit sign facing the deck."""
    what = f"{tag} rooftop pool club {name} at ({x:.0f},{y:.0f},{z:.0f})"
    hx, hy, h = 900.0, 700.0, 500.0
    if not roof_flat(clear, x, y, z, hx, hy):
        log(f"skip {what}: roof not flat and free over the deck rectangle")
        return False
    why = clear.blocked_by(x - hx, x + hx, y - hy, y + hy, z + 1.0, z + h, ROOF_MARGIN)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    deck(b, x, y, z, hx, hy, tag)
    dz = z + 8.0
    # pool basin: four rim walls butted edge to edge (never a solid slab over the water), water below the coping
    px, py, phx, phy = x - 350.0, y, 260.0, 380.0
    b.box(f"{tag}_poolwall_n", "stone", px, py + phy, dz + 45.0, phx * 2.0 + 40.0, 40.0, 90.0)
    b.box(f"{tag}_poolwall_s", "stone", px, py - phy, dz + 45.0, phx * 2.0 + 40.0, 40.0, 90.0)
    b.box(f"{tag}_poolwall_e", "stone", px + phx, py, dz + 45.0, 40.0, phy * 2.0 - 40.0, 90.0)
    b.box(f"{tag}_poolwall_w", "stone", px - phx, py, dz + 45.0, 40.0, phy * 2.0 - 40.0, 90.0)
    b.box(f"{tag}_poolwater", "water", px, py, dz + 62.0, phx * 2.0, phy * 2.0, 4.0)
    b.box(f"{tag}_poolcoping_n", "trim", px, py + phy, dz + 92.0, phx * 2.0 + 80.0, 60.0, 6.0)
    b.box(f"{tag}_poolcoping_s", "trim", px, py - phy, dz + 92.0, phx * 2.0 + 80.0, 60.0, 6.0)
    b.box(f"{tag}_poolcoping_e", "trim", px + phx, py, dz + 92.0, 60.0, phy * 2.0 - 60.0, 6.0)
    b.box(f"{tag}_poolcoping_w", "trim", px - phx, py, dz + 92.0, 60.0, phy * 2.0 - 60.0, 6.0)
    # deck bar on the east half, stools on the deck alongside it
    bar_counter(b, x + 480.0, y - 320.0, dz, tag, length=420.0)
    # daybeds with shade canopies along the south edge (photoreal fix: the bases floated 4 cm and
    # the canopy posts 20 cm above the deck; both now stand on it)
    for i in range(3):
        dx = x - 100.0 + (i - 1) * 320.0
        b.box(f"{tag}_daybed", "trim", dx, y + 480.0, dz + 18.0, 200.0, 90.0, 36.0)
        b.box(f"{tag}_daybedmat", "cloth", dx, y + 480.0, dz + 39.0, 190.0, 80.0, 8.0)
        b.box(f"{tag}_daybedpillow", "cloth_b", dx - 70.0, y + 480.0, dz + 46.0, 40.0, 70.0, 10.0)
        for sx in (-90.0, 90.0):
            b.box(f"{tag}_cabpost", "steel", dx + sx, y + 420.0, dz + 110.0, 8.0, 8.0, 220.0)
            b.box(f"{tag}_cabpost", "steel", dx + sx, y + 540.0, dz + 110.0, 8.0, 8.0, 220.0)
        b.box(f"{tag}_cabtop", "awning_b", dx, y + 480.0, dz + 224.0, 220.0, 160.0, 8.0)
    planter_palm(b, x - 700.0, y - 500.0, dz, f"{tag}_p0")
    planter_palm(b, x + 700.0, y - 500.0, dz, f"{tag}_p1")
    planter_palm(b, x + 700.0, y + 500.0, dz, f"{tag}_p2")
    # hy 600, not 480 (photoreal fix): at 480 the north-west festoon pole stood at (x-400, y+480),
    # spearing the west daybed's mattress and canopy; at 600 all four poles stand clear of the
    # daybeds, the pool coping and the roof sign
    string_lights(b, x + 200.0, y, dz, tag, hx=600.0, hy=600.0)
    glass_rail(b, x, y, dz, hx, hy, tag)
    # roof sign on two posts at the deck's south edge, lettering on its face (photoreal fix: the
    # cabinet floated with nothing under it and its lettering sat 25 cm below the panel)
    for s in (-140.0, 140.0):
        b.box(f"{tag}_roofsignpost", "steel", x + 500.0 + s, y - 560.0, dz + 110.0, 10.0, 10.0, 220.0)
    b.box(f"{tag}_signcab", "cabinet", x + 500.0, y - 560.0, dz + 260.0, 360.0, 24.0, 90.0)
    b.box(f"{tag}_signneon", neon, x + 500.0, y - 547.0, dz + 298.0, 360.0, 2.0, 6.0)
    b.text(f"{tag}_sign", name, x + 500.0, y - 546.5, dz + 260.0, 90.0, fit_size(name, 360.0, 56.0), (255, 240, 220))
    b.light(f"{tag}_warm", x, y, dz + 320.0, 2200.0, 1600.0)
    clear.claim(x - hx, x + hx, y - hy, y + hy, z + 1.0, z + h)
    bump("places")
    log(f"built {what}")
    return True


# ------------------------------------------------------------------ run
# Ground candidates: forecourts inside the block lines (never on the road), clear of the
# arena blocks (D-S4/D-S5) and the theater block (B-S5). face -1 faces the boulevard from
# the S4 (north) side, +1 from the S5 (south) side.
GROUND_SPOTS = [
    # (kind, x, y, face, tag, name-key, neon)
    ("club", -37000.0, -45900.0, -1, "club_n", "club_n", "neon_pink"),
    ("bar", -25000.0, -45900.0, -1, "bar_n", "bar_n", "neon_amber"),
    ("lounge", -13000.0, -45900.0, -1, "lounge_n", "lounge_n", "neon_cyan"),
    ("bar", -37000.0, -50100.0, 1, "bar_s", "bar_s", "neon_cyan"),
    ("lounge", -35000.0, -50100.0, 1, "lounge_s", "lounge_s", "neon_pink"),
    ("club", -13000.0, -50100.0, 1, "club_s", "club_s", "neon_amber"),
    ("bar", -10800.0, -50100.0, 1, "bar_a", "bar_a", "neon_pink"),
]


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    make_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    log("photoreal pass 481: runtime chamfered/tapered meshes, lit glass, floating-sign/daybed/post, "
        "festoon/rope-wire, chair-back and mirrored-bar fixes; per-place batches merged only on success")
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    built, skipped = 0, 0

    for kind, x, y, face, tag, namek, neon in GROUND_SPOTS:
        lb = Batch()
        try:
            if kind == "club":
                ok = build_club_entry(lb, clear, x, y, face, tag, NAMES[namek], neon)
            elif kind == "bar":
                ok = build_neon_bar(lb, clear, x, y, face, tag, NAMES[namek], neon)
            else:
                ok = build_lounge_patio(lb, clear, x, y, face, tag, NAMES[namek], neon)
        except Exception as ex:  # noqa: BLE001
            log(f"FAILED {tag}: {ex}\n{traceback.format_exc()[-1200:]}")
            ok = False
        if ok:
            b.merge(lb)
        built += 1 if ok else 0
        skipped += 0 if ok else 1

    roofs = 0
    try:
        cands = roof_scan(clear)
        done_xy = []
        for (z, x, y, _hit) in cands:
            if roofs >= 2:
                break
            if any(math.hypot(x - qx, y - qy) < 10000.0 for qx, qy in done_xy):
                continue
            tag = "roof_a" if roofs == 0 else "roof_b"
            lb = Batch()
            try:
                ok = build_roof_club(lb, clear, x, y, z, tag, NAMES[tag],
                                     "neon_cyan" if roofs == 0 else "neon_pink")
            except Exception as ex:  # noqa: BLE001
                log(f"FAILED {tag}: {ex}\n{traceback.format_exc()[-1200:]}")
                ok = False
            if ok:
                b.merge(lb)
                roofs += 1
                done_xy.append((x, y))
                built += 1
        if roofs < 2:
            log(f"only {roofs} rooftop pool club(s) fit; ground places still stand alone")
    except Exception as ex:  # noqa: BLE001
        log(f"roof scan FAILED: {ex}\n{traceback.format_exc()[-1200:]}")

    b.flush()
    log(f"places built: {built} (ground {built - roofs}, roofs {roofs}); spots skipped: {skipped + clear.skipped}")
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
