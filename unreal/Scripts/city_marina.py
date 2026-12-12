"""29. city_marina (prefix marx_, folder Bay/Marina).

Job (unreal/Jobs/SWARM.md, word for word): "Picture to match: blacksite-comms references/city/port-of-entry.png.
Falling short of it gets the hand-in sent back. A marina in the bay: floating pontoons with cleats and power
pedestals, finger piers, a fuel dock, a harbourmaster kiosk in white and glass, a harbour walk with railings,
and moored yachts (reuse the boat builders in bay_boats_detail.py). Where: on the water along the bay shore,
clear of the existing boats (boatd_), the ship (shipx_), the quay (quayx_), the seawall (wallx_) and the
promenade (promx_). This is the only job allowed over the water (Clearance(..., allow_water=True)); keep 60 m
clear of the tower's waterside and never in Ryan's view straight out from his office windows (the east face of
the tower, y -1400..1400): put the marina north-east or south-east of it."

Where it goes. The city's north-west corner is at (6500, 6500): the west bank (x=6500, with its boardwalk,
coping, quayx_ bollards and the two bay_pier* piers) ends there, and so does the north bank (y=6500). North-east
of that corner, and north-east of the tower's view corridor (y -1400..1400), the bay is open water (water A,
x >= 6500). The marina breaks out from that corner into the bay:

- A fixed landing (steel piles, grey deck, top z -3690) runs north from the corner at x 6600..7200,
  y 6800..8200: 100 cm clear of the west bank wall line, 300 cm clear of the north bank wall line, and both
  walls end at the corner, so nothing quayx_/wallx_ is touched. The harbourmaster kiosk (white base and roof,
  dark glass band) stands at its shore end. The nearest marina point (the landing's south-west corner at
  6600, 6800) is sqrt(5056^2 + 5400^2) ~ 74 m from the tower's north-east corner (1544, 1400): over 60 m
  clear of the tower's waterside, and the whole marina sits at y >= 6800, far north of the y -1400..1400
  view corridor.
- The harbour walk: a floating pontoon walkway, deck top z -3705 (45 cm over the water), 4 m wide, running
  east from the landing at x 7202..16200, y 7800..8200, in six ~15 m segments with 2 cm expansion joints
  (each clear-checked on its own), 2 cm clear of the landing across a steel gangway plate at y 7900..8100.
  Pontoon floats below the waterline, steel railings with two rails along the open (south) edge.
- Six finger piers, 1.5 m wide, 18 m long, running north from the walkway at x 7800, 9300, 10800, 12300,
  13800, 15300 (15 m apart), y 8202..10000 (2 cm clear of the walkway, same deck height), floats below.
  Steel cleats at the berth edges and a power pedestal (dark metal, white cap) at the walkway end of each
  finger, both sides.
- Twelve moored yachts, 10-15 m, stern to the walkway, one each side of every finger: the boat builder from
  bay_boats_detail.py (copied here because that script runs its main() on import), reusing its committed
  meshes /Game/Bay/BoatsDetail/SM_Boatd_* and materials M_Boatd_*. The builder's teak cockpit becomes a grey
  composite deck (M_Marx_Cockpit): the city look is no browns, no wood.
- A fuel dock at the east end: a 12 x 8 m pontoon pad (x 16204..17404, y 7600..8400), 2 cm clear of the
  walkway, with a white canopy on four steel posts, two dark fuel pods with white caps and a sign mast.
- A superyacht quay north of the finger field: a second floating pontoon row (x 6750..17248, y 11400..11800),
  seven ~15 m segments with 2 cm expansion joints, railing on the open north edge, mooring cleats along the
  south (berthing) face and a power pedestal at each berth. Three superyachts — 24, 28 and 32 m, white, grey
  and white — moored alongside its south face, 1 m off it, bow east. The reference picture's marina is full
  of yachts; this is the density.
- A floating link from the landing's north end to the quay's west end: two ~16 m pontoon segments
  (x 6750..6930, y 8202..11398), railing on both sides. It runs due north in open water west of finger 0,
  230 cm clear of the nearest finger-berth boat box, so the link never threads between moored hulls.

Every piece is clear-checked with city_clear.Clearance(own_prefix="marx_", log=log, allow_water=True) before it
is placed; anything blocked is skipped and logged. Pieces are claimed so later pieces do not land on them;
pieces that stand on a claimed deck start exactly at the deck top (touching, not overlapping).

New materials (made here, in /Game/Bay/Marina, all rebuilt on every run): grey composite deck, white, dark
metal, dark tinted glass, dark pontoon float, grey cockpit deck. Reused: /Game/Bay/M_Bay_Steel (rails, posts,
piles, cleats) and the boat materials above. No browns anywhere.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/city_marina.py"
Safe to re-run: destroys every marx_* actor first, then rebuilds. Writes city_marina.txt next to this file.

Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ), ground z -3800, boardwalk top z -3700,
west quay coping top z -3678.
"""

