"""Bay boats, detail pass: the ten small boats in the bay become real motor yachts and day cruisers.

Derek's job (Ryan, Dec 9): "I'd like to focus on more details. ... the boats in the water?"
Replaces the bay_boat0..9 actors from tower_city_bay.py (same ten places, same yaw and length) with:
- a lofted hull (one unit mesh, scaled per boat): the topsides flare outward from the waterline to the deck, the stem
  is raked, and the sheer line rises toward the bow. Dark antifouling below and just above the waterline, a thin band
  of hull colour, a boot stripe, then the topsides. The deck is white and follows the sheer.
- a cabin narrower than the hull (side decks left and right) with a raked windscreen, sides that lean in a little,
  dark tinted glass in the windscreen and three panes a side, and a roof slab with a brow over the windscreen that
  overhangs the cockpit on two steel posts.
- boats of 18 m and up get a flybridge on that roof: a low raked screen, a helm console, a seat and an overhanging
  hardtop on four steel posts.
- teak cockpit, cleats, stainless rails (two rails on stanchions along the side decks, closing in a pulpit at the
  bow, following the sheer), a mast. Boats 0-3 get a swim platform at the transom.
- materials (made here, in /Game/Bay/BoatsDetail): glossy gel coat white / grey / navy (roughness 0.15), dark tinted
  glass (roughness 0.05, slightly metallic), stainless (metallic 1, roughness 0.25), matte antifouling.
The cargo ship is left alone.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/bay_boats_detail.py"
Safe to re-run: destroys every boatd_* actor first, removes only bay_boat<digit>_* actors, then rebuilds.
Writes bay_boats_detail.txt next to this file: what was removed, what was made, any error (traceback).

Everything is instanced: one actor per part and material for all ten boats (about 25 actors), not per boat.

How the meshes are made. The hull and cabin are skinned from rings of points into static meshes with a mesh
description (the way tower_city_bay.py builds its terrain). The script then reads the deck mesh back and compares its
winding with the engine cube: if the deck faces down, every mesh is rebuilt the other way round. If that whole path
raises, the fallback is the hull as stacked GeometryScript extrude slices (flare in steps, no sheer) and a box cabin;
the log says which one ran.

Units are cm, z is up. Water surface z -3750. Boat i at (x, y) with yaw in degrees, bow along +x turned by yaw.
The unit hull is 100 long (transom at x 0, bow tip at x 100), 33 wide at the deck, 100 tall at the stern (keel z 0,
waterline z 20, deck z 100, rising to 130 at the bow). Each boat scales it: x = length/100, y = beam/33,
z = height/100. The unit cabin is 100 long (back at x 0), 100 wide, 100 tall.
"""
import math
import os
import random
import re
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PREFIX = "boatd"
FOLDER = "Bay/BoatsDetail"
WZ = -3750.0                 # water surface
GAME = "/Game/Bay"
ASSETS = GAME + "/BoatsDetail"   # every asset this script makes lives here
OLD_HULL = ASSETS + "/SM_Boatd_Hull"   # the earlier rounds' hull mesh, not used any more

