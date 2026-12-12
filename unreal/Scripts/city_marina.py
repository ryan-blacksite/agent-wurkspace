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

- A fixed landing (steel piles, concrete deck, top z -3690) at x 6510..7200, y 5700..8200: its west edge lies 10 cm
  off the west bank's wall face (the wallx_ ashlar stands 3.5 cm proud of it) for y 5700..6500, and runs on north
  past the corner. (Dec 12 review: the first version stood in open water 3 m off the corner, so the marina had no way
  in from the land.) A steel gangway with handrails crosses from the coping (top -3678) down onto it at y 5940..6120,
  between two posts of the bay's rail_west; that rail's two bars still run across the gangway head, as they cross
  both bay piers, so the PC opens a gate there. Railings on every open edge, two lamps. The harbourmaster kiosk
  (3.2 x 3.2 m: glass on four sides between slim white mullions, a glass door facing the gangway, a white roof slab
  with a deep overhang and a lit cove, a counter and a glowing ceiling inside, one warm point light) stands beside the
  gangway head. The nearest marina point (the landing's south-west corner, 6510, 5700) is sqrt(4966^2 + 4306^2)
  ~ 66 m from the tower's north-east corner (1544, 1394): over 60 m clear of the tower's waterside, and the whole
  marina sits at y >= 5700, far north of the y -1400..1400 view corridor. Everything stays south of y 12000, so
  port_entry's island search (it needs y >= 12000 there) still has its spot.
- The harbour walk: a floating pontoon walkway, deck top z -3705 (45 cm over the water), 4 m wide, running
  east from the landing at x 7202..16200, y 7800..8200, in six ~15 m segments with 2 cm expansion joints
  (each clear-checked on its own), 2 cm clear of the landing across a steel gangway plate at y 7900..8100.
  Pontoon floats below the waterline, steel railings with two rails along the open (south) edge, a lamp per
  segment.
- Six finger piers, 1.5 m wide, 18 m long, running north from the walkway at x 7800, 9300, 10800, 12300,
  13800, 15300 (15 m apart), y 8202..10000 (2 cm clear of the walkway, same deck height), floats below.
  Steel cleats at the berth edges, a black rubber rub strip along each berth face, a power pedestal (dark metal,
  white cap) at the walkway end of each finger, both sides, and two bollard lights.
- Twelve moored yachts, 10-15 m, stern to the walkway, one each side of every finger, lying alongside it 45 cm off on
  two fenders, with two stern lines to walkway cleats and a spring line to the finger: the boat builder from
  bay_boats_detail.py (copied here because that script runs its main() on import), reusing its committed
  meshes /Game/Bay/BoatsDetail/SM_Boatd_* and materials M_Boatd_*. The builder's teak cockpit becomes a grey
  composite deck (M_Marx_Cockpit): the city look is no browns, no wood.
- A fuel dock at the east end: a 12 x 8 m pontoon pad (x 16204..17404, y 7600..8400), 2 cm clear of the
  walkway, with a white canopy on four steel posts, two dark fuel pods with white caps and a sign mast.
- A superyacht quay north of the finger field: a second floating pontoon row (x 6750..17248, y 11400..11800),
  seven ~15 m segments with 2 cm expansion joints, railing on the open north edge, mooring cleats along the
  south (berthing) face, a rub strip along it, a power pedestal at each berth and a lamp per segment. Three
  superyachts, 24, 28 and 32 m, white, grey and white, moored alongside its south face, 70 cm off it on four big
  fenders, bow east, with a stern line and a bow line: the builder's flybridge and hardtop (18 m and over), the beam
  easing to length / 4.2 and a hull up to 3.4 m deep, so they read as superyachts, not stretched day boats.
- A floating link from the landing's north end to the quay's west end: two ~16 m pontoon segments
  (x 6750..6930, y 8202..11398), railing on both sides. It runs due north in open water west of finger 0,
  230 cm clear of the nearest finger-berth boat box, so the link never threads between moored hulls.

Every piece is clear-checked with city_clear.Clearance(own_prefix="marx_", log=log, allow_water=True) before it
is placed; anything blocked is skipped and logged. Pieces are claimed so later pieces do not land on them;
pieces that stand on a claimed deck start exactly at the deck top (touching, not overlapping).

Decks use the bay's world-aligned light concrete paving (/Game/Bay/MI_Bay_PaveLight); a flat grey M_Marx_Deck only if
it is missing. New flat materials (made here, in /Game/Bay/Marina, rebuilt on every run, never saved by the script):
white, dark metal, dark tinted glass, dark pontoon float, grey cockpit deck, black rubber, rope, fender white, a warm
emissive lamp lens and a pale interior floor. Reused: /Game/Bay/M_Bay_Steel (rails, posts, piles, cleats) and the boat
materials above. No browns anywhere. Night: emissive lamp lenses, bollard bands, kiosk ceiling and cove, canopy strips
and the fuel sign; three warm point lights without shadows (kiosk, fuel canopy).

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
# Fixed landing against the west bank's north end. Dec 12 review: it stood at y 6800.. in open water, 3 m off the corner,
# so nothing joined the marina to the land. Now its west edge is 10 cm off the bank face (x 6500; the wallx_ ashlar
# cladding stands 3.5 cm proud of it) for y 5700..6500, with a gangway onto the coping.
LAND_X0, LAND_X1, LAND_Y0, LAND_Y1 = 6510.0, 7200.0, 5700.0, 8200.0
BANK_Y1 = 6500.0                      # the west bank (and its wall face) ends here; north of it the landing is open water
COPING_TOP = -3678.0                  # west quay coping top (tower_city_bay.shore: DECK + 22)
# Gangway from the coping down onto the landing, between two posts of the bay's rail_west (posts every 303.4 cm from
# y -9900: 5878.3 and 6181.7). The bay's two rails still cross it, as they cross both bay piers: the PC opens a gate.
GANG_Y0, GANG_Y1 = 5940.0, 6120.0
KIOSK = (6800.0, 7120.0, 6260.0, 6580.0)   # harbourmaster kiosk walls, beside the gangway head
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
# Superyachts: (centre x, length cm, colour), moored alongside the quay's south face, 70 cm off it, bow east.
# Hulls 5 m apart; hulls end 233 cm south of the finger tips (y 10000), so nothing overlaps.
SUPER = [(8500.0, 2400, "white"), (11600.0, 2800, "grey"), (15100.0, 3200, "white")]
SUPER_AFT = 70.0                      # gap between the quay face and the boat's side (fenders in it)
BOAT_AFT, BOAT_STERN_Y = 70.0, 8350.0  # boat box pads aft of the stern; stern y (finger berths)
BOAT_GAP = 45.0                       # hull side to finger edge (fenders in it): the boat lies alongside its finger
MARGIN = 0.5                          # cm margin for clear checks: pieces butt edge to edge by design,
                                      # real obstacles (wallx_, quayx_, boatd_, shipx_) are >= 100 cm away

# Boats: one each side of every finger, (finger index, side, length cm, colour). Stern to the walkway.
# Mostly white hulls, as in the reference picture.
BOATS = [(0, -1, 1200, "white"), (0, 1, 1000, "white"),
         (1, -1, 1400, "white"), (1, 1, 1300, "navy"),
         (2, -1, 1500, "white"), (2, 1, 1200, "grey"),
         (3, -1, 1300, "white"), (3, 1, 1400, "white"),
         (4, -1, 1100, "grey"), (4, 1, 1500, "white"),
         (5, -1, 1200, "white"), (5, 1, 1000, "navy")]

# name: (asset name, rgb, roughness, metallic, existing material to fall back on)
MAT_SPECS = {
    "deck": ("M_Marx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, "/Game/Bay/MI_Bay_Concrete"),
    "white": ("M_Marx_White", (0.84, 0.85, 0.86), 0.35, 0.0, "/Game/Bay/MI_Bay_ConcreteWhite"),
    "dark": ("M_Marx_Dark", (0.10, 0.11, 0.12), 0.45, 0.85, STEEL),
    "glass": ("M_Marx_Glass", (0.03, 0.05, 0.07), 0.08, 0.35, "/Game/Bay/MI_Bay_DarkGlass"),
    "float": ("M_Marx_Float", (0.15, 0.16, 0.17), 0.65, 0.0, "/Game/Bay/MI_Bay_Concrete"),
    "cockpit": ("M_Marx_Cockpit", (0.40, 0.41, 0.42), 0.50, 0.0, "/Game/Bay/MI_Bay_Concrete"),
    "rubber": ("M_Marx_Rubber", (0.025, 0.026, 0.028), 0.80, 0.0, "/Game/Bay/M_Bay_Steel"),
    "rope": ("M_Marx_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, "/Game/Bay/M_Bay_BoatWhite"),
    "fender": ("M_Marx_Fender", (0.78, 0.79, 0.80), 0.45, 0.0, "/Game/Bay/M_Bay_BoatWhite"),
    "lamp": ("M_Marx_Lamp", (1.0, 0.90, 0.74), 0.40, 0.0, "/Game/Bay/M_Bay_BoatWhite", 6.0),   # emissive lens
    "interior": ("M_Marx_Interior", (0.46, 0.47, 0.48), 0.70, 0.0, "/Game/Bay/MI_Bay_Concrete"),
}
# Existing textured materials used before the flat ones above: the pontoon decks get the bay's world-aligned light
# concrete paving (MI_Bay_PaveLight, tower_city_bay M_Bay_Surface), so a 15 m deck shows real concrete, not a flat grey.
# Not MI_Bay_Concrete / MI_Bay_ConcreteWhite: those are office facade instances with a punched window grid.
EXISTING = {"deck": "/Game/Bay/MI_Bay_PaveLight"}
LIGHTS = []             # (x, y, z, intensity, radius): a few point lights, no shadows (kiosk, fuel canopy)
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
def flat_material(name, rgb, rough, metal, emit=0.0):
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
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 450)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided")
    mel.recompile_material(m)
    return m          # never saved here (RULES.md): whoever reviews the run saves


def make_materials():
    mats = {}
    for key, spec in MAT_SPECS.items():
        name, rgb, rough, metal, fallback = spec[:5]
        emit = spec[5] if len(spec) > 5 else 0.0
        if key in EXISTING and unreal.EditorAssetLibrary.does_asset_exist(EXISTING[key]):
            mats[key] = unreal.load_asset(EXISTING[key])
            log(f"material {key}: existing {EXISTING[key]}")
            if mats[key] is not None:
                continue
        try:
            mats[key] = flat_material(name, rgb, rough, metal, emit)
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
    """Keel to the deck line at the stern. bay_boats_detail caps it at 260; the marina's 24-32 m superyachts get up to
    340, so a 32 m hull stands 2.7 m out of the water as a real one does."""
    return min(340.0, max(90.0, 0.11 * length))


FLY_MIN = 1800.0             # boats this long or longer get a flybridge and hardtop (bay_boats_detail.FLY_MIN)
FLY_RAKE = 35.0              # flybridge screen rake (bay_boats_detail.FLY_RAKE)


def beam_of(length):
    """Beam: a third of the length up to 15 m (bay_boats_detail), easing to length / 4.2 at 32 m. A 32 m yacht at a
    third of its length would be 10.7 m wide, half again a real one (about 7.5 m)."""
    if length <= 1500.0:
        return length / 3.0
    return length / (3.0 + 1.2 * min(1.0, (length - 1500.0) / 1700.0))


# ------------------------------------------------------------------ instancing
class Parts:
    """Queues instances by key (one key = one part and material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        # queued by part name AND material AND mesh: the marina's rails and the boats' rails share the names "rail" and
        # "rail_post" but not the material (city steel vs the builder's stainless), and a queue keyed by name alone
        # gave every boat rail the first material it saw
        qk = (key, mat.get_name() if mat is not None else "", mesh if isinstance(mesh, str) else mesh.get_name())
        self.q.setdefault(qk, (mesh, mat, [], shadow))[2].append(t)

    def flush(self):
        counts = {}
        names = {}
        for qk in self.q:
            names.setdefault(qk[0], []).append(qk)
        for qk, (mesh, mat, ts, shadow) in self.q.items():
            key = qk[0] if len(names[qk[0]]) == 1 else f"{qk[0]}_{qk[1]}"
            ism_actor(f"{PREFIX}{key}", mesh, mat, ts, shadow)
            counts[key] = counts.get(key, 0) + len(ts)
        self.q = {}
        return counts


_sds = [None]


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    comp.set_editor_property("cast_shadow", shadow)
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


def wbox(P, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
    """An axis-aligned world box as a cube instance (engine cube is 100 cm at scale 1)."""
    P.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)


def wcyl(P, key, mat, x, y, z0, z1, r, shadow=True):
    """An upright world cylinder (engine cylinder is 100 cm at scale 1)."""
    P.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100), shadow)


def wseg(P, key, mat, a, b, thick, shadow=False):
    """A straight bar between two world points (x, y, z): a mooring line, turned to the run, pitched to the rise."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    run, rise = math.hypot(x1 - x0, y1 - y0), z1 - z0
    P.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2,
                                math.degrees(math.atan2(y1 - y0, x1 - x0)), math.hypot(run, rise) / 100,
                                thick / 100, thick / 100, math.degrees(math.atan2(rise, run))), shadow)