import math
import os
import random
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PREFIX = "marx_"
FOLDER = "Bay/Marina"
ASSETS = "/Game/Bay/Marina"          # every asset this script makes lives here
WZ = -3750.0                          # water surface (tower_city_bay.WZ)
DECK = -3705.0                        # floating pontoon deck top (45 cm over the water)
FIXED = -3690.0                       # fixed landing deck top (12 cm under the coping, 10 cm over the boardwalk)
STEEL = "/Game/Bay/M_Bay_Steel"       # reused for rails, posts, piles, cleats

# The marina frame. Fixed landing at the corner, then the floating walkway east of it, fingers off the
# walkway, fuel dock at the east end. Floating pieces butt on the fixed landing and on each other with a
# 2 cm expansion gap (a floating pontoon moves on the water; the clearance margin is 0.5 cm, so boxes
# butting exactly would read as blocked).
GAP = 2.0
LAND_X0, LAND_X1, LAND_Y0, LAND_Y1 = 6600.0, 7200.0, 6800.0, 8200.0   # fixed landing at the corner
WALK_X0, WALK_X1, WALK_Y0, WALK_Y1 = LAND_X1 + GAP, 16202.0, 7800.0, 8200.0   # walkway, 6 x 15 m segments
WALK_SEGS = 6                         # each clear-checked on its own
FINGER_X = (7800.0, 9300.0, 10800.0, 12300.0, 13800.0, 15300.0)
FINGER_W = 150.0                      # finger pier width
FINGER_Y0, FINGER_Y1 = WALK_Y1 + GAP, 10000.0
FUEL_X0, FUEL_X1, FUEL_Y0, FUEL_Y1 = WALK_X1 + GAP, 17404.0, 7600.0, 8400.0  # fuel dock pad, east of the walkway
# Superyacht quay: a second floating row north of the finger field (the reference picture's marina is "full of
# yachts"), reached from the landing's north end by a floating link that runs due north in open water west of
# finger 0 — west of every finger-berth boat box, so nothing in the finger field is in the way.
QUAY_X0, QUAY_X1, QUAY_Y0, QUAY_Y1 = 6750.0, 17250.0, 11400.0, 11800.0
QUAY_SEGS = 7                         # 15 m segments, each clear-checked on its own
LINK_X0, LINK_X1 = QUAY_X0, QUAY_X0 + 180.0   # 1.8 m wide, flush with the quay's west end, 230 cm west of
                                              # the nearest finger-berth boat box (x 7160 worst case)
LINK_Y0, LINK_Y1 = LAND_Y1 + GAP, QUAY_Y0 - GAP
# Superyachts: (centre x, length cm, colour), moored alongside the quay's south face, 1 m off it, bow east.
# Hulls 5 m apart; hulls end 233 cm south of the finger tips (y 10000), so nothing overlaps.
SUPER = [(8500.0, 2400, "white"), (11600.0, 2800, "grey"), (15100.0, 3200, "white")]
SUPER_AFT = 100.0                     # gap between the quay face and the boat's side
BOAT_AFT, BOAT_STERN_Y = 70.0, 8350.0  # boat box pads aft of the stern; stern y (finger berths)
BOAT_OFFSET = 400.0                   # boat centreline offset from the finger centre, each side
MARGIN = 0.5                          # cm margin for clear checks: pieces butt edge to edge by design,
                                      # real obstacles (wallx_, quayx_, boatd_, shipx_) are >= 100 cm away

# Boats: one each side of every finger, (finger index, side, length cm, colour). Stern to the walkway.
BOATS = [(0, -1, 1200, "white"), (0, 1, 1000, "grey"),
         (1, -1, 1400, "white"), (1, 1, 1300, "navy"),
         (2, -1, 1500, "white"), (2, 1, 1200, "grey"),
         (3, -1, 1300, "white"), (3, 1, 1400, "navy"),
         (4, -1, 1100, "white"), (4, 1, 1500, "grey"),
         (5, -1, 1200, "white"), (5, 1, 1000, "navy")]