# name: (asset name, base colour, roughness, metallic, existing material to use if this one cannot be made)
MAT_SPECS = {
    "white": ("M_Boatd_GelWhite", (0.80, 0.81, 0.82), 0.15, 0.0, GAME + "/M_Bay_BoatWhite"),
    "grey": ("M_Boatd_GelGrey", (0.30, 0.32, 0.35), 0.15, 0.0, GAME + "/MI_Bay_Concrete"),
    "navy": ("M_Boatd_GelNavy", (0.02, 0.05, 0.13), 0.15, 0.0, GAME + "/M_Bay_ShipHull"),
    "glass": ("M_Boatd_Glass", (0.02, 0.035, 0.06), 0.05, 0.3, GAME + "/M_Bay_BoatGlass"),
    "steel": ("M_Boatd_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, GAME + "/M_Bay_Steel"),
    "antifoul": ("M_Boatd_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, GAME + "/M_Bay_BoatGlass"),
}
TEAK = GAME + "/MI_Bay_Boardwalk"
STRIPE = {"white": "navy", "grey": "white", "navy": "white"}     # boot stripe colour for each hull colour

# (x, y, yaw deg, length cm), same places as tower_city_bay.py boats()
BOATS = [(7000, 2000, 0, 1300), (7900, 1400, 0, 900), (8800, 2000, 0, 1100),
         (7300, -4500, 0, 1500), (8400, -3800, 0, 800), (9300, -4700, 0, 1000),
         (10500, 6900, 90, 1200), (13000, 3500, 40, 2200), (16500, -2500, 75, 1800), (19000, 11000, 20, 2600)]
COLOURS = ["white", "grey", "white", "navy", "white", "white", "navy", "grey", "white", "white"]
SWIM_PLATFORM = {0, 1, 2, 3}
FLY_MIN = 1800.0             # boats this long or longer get a flybridge and hardtop
RAKE = 25.0                  # box-cabin fallback windscreen rake, degrees (top leans back toward the stern)
FLY_RAKE = 35.0              # flybridge screen rake

LOG = []


def log(msg):
    LOG.append(str(msg))
    print("[boatd] " + str(msg))


# ------------------------------------------------------------------ boat frame
def to_world(x, y, yaw, lx, ly):
    """Boat-local (lx forward, ly to port) to world, for a boat at (x, y) with yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def xform(wx, wy, z, yaw, sx, sy, sz, pitch=0.0):
    return unreal.Transform(unreal.Vector(wx, wy, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ unit hull shape
HW = 16.5                    # half beam of the unit outline at the deck (33 wide)
TAPER_AT = 70.0              # the bow taper starts 70 units from the transom: the front 30% converges
SHEER = 30.0                 # how far the deck line rises at the bow tip, in unit-hull z (30% of the hull height)
SHEER_FROM = 0.30            # the aft 30% of the deck is level (cockpit), the sheer starts there
Z_WL = 20.0                  # waterline on the unit hull: a fifth of the hull is below the water

# rings of the unit hull, keel to deck: (z, width factor, x of the bow tip, share of the sheer this ring takes).
# Width grows with height (flare), the tip moves forward with height (raked stem), only the upper rings rise.
LEVELS = [
    (0.0, 0.50, 86.0, 0.0),      # 0 keel
    (20.0, 0.86, 92.0, 0.0),     # 1 waterline
    (27.0, 0.875, 93.2, 0.0),    # 2 top of the antifouling
    (30.0, 0.88, 93.7, 0.0),     # 3 bottom of the boot stripe
    (36.0, 0.89, 94.6, 0.0),     # 4 top of the boot stripe
    (68.0, 0.935, 97.6, 0.5),    # 5 mid topsides
    (100.0, 1.0, 100.0, 1.0),    # 6 deck line
]


def outline_half(x):
    """Half width of the unit outline at x (0 transom .. 100 bow tip): parallel sides, then a rounded
    ellipse-shaped taper that ends in a narrow rounded bow."""
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    """Half the deck beam at t (0 = transom, 1 = bow tip)."""
    return 0.5 * beam * outline_half(100.0 * t) / HW


def sheer_frac(t):
    """0 over the level aft deck, rising smoothly to 1 at the bow tip."""
    return max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2


def outline_pts():
    """Deck outline of the unit hull as (x, y): 39 points, from the starboard transom corner (0, -HW) forward along
    the starboard side, round the bow tip (index 19) and back along the port side to (0, HW). Point j (0..18) on the
    starboard side mirrors point 38 - j on the port side."""
    back = [10.0 * i for i in range(8)]                                  # 0 .. 70
    angles = [(math.pi / 2) * k / 12 for k in range(1, 12)]              # 11 steps round the bow
    bow = [(TAPER_AT + 30.0 * math.sin(a), HW * math.cos(a)) for a in angles]
    right = [(x, -HW) for x in back] + [(x, -y) for x, y in bow] + [(100.0, 0.0)]
    left = [(x, y) for x, y in reversed(bow)] + [(x, HW) for x in reversed(back)]
    return right + left


OUTLINE = outline_pts()
N_SIDE = 19                  # index of the bow tip in OUTLINE


def ring(k, sheer):
    z, s, tip, f = LEVELS[k]
    return [(x * tip / 100.0, y * s, z + f * sheer * sheer_frac(x / 100.0)) for x, y in OUTLINE]


# ------------------------------------------------------------------ triangle soup for the mesh description
class Geo:
    """Collects vertices and triangles. A triangle (a, b, c) faces the way (b - a) x (c - a) points.
    Triangles that share vertices shade smooth across the joint; faces with their own vertices get a hard edge."""

    def __init__(self):
        self.v, self.t = [], []

    def add(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def poly(self, pts):
        """A flat convex face with its own vertices, as a fan."""
        i = [self.add(p) for p in pts]
        for k in range(1, len(i) - 1):
            self.t.append((i[0], i[k], i[k + 1]))

    def skin(self, rings):
        """An open strip between rings (lowest first, points running stern -> bow -> stern anticlockwise seen from
        above): faces outward, smooth along and across."""
        idx = [[self.add(p) for p in r] for r in rings]
        for i in range(len(rings) - 1):
            for j in range(len(rings[0]) - 1):
                a, b, c, d = idx[i][j], idx[i][j + 1], idx[i + 1][j + 1], idx[i + 1][j]
                self.t.extend([(a, b, c), (a, c, d)])

    def cover(self, pts, up=True):
        """A surface across a mirrored outline (OUTLINE order), in strips from the transom to the bow tip."""
        i = [self.add(p) for p in pts]
        tris = []
        for j in range(N_SIDE - 1):
            r0, r1, l0, l1 = i[j], i[j + 1], i[2 * N_SIDE - j], i[2 * N_SIDE - j - 1]
            tris.extend([(r0, r1, l1), (r0, l1, l0)])
        tris.append((i[N_SIDE - 1], i[N_SIDE], i[N_SIDE + 1]))
        self.t.extend(tris if up else [(a, c, b) for a, b, c in tris])


def transom(g, k0, k1):
    """The flat stern face between rings k0 and k1 (facing aft)."""
    for k in range(k0, k1):
        (z0, s0, _, _), (z1, s1, _, _) = LEVELS[k], LEVELS[k + 1]
        g.poly([(0.0, HW * s0, z0), (0.0, -HW * s0, z0), (0.0, -HW * s1, z1), (0.0, HW * s1, z1)])


def hull_geos(sheer):
    """The four parts of the unit hull: antifouling, boot stripe, topsides (hull colour), deck."""
    bottom, stripe, top, deck = Geo(), Geo(), Geo(), Geo()
    bottom.skin([ring(0, sheer), ring(1, sheer), ring(2, sheer)])
    bottom.cover(ring(0, sheer), up=False)
    transom(bottom, 0, 2)
    stripe.skin([ring(3, sheer), ring(4, sheer)])
    transom(stripe, 3, 4)
    top.skin([ring(2, sheer), ring(3, sheer)])
    top.skin([ring(4, sheer), ring(5, sheer), ring(6, sheer)])
    transom(top, 2, 3)
    transom(top, 4, 6)
    deck.cover(ring(6, sheer), up=True)
    return {"bottom": bottom, "stripe": stripe, "top": top, "deck": deck}


# unit cabin, side view (x, z): back wall, roof, raked windscreen, low trunk front
CAB_FRONT_Z = 42.0           # the windscreen starts this high on the front
CAB_ROOF_X0, CAB_ROOF_X1 = 3.0, 80.0   # the roof runs from x 3 to x 80; the windscreen from (100, 42) to (80, 100)
CAB_LEAN = 4.0               # each side leans in by 4 units from the base to the roof (tumblehome)
GLASS_OUT = 0.8              # glass sits this far proud of the cabin face


def cab_half(z):
    return 50.0 - CAB_LEAN * z / 100.0


def screen_x(z):
    """x of the windscreen face at height z."""
    return 100.0 - (100.0 - CAB_ROOF_X1) * (z - CAB_FRONT_Z) / (100.0 - CAB_FRONT_Z)


def cabin_geos():
    """The unit cabin shell and its glass (windscreen and three panes a side)."""
    cab, glass = Geo(), Geo()
    prof = [(0.0, 0.0), (100.0, 0.0), (100.0, CAB_FRONT_Z), (CAB_ROOF_X1, 100.0), (CAB_ROOF_X0, 100.0)]
    cab.poly([(x, -cab_half(z), z) for x, z in prof])                        # starboard side
    cab.poly([(x, cab_half(z), z) for x, z in reversed(prof)])               # port side
    h0, h1, hf = cab_half(0.0), cab_half(100.0), cab_half(CAB_FRONT_Z)
    cab.poly([(0.0, h0, 0.0), (0.0, -h0, 0.0), (CAB_ROOF_X0, -h1, 100.0), (CAB_ROOF_X0, h1, 100.0)])       # back
    cab.poly([(CAB_ROOF_X0, -h1, 100.0), (CAB_ROOF_X1, -h1, 100.0), (CAB_ROOF_X1, h1, 100.0), (CAB_ROOF_X0, h1, 100.0)])
    cab.poly([(100.0, -hf, CAB_FRONT_Z), (100.0, hf, CAB_FRONT_Z), (CAB_ROOF_X1, h1, 100.0), (CAB_ROOF_X1, -h1, 100.0)])
    cab.poly([(100.0, -h0, 0.0), (100.0, h0, 0.0), (100.0, hf, CAB_FRONT_Z), (100.0, -hf, CAB_FRONT_Z)])   # trunk front

    # windscreen glass: the middle of the raked face, pushed out along the face normal
    run, rise = 100.0 - CAB_ROOF_X1, 100.0 - CAB_FRONT_Z
    ln = math.hypot(run, rise)
    nx, nz = rise / ln, run / ln
    z0, z1 = CAB_FRONT_Z + 0.12 * rise, CAB_FRONT_Z + 0.90 * rise
    p0 = (screen_x(z0) + GLASS_OUT * nx, z0 + GLASS_OUT * nz)
    p1 = (screen_x(z1) + GLASS_OUT * nx, z1 + GLASS_OUT * nz)
    y0, y1 = cab_half(z0) - 3.0, cab_half(z1) - 3.0
    glass.poly([(p0[0], -y0, p0[1]), (p0[0], y0, p0[1]), (p1[0], y1, p1[1]), (p1[0], -y1, p1[1])])
    # side windows: three panes a side, the front pane raked with the windscreen
    w0, w1 = 52.0, 90.0
    front = lambda z: screen_x(z) - 6.0
    panes = [(8.0, 8.0, 34.0, 34.0), (37.0, 37.0, 63.0, 63.0), (66.0, 66.0, front(w0), front(w1))]
    for xa0, xa1, xb0, xb1 in panes:                 # back edge x at w0 / w1, front edge x at w0 / w1
        ya, yb = cab_half(w0) + GLASS_OUT, cab_half(w1) + GLASS_OUT
        glass.poly([(xa0, -ya, w0), (xb0, -ya, w0), (xb1, -yb, w1), (xa1, -yb, w1)])
        glass.poly([(xa1, yb, w1), (xb1, yb, w1), (xb0, ya, w0), (xa0, ya, w0)])
    return {"cabin": cab, "cabglass": glass}


MESH_NAMES = {"bottom": "SM_Boatd_HullBottom", "stripe": "SM_Boatd_HullStripe", "top": "SM_Boatd_HullTopsides",
              "deck": "SM_Boatd_HullDeck", "cabin": "SM_Boatd_Cabin", "cabglass": "SM_Boatd_CabinGlass"}


# ------------------------------------------------------------------ mesh assets
def build_mesh(name, geo, flip):
    """A static mesh asset in ASSETS from a Geo (one material slot; the material is set on the component)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(geo.v))
    d.reserve_new_vertex_instances(len(geo.v))
    d.reserve_new_triangles(len(geo.t))
    vi = []
    for x, y, z in geo.v:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "boatd")
    for a, b, c in geo.t:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if flip else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def facing(mesh, top_only):
    """(winding sign of the triangles seen from above, mean normal z) of a built mesh. top_only: just the triangles
    in the top 0.01 of the mesh (for the engine cube)."""
    res = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, 0)
    v, t, n = res[0], res[1], res[2]
    zmax = max(p.z for p in v)
    s = 0.0
    for i in range(0, len(t), 3):
        p, q, r = v[t[i]], v[t[i + 1]], v[t[i + 2]]
        if top_only and min(p.z, q.z, r.z) < zmax - 0.01:
            continue
        s += (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)
    nz = sum(p.z for p in n) / max(1, len(n))
    return (1 if s > 0 else -1), nz