def lamp_post(P, mats, x, y, z, h=360.0):
    """A slim marina lamp: dark post on a base plate, a flat lantern head with a glowing lens under it."""
    wcyl(P, "lamp_base", mats["dark"], x, y, z, z + 3.0, 14.0)
    wcyl(P, "lamp_post", mats["dark"], x, y, z + 3.0, z + h, 4.5)
    wbox(P, "lamp_head", mats["dark"], x - 22.0, x + 22.0, y - 22.0, y + 22.0, z + h, z + h + 12.0)
    wbox(P, "lamp_lens", mats["lamp"], x - 18.0, x + 18.0, y - 18.0, y + 18.0, z + h - 1.5, z + h, shadow=False)


def bollard_light(P, mats, x, y, z):
    """A 75 cm dock bollard light: dark body, a glowing band under its cap."""
    wcyl(P, "bollard_body", mats["dark"], x, y, z, z + 62.0, 8.0)
    wcyl(P, "bollard_band", mats["lamp"], x, y, z + 62.0, z + 70.0, 7.5, shadow=False)
    wcyl(P, "bollard_cap", mats["dark"], x, y, z + 70.0, z + 75.0, 9.0)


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


def panel(P, key, mat, boat, cx, cz, thick, width, length, pitch):
    """Copied from bay_boats_detail.py: a flat panel standing in the boat's frame, centre at local x cx, world z cz."""
    x, y, yaw = boat
    wx, wy = to_world(x, y, yaw, cx, 0.0)
    P.add(key, CUBE, mat, xform(wx, wy, cz, yaw, thick / 100, width / 100, length / 100, pitch))