# name: (asset name, rgb, roughness, metallic, existing material to fall back on)
MAT_SPECS = {
    "deck": ("M_Marx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, "/Game/Bay/MI_Bay_Concrete"),
    "white": ("M_Marx_White", (0.84, 0.85, 0.86), 0.35, 0.0, "/Game/Bay/MI_Bay_ConcreteWhite"),
    "dark": ("M_Marx_Dark", (0.10, 0.11, 0.12), 0.45, 0.85, STEEL),
    "glass": ("M_Marx_Glass", (0.03, 0.05, 0.07), 0.08, 0.35, "/Game/Bay/MI_Bay_DarkGlass"),
    "float": ("M_Marx_Float", (0.15, 0.16, 0.17), 0.65, 0.0, "/Game/Bay/MI_Bay_Concrete"),
    "cockpit": ("M_Marx_Cockpit", (0.40, 0.41, 0.42), 0.50, 0.0, "/Game/Bay/MI_Bay_Concrete"),
}
# The boat builder's hull colours, straight from bay_boats_detail.py (committed assets).
BOAT_MATS = {
    "white": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "grey": "/Game/Bay/BoatsDetail/M_Boatd_GelGrey",
    "navy": "/Game/Bay/BoatsDetail/M_Boatd_GelNavy",
    "glass": "/Game/Bay/BoatsDetail/M_Boatd_Glass",
    "steel": "/Game/Bay/BoatsDetail/M_Boatd_Stainless",
    "antifoul": "/Game/Bay/BoatsDetail/M_Boatd_Antifoul",
}
BOAT_MESHES = {
    "bottom": "/Game/Bay/BoatsDetail/SM_Boatd_HullBottom",
    "stripe": "/Game/Bay/BoatsDetail/SM_Boatd_HullStripe",
    "top": "/Game/Bay/BoatsDetail/SM_Boatd_HullTopsides",
    "deck": "/Game/Bay/BoatsDetail/SM_Boatd_HullDeck",
    "cabin": "/Game/Bay/BoatsDetail/SM_Boatd_Cabin",
    "cabglass": "/Game/Bay/BoatsDetail/SM_Boatd_CabinGlass",
}
STRIPE = {"white": "navy", "grey": "white", "navy": "white"}   # boot stripe per hull colour (as in bay_boats_detail)

LOG = []
CLEAR = None            # city_clear.Clearance, built in main()


def log(msg):
    LOG.append(str(msg))
    print("[marx] " + str(msg))

# ------------------------------------------------------------------ materials
def flat_material(name, rgb, rough, metal):
    """A plain material in ASSETS: base colour, roughness, metallic. Rebuilt on every run. Two sided, so a face
    that ends up wound the wrong way still draws."""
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
        log(f"{name}: could not set two_sided")
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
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
    return mats


def load_boat_assets():
    """The boat builder's meshes and materials (bay_boats_detail.py, committed on main). Raises with the full
    list if anything is missing, so the run fails loudly instead of half-building."""
    missing = [p for p in list(BOAT_MESHES.values()) + list(BOAT_MATS.values()) + [STEEL]
               if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        raise RuntimeError("missing boat assets (bay_boats_detail.py must have been run and saved): "
                           + ", ".join(missing))
    mats = {k: unreal.load_asset(p) for k, p in BOAT_MATS.items()}
    mats["teak"] = MATERIALS["cockpit"]       # the builder's teak becomes a grey composite deck: no browns
    G = {k: unreal.load_asset(p) for k, p in BOAT_MESHES.items()}
    G.update({"mode": "boatd", "sheer": 30.0, "lift": 0.0})
    return mats, G

# ------------------------------------------------------------------ boat frame (copied from bay_boats_detail.py)
SHEER_FROM = 0.30            # the aft 30% of the deck is level, the sheer starts there (unit hull)


def to_world(x, y, yaw, lx, ly):
    """Boat-local (lx forward, ly to port) to world, for a boat at (x, y) with yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def xform(wx, wy, z, yaw, sx, sy, sz, pitch=0.0):
    return unreal.Transform(unreal.Vector(wx, wy, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def sheer_frac(t):
    """0 over the level aft deck, rising smoothly to 1 at the bow tip."""
    return max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2


def hull_height(length):
    return min(260.0, max(90.0, 0.11 * length))        # keel to the deck line at the stern


# ------------------------------------------------------------------ instancing
class Parts:
    """Queues instances by key (one key = one part and material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        self.q.setdefault(key, (mesh, mat, []))[2].append(t)

    def flush(self):
        counts = {}
        for key, (mesh, mat, ts) in self.q.items():
            ism_actor(f"{PREFIX}{key}", mesh, mat, ts)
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
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                               new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def wbox(P, key, mat, x0, x1, y0, y1, z0, z1):
    """An axis-aligned world box as a cube instance (engine cube is 100 cm at scale 1)."""
    P.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))


def wcyl(P, key, mat, x, y, z0, z1, r):
    """An upright world cylinder (engine cylinder is 100 cm at scale 1)."""
    P.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))


# ------------------------------------------------------------------ boat part helpers (copied from bay_boats_detail.py)
def lbox(P, key, mat, boat, lx0, lx1, ly0, ly1, z0, z1):
    """An axis-aligned box in the boat's frame, placed and turned with the boat."""
    x, y, yaw = boat
    cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
    P.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100,
                                abs(z1 - z0) / 100))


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
    P.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2, seg_yaw, (math.hypot(run, rise) + 1.0) / 100,
                                thick / 100, thick / 100, math.degrees(math.atan2(rise, run))))