def loft_meshes():
    """Build the six unit meshes, check which way the deck faces against the engine cube and rebuild flipped if it
    faces down. Returns the mesh dict for build_boat."""
    geos = hull_geos(SHEER)
    geos.update(cabin_geos())
    flip = True                                    # what tower_city_bay.py found right for this build path
    built = {k: build_mesh(MESH_NAMES[k], g, flip) for k, g in geos.items()}
    try:
        want, _ = facing(unreal.load_asset(CUBE), True)
        got, nz = facing(built["deck"], False)
        if got != want:
            flip = not flip
            built = {k: build_mesh(MESH_NAMES[k], g, flip) for k, g in geos.items()}
            got, nz = facing(built["deck"], False)
            log(f"deck faced down: rebuilt every mesh with the winding flipped (flip={flip})")
        log(f"winding check: deck {'matches' if got == want else 'DOES NOT MATCH'} the engine cube, "
            f"mean deck normal z {nz:.2f} (want close to +1)")
        if nz < 0.5:
            log("WARNING: the deck normals do not point up; the hull may shade wrong")
    except Exception:  # noqa: BLE001
        log("winding check skipped (could not read the mesh back), kept flip=True:\n" + traceback.format_exc())
    for k, g in geos.items():
        log(f"made {ASSETS}/{MESH_NAMES[k]}: {len(g.v)} vertices, {len(g.t)} triangles")
    built.update({"mode": "loft", "sheer": SHEER, "lift": 0.0})
    return built