def raked_panel(P, key, mat, boat, foot_x, foot_z, thick, width, length, rake):
    """Copied from bay_boats_detail.py: a panel whose bottom edge is at local x foot_x, world z foot_z, leaning back."""
    r = math.radians(rake)
    panel(P, key, mat, boat, foot_x - 0.5 * length * math.sin(r), foot_z + 0.5 * length * math.cos(r),
          thick, width, length, rake)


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
    platform become grey composite decks (no browns in the city look). Dec 12 review: the flybridge and hardtop of
    boats 18 m and longer are back (the first copy dropped them, so the superyachts were stretched day cruisers), and the
    beam eases off past 15 m (beam_of)."""
    x, y, yaw = boat
    B = beam_of(length)
    Hh = hull_height(length)
    z_keel = WZ - Hh * 0.2                             # a fifth of the hull below the water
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


def post_stations(a, b, skip_first=False):
    """rail_run's default post stations from a to b (one every ~200 cm, both ends), optionally without the first one:
    for a run that starts against another run's corner post."""
    n = max(1, int(abs(b - a) // 200.0))
    return [a + (b - a) * i / n for i in range(1 if skip_first else 0, n + 1)]


def build_landing(P, mats):
    """Fixed landing against the west bank's north end: steel piles, concrete deck, top z -3690, railings on every open
    edge, two lamps. Its west edge lies 10 cm off the bank face for y 5700..6500 (the gangway crosses there)."""
    what = "landing on the west bank"
    if not clear_ok(LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, -3950.0, FIXED, what):
        return False
    steel = mats["msteel"]
    wbox(P, "landing_deck", mats["deck"], LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, FIXED - 15.0, FIXED)
    for px in (LAND_X0 + 80.0, LAND_X1 - 80.0):
        for py in range(int(LAND_Y0 + 100), int(LAND_Y1) - 50, 400):
            wcyl(P, "landing_pile", steel, px, py, -3950.0, FIXED - 15.0, 15.0)
    # railings on the open edges: south, east (to the walkway), west north of the bank, north either side of the link.
    # The two corners meet as an L: the south and west runs stop flush with the outer face of the run they meet
    # (6 cm in plus half the 5 cm rail), and the east and north runs start just past their rails without a post of
    # their own there, so no two rails share a face and no two posts stand in each other.
    se_x, nw_y = LAND_X1 - 6.0 + 2.5, LAND_Y1 - 6.0 + 2.5
    e_y0, n_x0 = LAND_Y0 + 6.0 + 2.5, LAND_X0 + 6.0 + 2.5
    rail_run(P, steel, LAND_X0, LAND_Y0 + 6.0, se_x, LAND_Y0 + 6.0, FIXED)
    rail_run(P, steel, LAND_X1 - 6.0, e_y0, LAND_X1 - 6.0, WALK_Y0 - 10.0, FIXED,
             post_xs=post_stations(e_y0, WALK_Y0 - 10.0, skip_first=True))
    rail_run(P, steel, LAND_X0 + 6.0, BANK_Y1 + 10.0, LAND_X0 + 6.0, nw_y, FIXED)
    rail_run(P, steel, n_x0, LAND_Y1 - 6.0, LINK_X0 - 10.0, LAND_Y1 - 6.0, FIXED,
             post_xs=post_stations(n_x0, LINK_X0 - 10.0, skip_first=True))
    rail_run(P, steel, LINK_X1 + 10.0, LAND_Y1 - 6.0, LAND_X1, LAND_Y1 - 6.0, FIXED)
    for ly in (6900.0, 7700.0):
        lamp_post(P, mats, LAND_X1 - 40.0, ly, FIXED)
    CLEAR.claim(LAND_X0, LAND_X1, LAND_Y0, LAND_Y1, -3950.0, FIXED)
    log(f"landing: x {LAND_X0:.0f}..{LAND_X1:.0f}, y {LAND_Y0:.0f}..{LAND_Y1:.0f}, deck top {FIXED:.0f}, piles to -3950, "
        f"railings on the open edges, 2 lamps")
    return True


def build_gangway(P, mats):
    """Steel gangway from the west quay coping (top -3678) down onto the landing (top -3690), between two posts of the
    bay's rail_west, with a handrail on each side over the gap."""
    what = "gangway from the coping"
    if not clear_ok(6440.0, LAND_X0 - 1.0, GANG_Y0, GANG_Y1, FIXED, FIXED + 110.0, what):
        return False
    steel = mats["msteel"]
    # a flat lip resting on the coping, then the slope from the coping's water edge down onto the landing deck
    wbox(P, "gangway", steel, 6466.0, 6500.0, GANG_Y0, GANG_Y1, COPING_TOP, COPING_TOP + 4.0)
    ramp_plate(P, "gangway", steel, 6500.0, LAND_X0 + 50.0, GANG_Y0, GANG_Y1, COPING_TOP + 2.0, FIXED + 2.0)
    for gy in (GANG_Y0 + 4.0, GANG_Y1 - 4.0):
        wcyl(P, "rail_post", steel, 6460.0, gy, COPING_TOP, COPING_TOP + 105.0, 3.5)       # on the coping
        wcyl(P, "rail_post", steel, LAND_X0 + 30.0, gy, FIXED, FIXED + 105.0, 3.5)         # on the landing
        wseg(P, "rail", steel, (6460.0, gy, COPING_TOP + 100.0), (LAND_X0 + 30.0, gy, FIXED + 100.0), 5.0, True)
    log(f"gangway: coping (x 6446, top {COPING_TOP:.0f}) to the landing (top {FIXED:.0f}) at y {GANG_Y0:.0f}..{GANG_Y1:.0f}; "
        f"the bay's rail_west still runs across its head (PC: open a gate there)")
    return True


def build_kiosk(P, mats):
    """Harbourmaster kiosk beside the gangway head: white base and roof slab with a deep overhang and a lit cove under
    it, glass on all four sides between slim white mullions and a transom, a glass door facing the gangway, a counter and
    a glowing ceiling inside, and one warm point light."""
    kx0, kx1, ky0, ky1 = KIOSK
    ov = 45.0                                   # roof overhang
    zf = FIXED + 12.0                           # floor top
    zc = zf + 285.0                             # glass top / ceiling
    zr = zc + 28.0                              # roof top
    what = "harbourmaster kiosk"
    if not clear_ok(kx0 - ov, kx1 + ov, ky0 - ov, ky1 + ov, FIXED, zr, what):
        return False
    white, glass = mats["white"], mats["glass"]
    wbox(P, "kiosk_base", white, kx0 - 10.0, kx1 + 10.0, ky0 - 10.0, ky1 + 10.0, FIXED, zf)
    wbox(P, "kiosk_floor", mats["interior"], kx0 + 4.0, kx1 - 4.0, ky0 + 4.0, ky1 - 4.0, zf, zf + 1.0)
    # glass: a pane 2 cm thick along each side, 3 cm in from the wall line; the west side has a 110 cm door gap
    door_y0, door_y1 = (ky0 + ky1) / 2 - 55.0, (ky0 + ky1) / 2 + 55.0
    wbox(P, "kiosk_glass", glass, kx0 + 3.0, kx1 - 3.0, ky0 + 3.0, ky0 + 5.0, zf, zc)
    wbox(P, "kiosk_glass", glass, kx0 + 3.0, kx1 - 3.0, ky1 - 5.0, ky1 - 3.0, zf, zc)
    wbox(P, "kiosk_glass", glass, kx1 - 5.0, kx1 - 3.0, ky0 + 5.0, ky1 - 5.0, zf, zc)
    wbox(P, "kiosk_glass", glass, kx0 + 3.0, kx0 + 5.0, ky0 + 5.0, door_y0, zf, zc)
    wbox(P, "kiosk_glass", glass, kx0 + 3.0, kx0 + 5.0, door_y1, ky1 - 5.0, zf, zc)
    wbox(P, "kiosk_glass", glass, kx0 + 3.0, kx0 + 5.0, door_y0, door_y1, zf + 225.0, zc)        # over the door
    # the glass door, a hair inside the line, with a steel pull bar
    wbox(P, "kiosk_door", glass, kx0 + 7.0, kx0 + 9.0, door_y0 + 3.0, door_y1 - 3.0, zf + 1.0, zf + 221.0)
    wcyl(P, "kiosk_pull", mats["msteel"], kx0 + 4.5, door_y1 - 14.0, zf + 80.0, zf + 160.0, 1.5)
    # mullions: corners, every ~80 cm along each side, the door jambs; a transom round at door-head height
    posts = [(kx0, ky0), (kx1 - 8.0, ky0), (kx0, ky1 - 8.0), (kx1 - 8.0, ky1 - 8.0),
             (kx0, door_y0 - 8.0), (kx0, door_y1)]
    nx = int((kx1 - kx0) // 80.0)
    for i in range(1, nx):
        px = kx0 + (kx1 - kx0) * i / nx - 3.0
        posts += [(px, ky0), (px, ky1 - 6.0)]
    ny = int((ky1 - ky0) // 80.0)
    for i in range(1, ny):
        py = ky0 + (ky1 - ky0) * i / ny - 3.0
        posts.append((kx1 - 6.0, py))
        if not (door_y0 - 20.0 < py < door_y1 + 20.0):
            posts.append((kx0, py))
    for px, py in posts:
        w = 8.0 if (px in (kx0, kx1 - 8.0) and py in (ky0, ky1 - 8.0)) else 6.0
        wbox(P, "kiosk_mullion", white, px, px + w, py, py + w, zf, zc)
    for (ax0, ax1, ay0, ay1) in ((kx0, kx1, ky0, ky0 + 6.0), (kx0, kx1, ky1 - 6.0, ky1),
                                 (kx1 - 6.0, kx1, ky0, ky1), (kx0, kx0 + 6.0, ky0, ky1)):
        wbox(P, "kiosk_transom", white, ax0, ax1, ay0, ay1, zf + 221.0, zf + 227.0)
    # inside: a white counter along the east glass with a dark top, a glowing ceiling panel
    wbox(P, "kiosk_counter", white, kx1 - 75.0, kx1 - 15.0, ky0 + 40.0, ky1 - 40.0, zf + 1.0, zf + 100.0)
    wbox(P, "kiosk_counter_top", mats["dark"], kx1 - 78.0, kx1 - 12.0, ky0 + 37.0, ky1 - 37.0, zf + 100.0, zf + 104.0)
    wbox(P, "kiosk_ceiling", mats["lamp"], kx0 + 30.0, kx1 - 30.0, ky0 + 30.0, ky1 - 30.0, zc - 4.0, zc - 1.0, shadow=False)
    # roof slab with a deep overhang, a dark fascia band and a lit cove under the overhang
    wbox(P, "kiosk_roof", white, kx0 - ov, kx1 + ov, ky0 - ov, ky1 + ov, zc, zr)
    wbox(P, "kiosk_fascia", mats["dark"], kx0 - ov - 1.0, kx1 + ov + 1.0, ky0 - ov - 1.0, ky1 + ov + 1.0, zr - 8.0, zr - 3.0)
    for (ax0, ax1, ay0, ay1) in ((kx0 - ov + 8.0, kx1 + ov - 8.0, ky0 - ov + 8.0, ky0 - ov + 14.0),
                                 (kx0 - ov + 8.0, kx1 + ov - 8.0, ky1 + ov - 14.0, ky1 + ov - 8.0),
                                 (kx0 - ov + 8.0, kx0 - ov + 14.0, ky0 - ov + 14.0, ky1 + ov - 14.0),
                                 (kx1 + ov - 14.0, kx1 + ov - 8.0, ky0 - ov + 14.0, ky1 + ov - 14.0)):
        wbox(P, "kiosk_cove", mats["lamp"], ax0, ax1, ay0, ay1, zc - 1.5, zc, shadow=False)
    LIGHTS.append(((kx0 + kx1) / 2, (ky0 + ky1) / 2, zc - 40.0, 1500.0, 900.0))
    CLEAR.claim(kx0 - ov, kx1 + ov, ky0 - ov, ky1 + ov, FIXED, zr)
    log(f"kiosk: {(kx1 - kx0) / 100:.1f} x {(ky1 - ky0) / 100:.1f} m white and glass at x {kx0:.0f}..{kx1:.0f}, "
        f"y {ky0:.0f}..{ky1:.0f}, door facing the gangway, roof top {zr:.0f}, {len(posts)} mullions, one point light")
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
            lamp_post(P, mats, (x0 + x1) / 2 + 50.0, WALK_Y0 + 40.0, DECK)   # clear of the rail posts (every 200)
        log(f"walkway: {len(built)} of {WALK_SEGS} segments built, deck top {DECK:.0f}, floats to -3820, "
            f"{len(posts)} railing posts on the south edge, a lamp per segment")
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
        for sgn in (-1, 1):                                   # black rubber rub strip along each berth face
            ex = fx + sgn * FINGER_W / 2
            wbox(P, "rub_strip", mats["rubber"], min(ex, ex + sgn * 4.0), max(ex, ex + sgn * 4.0),
                 FINGER_Y0 + 10.0, FINGER_Y1 - 10.0, DECK - 28.0, DECK - 8.0)
        bollard_light(P, mats, fx, FINGER_Y1 - 45.0, DECK)  # a bollard light at the finger tip, one halfway
        bollard_light(P, mats, fx, (FINGER_Y0 + FINGER_Y1) / 2 + 100.0, DECK)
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
    for py in (7850.0, 8150.0):                                # two LED strips under the canopy, two point lights
        wbox(P, "canopy_light", mats["lamp"], 16400.0, 17200.0, py - 8.0, py + 8.0, -3427.0, -3425.0, shadow=False)
    LIGHTS.append((16804.0, 7900.0, -3460.0, 2500.0, 1400.0))
    LIGHTS.append((16804.0, 8100.0, -3460.0, 2500.0, 1400.0))
    for px, py in ((16654.0, 7950.0), (17004.0, 8050.0)):
        wbox(P, "fuel_pod", mats["dark"], px - 35.0, px + 35.0, py - 35.0, py + 35.0, DECK, DECK + 140.0)
        wbox(P, "fuel_cap", mats["white"], px - 40.0, px + 40.0, py - 40.0, py + 40.0,
             DECK + 140.0, DECK + 148.0)
    # sign mast just outside the canopy's south-east corner, panel reaching back over the deck
    wcyl(P, "fuel_signpost", mats["msteel"], 17364.0, 7660.0, DECK, -2950.0, 6.0)
    wbox(P, "fuel_sign", mats["dark"], 17284.0, 17364.0, 7650.0, 7670.0, -3090.0, -2950.0)
    wbox(P, "fuel_sign_lit", mats["lamp"], 17292.0, 17356.0, 7647.0, 7650.0, -3082.0, -3070.0, shadow=False)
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
    for x0, x1 in built:
        rx0 = max(x0, LINK_X1) + 10.0                    # not across the link's landing at the west end
        wbox(P, "rub_strip", mats["rubber"], rx0, x1 - 10.0, QUAY_Y0 - 4.0, QUAY_Y0, DECK - 28.0, DECK - 8.0)
        lamp_post(P, mats, (x0 + x1) / 2 + 50.0, QUAY_Y1 - 40.0, DECK)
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
        # posts 10 cm in from each segment end: at the ends they stood half off the deck, over the landing's and the
        # quay's edges and doubled 2 cm apart across the joint between the two segments
        posts = post_stations(y0 + 10.0, y1 - 10.0)
        rail_run(P, steel, LINK_X0 + 6.0, y0, LINK_X0 + 6.0, y1, DECK, post_xs=posts)
        rail_run(P, steel, LINK_X1 - 6.0, y0, LINK_X1 - 6.0, y1, DECK, post_xs=posts)
        CLEAR.claim(LINK_X0, LINK_X1, y0, y1, -3820.0, DECK)
        built += 1
    log(f"quay link: {built} of 2 segments built, x {LINK_X0:.0f}..{LINK_X1:.0f}, "
        f"y {LINK_Y0:.0f}..{LINK_Y1:.0f}, railings both sides")
    return built == 2


def fender(P, mats, x, y, r=11.0, h=55.0):
    """A white cylindrical fender hanging just above the water between a hull and its berth."""
    wcyl(P, "fender", mats["fender"], x, y, WZ + 6.0, WZ + 6.0 + h, r)


def boat_deck_z(length, t=0.0):
    """World z of a moored boat's deck line at t (0 stern .. 1 bow), as build_boat makes it (boatd meshes, sheer 30)."""
    Hh = hull_height(length)
    return WZ - Hh * 0.2 + Hh * (100.0 + 30.0 * sheer_frac(t)) / 100.0


def build_supers(P, mats, bmats, G):
    """Three superyachts moored alongside the quay's south face, 70 cm off it on fenders: 24, 28 and 32 m, the same
    boat builder (flybridge and hardtop at 18 m and over), bow east, with a stern line and a bow line to the quay
    cleats. The claim box tops out at -2500: the 32 m boat's hardtop mast reaches about -2630."""
    rng = random.Random(31)
    placed = skipped = 0
    for cx, length, colour in SUPER:
        B = beam_of(length)
        cy = QUAY_Y0 - SUPER_AFT - B / 2.0                # hull's north side 70 cm off the quay face
        bx0, bx1 = cx - length / 2.0 - 70.0, cx + length / 2.0 + 40.0
        by0, by1 = cy - B / 2.0 - 40.0, cy + B / 2.0 + 40.0
        what = f"superyacht at x {cx:.0f} ({length / 100:.0f} m {colour})"
        if not clear_ok(bx0, bx1, by0, by1, -3900.0, -2500.0, what):
            skipped += 1
            continue
        build_boat(P, rng, (cx, cy, 0.0), length, colour, False, bmats, G)
        CLEAR.claim(bx0, bx1, by0, by1, -3900.0, -2500.0)
        for fx in (-0.30, -0.10, 0.10, 0.28):              # four fenders along the side
            fender(P, mats, cx + fx * length, QUAY_Y0 - SUPER_AFT / 2.0, 31.0, 110.0)
        zd = boat_deck_z(length)
        stern = (cx - 0.43 * length + 4.0, cy + 0.11 * length, zd + 3.0)        # the builder's port stern cleat
        bow = (cx + 0.40 * length, cy, boat_deck_z(length, 0.9) + 3.0)
        wseg(P, "mooring_line", mats["rope"], stern, (cx - length / 2.0 + 300.0, QUAY_Y0 + 10.0, DECK + 5.0), 2.6)
        wseg(P, "mooring_line", mats["rope"], bow, (cx + length / 2.0 - 300.0, QUAY_Y0 + 10.0, DECK + 5.0), 2.6)
        placed += 1
        log(f"superyacht {what}: at ({cx:.0f}, {cy:.0f}) yaw 0, beam {B:.0f}, hull height {hull_height(length):.0f}, "
            f"flybridge yes, boot stripe {STRIPE[colour]}, alongside the quay on 4 fenders, 2 lines")
    log(f"superyachts: {placed} placed, {skipped} skipped (blocked)")


def build_boats(P, mats, bmats, G):
    """Twelve moored yachts, stern to the walkway, one each side of every finger, lying alongside it 45 cm off on
    fenders, with two stern lines to walkway cleats and a spring line to the finger. Each boat's box is checked before
    it is placed and claimed after, so nothing overlaps."""
    rng = random.Random(29)
    placed = skipped = 0
    for fi, sgn, length, colour in BOATS:
        fx = FINGER_X[fi]
        B = beam_of(length)
        cx = fx + sgn * (FINGER_W / 2 + BOAT_GAP + B / 2)
        bx0, bx1 = cx - B / 2 - 40.0, cx + B / 2 + 40.0
        by0, by1 = BOAT_STERN_Y - BOAT_AFT, BOAT_STERN_Y + length + 40.0
        what = f"berth {fi}{'E' if sgn > 0 else 'W'} ({length / 100:.0f} m {colour})"
        if not clear_ok(bx0, bx1, by0, by1, -3900.0, -3000.0, what):
            skipped += 1
            continue
        cy = BOAT_STERN_Y + length / 2
        build_boat(P, rng, (cx, cy, 90.0), length, colour, length <= 1100, bmats, G)
        CLEAR.claim(bx0, bx1, by0, by1, -3900.0, -3000.0)
        edge = fx + sgn * (FINGER_W / 2 + BOAT_GAP / 2)       # fenders midway between the finger and the hull
        for fy in (0.25, 0.55):
            fender(P, mats, edge, BOAT_STERN_Y + fy * length, 19.0, 70.0)
        zd = boat_deck_z(length)
        sy = BOAT_STERN_Y + 0.07 * length + 4.0                # the builder's stern cleats (local x -0.43 L)
        for side in (-1, 1):                                  # boat at yaw 90: local +y (port) is world -x
            a = (cx - side * 0.11 * length, sy, zd + 3.0)
            dock = (cx - side * 0.20 * length, WALK_Y1 - 14.0, DECK)
            wbox(P, "dock_cleat", mats["msteel"], dock[0] - 15.0, dock[0] + 15.0, dock[1] - 5.0, dock[1] + 5.0,
                 DECK, DECK + 7.0)
            wseg(P, "mooring_line", mats["rope"], a, (dock[0], dock[1], DECK + 5.0), 2.0)
        spring_from = (cx - sgn * (B / 2 - 25.0), cy, boat_deck_z(length, 0.5) + 3.0)    # mid side, finger side
        wseg(P, "mooring_line", mats["rope"], spring_from,
             (fx + sgn * (FINGER_W / 2 + 3.0), 8700.0, DECK + 5.0), 2.0)
        placed += 1
        log(f"boat {what}: at ({cx:.0f}, {cy:.0f}) yaw 90, beam {B:.0f}, hull height {hull_height(length):.0f}, "
            f"boot stripe {STRIPE[colour]}, swim platform {'yes' if length <= 1100 else 'no'}, 2 fenders, 3 lines")
    log(f"boats: {placed} placed, {skipped} skipped (blocked)")


def spawn_lights():
    """A few warm point lights, no shadows (the lamps and coves are emissive only)."""
    n = 0
    for k, (x, y, z, inten, rad) in enumerate(LIGHTS):
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label(f"{PREFIX}light_{k:02d}")
            a.set_folder_path(FOLDER)
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=255, g=226, b=186, a=255))
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {k} failed: {ex}")
    log(f"lights: {n} point lights (no shadows)")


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

    # Two material sets. Dec 12 review: the first version passed only the boat builder's set to every builder, so the
    # landing's mats["deck"] raised a KeyError and nothing was built, and "white"/"glass" would have been the boats'
    # gelcoat and glazing. mats: the marina's own (MATERIALS, plus the city steel for rails, posts, piles and cleats);
    # bmats: the boat builder's (gelcoats, stainless, antifouling, glass, the grey cockpit).
    bmats, G = load_boat_assets()
    mats = dict(MATERIALS)
    mats["msteel"] = unreal.load_asset(STEEL)
    P = Parts()
    del LIGHTS[:]
    landing = build_landing(P, mats)
    if landing:
        build_gangway(P, mats)
        build_kiosk(P, mats)
    built = build_walkway(P, mats)
    if landing and built and built[0][0] == WALK_X0:
        # steel gangway over the 2 cm expansion gap, landing top down to walkway top
        ramp_plate(P, "gangway", mats["msteel"], WALK_X0 - 12.0, WALK_X0 + 12.0, WALK_Y0 + 12.0, WALK_Y1 - 4.0,
                   FIXED, DECK)
        log(f"walkway plate: steel plate over the {GAP:.0f} cm gap at x {WALK_X0:.0f}, landing top {FIXED:.0f} "
            f"down to walkway top {DECK:.0f}")
    build_fingers(P, mats)
    build_fuel(P, mats)
    build_quay(P, mats)
    if build_link(P, mats) and landing:
        # the same steel plate where the link leaves the landing's north edge, sloping in y this time
        y0, y1, z0, z1 = LAND_Y1 - 12.0, LINK_Y0 + 12.0, FIXED, DECK
        P.add("gangway", CUBE, mats["msteel"], xform((LINK_X0 + LINK_X1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 90.0,
                                                     (math.hypot(y1 - y0, z1 - z0) + 4.0) / 100,
                                                     (LINK_X1 - LINK_X0 - 20.0) / 100, 0.04,
                                                     math.degrees(math.atan2(z1 - z0, y1 - y0))))
        log(f"link plate: steel plate over the gap at y {LAND_Y1:.0f}, landing top {FIXED:.0f} down to {DECK:.0f}")
    build_boats(P, mats, bmats, G)
    build_supers(P, mats, bmats, G)
    counts = P.flush()
    spawn_lights()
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

