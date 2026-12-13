"""hang_neighborhoods: hangout layer in the neighborhoods, southwest district (job 275 of the office swarm).

SWARM.md job table, row 275, word for word:
"Hangout layer (add-only): Neighborhoods: corner cafes, pubs, a pool club at the resort apartments"
Label prefix hnbx_, folder City/Hangout/Neighborhoods. Needs: 39 out_southwest, 248 cl_sw_blocks (PC order).

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", word for word:
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn
out. One job per district, plus downtown rooftops and a bay beach club. Each script is
`unreal/Scripts/hang_<key>.py`.
Rules for every hangout job:
- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find
  space with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least
  3 m of clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line
  and the River Walk walkways. A district with no room logs that and ends cleanly.
- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
  dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
  shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit
  name sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine
  cubes, no people, no real brands, no browns on facades.
- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free
  roof at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and
  hatches, and put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area).
- Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
  view. Log each place and where it went.
- Self-review passes per `RULES.md` before handing in. No final pass (Ryan's hold)."

SWARM.md, top of file (the utopia rule), in short: the city is a utopia, a virtual world to hang out in; every city
job adds places where people gather and talk on top of what is built, and never tears out a built building. This
script follows the hangout-layer rules above exactly.

What it builds (label prefix hnbx_, folder City/Hangout/Neighborhoods; runtime-generated chamfered boxes and
tapered rounds (SM_HNBX_* meshes in /Game/City/Hangout/Neighborhoods, built the street_life.py / city_rooftops.py
way) with existing materials only, nothing hidden, nothing removed but its own hnbx_ actors). All on the southwest district blocks
(district_plan.theme_blocks("neighborhoods"): outskirts_plan "southwest", columns E-G, rows S4-S6, nine 90 m blocks).
Every place is found at run time: candidate spots inside a block are generated on a lattice that keeps each
footprint at least 12 m inside the block line (so job 34's sidewalks and the 3 m walking width stay clear), each
spot is checked with city_clear.Clearance (ground traced, slope limited, footprint and full height clear) and
claimed before anything stands there. In order:
  1. a pool club (the largest clear ground, tried at three sizes down to 23 x 17 m): a stone-plinth deck round an
     open rectangular pool (coping, basin walls and floor, visible submerged steps, water, a swim-up bar with
     stools standing in the water), a beach bar at the far end, cabanas, loungers under umbrellas on a sand strip,
     palms with uplights, string lights over the water, a fire-pit lounge, and a glass rail round the deck edge
     with a gap and steps down at the entrance side. Its name is on the swim-up bar canopy, the beach bar and the
     entrance totem.
  2. three corner cafes (spots nearest a block corner first): a stone pavilion with open front columns, a lit
     interior with counter, espresso machine and pendant globes, a striped awning, bistro tables and lounge sofas
     on the patio, planters, string lights and the name in lit letters on the fascia.
  3. three neighbourhood pubs (the most interior clear spots, tried at two sizes): a stone pier-and-glass front
     with a lit warm interior, a long bar with back-bar shelves of bottles and five stools, a dining table with
     chairs, a fireplace lounge, a pergola patio with long tables and benches, string lights, a fire pit with sofas,
     planters and the name on the head beam and a blade sign.
  4. up to two rooftop lounges (flat roofs at least 15 m up found with Clearance.ground() traces the way
     city_rooftops.py does, the deck box checked with a 4 m margin so it stays clear of rooftop plant, stairs and
     hatches): a paver deck, a pergola bar with stools and bottles, sofas round a fire pit, cafe tables, planters,
     string lights and a glass rail round the deck with one access gap. Never on Ryan's tower (protected area).
A place whose spot cannot be found is logged and skipped; a district with no room ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hnbx_, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or deletes any actor it did not make. Its "Removes" is nothing and
  it hides nothing.
- Every footprint passes Clearance.is_clear(...) before placement (footprint, plinth rim and full height, at the
  place's real yaw) and is claimed after. Ground comes from Clearance.ground(). A spot with no ground, ground that
  varies more than the place's slope limit, or anything in the way is skipped and logged.
- Every ground place sits on a stone plinth from under the lowest ground of its footprint and rim to a base above
  the highest (the pool club's plinth is built round an open shaft over its basin, so the water shows), so nothing
  floats or sinks; everything inside a plinth stands on it. Roof decks sit 0.5 cm above the roof slab they touch;
  no two new surfaces share a height over the same ground.
- Every piece stays inside its block, at least 12 m inside the block line, so streets, sidewalks, crossings, doors
  and the tram line are never touched.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast no
  shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black metal, brass trim;
  colour only in fabric, cushions, bottles and flowers, and the pool water.
- A place whose builder fails is logged with its traceback and its queued pieces are dropped; other places build.

Run in the live editor (PC session only, after jobs 39 and 248 in the PC order):
    py "Scripts/hang_neighborhoods.py"
Log: hang_neighborhoods.txt next to this script.

Photoreal pass (job 473 `pass_hang_neighborhoods`, Dec 13; edits this script in place, same hnbx_ prefix, same
folder, same places found the same way, same seeds): every engine cube, cylinder, sphere and cone is now a
runtime-generated mesh at its real size (chamfered boxes cached by size; 24-sided drums and cones and a 20-sided
sphere with both end caps, centred where the engine shapes were centred), so nothing stretches a 100 cm primitive.
Fixes for pieces that were plainly floating or wrong, all logged in the hand-in: the cafe and pub interior panels
hung 30 cm above their floors; five name signs floated beside their canopies, beams or roof edges and now mount
on the face they letter (tops embedded where they hang from a canopy); the pub door handle floated 6 cm off the
door and the brass foot rail had no brackets; the blade sign's iron was buried inside its pier; the swim-up bar
counter stopped 25 cm short of the basin wall; deck stripes and the sand strip shared their bottom face with the
plinth cap; festoon wire segments ignored their slope and stepped at the joints; the lounger backrest pitched
forwards like a ramp; cafe and pub floors ended coplanar with column and pier faces; umbrella canopies were flat
slabs crossing at the hub and are now cones; palm fronds narrow from 64 cm planks to tapered widths; glass,
lantern, bulb, fire, bottle and basin pieces no longer cast shadows; a roof lounge deck could be pierced by a
roof spot 12 cm high, so the flat recheck now allows 6 cm. One placement move: the rooftop planter beds shift
10 cm west, clear of the bar back (they embedded 5 cm in it).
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

P = "hnbx_"
FOLDER = "City/Hangout/Neighborhoods"
THEME = "neighborhoods"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/). A key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_pub": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "awning_sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_AwningTeal"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "basin": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
}

SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")
NAMES = {
    "cafe": ["Corner Perch Cafe", "Juniper & Rye", "The Morning Room", "Fernwood Coffee", "Wren & Tower Cafe"],
    "pub": ["The Foxglove Arms", "Hearthside Pub", "The Saltbox Tavern", "The Marrow Room", "Lantern & Hound"],
    "pool": ["The Lagoon Pool Club", "Sandhaven Swim Club", "Coral Deck Club"],
    "roof": ["Vista Alta Lounge", "The Overlook Bar", "High Fern Terrace"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

ASSETS = "/Game/City/Hangout/Neighborhoods"      # runtime-generated SM_HNBX_* meshes live here (created in the editor, never saved by this script)

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)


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


# ------------------------------------------------------------------ transforms and instancing (the district kit)
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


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
    """The chamfered box at its real size, cached by rounded size: a 100 cm cube stretched to a 9 m plinth would
    smear its edges and its material. Sizes round to whole centimetres (under half a centimetre of edge shift)."""
    e = min(2.2, 0.10 * min(sx, sy, sz))
    e = max(0.2, min(e, 0.45 * min(sx, sy, sz)))
    rx, ry, rz = max(1, round(sx)), max(1, round(sy)), max(1, round(sz))
    key = "b_%d_%d_%d" % (rx, ry, rz)
    if key not in PMESH:
        vs, uvs, ts = chamfer_box_data(rx, ry, rz, round(e, 1))
        PMESH[key] = build_mesh("SM_HNBX_" + key, vs, uvs, ts, lambda c: (0.0, 0.0, 0.0))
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
    MESH["drum"] = build_mesh("SM_HNBX_Drum", *taper_data([(-50.0, 50.0), (50.0, 50.0)], 24), centre_of=axis)
    MESH["cone"] = build_mesh("SM_HNBX_Cone", *taper_data([(-50.0, 50.0), (50.0, 1.0)], 24), centre_of=axis)
    MESH["sphere"] = build_mesh("SM_HNBX_Sphere", *taper_data(
        [(-50.0, 1.0), (-42.0, 26.0), (-28.0, 41.0), (-12.0, 49.0), (0.0, 50.0), (12.0, 49.0), (28.0, 41.0),
         (42.0, 26.0), (50.0, 1.0)], 20), centre_of=axis)
    bump("custom_meshes", 3)
    log("custom meshes: drum, cone and sphere built in " + ASSETS + " (chamfered boxes are cached by size as they queue)")


_sds = [None]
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "lantern", "bulb", "fire",
             "bottle", "basin")   # material keys that never cast shadows (photoreal pass: lit glass and glows cast none)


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
        self._put(label, box_mesh(sx, sy, sz), mk, xform(x, y, z, yaw, pitch, roll, 1.0, 1.0, 1.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A 24-sided drum centred on x, y, z, its axis along local z before the turn (the centred engine cylinder's place)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, MESH["drum"], mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, MESH["cone"], mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, MESH["sphere"], mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2], str(kv[0][1]))):
            shadow = not any(w in mk for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk}_{mname}", mesh, M[mk], ts, shadow)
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

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth rim stand on ground
    that varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none of
    the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def pool_plinth(f, s, bcx, bcy, bhx, bhy):
    """The pool club's plinth: like plinth(), but body and cap are four boxes round a shaft left open over the
    basin's outer faces (centre bcx, bcy; half sizes bhx, bhy, drawn inside the basin walls), so the basin floor,
    walls and water show instead of being buried in stone."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    zb = s["mn"] - PLINTH_BELOW - s["base"]
    for w2, d2, z0, z1, label, mk in ((w, d, zb, -6.0, "plinth", "plinth"),
                                      (w + 8.0, d + 8.0, -6.0, 0.5, "plinth_cap", "plinth_cap")):
        f.box(label, mk, 0.0, (-d2 / 2.0 + bcy - bhy) / 2.0, z0, z1, w2, (bcy - bhy) - (-d2 / 2.0))
        f.box(label, mk, 0.0, (bcy + bhy + d2 / 2.0) / 2.0, z0, z1, w2, (d2 / 2.0) - (bcy + bhy))
        f.box(label, mk, (-w2 / 2.0 + bcx - bhx) / 2.0, bcy, z0, z1, (bcx - bhx) - (-w2 / 2.0), 2 * bhy)
        f.box(label, mk, (bcx + bhx + w2 / 2.0) / 2.0, bcy, z0, z1, (w2 / 2.0) - (bcx + bhx), 2 * bhy)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm. More than 24 risers: logged and
    skipped (a flight built here could not meet the ground at a walkable pitch)."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights")
    return n