CAB_ROOF_X1 = 80.0           # the unit cabin roof ends 80 units from the transom; the real roof slab
                             # overhangs the windscreen 4 units past the cabin front (see build_boat)


def build_boat(P, rng, boat, length, colour, swim, mats, G):
    """Copied from bay_boats_detail.py build_boat (the boat builder the job reuses). The teak cockpit and swim
    platform become grey composite decks (no browns in the city look)."""
    x, y, yaw = boat
    B = length / 3.0                                   # beam a third of the length
    Hh = hull_height(length)
    z_keel = WZ - Hh * 0.2                             # a fifth of the hull below the water
    deck_z = lambda t: z_keel + Hh * (100.0 + G["lift"] + G["sheer"] * sheer_frac(t)) / 100.0   # t: 0 stern .. 1 bow
    lx_at = lambda t: -length / 2 + t * length
    zd = deck_z(0.0)                                    # the level aft deck
    white, glass, steel = mats["white"], mats["glass"], mats["steel"]

    # hull: four unit meshes on the same transform, transom at the stern end of the boat
    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    ht = xform(hx, hy, z_keel, yaw, length / 100, B / 33, Hh / 100)
    P.add("hull_bottom", G["bottom"], mats["antifoul"], ht)
    P.add(f"hull_stripe_{STRIPE[colour]}", G["stripe"], mats[STRIPE[colour]], ht)
    P.add(f"hull_topsides_{colour}", G["top"], mats[colour], ht)
    P.add("hull_deck", G["deck"], white, ht)

    # grey composite cockpit on the rear 25 percent of the deck, 0.6 cm proud of the white deck
    lbox(P, "cockpit_deck", mats["teak"], boat, lx_at(0.015), lx_at(0.25), -0.45 * B, 0.45 * B, zd - 1, zd + 0.6)

    # cabin: front set back from the bow by 35 percent of the length, 60 percent of the beam wide (side decks)
    ch = max(110.0, 0.11 * length)
    cx1 = length / 2 - 0.35 * length                    # cabin front, local x
    cab_len = length * (0.30 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len                                 # cabin back
    chw = 0.30 * B
    zc = deck_z((cx0 + length / 2) / length) - 2.0      # cabin base, just under the deck at its back
    roof_front = cx0 + (CAB_ROOF_X1 + 4.0) / 100.0 * cab_len     # roof slab front: a brow over the windscreen
    wx, wy = to_world(x, y, yaw, cx0, 0.0)
    ct = xform(wx, wy, zc, yaw, cab_len / 100, 2 * chw / 100, ch / 100)
    P.add("cabin", G["cabin"], white, ct)
    P.add("cabin_glass", G["cabglass"], glass, ct)
    # roof slab: wider than the cabin top, overhanging the cockpit on two steel posts
    roof_back = cx0 - 0.30 * cab_len
    z_roof0, z_roof1 = zc + 0.965 * ch, zc + 1.03 * ch
    lbox(P, "roof", white, boat, roof_back, roof_front, -1.04 * chw, 1.04 * chw, z_roof0, z_roof1)
    for sgn in (-1, 1):
        lcyl(P, "roof_post", steel, boat, roof_back + 0.04 * cab_len, sgn * 0.95 * chw, zd - 1, z_roof0 + 1, 2.5)

    mast_x, mast_z = (roof_back + roof_front) / 2, z_roof1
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
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t, B), deck_z(t))
                for t in (0.40, 0.49, 0.58, 0.67, 0.76, 0.85, 0.93)]
        for lx, ly, z in feet:
            lcyl(P, "rail_post", steel, boat, lx, ly, z - 1, z + rail_h, 1.5)
        feet.append((lx_at(pulpit_t), 0.0, deck_z(pulpit_t)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (rail_h, 0.5 * rail_h):
                rail_seg(P, "rail", steel, boat, (lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 2.5)
    lcyl(P, "rail_post", steel, boat, lx_at(pulpit_t), 0.0, deck_z(pulpit_t) - 1, deck_z(pulpit_t) + rail_h, 1.5)

    # swim platform at the transom: white, with a grey composite strip on top
    if swim:
        lbox(P, "swim", white, boat, -length / 2 - 45, -length / 2 + 30, -0.25 * B, 0.25 * B,
             WZ - 0.1 * Hh, WZ + 0.12 * Hh)
        lbox(P, "swim_deck", mats["teak"], boat, -length / 2 - 45, -length / 2 + 30, -0.15 * B, 0.15 * B,
             WZ + 0.12 * Hh - 1, WZ + 0.12 * Hh + 1)


HW = 16.5                    # half beam of the unit hull outline at the deck (33 wide)
TAPER_AT = 70.0              # the bow taper starts 70 units from the transom


def outline_half(x):
    """Half width of the unit outline at x (0 transom .. 100 bow tip)."""
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    """Half the deck beam at t (0 = transom, 1 = bow tip)."""
    return 0.5 * beam * outline_half(100.0 * t) / HW


# ------------------------------------------------------------------ the marina
def clear_ok(x0, x1, y0, y1, z0, z1, what):
    return CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN, what=what)


def ramp_plate(P, key, mat, x0, x1, y0, y1, z0, z1):
    """A thin plate sloping in x from (x0, z0) to (x1, z1), y0..y1 wide: a gangway over an expansion gap."""
    run, rise = x1 - x0, z1 - z0
    P.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                (math.hypot(run, rise) + 4.0) / 100, (y1 - y0) / 100, 4.0 / 100,
                                math.degrees(math.atan2(rise, run))))