def gs_mesh(name, slices):
    """Fallback: stacked GeometryScript extrude slices (z0, z1, width factor, bow tip x) as one static mesh."""
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    dm = unreal.DynamicMesh()
    for z0, z1, s, tip in slices:
        poly = [unreal.Vector2D(x * tip / 100.0, y * s) for x, y in OUTLINE]
        unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
            dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(location=unreal.Vector(0.0, 0.0, z0)),
            poly, z1 - z0, 0, True)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(sm, unreal.StaticMesh):
        raise RuntimeError("could not create " + path)
    return sm


def slice_meshes():
    """Fallback hull: flare in five steps, antifouling, boot stripe, a white deck 0.3 units proud. No sheer, and the
    cabin is built from boxes."""
    built = {
        "bottom": gs_mesh("SM_Boatd_HullBottom_GS", [(0.0, 27.0, 0.80, 90.0)]),
        "stripe": gs_mesh("SM_Boatd_HullStripe_GS", [(30.0, 36.0, 0.885, 94.0)]),
        "top": gs_mesh("SM_Boatd_HullTopsides_GS", [(27.0, 30.0, 0.877, 93.4), (36.0, 52.0, 0.90, 95.5),
                                                    (52.0, 68.0, 0.925, 97.0), (68.0, 84.0, 0.955, 98.5),
                                                    (84.0, 100.0, 1.0, 100.0)]),
        "deck": gs_mesh("SM_Boatd_HullDeck_GS", [(99.3, 100.3, 0.985, 98.5)]),
        "cabin": None, "cabglass": None, "mode": "slices", "sheer": 0.0, "lift": 0.3,
    }
    log("made the four _GS hull meshes from stacked extrude slices")
    return built