def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a 6 m lattice, keeping
    the footprint and its plinth rim at least INSET inside the block line. The front (+x local) faces the nearest
    block edge. Sorted by the kind's preference (corner-nearest for cafes, most interior for pubs and the pool
    club), with a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("hang_neighborhoods-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))   # east, north, west, south
                edge_dist, yaw = min(edges)
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    corner_dist = min(math.hypot(cx - px, cy - py)
                                      for px in (x0, x1) for py in (y0, y1))
                    spots.append((cx, cy, yaw, block, edge_dist, corner_dist, rng.random()))
                cy += step
            cx += step
    if kind == "cafe":
        spots.sort(key=lambda s: (int(s[5] // 1200.0), s[6]))
    else:                                   # pub and pool: most interior first
        spots.sort(key=lambda s: (-int(s[4] // 1200.0), s[6]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A small street or garden tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", "box_leaf" if i % 3 == 2 else leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1),
              s * 0.72, yaw=a)          # photoreal pass: a third of the crown masses in the shrub's leaf, varied up close
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, z0 - 1.0, z0 + 1.5, 150.0, 150.0)   # photoreal fix: the grate ignored z0 and sat at frame zero
    bump("trees")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 38.0, 2.5,
               yaw=a, pitch=p, roll=rl)          # photoreal pass: 38 cm wide tapering to 26, not 64 cm planks
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 26.0, 2.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        # photoreal fix: the uplight and its light ignored z0 and sat at frame zero
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge. The length runs along local x."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats (their own batch key), cast end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "steel", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, umbrella_mk="umbrella", chairs=2, yaw0=0.0):
    """A round cafe table with bistro chairs facing it and, if umbrella_mk, a cone market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = yaw0 + k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella_mk:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        # photoreal pass: one sloping cone canopy (rim at the old panels' outer drop, apex at the old hub)
        # instead of four flat slabs crossing through each other at the centre
        f.cone("umb_canopy", umbrella_mk, lx, ly, z0 + 218.0, z0 + 254.0, 148.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def sofa(f, lx, ly, z0, yaw, mk, width=200.0):
    """A low lounge sofa facing local +x of its turn: base, backrest behind (-x), arms, two seat cushions."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", mk, 0.0, 0.0, 0.0, 40.0, 85.0, width)
    sf.box("sofa_back", mk, -36.0, 0.0, 40.0, 82.0, 16.0, width)
    sf.box("sofa_cushion", "linen_chalk", 6.0, -width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    sf.box("sofa_cushion", "linen_chalk", 6.0, width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", mk, 0.0, sy * (width / 2.0 - 9.0), 0.0, 62.0, 85.0, 18.0)
    for dx in (-34.0, 34.0):
        for dy in (-1.0, 1.0):
            sf.box("sofa_leg", "black", dx, dy * (width / 2.0 - 14.0), -8.0, 0.0, 5.0, 5.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0, yaw):
    """A low stone coffee table, 120 x 60, 38 cm high. Its long side runs along local x."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("ctop", "table_top", 0.0, 0.0, 34.0, 38.0, 120.0, 60.0)
    for dx in (-48.0, 48.0):
        for dy in (-20.0, 20.0):
            tf.box("ctable_leg", "black", dx, dy, 0.0, 34.0, 5.0, 5.0)
    bump("coffee tables")


def bar_stool(f, lx, ly, z0, yaw=0.0):
    """A bar stool: round seat at 78 cm, a slim stem, a disc foot and a foot ring."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("stool_seat", "dark_metal", 0.0, 0.0, 74.0, 82.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 4.0, 74.0, 3.0)
    sf.cyl("stool_foot", "black", 0.0, 0.0, 0.0, 4.0, 19.0)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, 24.0, 27.0, 17.0)
    bump("bar stools")


def bottles(f, rng, lx, ly, z0, width, n=7):
    """A row of back-bar bottles on a shelf along ly: small cylinders in amber, green and clear glass, steel necks."""
    mats = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n + rng.uniform(-4.0, 4.0)
        f.cyl("bottle", mats[i % 3], lx, ly + u, z0, z0 + 26.0, 4.2)
        f.cyl("bottle_neck", "steel", lx, ly + u, z0 + 26.0, z0 + 33.0, 1.6)
    bump("bottles", n)


def string_lights(f, p0, p1, sag=55.0):
    """A festoon string between two points (lx, ly, z) in frame f: short wire segments on a sagging curve and a
    warm globe bulb every other joint."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(4, int(dist / 45.0))
    yaw = math.degrees(math.atan2(dy, dx))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(n):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2.0, (pts[i][1] + pts[i + 1][1]) / 2.0
        mz = (pts[i][2] + pts[i + 1][2]) / 2.0
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2])
        # photoreal fix: pitch each segment along the sag curve (positive pitch raises +x, as Frame.rod assumes);
        # unpitched segments stepped at every joint and never met the bulbs
        sdz = pts[i + 1][2] - pts[i][2]
        plan = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        f.boxc("string_wire", "black", mx, my, mz, seg + 4.0, 1.8, 1.8, yaw=yaw,
               pitch=math.degrees(math.atan2(sdz, plan)))
        if i % 2 == 0:
            f.ell("string_bulb", "bulb", pts[i][0], pts[i][1], pts[i][2] - 9.0, 5.5, 5.5, 7.0)
    bump("string lights")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit with a warm glow and four low sofas round it, backs outward, facing the fire."""
    f.cyl("firepit", "stone_white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 44.0, 48.0)
    f.light("fire_light", lx, ly, z0 + 95.0, 260.0, 520.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 215.0, 0.0)
        sofa(f, sx, sy, z0, a + 180.0, rng.choice(SOFA), width=190.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low white frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_panel", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=-40.0)   # photoreal fix: pitch +40 raised the front edge like a ramp; -40 puts the low edge on the cushion and the top at the rear
    bump("loungers")


def umbrella(f, lx, ly, z0, mk):
    """A round beach umbrella: a steel pole in a weighted base and a sloping cone canopy (photoreal pass: one
    cone at the old panels' rim and hub heights instead of eight flat slabs crossing at the centre)."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 250.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, z0 + 214.0, z0 + 252.0, 118.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, curtains tied back at the front
    (+x local) corners and drawn at the back, a cushioned day bed, a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("linen_chalk", "awning_cream"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white_panel", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "linen_chalk", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                           # tied back at the front
        cf.box("cabana_curtain", "linen_chalk", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white_panel", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "linen_chalk", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", rng.choice(SOFA), -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    cf.light("cabana_light", 0.0, 0.0, 220.0, 120.0, 450.0, (255, 214, 170))
    bump("cabanas")


def glass_rail(f, lx0, lx1, ly0, ly1, z0, gap=None):
    """A glass panel rail with a steel top rail along one straight edge from (lx0, ly0) to (lx1, ly1) at deck z0.
    gap, if given, is (lo, hi) along the edge's length to leave open (an entrance or roof access)."""
    length = math.hypot(lx1 - lx0, ly1 - ly0)
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    segs = []
    if gap is None:
        segs = [(0.0, length)]
    else:
        if gap[0] > 30.0:
            segs.append((0.0, gap[0]))
        if length - gap[1] > 30.0:
            segs.append((gap[1], length))
    for (a, b) in segs:
        seg_len = b - a
        mid = (a + b) / 2.0
        mx, my = lx0 + (lx1 - lx0) * mid / length, ly0 + (ly1 - ly0) * mid / length
        f.boxc("rail_glass", "glass", mx, my, z0 + 57.0, seg_len, 3.0, 104.0, yaw=yaw)
        f.boxc("rail_top", "steel", mx, my, z0 + 112.0, seg_len, 7.0, 6.0, yaw=yaw)
        np_ = max(2, int(seg_len // 450.0) + 1)
        for i in range(np_):
            t = a + seg_len * i / (np_ - 1.0)
            px, py = lx0 + (lx1 - lx0) * t / length, ly0 + (ly1 - ly0) * t / length
            f.cyl("rail_post", "steel", px, py, z0, z0 + 112.0, 3.5)
    bump("glass rail runs")


def name_sign(f, label, name, lx, ly, z0, z1, width, size=44.0, board_mk="dark_metal", facing_yaw=0.0):
    """A lit name board on a fascia facing local +x (turned facing_yaw more): a dark board with a brass edge and
    light lettering. lx, ly is the face it mounts on; z0..z1 are frame-local heights (the sub-frame keeps z 0)."""
    sf = f.sub(lx, ly, yaw=facing_yaw)
    sf.box(label + "_board", board_mk, 6.0, 0.0, z0, z1, 6.0, width)
    sf.box(label + "_edge", "brass", 10.0, 0.0, z1 - 2.0, z1, 3.0, width)
    sf.text(label + "_text", name, 12.0, 0.0, (z0 + z1) / 2.0, size, (255, 238, 205))
    bump("name signs")


# ------------------------------------------------------------------ corner cafe
def build_cafe(b, s, rng, name):
    """A corner cafe on its plinth (site w = depth front-to-back, d = width along the street; the pavilion at the
    back -x, the patio at the front +x): stone walls, a lit interior with counter and pendants, a striped awning,
    bistro tables and sofas, planters, string lights and the name on the fascia."""
    f = site_frame(b, s)
    plinth(f, s)
    w, d = s["w"], s["d"]
    # pavilion shell: back and side walls, open front on slim columns, flat roof with a lit soffit
    f.box("cafe_back_wall", "stone_white", -w / 2.0 + 13.0, 0.0, 0.0, 320.0, 26.0, d - 60.0)
    for sy in (-1.0, 1.0):
        f.box("cafe_side_wall", "stone_white", -w / 4.0 - 75.0, sy * (d / 2.0 - 43.0), 0.0, 320.0, w / 2.0 - 150.0, 26.0)
    # photoreal fix: the lit back panel hung 30 cm above the floor (a dark slot behind the counter) and its face
    # sat exactly on the floor's west edge; it now stands on the floor, 4 cm clear of that edge
    f.box("cafe_interior", "int_cafe", -w / 2.0 + 36.0, 0.0, 2.0, 300.0, 6.0, d - 140.0)
    _fx0, _fx1 = -w / 2.0 + 43.0, -16.0                  # interior floor: back panel to just short of the column faces (no coplanar ends), top clear of the cap
    f.box("cafe_floor", "interior_floor", (_fx0 + _fx1) / 2.0, 0.0, -3.0, 1.5, _fx1 - _fx0, d - 116.0)
    f.box("cafe_roof", "black", -w / 4.0 - 60.0, 0.0, 320.0, 344.0, w / 2.0 + 120.0, d - 20.0)
    f.box("cafe_soffit", "soffit_glow", -320.0, 0.0, 316.0, 320.0, 560.0, d - 90.0)
    for ly in (-d / 2.0 + 90.0, -d / 6.0, d / 6.0, d / 2.0 - 90.0):
        f.box("cafe_column", "black", -20.0, ly, 0.0, 320.0, 14.0, 14.0)
    # counter with an espresso machine, pastry case and cup shelves; pendant globes over it
    f.box("cafe_counter", "stone_cream", -w / 4.0 - 170.0, 0.0, 0.0, 104.0, 62.0, d - 340.0)
    f.box("cafe_counter_top", "table_top", -w / 4.0 - 170.0, 0.0, 104.0, 112.0, 76.0, d - 310.0)
    f.box("espresso", "steel", -w / 4.0 - 185.0, -d / 4.0, 112.0, 152.0, 46.0, 90.0)
    for dy in (-24.0, 0.0, 24.0):
        f.cyl("espresso_knob", "black", -w / 4.0 - 185.0, -d / 4.0 + dy, 152.0, 158.0, 4.0)
    # photoreal pass detail: the machine's group-head bar and drip tray on its front face, and a steel frame
    # round the pastry case (was a bare steel block beside a bare glass block)
    f.box("espresso_bar", "black", -w / 4.0 - 158.0, -d / 4.0, 132.0, 140.0, 10.0, 80.0)
    f.box("espresso_tray", "dark_metal", -w / 4.0 - 166.0, -d / 4.0, 112.0, 116.0, 16.0, 86.0)
    f.box("pastry_case", "glass", -w / 4.0 - 160.0, d / 4.0, 112.0, 142.0, 40.0, 120.0)
    for sy in (-1.0, 1.0):
        f.box("pastry_frame", "steel", -w / 4.0 - 160.0, d / 4.0 + sy * 58.0, 112.0, 142.0, 44.0, 4.0)
    f.box("pastry_top", "steel", -w / 4.0 - 160.0, d / 4.0, 142.0, 145.0, 46.0, 124.0)
    f.box("pastry_shelf", "table_top", -w / 4.0 - 160.0, d / 4.0, 118.0, 121.0, 34.0, 110.0)
    for k in range(2):                                    # cup shelves on the back wall
        f.box("cup_shelf", "dark_metal", -w / 2.0 + 74.0, -d / 5.0, 150.0 + k * 55.0, 154.0 + k * 55.0, 34.0, 300.0)
        for i in range(5):
            f.cyl("cup", "white_panel", -w / 2.0 + 74.0, -d / 5.0 - 110.0 + i * 55.0, 154.0 + k * 55.0, 166.0 + k * 55.0, 6.0)
    for ly in (-d / 4.0, 0.0, d / 4.0):
        f.cyl("pendant_rod", "black", -w / 4.0 - 60.0, ly, 250.0, 320.0, 2.0)
        f.ell("pendant_globe", "bulb", -w / 4.0 - 60.0, ly, 238.0, 10.0, 10.0, 12.0)
    f.light("cafe_light", -w / 4.0 - 60.0, 0.0, 230.0, 500.0, 800.0)
    f.box("menu_board", "dark_metal", -w / 2.0 + 50.0, d / 4.0, 170.0, 265.0, 8.0, 250.0)   # menu on the back wall
    for mz in (192.0, 218.0, 244.0):
        f.box("menu_line", "table_top", -w / 2.0 + 56.0, d / 4.0, mz, mz + 4.0, 3.0, 190.0)
    # striped awning over the first row of patio tables, its top edge tucked under the soffit, clear of the sign
    n = 6
    for i in range(n):
        ly = -d / 2.0 + 80.0 + (d - 160.0) * (i + 0.5) / n
        f.boxc("cafe_awning", "awning_teal" if i % 2 else "awning_cream", 70.0, ly, 278.0, 360.0,
               (d - 160.0) / n - 1.0, 4.0, pitch=-10.0)
    # photoreal fix: the awning's top edge stopped 7 cm short of the soffit with nothing holding it; a header
    # rail along that edge and two straps up into the soffit carry it
    f.box("awning_rail", "black", -102.0, 0.0, 300.0, 310.0, 10.0, d - 160.0)
    for sy in (-1.0, 1.0):
        f.box("awning_strap", "black", -102.0, sy * (d / 2.0 - 120.0), 310.0, 318.0, 6.0, 10.0)
    # patio: bistro tables in a row, a sofa pair at the front, planters and string lights
    for ly in (-d / 3.2, 0.0, d / 3.2):
        bistro_set(f, rng, 190.0, ly, 0.0, umbrella_mk=None, chairs=2, yaw0=rng.uniform(0.0, 180.0))
    for sy in (-1.0, 1.0):
        sofa(f, w / 2.0 - 220.0, sy * d / 4.6, 0.0, 0.0, rng.choice(SOFA))
        topiary(f, w / 2.0 - 90.0, sy * (d / 2.0 - 70.0), 0.0, kind=0, size=1.1)
        bollard(f, w / 2.0 - 15.0, sy * (d / 2.0 - 40.0), 0.0)
    coffee_table(f, w / 2.0 - 190.0, 0.0, 0.0, 90.0)      # a shared low table between the sofa pair, clear of the beds
    for sy in (-1.0, 1.0):                                 # planter beds along the front edge, gap in the middle
        planter_bed(f.sub(w / 2.0 - 130.0, sy * d / 5.2, yaw=90.0), rng, 0.0, 0.0, 0.0, d / 3.2, 60.0)
    for sy in (-1.0, 1.0):                                 # string-light posts at the patio corners and mid-front
        f.cyl("string_post", "black", w / 2.0 - 190.0, sy * (d / 2.0 - 90.0), 0.0, 285.0, 4.0)
        f.cyl("string_post", "black", 240.0, sy * (d / 2.0 - 90.0), 0.0, 285.0, 4.0)
    string_lights(f, (w / 2.0 - 190.0, -(d / 2.0 - 90.0), 285.0), (w / 2.0 - 190.0, d / 2.0 - 90.0, 285.0))
    string_lights(f, (240.0, -(d / 2.0 - 90.0), 285.0), (240.0, d / 2.0 - 90.0, 285.0))
    string_lights(f, (w / 2.0 - 190.0, -(d / 2.0 - 90.0), 285.0), (240.0, -(d / 2.0 - 90.0), 285.0))
    string_lights(f, (w / 2.0 - 190.0, d / 2.0 - 90.0, 285.0), (240.0, d / 2.0 - 90.0, 285.0))
    tree(f, rng, w / 2.0 - 260.0, -d / 2.0 + 120.0, 0.0, 560.0)
    name_sign(f, "cafe_sign", name, -3.0, 0.0, 296.0, 340.0, d - 240.0, size=46.0)   # photoreal fix: board back now on the roof edge face (was a 5 cm float)
    f.light("cafe_patio_light", 260.0, 0.0, 260.0, 400.0, 900.0)
    bump("corner cafes")
    log(f"  cafe '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ neighbourhood pub
def build_pub(b, s, rng, name):
    """A neighbourhood pub on its plinth: a stone pier-and-glass front with a lit interior, a long bar with
    back-bar bottles and stools, a dining table with chairs, a fireplace lounge, and a pergola patio with long
    tables, a fire pit, sofas, planters and string lights. The name is on the head beam; a blade sign hangs at
    the corner pier."""
    f = site_frame(b, s)
    plinth(f, s)
    w, d = s["w"], s["d"]
    fx = -w / 4.0 + 100.0                                  # the shopfront line (pavilion behind at -x, patio +x)
    # shell: back and side walls, flat roof; front wall of stone piers, a head beam and glass between
    f.box("pub_back_wall", "stone_cream", -w / 2.0 + 13.0, 0.0, 0.0, 360.0, 26.0, d - 60.0)
    for sy in (-1.0, 1.0):
        f.box("pub_side_wall", "stone_cream", -w / 4.0 - 100.0, sy * (d / 2.0 - 43.0), 0.0, 360.0, w / 2.0 - 200.0, 26.0)
    # photoreal fix: as at the cafe, the lit back panel hung 30 cm off the floor; it now stands on it
    f.box("pub_interior", "int_pub", -w / 2.0 + 44.0, 0.0, 2.0, 330.0, 6.0, d - 150.0)
    _fx0, _fx1 = -w / 2.0 + 41.0, fx + 24.0              # interior floor: back panel to just short of the pier faces (no coplanar ends), top clear of the cap
    f.box("pub_floor", "interior_floor", (_fx0 + _fx1) / 2.0, 0.0, -3.0, 1.5, _fx1 - _fx0, d - 116.0)
    f.box("pub_roof", "black", -w / 4.0 - 60.0, 0.0, 360.0, 386.0, w / 2.0 + 160.0, d - 10.0)
    f.box("pub_soffit", "soffit_glow", fx + 60.0, 0.0, 352.0, 360.0, 180.0, d - 110.0)
    tiers = (-d / 2.0 + 60.0, -d / 6.0, d / 6.0, d / 2.0 - 60.0)
    for ly in tiers:
        f.box("pub_pier", "stone_white", fx, ly, 0.0, 360.0, 55.0, 120.0)
    f.box("pub_head", "stone_white", fx, 0.0, 296.0, 360.0, 55.0, d - 40.0)
    f.box("pub_riser", "dark_metal", fx, 0.0, 0.0, 48.0, 40.0, d - 140.0)
    for i in range(3):                                     # glass bays between the piers, mullioned
        a, bb = tiers[i] + 60.0, tiers[i + 1] - 60.0
        f.box("pub_glass", "glass", fx + 6.0, (a + bb) / 2.0, 48.0, 296.0, 3.0, bb - a)
        for u in (a + (bb - a) / 3.0, a + 2.0 * (bb - a) / 3.0):
            f.box("pub_mullion", "black", fx + 8.0, u, 48.0, 296.0, 6.0, 7.0)
    door_y = d / 6.0 + 130.0                               # a brass-handled door in the middle bay
    # photoreal fix: the door sat proud of the glazing and its handle floated 6 cm off the door face; the leaf
    # now sits in the glass line (face with the mullions) and the pull bar touches it
    f.box("pub_door", "dark_metal", fx + 6.0, door_y, 0.0, 250.0, 8.0, 110.0)
    f.cyl("door_handle", "brass", fx + 12.0, door_y - 38.0, 95.0, 160.0, 2.2)
    f.box("pub_step", "plinth_cap", fx + 55.0, door_y, -4.0, 3.0, 110.0, 160.0)
    # the bar: counter along the back wall, shelves of bottles behind it, five stools, a brass foot rail
    bar_y0, bar_y1 = -d / 3.4, d / 3.4
    f.box("bar_counter", "dark_metal", -w / 2.0 + 190.0, (bar_y0 + bar_y1) / 2.0, 0.0, 106.0, 62.0, bar_y1 - bar_y0)
    f.box("bar_top", "table_top", -w / 2.0 + 190.0, (bar_y0 + bar_y1) / 2.0, 106.0, 114.0, 78.0, bar_y1 - bar_y0 + 30.0)
    f.rod("foot_rail", "brass", -w / 2.0 + 252.0, (bar_y0 + bar_y1) / 2.0, 28.0, bar_y1 - bar_y0 - 20.0, 2.6, roll=90.0)
    for ly in (bar_y0 + 60.0, (bar_y0 + bar_y1) / 2.0, bar_y1 - 60.0):   # photoreal fix: brackets from the counter face to the rail (it floated 31 cm out)
        f.rod("foot_rail_bracket", "brass", -w / 2.0 + 236.0, ly, 28.0, 34.0, 1.8, pitch=90.0)
    for ly in (-d / 3.4 + 60.0, -d / 6.8, 0.0, d / 6.8, d / 3.4 - 60.0):
        bar_stool(f, -w / 2.0 + 320.0, ly, 0.0)
    for k in range(2):
        f.box("backbar_shelf", "dark_metal", -w / 2.0 + 96.0, (bar_y0 + bar_y1) / 2.0, 130.0 + k * 62.0,
              135.0 + k * 62.0, 30.0, bar_y1 - bar_y0 + 40.0)
        bottles(f, rng, -w / 2.0 + 96.0, (bar_y0 + bar_y1) / 2.0, 135.0 + k * 62.0, bar_y1 - bar_y0 + 10.0, n=9)
    for ly in (-d / 4.0, 0.0, d / 4.0):
        f.cyl("pub_pendant_rod", "black", -w / 2.0 + 300.0, ly, 280.0, 360.0, 2.0)
        f.ell("pub_pendant", "bulb", -w / 2.0 + 300.0, ly, 266.0, 11.0, 11.0, 13.0)
    f.light("pub_bar_light", -w / 2.0 + 300.0, 0.0, 250.0, 600.0, 900.0)
    # one dining table with four chairs near the windows at the south end of the room, clear of the bar stools
    tx, ty = fx - 120.0, -d / 3.4
    f.cyl("dining_top", "table_top", tx, ty, 72.0, 76.0, 55.0)
    f.cyl("dining_stem", "black", tx, ty, 0.0, 72.0, 4.0)
    f.cyl("dining_foot", "black", tx, ty, -1.0, 2.0, 28.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx_, cy_ = rel(tx, ty, a, 95.0, 0.0)
        cf = f.sub(cx_, cy_, yaw=a + 180.0)
        cf.box("dining_chair_seat", "chair", 0.0, 0.0, 45.0, 49.0, 42.0, 42.0)
        cf.box("dining_chair_back", "chair", -20.0, 0.0, 49.0, 89.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("dining_chair_leg", "black", dx, dy, 0.0, 45.0, 2.5, 2.5)
    # a fireplace on the north side wall at the window end, with a sofa and coffee table facing it
    fpx = fx - 110.0
    fy = d / 2.0 - 95.0
    f.box("fireplace", "stone_white", fpx, fy, 0.0, 190.0, 260.0, 46.0)
    f.box("firebox", "black", fpx, fy - 26.0, 18.0, 118.0, 150.0, 6.0)
    f.box("fireplug", "fire", fpx, fy - 31.0, 24.0, 52.0, 110.0, 4.0)
    f.box("mantel", "dark_metal", fpx, fy - 4.0, 190.0, 198.0, 300.0, 60.0)
    f.light("fireplace_light", fpx, fy - 80.0, 130.0, 300.0, 600.0, (255, 175, 115))
    sofa(f, fpx, fy - 410.0, 0.0, 90.0, rng.choice(SOFA))
    coffee_table(f, fpx, fy - 300.0, 0.0, 0.0)
    # pergola patio: posts, beams and slats, long tables with benches, string lights
    px0, px1 = fx + 220.0, w / 2.0 - 260.0
    for px in (px0, px1):
        for sy in (-1.0, 1.0):
            f.box("pergola_post", "dark_metal", px, sy * (d / 2.0 - 110.0), 0.0, 280.0, 16.0, 16.0)
    for sy in (-1.0, 1.0):
        f.box("pergola_beam", "dark_metal", (px0 + px1) / 2.0, sy * (d / 2.0 - 110.0), 280.0, 296.0, px1 - px0 + 16.0, 14.0)
    for px in (px0, px1):
        f.box("pergola_beam", "dark_metal", px, 0.0, 280.0, 296.0, 14.0, d - 204.0)
    nslat = max(3, int((px1 - px0) / 55.0))
    for i in range(nslat):
        px = px0 + (px1 - px0) * (i + 0.5) / nslat
        f.box("pergola_slat", "steel", px, 0.0, 296.0, 302.0, 9.0, d - 190.0)
    for ly in (-d / 4.0, d / 4.0):                         # two long communal tables with benches
        f.box("long_table_top", "table_top", (px0 + px1) / 2.0, ly, 74.0, 78.0, px1 - px0 - 300.0, 95.0)
        for dx in (-(px1 - px0) / 2.0 + 220.0, (px1 - px0) / 2.0 - 220.0):
            f.box("long_table_leg", "black", (px0 + px1) / 2.0 + dx, ly, 0.0, 74.0, 10.0, 80.0)
        for sy in (-1.0, 1.0):
            f.box("long_bench", "steel", (px0 + px1) / 2.0, ly + sy * 78.0, 44.0, 49.0, px1 - px0 - 340.0, 14.0)
            for dx in (-(px1 - px0) / 2.0 + 240.0, (px1 - px0) / 2.0 - 240.0):
                f.box("long_bench_leg", "black", (px0 + px1) / 2.0 + dx, ly + sy * 78.0, 0.0, 44.0, 6.0, 10.0)
    string_lights(f, (px0, -(d / 2.0 - 110.0), 275.0), (px0, d / 2.0 - 110.0, 275.0))
    string_lights(f, ((px0 + px1) / 2.0, -(d / 2.0 - 110.0), 275.0), ((px0 + px1) / 2.0, d / 2.0 - 110.0, 275.0))
    string_lights(f, (px1, -(d / 2.0 - 110.0), 275.0), (px1, d / 2.0 - 110.0, 275.0))
    # fire-pit lounge in front of the pergola, a bench facing it, planters along the front edge, a tree, bollards
    fire_pit(f, rng, w / 2.0 - 330.0, 0.0, 0.0)
    bench(f, w / 2.0 - 210.0, 0.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):
        planter_bed(f.sub(w / 2.0 - 130.0, sy * d / 4.0, yaw=90.0), rng, 0.0, 0.0, 0.0, d / 2.0 - 220.0, 60.0)
    tree(f, rng, w / 2.0 - 560.0, -d / 2.0 + 170.0, 0.0, 600.0)
    for sy in (-1.0, 1.0):
        bollard(f, w / 2.0 - 60.0, sy * (d / 2.0 - 120.0), 0.0)
        topiary(f, fx + 150.0, sy * (d / 2.0 - 120.0), 0.0, kind=1, size=1.0)
    f.light("pub_patio_light", (px0 + px1) / 2.0, 0.0, 250.0, 500.0, 1000.0)
    name_sign(f, "pub_sign", name, fx + 24.5, 0.0, 300.0, 352.0, d - 300.0, size=50.0)   # photoreal fix: board back on the head-beam face (was a 5 cm float)
    # blade sign hanging from the south corner pier, lettered on its street face
    by = -(d / 2.0 - 60.0)
    f.box("blade_sign", "dark_metal", fx + 40.0, by, 238.0, 322.0, 84.0, 8.0)
    f.box("blade_edge", "brass", fx + 82.0, by, 238.0, 322.0, 3.0, 12.0)
    # photoreal fix: the old iron rod ran along y inside the pier, buried and holding nothing; an arm out of
    # the pier face over the blade, with two straps down to the blade's top edge, carries it instead
    f.rod("blade_iron", "black", fx + 40.0, by, 330.0, 120.0, 2.2, pitch=90.0)
    for sx in (fx + 18.0, fx + 64.0):
        f.cyl("blade_strap", "black", sx, by, 322.0, 330.0, 1.8)
    f.text("blade_text", name.split()[0].upper(), fx + 40.0, by - 8.0, 280.0, 34.0, (255, 238, 205), yaw=-90.0)
    bump("pubs")
    log(f"  pub '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ pool club
def build_pool_club(b, clear, s, rng, name):
    """The pool club on its plinth (built round an open shaft over the basin): a rectangular pool with coping,
    visible submerged steps and a swim-up bar, a beach bar at the far end, cabanas, loungers on a sand strip,
    palms, string lights over the water, a fire-pit lounge, and a glass rail round the deck with an entrance gap
    and steps down. Layout centres scale with the site (k = site / 3000 x 2200) so the smaller fallback sizes
    keep the same clearances round the water."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    k = min(w / 3000.0, d / 2200.0)
    bcx, bcy = 150.0 * k, 0.0
    bw_, bd_ = 1900.0 * k, 1000.0 * k
    pool_plinth(f, s, bcx, bcy, bw_ / 2.0 + 13.0, bd_ / 2.0 + 13.0)
    steps_down(f, clear, s, d / 2.0, 420.0, lx=0.0, what=f"pool club steps {s['block']}")
    claim_site(clear, s, 20.0)
    # basin: floor, walls, coping, water, submerged steps at the west (shallow) end
    f.box("basin_floor", "basin", bcx, bcy, -165.0, -140.0, bw_ + 30.0, bd_ + 30.0)
    for sx in (-1.0, 1.0):
        f.box("basin_wall", "basin", bcx + sx * (bw_ / 2.0 + 7.0), bcy, -165.0, 0.0, 14.0, bd_ + 30.0)
        f.box("basin_wall", "basin", bcx, bcy + sx * (bd_ / 2.0 + 7.0), -165.0, 0.0, bw_ + 30.0, 14.0)
        f.box("coping", "stone_white", bcx + sx * (bw_ / 2.0 + 37.0), bcy, 0.0, 7.0, 60.0, bd_ + 134.0)
        f.box("coping", "stone_white", bcx, bcy + sx * (bd_ / 2.0 + 37.0), 0.0, 7.0, bw_ + 74.0, 60.0)
    f.box("pool_water", "pool_water", bcx, bcy, -46.0, -38.0, bw_, bd_)
    for kk in range(4):                                    # steps down into the water at the west end
        f.box("pool_step", "stone_white", bcx - bw_ / 2.0 + 35.0 + kk * 34.0, bcy, -150.0 + kk * 38.0,
              -112.0 + kk * 38.0, 34.0, 380.0)
    for ly in (-300.0, 300.0):                             # steel ladder rails beside the steps, over the coping
        f.cyl("ladder_rail", "steel", bcx - bw_ / 2.0 + 40.0, bcy + ly, -140.0, 75.0, 2.6)
        f.rod("ladder_grip", "steel", bcx - bw_ / 2.0 - 60.0, bcy + ly, 72.0, 210.0, 2.6, pitch=90.0)
        f.cyl("ladder_rail", "steel", bcx - bw_ / 2.0 - 160.0, bcy + ly, 0.0, 75.0, 2.6)
    # photoreal fix: stripes and sand started exactly on the cap top (0.5), sharing that face; they now embed
    # 0.4 cm into the cap (sand top 3.4, so the loungers and umbrella bases at z 3 sit 0.4 into it)
    f.box("deck_stripe", "dark_metal", bcx, bcy - bd_ / 2.0 - 130.0, 0.1, 2.0, bw_ + 500.0 * k, 10.0)
    f.box("deck_stripe", "dark_metal", bcx, bcy + bd_ / 2.0 + 130.0, 0.1, 2.0, bw_ + 500.0 * k, 10.0)
    # a sand strip along the south deck where the loungers stand (banked against the coping)
    f.box("sand_strip", "sand", bcx - 100.0 * k, -(bd_ / 2.0 + 280.0 * k) - 10.0, 0.1, 3.4, bw_ + 300.0 * k, 380.0)
    # swim-up bar across the east end of the pool: counter over the water, stools standing in it, a shelf behind
    bx = bcx + bw_ / 2.0 - 60.0
    shelf_x = bcx + bw_ / 2.0 + 190.0 * k
    # photoreal fix: the counter stopped 25 cm short of the basin wall, a freestanding pier in the water with
    # the bartender's side a water slot; it now runs through the wall to the coping (front face 5 cm east)
    f.box("swimup_counter", "stone_white", bx + 25.0, bcy, -140.0, 104.0, 110.0, 760.0 * k)
    f.box("swimup_top", "table_top", bx + 25.0, bcy, 104.0, 112.0, 132.0, 800.0 * k)
    for ly in (-300.0 * k, -100.0 * k, 100.0 * k, 300.0 * k):
        f.cyl("swimup_stool_seat", "dark_metal", bx - 85.0, bcy + ly, -14.0, -4.0, 22.0)
        f.cyl("swimup_stool_stem", "steel", bx - 85.0, bcy + ly, -140.0, -14.0, 3.0)
    f.box("swimup_shelf_back", "stone_cream", shelf_x, bcy, 0.0, 250.0, 24.0, 820.0 * k)
    for kk in range(2):
        f.box("swimup_shelf", "dark_metal", shelf_x - 26.0, bcy, 120.0 + kk * 66.0, 124.0 + kk * 66.0, 28.0, 780.0 * k)
        bottles(f, rng, shelf_x - 26.0, bcy, 124.0 + kk * 66.0, 740.0 * k, n=11)
    for sy in (-1.0, 1.0):                                 # canopy over the swim-up bar, posts on the deck
        f.box("swimup_post", "dark_metal", shelf_x - 30.0, bcy + sy * 410.0 * k, 0.0, 300.0, 14.0, 14.0)
        f.box("swimup_post", "dark_metal", bx + 70.0, bcy + sy * 410.0 * k, 0.0, 300.0, 14.0, 14.0)
    f.box("swimup_canopy", "black", (bx + shelf_x) / 2.0 + 30.0, bcy, 300.0, 322.0, shelf_x - bx + 170.0, 900.0 * k)
    f.box("swimup_soffit", "soffit_glow", (bx + shelf_x) / 2.0 + 30.0, bcy, 296.0, 300.0, shelf_x - bx + 140.0, 860.0 * k)
    # photoreal fix: the sign floated west of and below the canopy edge holding nothing; its board now overlaps
    # the canopy's west edge and its top embeds 6 cm into the canopy slab
    name_sign(f, "pool_sign", name, bx - 48.0, bcy, 260.0, 306.0, 760.0 * k, size=42.0, facing_yaw=180.0)
    for ly in (-240.0 * k, 0.0, 240.0 * k):
        f.ell("swimup_lantern", "lantern", bx + 30.0, bcy + ly, 286.0, 9.0, 9.0, 11.0)   # top 1 cm into the soffit (was a 3 cm float)
    f.light("pool_bar_light", bx + 40.0, bcy, 260.0, 500.0, 900.0)
    # beach bar at the west end: counter, canopy on posts, bottles, stools on the deck
    wx = bcx - bw_ / 2.0 - 250.0 * k
    f.box("beachbar_counter", "stone_white", wx, bcy, 0.0, 104.0, 62.0, 700.0 * k)
    f.box("beachbar_top", "table_top", wx, bcy, 104.0, 112.0, 78.0, 740.0 * k)
    for ly in (-240.0 * k, 0.0, 240.0 * k):
        bar_stool(f, wx + 95.0, bcy + ly, 0.0)
    f.box("beachbar_shelf", "dark_metal", wx - 120.0, bcy, 150.0, 154.0, 28.0, 660.0 * k)
    bottles(f, rng, wx - 120.0, bcy, 154.0, 620.0 * k, n=9)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("beachbar_post", "dark_metal", wx + sx * 90.0, bcy + sy * 360.0 * k, 0.0, 295.0, 13.0, 13.0)
    f.box("beachbar_canopy", "black", wx, bcy, 295.0, 316.0, 260.0, 820.0 * k)
    f.box("beachbar_soffit", "soffit_glow", wx, bcy, 291.0, 295.0, 220.0, 780.0 * k)
    f.light("pool_beachbar_light", wx, bcy, 255.0, 500.0, 900.0)
    # photoreal fix: the board floated 5 cm east of the canopy face and 3 cm below its slab; it now mounts on
    # that face with its top 7 cm into the canopy edge
    name_sign(f, "beachbar_sign", name, wx + 127.0, bcy, 258.0, 302.0, 700.0 * k, size=38.0)
    # cabanas along the north deck and the west deck, facing the water; loungers on the sand to the south
    cabana(f, rng, bcx - bw_ / 6.0, bcy + bd_ / 2.0 + 300.0 * k, 0.0, -90.0)
    cabana(f, rng, bcx + bw_ / 4.0 + 100.0 * k, bcy + bd_ / 2.0 + 300.0 * k, 0.0, -90.0)
    cabana(f, rng, -w / 2.0 + 210.0, bcy + bd_ / 2.0 + 150.0 * k, 0.0, 0.0)
    for lx in (bcx - bw_ / 3.0, bcx, bcx + bw_ / 3.0):
        ly = bcy - bd_ / 2.0 - 280.0 * k
        for sgn in (-1.0, 1.0):
            lounger(f, lx + sgn * 85.0, ly, 3.0, 90.0, rng.choice(SOFA))
        umbrella(f, lx, ly - 150.0 * k, 3.0, rng.choice(("umbrella", "awning_navy", "awning_sage")))
    lounger(f, -w / 2.0 + 210.0, bcy - bd_ / 2.0 - 150.0 * k, 0.0, 0.0, rng.choice(SOFA))
    # palms at the deck corners and the west edge, topiary and bollards flanking the entrance, string lights
    for (px, py) in ((-w / 2.0 + 170.0, d / 2.0 - 170.0), (w / 2.0 - 170.0, d / 2.0 - 170.0),
                     (-w / 2.0 + 170.0, -(d / 2.0 - 170.0)), (-w / 2.0 + 120.0, 0.0)):
        palm(f, rng, px, py, 0.0, rng.uniform(700.0, 860.0), uplight=True, light=True)
    for sy in (-1.0, 1.0):
        topiary(f, sy * 380.0, d / 2.0 - 190.0, 0.0, kind=1, size=1.15)
        bollard(f, sy * 300.0, d / 2.0 - 60.0, 0.0)
    for lx in (bcx - bw_ / 2.0 + 60.0, bcx, bcx + bw_ / 2.0 + 40.0):
        for sy in (-1.0, 1.0):
            f.cyl("pool_string_post", "black", lx, bcy + sy * (bd_ / 2.0 + 240.0 * k), 0.0, 310.0, 4.0)
        string_lights(f, (lx, bcy - (bd_ / 2.0 + 240.0 * k), 310.0), (lx, bcy + (bd_ / 2.0 + 240.0 * k), 310.0), sag=70.0)
    fire_pit(f, rng, bcx + bw_ / 2.0 + 150.0 * k, -(bd_ / 2.0 + 330.0 * k), 0.0)
    f.light("pool_light", bcx, bcy, 280.0, 700.0, 1800.0, (205, 228, 255))
    # glass rail round the plinth edge, with the entrance gap where the steps come up (+ly face, |lx| < 260)
    ex, ey = w / 2.0 + RIM - 30.0, d / 2.0 + RIM - 30.0
    glass_rail(f, -ex, ex, -ey, -ey, 0.0)
    glass_rail(f, -ex, ex, ey, ey, 0.0, gap=(ex - 260.0, ex + 260.0))
    glass_rail(f, -ex, -ex, -ey, ey, 0.0)
    glass_rail(f, ex, ex, -ey, ey, 0.0)
    # entrance totem by the steps, lettered toward the street (+ly); the post now ends level with the board
    # top it carries through (photoreal pass: the two tops shared one plane over the post)
    f.box("totem_post", "dark_metal", 420.0, ey - 90.0, 0.0, 306.0, 12.0, 12.0)
    name_sign(f, "totem_sign", name, 420.0, ey - 90.0, 170.0, 300.0, 560.0, size=36.0, facing_yaw=90.0)
    bump("pool clubs")
    log(f"  pool club '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}, "
        f"pool {bw_:.0f} x {bd_:.0f} cm")


# ------------------------------------------------------------------ rooftop lounge
ROOF_DECK = (1500.0, 1300.0)     # deck size built (the roof search needs a flat free 12 x 12 m; checked at 4 m margin)


def build_roof_lounge(b, cx, cy, z_roof, yaw, rng, name, tag):
    """A rooftop lounge on a found flat roof: a paver deck proud of the slab, a pergola bar with stools and
    bottles, sofas round a fire pit, cafe tables, planters, string lights and a glass rail with one access gap."""
    f = Frame(b, cx, cy, z_roof, yaw)
    w, d = ROOF_DECK
    f.box("roof_deck", "deck", 0.0, 0.0, 0.5, 9.0, w, d)
    z0 = 9.0
    # pergola over the back half (-x): four posts, beams, slats; the bar under its back edge
    px0, px1 = -w / 2.0 + 180.0, -60.0
    for px in (px0, px1):
        for sy in (-1.0, 1.0):
            f.box("roof_perg_post", "dark_metal", px, sy * (d / 2.0 - 170.0), z0, z0 + 270.0, 15.0, 15.0)
    for sy in (-1.0, 1.0):
        f.box("roof_perg_beam", "dark_metal", (px0 + px1) / 2.0, sy * (d / 2.0 - 170.0), z0 + 270.0, z0 + 285.0,
              px1 - px0 + 15.0, 13.0)
    for px in (px0, px1):
        f.box("roof_perg_beam", "dark_metal", px, 0.0, z0 + 270.0, z0 + 285.0, 13.0, d - 327.0)
    nslat = max(3, int((px1 - px0) / 55.0))
    for i in range(nslat):
        px = px0 + (px1 - px0) * (i + 0.5) / nslat
        f.box("roof_perg_slat", "steel", px, 0.0, z0 + 285.0, z0 + 291.0, 9.0, d - 320.0)
    f.box("roof_bar", "dark_metal", px0 + 110.0, 0.0, z0, z0 + 106.0, 60.0, d - 480.0)
    f.box("roof_bar_top", "table_top", px0 + 110.0, 0.0, z0 + 106.0, z0 + 114.0, 76.0, d - 450.0)
    for ly in (-d / 4.0, 0.0, d / 4.0):
        bar_stool(f, px0 + 235.0, ly, z0)
    f.box("roof_backbar", "stone_cream", px0 + 24.0, 0.0, z0, z0 + 240.0, 22.0, d - 500.0)
    for kk in range(2):
        f.box("roof_shelf", "dark_metal", px0 + 62.0, 0.0, z0 + 120.0 + kk * 60.0, z0 + 124.0 + kk * 60.0, 26.0, d - 540.0)
        bottles(f, rng, px0 + 62.0, 0.0, z0 + 124.0 + kk * 60.0, d - 580.0, n=8)
    for ly in (-d / 5.0, d / 5.0):
        f.ell("roof_lantern", "lantern", px0 + 200.0, ly, z0 + 250.0, 9.0, 9.0, 11.0)
        f.cyl("roof_lantern_rod", "black", px0 + 200.0, ly, z0 + 261.0, z0 + 285.0, 1.6)   # photoreal fix: a stem up to the pergola slats (the globes floated 24 cm under them)
    f.light("roof_bar_light", px0 + 200.0, 0.0, z0 + 240.0, 450.0, 850.0)
    # photoreal fix: the board floated east of and below the pergola beam; it now hangs on that beam, top embedded
    name_sign(f, "roof_sign", name, px1 + 0.5, 0.0, z0 + 222.0, z0 + 274.0, d - 520.0, size=40.0)
    # sofas round a fire pit in the middle, cafe tables toward the front edge, planters along the back
    fire_pit(f, rng, 130.0, 0.0, z0)
    for ly in (-d / 3.4, d / 3.4):
        bistro_set(f, rng, w / 2.0 - 320.0, ly, z0, umbrella_mk=None, chairs=2, yaw0=rng.uniform(0.0, 180.0))
    for sy in (-1.0, 1.0):
        # photoreal move: beds 10 cm west, clear of the bar back (their east edge embedded 5 cm in it)
        planter_bed(f.sub(px0 + 45.0, sy * 280.0, yaw=90.0), rng, 0.0, 0.0, z0, 460.0, 60.0)
        topiary(f, w / 2.0 - 130.0, sy * (d / 2.0 - 160.0), z0, kind=0, size=1.1)
    tree(f, rng, w / 2.0 - 140.0, -250.0, z0, 520.0, grate=False)
    string_lights(f, (px1, -(d / 2.0 - 170.0), z0 + 265.0), (px1, d / 2.0 - 170.0, z0 + 265.0))
    string_lights(f, (px0, -(d / 2.0 - 170.0), z0 + 265.0), (px1, d / 2.0 - 170.0, z0 + 265.0))
    string_lights(f, (px0, d / 2.0 - 170.0, z0 + 265.0), (px1, -(d / 2.0 - 170.0), z0 + 265.0))
    f.light("roof_light", 100.0, 0.0, z0 + 260.0, 500.0, 1100.0)
    # glass rail inset from the deck edge, with one access gap on the back edge
    ex, ey = w / 2.0 - 70.0, d / 2.0 - 70.0
    glass_rail(f, -ex, ex, -ey, -ey, z0)
    glass_rail(f, -ex, ex, ey, ey, z0)
    glass_rail(f, ex, ex, -ey, ey, z0)
    glass_rail(f, -ex, -ex, -ey, ey, z0, gap=(ey - 70.0, ey + 70.0))
    bump("rooftop lounges")
    log(f"  rooftop lounge '{name}' ({tag}) at ({cx:.0f},{cy:.0f},{z_roof:.0f}) yaw {yaw:.0f}")


def find_roofs(clear, blocks):
    """Flat-roof candidate points (z, x, y, block) on the district blocks: Clearance.ground() traces on a 5 m
    lattice (the city_rooftops.py way), flat within 12 cm over 8 neighbours at 6.5 m, and at least 15 m above the
    lowest ground sampled round the block. Sorted highest first, seeded tie-break."""
    rng = random.Random(OP.seed("hang_neighborhoods-roofs"))
    cand = []
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        per = []
        for fx in (0.15, 0.5, 0.85):
            for (px, py) in ((x0 + 400.0, y0 + (y1 - y0) * fx), (x1 - 400.0, y0 + (y1 - y0) * fx),
                             (x0 + (x1 - x0) * fx, y0 + 400.0), (x0 + (x1 - x0) * fx, y1 - 400.0)):
                z = clear.ground(px, py)
                if z is not None:
                    per.append(z)
        if not per:
            log(f"roofs on {block}: no ground round the block, skipped")
            continue
        gmin = min(per)
        y = y0 + 1500.0
        while y <= y1 - 1500.0:
            x = x0 + 1500.0
            while x <= x1 - 1500.0:
                z = clear.ground(x, y)
                if z is not None and z >= gmin + 1500.0:
                    good = 0
                    for kk in range(8):
                        a = math.radians(kk * 45.0)
                        zn = clear.ground(x + 650.0 * math.cos(a), y + 650.0 * math.sin(a))
                        if zn is not None and abs(zn - z) <= 12.0:
                            good += 1
                    if good == 8:
                        cand.append((z, x, y, block, rng.random()))
                x += 500.0
            y += 500.0
    cand.sort(key=lambda c: (-c[0], c[4]))
    log(f"roof candidates: {len(cand)} flat points at least 15 m up on the district blocks")
    return cand


def place_roofs(b, clear, blocks, names):
    """Try each roof candidate for a lounge deck (1500 x 1300): the box checked with a 4 m margin (clear of
    rooftop plant, stairs and hatches), the roof flat under the whole deck, then claimed. At most two, on
    different blocks at least 80 m apart."""
    cand = find_roofs(clear, blocks)
    w, d = ROOF_DECK
    placed = []
    for (z, x, y, block, _r) in cand:
        if len(placed) >= 2:
            break
        if any(pb == block or math.hypot(x - px, y - py) < 8000.0 for (pb, px, py) in placed):
            continue
        yaw = 0.0
        x0, x1, y0, y1 = rect_bounds(x, y, w, d, yaw)
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 330.0, margin=400.0,
                              what=f"roof lounge on {block} at ({x:.0f},{y:.0f},{z:.0f})"):
            continue
        flat = True
        for (ox, oy) in ((0.0, 0.0), (-w / 2.0 + 80.0, -d / 2.0 + 80.0), (-w / 2.0 + 80.0, d / 2.0 - 80.0),
                         (w / 2.0 - 80.0, -d / 2.0 + 80.0), (w / 2.0 - 80.0, d / 2.0 - 80.0),
                         (-w / 2.0 + 80.0, 0.0), (w / 2.0 - 80.0, 0.0), (0.0, -d / 2.0 + 80.0), (0.0, d / 2.0 - 80.0)):
            zn = clear.ground(x + ox, y + oy)
            # photoreal fix: 6 cm, not 12 — the deck top is 9 cm over the slab, so a spot 12 cm high poked through it
            if zn is None or abs(zn - z) > 6.0:
                flat = False
                break
        if not flat:
            log(f"  roof lounge on {block} at ({x:.0f},{y:.0f}): roof not flat under the whole deck, skipped")
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"roof-{block}-{x:.0f}-{y:.0f}"))
        nm = names.pop() if names else "Vista Alta Lounge"
        try:
            build_roof_lounge(local, x, y, z, yaw, rng, nm, block)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED roof lounge on {block}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"roof lounge {block} (error)")
            continue
        b.merge(local)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + 330.0)
        placed.append((block, x, y))
    if not placed:
        log("roof lounges: no flat free roof at least 12 x 12 m and 15 m up found, none built")
    return len(placed)


# ------------------------------------------------------------------ run
def build_place(kind, b, clear, blocks, names):
    """Find and build one place of the given kind into batch b (its own Batch first, merged on success).
    Returns True when built. Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = {"pool": [(3000.0, 2200.0, 900.0, 300.0), (2600.0, 1900.0, 900.0, 300.0), (2300.0, 1700.0, 900.0, 300.0)],
             "cafe": [(1500.0, 1100.0, 720.0, 250.0), (1300.0, 1000.0, 720.0, 250.0), (1100.0, 900.0, 720.0, 250.0)],
             "pub": [(1900.0, 1500.0, 780.0, 250.0), (1600.0, 1300.0, 780.0, 250.0)]}[kind]
    max_tries = 260 if kind == "pool" else 170
    for (w, d, h, slope) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, h, f"{kind} {w / 100:.0f} x {d / 100:.0f} m", slope, max_tries)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"hang-{kind}-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "The Morning Room"
        try:
            if kind == "pool":
                build_pool_club(local, clear, s, rng, nm)          # claims its site itself, after its steps
            elif kind == "cafe":
                build_cafe(local, s, rng, nm)
                claim_site(clear, s)
            else:
                build_pub(local, s, rng, nm)
                claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {nm} (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append(f"{kind} (no clear spot)")
    return False


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    make_meshes()               # likewise: the three centred rounds exist before the old build comes down
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed("hang-names-" + k)).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    # the pool club first (the largest footprint is the hardest to fit), then cafes and pubs in turns
    plan = ["pool", "cafe", "pub", "cafe", "pub", "cafe", "pub"]
    for kind in plan:
        try:
            ok = build_place(kind, batch, clear, blocks, names[kind])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} (search error)")
            ok = False
        if not ok:
            log(f"no {kind} built this round (see skip lines above)")
    try:
        place_roofs(batch, clear, blocks, names["roof"])
    except Exception as e:  # noqa: BLE001
        log(f"FAILED roof lounge search: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("roof lounges (error)")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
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