def rail_run(P, steel, x0, y0, x1, y1, z, post_xs=None, rails=True):
    """Posts along a straight line plus two rails (as tower_city_bay.railing, in world space). post_xs: explicit
    post positions (defaults to one every ~200 cm). rails=False when the caller lays its own rails."""
    if post_xs is None:
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // 200.0))
        post_xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)] if abs(x1 - x0) >= abs(y1 - y0) \
            else [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    horizontal = abs(x1 - x0) >= abs(y1 - y0)
    for p in post_xs:
        px, py = (p, y0) if horizontal else (x0, p)
        wcyl(P, "rail_post", steel, px, py, z, z + 105, 3.5)
    if not rails:
        return
    for hz in (95.0, 55.0):
        if horizontal:
            wbox(P, "rail", steel, x0, x1, y0 - 2.5, y0 + 2.5, z + hz, z + hz + 4)
        else:
            wbox(P, "rail", steel, x0 - 2.5, x0 + 2.5, y0, y1, z + hz, z + hz + 4)


def build_landing(P, mats):
    """Fixed landing at the corner: steel piles, grey deck, top z -3690, with a railing on the open west edge."""
    what = "landing at the corner"
    if not clear_ok(LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, -3950.0, FIXED, what):
        return False
    wbox(P, "landing_deck", mats["deck"], LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, FIXED - 15.0, FIXED)
    for px in (LAND_X0 + 80.0, LAND_X1 - 80.0):
        for py in range(int(LAND_Y0 + 100), int(LAND_Y1) - 50, 400):
            wcyl(P, "landing_pile", mats["msteel"], px, py, -3950.0, FIXED - 15.0, 15.0)
    rail_run(P, mats["msteel"], LAND_X0 + 6.0, LAND_Y0, LAND_X0 + 6.0, LAND_Y1, FIXED)
    CLEAR.claim(LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, -3950.0, FIXED)
    log(f"landing: x {LAND_X0:.0f}..{LAND_X1:.0f}, y {LAND_Y0:.0f}..{LAND_Y1:.0f}, deck top {FIXED:.0f}, "
        f"8 piles to -3950, railing on the west edge")
    return True


def build_kiosk(P, mats):
    """Harbourmaster kiosk at the landing's shore end: white base and roof, dark glass band, white corner posts."""
    what = "harbourmaster kiosk"
    if not clear_ok(6730.0, 7070.0, 6880.0, 7220.0, FIXED, -3400.0, what):
        return False
    wbox(P, "kiosk_base", mats["white"], 6750.0, 7050.0, 6900.0, 7200.0, FIXED, FIXED + 10.0)
    wbox(P, "kiosk_glass", mats["glass"], 6770.0, 7030.0, 6920.0, 7180.0, FIXED + 10.0, -3420.0)
    for px, py in ((6750.0, 6900.0), (7030.0, 6900.0), (6750.0, 7180.0), (7030.0, 7180.0)):
        wbox(P, "kiosk_post", mats["white"], px, px + 20.0, py, py + 20.0, FIXED + 10.0, -3420.0)
    wbox(P, "kiosk_roof", mats["white"], 6730.0, 7070.0, 6880.0, 7220.0, -3420.0, -3400.0)
    log("kiosk: 3.4 x 3.4 m white and glass at (6900, 7050) on the landing, roof top -3400")
    return True


def build_walkway(P, mats):
    """The harbour walk: floating pontoon walkway in six 15 m segments, deck top -3705, floats below, railing
    along the open south edge. Returns the x ranges of the segments that were built."""
    steel = mats["msteel"]
    built = []
    for i in range(WALK_SEGS):
        x0 = WALK_X0 + i * 1500.0
        x1 = x0 + 1500.0 - GAP        # 2 cm expansion joint between segments, as at every other joint:
                                      # a claim box butting the next segment's would read as blocked
        what = f"walkway segment {i} (x {x0:.0f}..{x1:.0f})"
        if not clear_ok(x0, x1, WALK_Y0, WALK_Y1, -3820.0, DECK, what):
            continue
        wbox(P, "walk_deck", mats["deck"], x0, x1, WALK_Y0, WALK_Y1, DECK - 15.0, DECK)
        wbox(P, "walk_float", mats["float"], x0, x1, WALK_Y0 + 50.0, WALK_Y1 - 50.0, -3820.0, DECK - 15.0)
        CLEAR.claim(x0, x1, WALK_Y0, WALK_Y1, -3820.0, DECK)
        built.append((x0, x1))
    if built:
        # railing posts every 200 cm over the built segments (no duplicates at segment joints), rails butt joint to joint
        posts = [x for x in range(int(WALK_X0) + 100, int(WALK_X1), 200)
                 if any(x0 <= x <= x1 for x0, x1 in built)]
        rail_run(P, steel, WALK_X0, WALK_Y0 + 6.0, WALK_X1, WALK_Y0 + 6.0, DECK, post_xs=posts, rails=False)
        for x0, x1 in built:
            for hz in (95.0, 55.0):
                wbox(P, "rail", steel, x0, x1, WALK_Y0 + 3.5, WALK_Y0 + 8.5, DECK + hz, DECK + hz + 4)
        log(f"walkway: {len(built)} of {WALK_SEGS} segments built, deck top {DECK:.0f}, floats to -3820, "
            f"{len(posts)} railing posts on the south edge")
    return built


def build_fingers(P, mats):
    """Six finger piers off the walkway, with cleats at the berth edges and a power pedestal each side."""
    built = []
    for fx in FINGER_X:
        what = f"finger pier at x {fx:.0f}"
        if not clear_ok(fx - FINGER_W / 2, fx + FINGER_W / 2, FINGER_Y0, FINGER_Y1, -3820.0, DECK, what):
            continue
        wbox(P, "finger_deck", mats["deck"], fx - FINGER_W / 2, fx + FINGER_W / 2,
             FINGER_Y0, FINGER_Y1, DECK - 15.0, DECK)
        wbox(P, "finger_float", mats["float"], fx - 60.0, fx + 60.0, FINGER_Y0 + 50.0, FINGER_Y1 - 50.0,
             -3820.0, DECK - 15.0)
        for sgn in (-1, 1):
            for cy in (8700.0, 9500.0):                       # cleats at the berth edges
                cx = fx + sgn * (FINGER_W / 2 + 3.0)
                wbox(P, "dock_cleat", mats["msteel"], cx - 5.0, cx + 5.0, cy - 15.0, cy + 15.0, DECK, DECK + 7.0)
            px = fx + sgn * 55.0                              # power pedestal at the walkway end
            wbox(P, "power_ped", mats["dark"], px - 15.0, px + 15.0, 8305.0, 8335.0, DECK, DECK + 110.0)
            wbox(P, "power_cap", mats["white"], px - 17.0, px + 17.0, 8303.0, 8337.0, DECK + 110.0, DECK + 116.0)
        CLEAR.claim(fx - FINGER_W / 2, fx + FINGER_W / 2, FINGER_Y0, FINGER_Y1, -3820.0, DECK)
        built.append(fx)
    log(f"fingers: {len(built)} of {len(FINGER_X)} built at x {', '.join('%.0f' % f for f in built)}, "
        f"cleats and a power pedestal each side of each")


def build_fuel(P, mats):
    """Fuel dock at the east end: pontoon pad, white canopy on four posts, two fuel pods, a sign mast, railing."""
    what = "fuel dock"
    if not clear_ok(FUEL_X0, FUEL_X1, FUEL_Y0, FUEL_Y1, -3820.0, DECK, what):
        return False
    wbox(P, "fuel_deck", mats["deck"], FUEL_X0, FUEL_X1, FUEL_Y0, FUEL_Y1, DECK - 15.0, DECK)
    wbox(P, "fuel_float", mats["float"], FUEL_X0 + 50.0, FUEL_X1 - 50.0, FUEL_Y0 + 50.0, FUEL_Y1 - 50.0,
         -3820.0, DECK - 15.0)
    for px, py in ((16354.0, 7750.0), (17254.0, 7750.0), (16354.0, 8250.0), (17254.0, 8250.0)):
        wcyl(P, "canopy_post", mats["msteel"], px, py, DECK, -3425.0, 8.0)
    wbox(P, "canopy_roof", mats["white"], 16284.0, 17324.0, 7680.0, 8320.0, -3425.0, -3400.0)
    for px, py in ((16654.0, 7950.0), (17004.0, 8050.0)):
        wbox(P, "fuel_pod", mats["dark"], px - 35.0, px + 35.0, py - 35.0, py + 35.0, DECK, DECK + 140.0)
        wbox(P, "fuel_cap", mats["white"], px - 40.0, px + 40.0, py - 40.0, py + 40.0,
             DECK + 140.0, DECK + 148.0)
    # sign mast just outside the canopy's south-east corner, panel reaching back over the deck
    wcyl(P, "fuel_signpost", mats["msteel"], 17364.0, 7660.0, DECK, -2950.0, 6.0)
    wbox(P, "fuel_sign", mats["white"], 17284.0, 17364.0, 7650.0, 7670.0, -3090.0, -2950.0)
    rail_run(P, mats["msteel"], 16254.0, FUEL_Y0 + 6.0, 17354.0, FUEL_Y0 + 6.0, DECK)
    CLEAR.claim(FUEL_X0, FUEL_X1, FUEL_Y0, FUEL_Y1, -3820.0, DECK)
    log(f"fuel dock: pad x {FUEL_X0:.0f}..{FUEL_X1:.0f}, y {FUEL_Y0:.0f}..{FUEL_Y1:.0f}, canopy to -3400, "
        f"2 pods, sign mast, railing on the south edge")
    return True


def build_quay(P, mats):
    """Superyacht quay: a second floating pontoon row north of the finger field, seven 15 m segments, deck top
    -3705, railing on the open north edge, mooring cleats along the south (berthing) face and a power pedestal
    at each superyacht berth."""
    steel = mats["msteel"]
    built = []
    for i in range(QUAY_SEGS):
        x0 = QUAY_X0 + i * 1500.0
        x1 = x0 + 1500.0 - GAP        # 2 cm expansion joint, as on the walkway: butted claims read as blocked
        what = f"quay segment {i} (x {x0:.0f}..{x1:.0f})"
        if not clear_ok(x0, x1, QUAY_Y0, QUAY_Y1, -3820.0, DECK, what):
            continue
        wbox(P, "quay_deck", mats["deck"], x0, x1, QUAY_Y0, QUAY_Y1, DECK - 15.0, DECK)
        wbox(P, "quay_float", mats["float"], x0, x1, QUAY_Y0 + 50.0, QUAY_Y1 - 50.0, -3820.0, DECK - 15.0)
        CLEAR.claim(x0, x1, QUAY_Y0, QUAY_Y1, -3820.0, DECK)
        built.append((x0, x1))
    if not built:
        log("quay: no segment built (blocked)")
        return []
    posts = [x for x in range(int(QUAY_X0) + 100, int(QUAY_X1), 200)
             if any(x0 <= x <= x1 for x0, x1 in built)]
    rail_run(P, steel, QUAY_X0, QUAY_Y1 - 6.0, QUAY_X1, QUAY_Y1 - 6.0, DECK, post_xs=posts, rails=False)
    for x0, x1 in built:
        for hz in (95.0, 55.0):
            wbox(P, "rail", steel, x0, x1, QUAY_Y1 - 8.5, QUAY_Y1 - 3.5, DECK + hz, DECK + hz + 4)
    for cx, length, _colour in SUPER:                     # cleats at the berth quarters, pedestal mid-berth
        for px in (cx - length / 2.0 + 300.0, cx + length / 2.0 - 300.0):
            wbox(P, "dock_cleat", steel, px - 15.0, px + 15.0, QUAY_Y0 + 5.0, QUAY_Y0 + 15.0, DECK, DECK + 7.0)
        py = QUAY_Y1 - 60.0
        wbox(P, "power_ped", mats["dark"], cx - 15.0, cx + 15.0, py - 15.0, py + 15.0, DECK, DECK + 110.0)
        wbox(P, "power_cap", mats["white"], cx - 17.0, cx + 17.0, py - 17.0, py + 17.0,
             DECK + 110.0, DECK + 116.0)
    log(f"quay: {len(built)} of {QUAY_SEGS} segments built, x {QUAY_X0:.0f}..{QUAY_X1:.0f}, "
        f"y {QUAY_Y0:.0f}..{QUAY_Y1:.0f}, railing on the north edge, cleats and a pedestal per berth")
    return built


def build_link(P, mats):
    """Floating link from the landing's north end to the superyacht quay: two ~16 m pontoon segments running
    due north in open water, railing on both sides."""
    steel = mats["msteel"]
    seg = (LINK_Y1 - LINK_Y0 - GAP) / 2.0
    built = 0
    for i in range(2):
        y0, y1 = LINK_Y0 + i * (seg + GAP), LINK_Y0 + i * (seg + GAP) + seg
        what = f"quay link segment {i} (y {y0:.0f}..{y1:.0f})"
        if not clear_ok(LINK_X0, LINK_X1, y0, y1, -3820.0, DECK, what):
            continue
        wbox(P, "link_deck", mats["deck"], LINK_X0, LINK_X1, y0, y1, DECK - 15.0, DECK)
        wbox(P, "link_float", mats["float"], LINK_X0 + 50.0, LINK_X1 - 50.0, y0 + 50.0, y1 - 50.0,
             -3820.0, DECK - 15.0)
        rail_run(P, steel, LINK_X0 + 6.0, y0, LINK_X0 + 6.0, y1, DECK)
        rail_run(P, steel, LINK_X1 - 6.0, y0, LINK_X1 - 6.0, y1, DECK)
        CLEAR.claim(LINK_X0, LINK_X1, y0, y1, -3820.0, DECK)
        built += 1
    log(f"quay link: {built} of 2 segments built, x {LINK_X0:.0f}..{LINK_X1:.0f}, "
        f"y {LINK_Y0:.0f}..{LINK_Y1:.0f}, railings both sides")


def build_supers(P, mats, G):
    """Three superyachts moored alongside the quay's south face, 1 m off it: 24, 28 and 32 m, the same boat
    builder, bow east. The claim box tops out at -2900 because the 32 m mast reaches -2964."""
    rng = random.Random(31)
    placed = skipped = 0
    for cx, length, colour in SUPER:
        B = length / 3.0
        cy = QUAY_Y0 - SUPER_AFT - B / 2.0                # hull's north side 1 m off the quay face
        bx0, bx1 = cx - length / 2.0 - 70.0, cx + length / 2.0 + 40.0
        by0, by1 = cy - B / 2.0 - 40.0, cy + B / 2.0 + 40.0
        what = f"superyacht at x {cx:.0f} ({length / 100:.0f} m {colour})"
        if not clear_ok(bx0, bx1, by0, by1, -3900.0, -2900.0, what):
            skipped += 1
            continue
        build_boat(P, rng, (cx, cy, 0.0), length, colour, False, mats, G)
        CLEAR.claim(bx0, bx1, by0, by1, -3900.0, -2900.0)
        placed += 1
        log(f"superyacht {what}: at ({cx:.0f}, {cy:.0f}) yaw 0, beam {B:.0f}, "
            f"hull height {hull_height(length):.0f}, boot stripe {STRIPE[colour]}, alongside the quay")
    log(f"superyachts: {placed} placed, {skipped} skipped (blocked)")


def build_boats(P, mats, G):
    """Twelve moored yachts, stern to the walkway, one each side of every finger. Each boat's box is checked
    before it is placed and claimed after, so nothing overlaps."""
    rng = random.Random(29)
    placed = skipped = 0
    for fi, sgn, length, colour in BOATS:
        fx = FINGER_X[fi]
        cx = fx + sgn * BOAT_OFFSET
        bx0, bx1 = cx - length / 6.0 - 40.0, cx + length / 6.0 + 40.0
        by0, by1 = BOAT_STERN_Y - BOAT_AFT, BOAT_STERN_Y + length + 40.0
        what = f"berth {fi}{'E' if sgn > 0 else 'W'} ({length / 100:.0f} m {colour})"
        if not clear_ok(bx0, bx1, by0, by1, -3900.0, -3000.0, what):
            skipped += 1
            continue
        build_boat(P, rng, (cx, BOAT_STERN_Y + length / 2, 90.0), length, colour,
                   length <= 1100, mats, G)
        CLEAR.claim(bx0, bx1, by0, by1, -3900.0, -3000.0)
        placed += 1
        log(f"boat {what}: at ({cx:.0f}, {BOAT_STERN_Y + length / 2:.0f}) yaw 90, beam {length / 3:.0f}, "
            f"hull height {hull_height(length):.0f}, boot stripe {STRIPE[colour]}, "
            f"swim platform {'yes' if length <= 1100 else 'no'}")
    log(f"boats: {placed} placed, {skipped} skipped (blocked)")


MATERIALS = {}


def main():
    log("city_marina: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:
                log("destroy failed for %s: %s" % (label, ex))
    log("city_marina: removed %d actors with prefix %s" % (removed, PREFIX))

    global CLEAR, MATERIALS
    MATERIALS = make_materials()
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True)

    mats, G = load_boat_assets()
    # boats keep the builder's stainless (mats["steel"]); the marina's own rails, posts, piles and cleats
    # use the city steel under its own key
    mats["msteel"] = unreal.load_asset(STEEL)
    P = Parts()
    landing = build_landing(P, mats)
    if landing:
        build_kiosk(P, mats)
    built = build_walkway(P, mats)
    if landing and built and built[0][0] == WALK_X0:
        # steel gangway over the 2 cm expansion gap, landing top down to walkway top
        ramp_plate(P, "gangway", mats["msteel"], WALK_X0 - 12.0, WALK_X0 + 12.0, 7900.0, 8100.0, FIXED, DECK)
        log(f"gangway: steel plate over the {GAP:.0f} cm gap at x {WALK_X0:.0f}, landing top {FIXED:.0f} "
            f"down to walkway top {DECK:.0f}")
    build_fingers(P, mats)
    build_fuel(P, mats)
    build_quay(P, mats)
    build_link(P, mats)
    build_boats(P, mats, G)
    build_supers(P, mats, G)
    counts = P.flush()
    for key in sorted(counts):
        log(f"actor {PREFIX}{key}: {counts[key]} instances")
    log(f"city_marina: done: {len(counts)} part actors, {sum(counts.values())} instances, "
        f"{CLEAR.skipped} spots skipped (blocked)")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "city_marina")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[marx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")