# ------------------------------------------------------------------ materials
def flat_material(name, rgb, rough, metal):
    """A plain material in ASSETS: base colour, roughness, metallic. Rebuilt on every run. Two sided, so a face that
    ends up wound the wrong way still draws."""
    mel = unreal.MaterialEditingLibrary
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.Material,
                                                                    unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, unreal.MaterialProperty.MP_ROUGHNESS),
                                         (metal, unreal.MaterialProperty.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided (not needed if the winding check passes)")
    mel.recompile_material(m)
    return m


def make_materials():
    mats = {}
    for key, (name, rgb, rough, metal, fallback) in MAT_SPECS.items():
        try:
            mats[key] = flat_material(name, rgb, rough, metal)
            log(f"material {ASSETS}/{name}: colour {rgb}, roughness {rough}, metallic {metal}")
        except Exception:  # noqa: BLE001
            log(f"could not make {name}, using {fallback}:\n" + traceback.format_exc())
            mats[key] = unreal.load_asset(fallback)
        if mats[key] is None:
            raise RuntimeError(f"no material for {key}: neither {name} nor {fallback}")
    mats["teak"] = unreal.load_asset(TEAK)
    if mats["teak"] is None:
        raise RuntimeError("missing material " + TEAK)
    return mats


# ------------------------------------------------------------------ instancing
class Parts:
    """Queues instances by key (one key = one part and material, for all boats) and turns each queue into one
    ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        self.q.setdefault(key, (mesh, mat, []))[2].append(t)

    def flush(self):
        counts = {}
        for key, (mesh, mat, ts) in self.q.items():
            ism_actor(f"{PREFIX}_{key}", mesh, mat, ts)
            counts[key] = len(ts)
        self.q = {}
        return counts


_sds = [None]


def ism_actor(label, mesh, mat, transforms):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent). mesh: asset or path."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# ------------------------------------------------------------------ boat parts (instanced)
def lbox(P, key, mat, boat, lx0, lx1, ly0, ly1, z0, z1):
    """An axis-aligned box in the boat's frame, placed and turned with the boat."""
    x, y, yaw = boat
    cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
    P.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100, abs(z1 - z0) / 100))


def panel(P, key, mat, boat, cx, cz, thick, width, length, pitch):
    """A flat panel standing in the boat's frame: centre at local x cx and world z cz, thin in x, `length` tall,
    tilted by pitch (positive pitch on a +x facing actor tilts its front up, so the top leans back)."""
    x, y, yaw = boat
    wx, wy = to_world(x, y, yaw, cx, 0.0)
    P.add(key, CUBE, mat, xform(wx, wy, cz, yaw, thick / 100, width / 100, length / 100, pitch))


def raked_panel(P, key, mat, boat, foot_x, foot_z, thick, width, length, rake):
    """A panel whose bottom edge is at local x foot_x, world z foot_z, leaning back toward the stern by rake."""
    r = math.radians(rake)
    panel(P, key, mat, boat, foot_x - 0.5 * length * math.sin(r), foot_z + 0.5 * length * math.cos(r),
          thick, width, length, rake)


def lcyl(P, key, mat, boat, lx, ly, z0, z1, r):
    """An upright cylinder at a boat-local point."""
    wx, wy = to_world(boat[0], boat[1], boat[2], lx, ly)
    P.add(key, CYL, mat, xform(wx, wy, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))


def rail_seg(P, key, mat, boat, a, b, thick):
    """A straight bar between two boat-local points (lx, ly, world z): turned to the run, pitched to the rise."""
    x, y, yaw = boat
    (lx0, ly0, z0), (lx1, ly1, z1) = a, b
    wx, wy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
    run, rise = math.hypot(lx1 - lx0, ly1 - ly0), z1 - z0
    seg_yaw = yaw + math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    P.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2, seg_yaw, (math.hypot(run, rise) + 1.0) / 100, thick / 100,
                                thick / 100, math.degrees(math.atan2(rise, run))))


def hull_height(length):
    return min(260.0, max(90.0, 0.11 * length))        # keel to the deck line at the stern


def build_boat(P, rng, i, boat, length, colour, swim, mats, G):
    x, y, yaw = boat
    B = length / 3.0                                   # beam a third of the length
    Hh = hull_height(length)
    z_keel = WZ - Hh * Z_WL / 100.0                     # a fifth of the hull below the water
    deck_z = lambda t: z_keel + Hh * (100.0 + G["lift"] + G["sheer"] * sheer_frac(t)) / 100.0   # t: 0 stern .. 1 bow
    lx_at = lambda t: -length / 2 + t * length
    zd = deck_z(0.0)                                    # the level aft deck
    fly = length >= FLY_MIN
    white, glass, steel = mats["white"], mats["glass"], mats["steel"]

    # hull: four unit meshes on the same transform, transom at the stern end of the boat
    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    ht = xform(hx, hy, z_keel, yaw, length / 100, B / 33, Hh / 100)
    P.add("hull_bottom", G["bottom"], mats["antifoul"], ht)
    P.add(f"hull_stripe_{STRIPE[colour]}", G["stripe"], mats[STRIPE[colour]], ht)
    P.add(f"hull_topsides_{colour}", G["top"], mats[colour], ht)
    P.add("hull_deck", G["deck"], white, ht)

    # teak cockpit on the rear 25 percent of the deck (the level part), 0.6 cm proud of the white deck
    lbox(P, "cockpit_teak", mats["teak"], boat, lx_at(0.015), lx_at(0.25), -0.45 * B, 0.45 * B, zd - 1, zd + 0.6)

    # cabin: front set back from the bow by 35 percent of the length, 60 percent of the beam wide (side decks)
    ch = max(110.0, 0.11 * length)
    cx1 = length / 2 - 0.35 * length                    # cabin front, local x
    cab_len = length * (0.30 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len                                 # cabin back
    chw = 0.30 * B
    zc = deck_z((cx0 + length / 2) / length) - 2.0      # cabin base, just under the deck at its back
    roof_front = cx0 + (CAB_ROOF_X1 + 4.0) / 100.0 * cab_len     # roof slab front: a brow over the windscreen
    if G["cabin"] is not None:
        wx, wy = to_world(x, y, yaw, cx0, 0.0)
        ct = xform(wx, wy, zc, yaw, cab_len / 100, 2 * chw / 100, ch / 100)
        P.add("cabin", G["cabin"], white, ct)
        P.add("cabin_glass", G["cabglass"], glass, ct)
    else:                                               # box cabin, glass band and a raked panel (fallback)
        lbox(P, "cabin", white, boat, cx0, cx1, -chw, chw, zc, zc + 0.96 * ch)
        lbox(P, "cabin_glass", glass, boat, cx0 - 1.5, cx1 + 1.5, -chw - 1.5, chw + 1.5, zc + 0.50 * ch, zc + 0.90 * ch)
        raked_panel(P, "cabin_screen", glass, boat, cx1 + 2.0 + 0.42 * ch * math.sin(math.radians(RAKE)),
                    zc + 0.52 * ch, 1.5, 1.7 * chw, 0.42 * ch, RAKE)
        roof_front = cx1 + 3.0
    # roof slab: wider than the cabin top, overhanging the cockpit on two steel posts
    roof_back = cx0 - (0.30 if fly else 0.10) * cab_len
    z_roof0, z_roof1 = zc + 0.965 * ch, zc + 1.03 * ch
    lbox(P, "roof", white, boat, roof_back, roof_front, -1.04 * chw, 1.04 * chw, z_roof0, z_roof1)
    for sgn in (-1, 1):
        lcyl(P, "roof_post", steel, boat, roof_back + 0.04 * cab_len, sgn * 0.95 * chw, zd - 1, z_roof0 + 1,
             2.5 if fly else 1.5)

    mast_x, mast_z = (roof_back + roof_front) / 2, z_roof1
    if fly:
        # flybridge on the roof slab: low raked screen, helm console, seat, and a hardtop on four posts
        flen = 0.30 * ch
        raked_panel(P, "fly_screen", glass, boat, cx0 + 0.74 * cab_len, z_roof1 - 1.0, 1.5, 1.7 * chw, flen, FLY_RAKE)
        lbox(P, "fly_console", white, boat, cx0 + 0.56 * cab_len, cx0 + 0.66 * cab_len, -0.55 * chw, 0.55 * chw,
             z_roof1 - 0.5, z_roof1 + 0.30 * ch)
        lbox(P, "fly_seat", white, boat, cx0 + 0.30 * cab_len, cx0 + 0.42 * cab_len, -0.60 * chw, 0.60 * chw,
             z_roof1 - 0.5, z_roof1 + 0.20 * ch)
        zt0, zt1 = z_roof1 + 0.72 * ch, z_roof1 + 0.78 * ch
        lbox(P, "hardtop", white, boat, cx0 - 0.02 * cab_len, cx0 + 0.74 * cab_len, -1.0 * chw, 1.0 * chw, zt0, zt1)
        for fx in (0.06, 0.60):
            for sgn in (-1, 1):
                lcyl(P, "hardtop_post", steel, boat, cx0 + fx * cab_len, sgn * 0.88 * chw, z_roof1 - 0.5, zt0 + 1, 3.0)
        mast_x, mast_z = cx0 + 0.36 * cab_len, zt1
    lcyl(P, "mast", steel, boat, mast_x, 0.0, mast_z - 1, mast_z + max(60.0, 0.6 * ch), 1.5)

    # two cleats near the transom
    for sgn in (-1, 1):
        lbox(P, "cleat", steel, boat, -0.43 * length, -0.43 * length + 8, sgn * 0.11 * length - 3,
             sgn * 0.11 * length + 3, zd - 1, zd + 2.5)

    # stainless rails: stanchions along both side decks, a top and a middle rail, closing in a pulpit at the bow.
    # Everything follows the sheer.
    rail_h = min(100.0, max(45.0, 0.05 * length))
    pulpit_t = 0.985
    for sgn in (-1, 1):
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t, B), deck_z(t)) for t in (0.40, 0.49, 0.58, 0.67, 0.76, 0.85, 0.93)]
        for lx, ly, z in feet:
            lcyl(P, "rail_post", steel, boat, lx, ly, z - 1, z + rail_h, 1.5)
        feet.append((lx_at(pulpit_t), 0.0, deck_z(pulpit_t)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (rail_h, 0.5 * rail_h):
                rail_seg(P, "rail", steel, boat, (lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 2.5)
    lcyl(P, "rail_post", steel, boat, lx_at(pulpit_t), 0.0, deck_z(pulpit_t) - 1, deck_z(pulpit_t) + rail_h, 1.5)

    # swim platform at the transom: white, with a teak strip on top
    if swim:
        lbox(P, "swim", white, boat, -length / 2 - 45, -length / 2 + 30, -0.25 * B, 0.25 * B,
             WZ - 0.1 * Hh, WZ + 0.12 * Hh)
        lbox(P, "swim_teak", mats["teak"], boat, -length / 2 - 45, -length / 2 + 30, -0.15 * B, 0.15 * B,
             WZ + 0.12 * Hh - 1, WZ + 0.12 * Hh + 1)


def clear_old():
    """Destroy every boatd_ actor, then every bay_boat<digit>_ actor (and nothing else)."""
    acts = eas.get_all_level_actors()
    mine = [a for a in acts if a.get_actor_label().startswith(PREFIX + "_")]
    pat = re.compile(r"^bay_boat\d+_")
    old = [a for a in acts if pat.match(a.get_actor_label())]
    for a in mine + old:
        eas.destroy_actor(a)
    return len(mine), len(old)


PIER_MARGIN = 40.0           # cm between a hull and a pier or dock edge


def pier_boxes():
    """Plan-view bounds (xmin, xmax, ymin, ymax, label) of every bay_pier* and bay_dock* actor. Read only."""
    boxes = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("bay_pier") or lab.startswith("bay_dock"):
            origin, extent = a.get_actor_bounds(False)
            boxes.append((origin.x - extent.x, origin.x + extent.x, origin.y - extent.y, origin.y + extent.y, lab))
    return boxes


def hull_aabb(x, y, yaw, length, beam, aft=0.0):
    """Plan-view box that holds the boat's rectangle (conservative for the pointed bow); aft pads the stern end."""
    pts = [to_world(x, y, yaw, lx, ly) for lx in (-length / 2 - aft, length / 2) for ly in (-beam / 2, beam / 2)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def clear_of_piers(x, y, yaw, length, beam, boxes, aft=0.0):
    """Shift the boat sideways (its own port or starboard, the smaller shift first, 10 cm steps) until its footprint
    is PIER_MARGIN clear of every pier or dock box. Returns (x, y, shift_cm, hit_label or None)."""
    if not boxes:
        return x, y, 0.0, None
    hit_label = None
    for step in range(0, 4001, 10):
        for sgn in ((1,) if step == 0 else (1, -1)):
            ly = sgn * step
            wx, wy = to_world(x, y, yaw, 0.0, ly)
            ax0, ax1, ay0, ay1 = hull_aabb(wx, wy, yaw, length, beam, aft)
            blocked = None
            for bx0, bx1, by0, by1, lab in boxes:
                if (ax1 > bx0 - PIER_MARGIN and ax0 < bx1 + PIER_MARGIN
                        and ay1 > by0 - PIER_MARGIN and ay0 < by1 + PIER_MARGIN):
                    blocked = lab
                    break
            if blocked is None:
                return wx, wy, float(ly), hit_label
            hit_label = hit_label or blocked
    raise RuntimeError(f"no clear spot within 40 m of ({x}, {y})")


def main():
    mine, old = clear_old()
    log(f"destroyed {mine} boatd_ actors (earlier run) and {old} bay_boat actors")
    if old == 0 and mine == 0:
        raise RuntimeError("no bay_boat<digit>_ actors found on a first run: the bay (tower_city_bay.py) must be built first")

    mats = make_materials()

    try:                                              # the earlier rounds' single hull mesh: nothing uses it now
        if unreal.EditorAssetLibrary.does_asset_exist(OLD_HULL):
            unreal.EditorAssetLibrary.delete_asset(OLD_HULL)
            log(f"deleted the old {OLD_HULL}")
    except Exception:  # noqa: BLE001
        log(f"could not delete the old {OLD_HULL} (harmless):\n" + traceback.format_exc())

    try:
        G = loft_meshes()
    except Exception:  # noqa: BLE001
        log("LOFT FAILED, falling back to stacked extrude slices and a box cabin:\n" + traceback.format_exc())
        G = slice_meshes()
    log(f"hull and cabin meshes: {G['mode']}")

    boxes = pier_boxes()
    log(f"pier and dock boxes read: {len(boxes)} ({', '.join(b[4] for b in boxes) or 'none'})")
    placed = []
    for i, (x, y, yaw, length) in enumerate(BOATS):
        aft = 50.0 if i in SWIM_PLATFORM else 0.0          # the swim platform reaches 45 cm past the transom
        wx, wy, shift, hit = clear_of_piers(x, y, yaw, length, length / 3.0, boxes, aft)
        if shift:
            log(f"boat {i} moved {shift:+.0f} cm sideways from ({x}, {y}) to ({wx:.0f}, {wy:.0f}) to clear {hit}")
        placed.append((wx, wy, yaw, length))

    P = Parts()
    rng = random.Random(9)
    for i, (x, y, yaw, length) in enumerate(placed):
        build_boat(P, rng, i, (x, y, yaw), length, COLOURS[i], i in SWIM_PLATFORM, mats, G)
        log(f"boat {i} at ({x:.0f}, {y:.0f}) yaw {yaw}, length {length} cm, beam {length / 3:.0f} cm, "
            f"hull height {hull_height(length):.0f} cm, {COLOURS[i]} hull with a {STRIPE[COLOURS[i]]} boot stripe, "
            f"swim platform {'yes' if i in SWIM_PLATFORM else 'no'}, flybridge {'yes' if length >= FLY_MIN else 'no'}")
    counts = P.flush()
    for key in sorted(counts):
        log(f"actor {PREFIX}_{key}: {counts[key]} instances")
    log(f"made {len(counts)} actors ({sum(counts.values())} instances) for {len(placed)} boats; "
        f"the cargo ship is untouched")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "bay_boats_detail")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[boatd] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
