"""636. par_marina_boardwalk (label prefix pmbwx_, folder City/Paradise/MarinaBoardwalk).

PHOTOREAL PASS, job 675 (`pass_par_marina_boardwalk`, SWARM.md row 675, word for word):
    "Photoreal pass on par_marina_boardwalk.py (job 636) by a different AI family from its
    author (Muse Ember; ...) edits that script | pmbwx_ | City/Paradise/MarinaBoardwalk"
Pass rules (SWARM.md, "Detail and props", layer 3): real meshes instead of engine cubes,
real thickness and materials, lit glass, no browns, no people; keep what it places where
it places it unless something is plainly wrong, and log any move. What this pass changed
(everything stays where the original build put it, nothing moves):
- Lamp posts: the engine-cylinder base/post/collar are replaced by the bay's real lamp
  parts (SM_LampX_Base chamfered plate and studs, SM_LampX_Foot flare, SM_LampX_Pole
  tapered pole, SM_LampX_Collar, all under M_Bay_LampPole, the bay_lamps_detail meshes)
  at the same spots and the same 3.7 m height; the emissive globe, cap disc and finial
  stay, and the festoons still tie at DECK + 306.
- Railings: the box top and mid rails become round steel tubes (7 cm handrail, 5 cm mid
  rail) so no rail reads as a box up close; posts unchanged.
- Lit glass: both kiosks and all three carts get a display guard on the counter top -
  a 2 cm MI_Bay_GlassTeal panel on two steel end posts over the stock (gelato tubs,
  bottles, the orange crate), lit by the existing warm under-beam / valance strips.
- Kiosk pergola posts now stop at the beam soffit (DECK + 282) instead of running through
  the steel beams (plainly-wrong overlap, fixed).
- Transverse deck beams butt against the longitudinal edge beams (S_Y0 + 75 .. S_Y1 - 75)
  instead of crossing through them (same overlap fix, hidden under the deck).
- Oranges in the crates get their own fruit-orange material (M_Pmbwx_Orange) instead of
  the coral canvas tone; the coral stays for the gelato tub flavour colour.
No piece changes position; no placement is otherwise touched.

SWARM.md table row 636, word for word:
    "A timber boardwalk round the Marina: shop kiosks, ice cream and juice carts, benches,
    lamp posts with festoons, railings over the water | pmbwx_ | City/Paradise/MarinaBoardwalk | | open"

Governing text (SWARM.md): the Dec 13 utopia rule ("the city is a utopia ... tons of places
to hang out ... bars, pubs, lounges ... loaded with places to hang out and enjoy the
ambiance"), the City build-out rules (additions only, city_clear check before every piece,
stand on traced ground, no browns, invented names, no people), the Outside-cleanup look
(whites, greys, glass, brushed/dark metal) and the paradise layer-3 rules for 630-649
(lines 2188-2198: additions only, own prefix and folder, Clearance before every piece,
skip and log where ground is unusable, invented names, never Ryan's tower, clear of every
earlier job's pieces). No hide-not-delete actors are listed for this job: nothing is hidden.

What it builds and where: a fixed timber boardwalk on steel piles over the bay water along
the open south frontage of the marina (job 29 city_marina: fixed landing x 6510..7200
y 5700..8200 deck top -3690, floating walkway y 7800..8200, fingers and superyacht quay
north of it, fuel dock x 16204..17404). The north and east sides of the marina are already
occupied (the quay, job 270's sunset deck x 17406..19606, job 557's yacht club pontoon
around (21200, 8000), the far-shore slab from x 22900 and job 61's port search water from
y 11000), so the only clear run round the marina is its south frontage, and that is the
run this job builds, segment by segment:

- Deck: x 7202..20900, y 6600..7200 (6 m wide), top z -3700 (50 cm over the water,
  the bay boardwalk level), in 19 segments of ~7.2 m with 2 cm expansion joints. Grey
  weathered-timber composite planks across the walk (the city_marina / par_boardwalk
  grey-composite precedent: no brown wood anywhere) on a dark substrate with steel edge
  fascia, transverse and longitudinal beams under every segment, and paired steel piles
  at alternate joints run down to the traced seabed (traces ignore the water planes).
  The west end butts the fixed landing's east face (2 cm gap) with a sloping gangway
  plate onto its deck (top -3690); the landing's east rail still crosses that plate,
  exactly as it crosses city_marina's own gangway and the two bay piers: the PC opens
  a gate there (logged, nothing existing is touched). The east end is an overlook
  platform facing the open bay, south of job 557's piles.
- Railings over the water: steel posts every ~1.8 m with round-tube top and mid rails along both
  long edges (segmented around the cart bays on the south edge and the kiosk bays on the
  north edge, whose backs close those edges), round the west end either side of the
  gangway gap, and across the east end.
- Lamp posts with festoons: 11 globe lamp posts (the bay's real SM_LampX base plate, foot
  flare, tapered pole and collar under the emissive globe, cap and finial) alternating
  along both edges, and
  festoon strands between consecutive posts on the same edge: a sagging wire with a
  socket and a warm bulb hanging under every ~85 cm. North-edge strands that would
  cross a kiosk canopy are left out and logged.
- Entry sign at the west end: two posts, a panel with trim and lit strips,
  "MARINA BOARDWALK" on both faces (invented name, lit).
- Two shop kiosks on the north edge (backs to the marina): "MARINA SCOOPS" (ice cream:
  tubs on the counter and shelves, menu board) and "CITRUS BAY JUICE" (bottles ranked
  on the counter and shelves, a crate of oranges, menu board). Each has a stone-topped
  serving counter facing the walkway, a slatted pergola canopy on steel posts with a
  lit strip under the front beam, and a lit name sign on the canopy front.
- Three carts on the south edge (backs to the south rail, vendor strip behind):
  "SOFT SCOOP" ice-cream cart, "FRESH PRESS" juice cart and "BAY SMOOTHIE" cart,
  each with a white body on two wheels and legs, a stone counter top, a striped
  slope canopy on four posts with a front valance, a lit name panel, a menu board
  on the front face and its stock (gelato tubs / bottles and a crate of oranges).
- Dressing: eight benches (the real ParkX slat/bar meshes, out_park recipe) facing
  the water, the marina and the open bay at the east platform; three stone planters
  with soil, a palm and shrubs (the promenade palm mesh); four litter bins; nine warm
  shadowless point lights (entry, kiosks, carts, mid-spans, east platform).

Every deck segment is checked with city_clear.Clearance(own_prefix="pmbwx_",
allow_water=True) before it is built (this job floats over the bay, like jobs 29 and
372) and claimed after; the River Walk keep-out (rw_keepout.py) is sampled over every
segment, and hard exclusion rectangles for the fixed neighbours (the landing, the
marina walkway/fingers/quay block, the fuel dock, the sunset deck, the far-shore slab
and the port search water) are applied first. A blocked segment is skipped whole and
logged, and no fixture is built on a segment that was not built; each fixture is then
checked on its claimed deck (small margin, the fixture's own box sized to the fixture)
and claimed. If a segment is lost, the rails, lamps and festoons simply break there.

Materials and meshes reused from main (every path verified under unreal/Content/ on
this branch and re-checked at run time before any pmbwx_ actor is destroyed, so a
missing asset leaves the old build intact): the plazas/street-life/furniture/park
materials and meshes listed in REUSED below, the bay lamp pole material
(Bay/M_Bay_LampPole) and the bay lamp parts (Bay/LampsDetail/SM_LampX_*, the
job 140/151 meshes), the ParkX bench meshes and the promenade palm/shrub meshes.
New flat materials only in /Game/City/Paradise/MarinaBoardwalk: grey deck planks
(two tones, hashed per plank so no dark line runs the length of the walk), the dark
substrate, a coral canvas accent and a fruit-orange for the crate oranges. No browns,
no people, no real brands. Instanced: one ISM actor per part and material.

Builders reused under the pmbwx_ prefix (copied, as the other paradise scripts do,
because those scripts run main() on import): Batch/Frame-style world boxes, cylinders,
ellipsoids and point-to-point segments, the seabed trace and the site checks from
par_boardwalk.py (job 392); the pile boardwalk deck, rails and globe lamps and the
ParkX benches and palm planters from par_boardwalk.py; the stall/snack-bar serving
counter, canopy, sign and bottle patterns adapted to the kiosks and carts from
par_boardwalk.py and hang_marina.py (job 270); the festoon strands from
hang_marina.py / night_marina.py (job 335); the 2 cm expansion-joint margin and the
gangway-over-the-rail note from city_marina.py (job 29).

Safety: the ONLY actors ever destroyed are pmbwx_* from a previous run of this script.
Nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.
The landing's east rail crosses the gangway plate as it crosses the bay piers; the PC
opens a gate there (logged at run time).

Run in the live editor (PC session only):
    py "Scripts/par_marina_boardwalk.py"
Log: par_marina_boardwalk.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750, boardwalk top z -3700, fixed landing top -3690.
Model: Muse Ember 1.1 Free
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pmbwx_"
FOLDER = "City/Paradise/MarinaBoardwalk"
GAME = "/Game/City/Paradise/MarinaBoardwalk"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                # bay water surface (tower_city_bay.WZ)
DECK = -3700.0              # boardwalk top (50 cm over the water, the bay boardwalk level)
LAND_DECK = -3690.0         # city_marina fixed landing deck top
SEG_Z0 = -4100.0            # deck segment clearance box bottom (below substrate and beams)

# The boardwalk run (world cm). South frontage of the marina, from the landing east face
# (x 7200, 2 cm expansion gap) to the east overlook (x 20900, south of job 557's piles
# and west of the far-shore slab from x 22900, south of the port search water y >= 11000).
S_X0, S_X1 = 7202.0, 20900.0
S_Y0, S_Y1 = 6600.0, 7200.0
SEG_N = 19                  # segments of ~7.2 m, each clear-checked on its own
GAP = 2.0                   # expansion joint between segments (city_marina habit)

# Hard exclusion rectangles (x0, x1, y0, y1) for the fixed neighbours, each a built piece
# this run must never touch. Searched/runtime-nudged jobs (557's yacht club, 372's barges,
# 394's taxi stops) are not rectangle-excluded: city_clear checks their real boxes.
EXCL_RECTS = [
    ("fixed landing", 6510.0, 7200.0, 5700.0, 8200.0),
    ("marina walkway, fingers and quay", 6750.0, 17404.0, 7780.0, 11800.0),
    ("fuel dock", 16204.0, 17404.0, 7600.0, 8400.0),
    ("sunset deck (job 270)", 17406.0, 19606.0, 7520.0, 8480.0),
    ("far-shore east slab", 22900.0, 41100.0, -11100.0, 13100.0),
    ("port search water (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
]

# Fixtures on the deck (world x ranges; each is built only on a built segment).
KIOSKS = ((11800.0, 12500.0, "MARINA SCOOPS", "icecream"),
          (15800.0, 16500.0, "CITRUS BAY JUICE", "juice"))
CARTS = ((8450.0, 8650.0, "SOFT SCOOP", "icecream"),
         (14550.0, 14750.0, "FRESH PRESS", "juice"),
         (19700.0, 19900.0, "BAY SMOOTHIE", "juice"))
GANG_Y0, GANG_Y1 = 6980.0, 7140.0   # between two posts of the landing's east rail
SOUTH_LAMPS_X = (8000.0, 10500.0, 13000.0, 15500.0, 18000.0, 20500.0)
NORTH_LAMPS_X = (9250.0, 11600.0, 14250.0, 16750.0, 19250.0)
LAMP_S_Y, LAMP_N_Y = 6650.0, 7150.0

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "lifeblack": "/Game/City/StreetLife/M_Lifex_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "gelwhite": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "lamppole": "/Game/Bay/M_Bay_LampPole",
}
# Real lamp parts (the bay_lamps_detail meshes, job 140/151) under M_Bay_LampPole:
# bottom-origin meshes in local cm. base 90x90x16 plate + 4 studs; foot flare 34 tall;
# pole 800 tall, r 11 -> 7; collar 22 tall, r 8.8.
LAMPMESH = {
    "lampx_base": "/Game/Bay/LampsDetail/SM_LampX_Base",
    "lampx_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",
    "lampx_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",
    "lampx_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"    # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"    # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"          # 100 x 100 x 100 chamfered bar, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED_CACHE = {}
SEG_BUILT = []              # (x0, x1) deck segments that passed and were built
SEG_LEN = 0.0


def log(msg):
    L.append(str(msg))
    print("[pmbwx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) in world space."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError("pmbwx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("pmbwx part %s mixes materials" % key)
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at (x, y, z) with full sizes along its turned axes."""
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        self.add(key, CUBE, mat, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def boxr(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        """An axis-aligned world box from ranges."""
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 x1 - x0, y1 - y0, z1 - z0, shadow=shadow)

    def cylv(self, key, mat, x, y, z0, z1, r, shadow=True):
        """An upright cylinder from z0 to z1 at (x, y), radius r."""
        if z1 - z0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, sx=r / 50.0, sy=r / 50.0,
                                      sz=abs(z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        """An ellipsoid (engine sphere scaled) centred at (x, y, z)."""
        if min(rx, ry, rz) < 0.4:
            bump("degenerate_skipped")
            return
        self.add(key, SPHERE, mat, xform(x, y, z, yaw=yaw, sx=2.0 * rx / 100.0,
                                         sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def cone(self, key, mat, x, y, z, r, h):
        """An engine cone centred at (x, y, z) (base down, apex up)."""
        self.add(key, CONE, mat, xform(x, y, z, sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0))

    def seg(self, key, mat, p0, p1, r, shadow=True):
        """A round bar between world points p0 and p1 (the par_boardwalk recipe:
        negative pitch leans +z toward the yaw, so the centred cylinder joins both)."""
        (x0, y0, z0), (x1, y1, z1) = p0, p1
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            bump("degenerate_skipped")
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, CYL, mat, xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                                      yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0), shadow)

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log("actor %s%s: %d instances" % (P, key, len(ts)))
        self.q = {}
        return actors, instances


def add_text(label, text, x, y, z, yaw, size):
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, float(x), float(y), float(z), float(yaw), float(size)))
    bump("signs")


def add_light(label, x, y, z, cd, radius, color=(255, 205, 150)):
    LIGHTS.append((label, float(x), float(y), float(z), float(cd), float(radius), color))
    bump("lights")


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if it exists (the par_boardwalk recipe)."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    MAT["deck_a"] = make_mat("M_Pmbwx_DeckA", (0.34, 0.35, 0.36), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pmbwx_DeckB", (0.26, 0.27, 0.29), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pmbwx_DeckDark", (0.09, 0.09, 0.10), rough=0.9, metal=0.2)
    MAT["coral"] = make_mat("M_Pmbwx_Coral", (0.50, 0.13, 0.09), rough=0.75)
    MAT["orange"] = make_mat("M_Pmbwx_Orange", (0.72, 0.31, 0.05), rough=0.55)
    bump("materials_made", 5)
    log("materials: %d reused from main, 5 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ seabed (piles)
def _trace_floor(x, y):
    """Floor height with the water surface actors ignored (the par_boardwalk recipe)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def seabed_at(x, y):
    """Traced seabed under a pile, cached per metre; falls back deep (and logs) off the bay floor."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED_CACHE:
        z = _trace_floor(x, y)
        if z is None or z > WZ - 20.0:
            bump("seabed_fallback")
            z = WZ - 800.0
        SEABED_CACHE[key] = z
    return SEABED_CACHE[key]


# ------------------------------------------------------------------ site and segment checks
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def seg_ranges():
    """The 19 deck segment (x0, x1) ranges along the run, 2 cm joints between them."""
    step = (S_X1 - S_X0) / SEG_N
    out = []
    for i in range(SEG_N):
        x0 = S_X0 + i * step
        x1 = S_X1 if i == SEG_N - 1 else x0 + step - GAP
        out.append((x0, x1))
    return out


def seg_built_at(x):
    return any(x0 <= x <= x1 for x0, x1 in SEG_BUILT)


def on_deck_ok(x0, x1, y0, y1, z1, what, margin=15.0):
    """A fixture on the claimed deck (its box starts exactly at the deck top)."""
    return CLEAR.is_clear(x0, x1, y0, y1, DECK, z1, margin=margin, what=what)


def check_segments():
    """Clear-check every deck segment (exclusions, River Walk keep-out, city_clear)."""
    global SEG_LEN
    SEG_LEN = (S_X1 - S_X0) / SEG_N
    built = []
    for i, (x0, x1) in enumerate(seg_ranges()):
        what = "deck segment %d (x %.0f..%.0f)" % (i, x0, x1)
        rect = (x0, x1, S_Y0, S_Y1)
        refused = None
        for (name, ex0, ex1, ey0, ey1) in EXCL_RECTS:
            if rects_overlap(rect, (ex0, ex1, ey0, ey1)):
                refused = "touches %s" % name
                break
        if refused is None:
            for (px, py) in ((x0 + 10.0, S_Y0 + 10.0), (x0 + 10.0, S_Y1 - 10.0),
                             ((x0 + x1) / 2.0, (S_Y0 + S_Y1) / 2.0),
                             (x1 - 10.0, S_Y0 + 10.0), (x1 - 10.0, S_Y1 - 10.0)):
                why = RWK.rw_keepout_why(px, py)
                if why:
                    refused = "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), px, py)
                    break
        if refused is not None:
            bump("segments_refused")
            log("skip %s: %s" % (what, refused))
            continue
        if not CLEAR.is_clear(x0, x1, S_Y0, S_Y1, SEG_Z0, DECK, margin=50.0, what=what):
            bump("segments_refused")
            continue
        built.append((x0, x1))
    return built


# ------------------------------------------------------------------ the deck
def pile(b, x, y):
    zb = seabed_at(x, y)
    b.cylv("pile", MAT["steel"], x, y, zb - 60.0, DECK - 34.0, 18.0)
    b.cylv("pile_wet", MAT["deck_dark"], x, y, WZ - 25.0, WZ + 8.0, 18.8, shadow=False)
    bump("piles")


def plank_field(b, x0, x1, tag):
    """Cross planks over one segment: ~120 cm chunks with 2 cm gaps, tones hashed
    per chunk so no dark plank line runs the length of the walk."""
    span = x1 - x0
    n = max(1, int(round(span / 120.0)))
    step = span / n
    for i in range(n):
        cx0 = x0 + i * step
        cx1 = cx0 + step
        key = "plank_b" if ((i + tag) * 37) % 11 < 2 else "plank_a"
        b.boxr(key, MAT["deck_b" if key == "plank_b" else "deck_a"],
               cx0 + 1.0, cx1 - 1.0, S_Y0 + 8.0, S_Y1 - 8.0, DECK - 9.0, DECK, shadow=False)
        bump("planks")


def build_deck(b):
    joints = [S_X0 + i * SEG_LEN for i in range(SEG_N + 1)]
    for tag, (x0, x1) in enumerate(SEG_BUILT):
        b.boxr("substrate", MAT["deck_dark"], x0, x1, S_Y0 + 8.0, S_Y1 - 8.0,
               DECK - 34.0, DECK - 9.0, shadow=False)
        b.boxr("fascia", MAT["darkmetal"], x0, x1, S_Y0, S_Y0 + 8.0, DECK - 34.0, DECK - 9.0)
        b.boxr("fascia", MAT["darkmetal"], x0, x1, S_Y1 - 8.0, S_Y1, DECK - 34.0, DECK - 9.0)
        plank_field(b, x0, x1, tag)
        # Longitudinal edge beams under the substrate (tops touching it at DECK - 34).
        b.boxr("beam_edge", MAT["darkmetal"], x0, x1, S_Y0 + 25.0, S_Y0 + 75.0, DECK - 115.0, DECK - 34.0)
        b.boxr("beam_edge", MAT["darkmetal"], x0, x1, S_Y1 - 75.0, S_Y1 - 25.0, DECK - 115.0, DECK - 34.0)
        CLEAR.claim(x0, x1, S_Y0, S_Y1, SEG_Z0, DECK)
    # Transverse beams at every joint of a built run (flush at the two ends), piles at
    # alternate joints and inset at the ends.
    for jx in joints:
        jx_c = min(max(jx, S_X0 + 25.0), S_X1 - 25.0)
        if not (seg_built_at(jx_c - 30.0) or seg_built_at(jx_c + 30.0)):
            continue
        # Transverse beam butts between the longitudinal edge beams (no crossing volumes).
        b.boxr("beam", MAT["darkmetal"], jx_c - 25.0, jx_c + 25.0, S_Y0 + 75.0, S_Y1 - 75.0,
               DECK - 115.0, DECK - 34.0)
    pile_xs = []
    for i, jx in enumerate(joints):
        if i % 2 == 0 or i == SEG_N:
            pile_xs.append(min(max(jx, S_X0 + 60.0), S_X1 - 60.0))
    for px in sorted(set(pile_xs)):
        if not seg_built_at(px):
            continue
        for py in (S_Y0 + 80.0, S_Y1 - 80.0):
            pile(b, px, py)
    # End fascia on the built end segments (flush faces, no coplanar overlap inside).
    if SEG_BUILT:
        x0 = SEG_BUILT[0][0]
        x1 = SEG_BUILT[-1][1]
        b.boxr("fascia_end", MAT["darkmetal"], x0, x0 + 8.0, S_Y0, S_Y1, DECK - 34.0, DECK - 9.0)
        b.boxr("fascia_end", MAT["darkmetal"], x1 - 8.0, x1, S_Y0, S_Y1, DECK - 34.0, DECK - 9.0)
    log("deck: segments built %d of %d: x %.0f..%.0f, y %.0f..%.0f, top z %.0f, "
        "piles to the traced seabed" % (len(SEG_BUILT), SEG_N, SEG_BUILT[0][0], SEG_BUILT[-1][1], S_Y0, S_Y1, DECK))


GANG_BOX = (7150.0, 7340.0, GANG_Y0, GANG_Y1, DECK - 6.0, LAND_DECK + 10.0)


def gangway_clear():
    """Clear-check the gangway plate box BEFORE the deck segments are claimed (the
    plate rests on the first segment's top, so afterwards its own claim would refuse
    it). The box starts east of the landing's pile line and between two posts of its
    east rail (y 6980..7140; posts stand at about y 6953 and y 7160 there)."""
    if not seg_built_at(S_X0 + 50.0):
        log("gangway: first deck segment not built, gangway skipped")
        return False
    return CLEAR.is_clear(GANG_BOX[0], GANG_BOX[1], GANG_BOX[2], GANG_BOX[3], GANG_BOX[4], GANG_BOX[5],
                          margin=10.0, what="gangway plate")


def build_gangway(b, ok):
    """Sloping steel plate from the fixed landing's east edge (top -3690) down onto the
    boardwalk's west end (top -3700), between two posts of the landing's east rail.
    That rail still crosses the plate (as on city_marina's gangway); PC opens a gate."""
    if not ok:
        return
    pitch = -math.degrees(math.atan2(14.0, 220.0))
    b.box("gangway", MAT["steel"], 7230.0, (GANG_Y0 + GANG_Y1) / 2.0, (LAND_DECK + DECK) / 2.0,
          260.0, GANG_Y1 - GANG_Y0, 5.0, pitch=pitch)
    CLEAR.claim(GANG_BOX[0], GANG_BOX[1], GANG_BOX[2], GANG_BOX[3], GANG_BOX[4], GANG_BOX[5])
    bump("gangways")
    log("gangway: landing (top %.0f) to the boardwalk west end (top %.0f) at y %.0f..%.0f; "
        "the landing's east rail still crosses its head (PC: open a gate there)" % (LAND_DECK, DECK, GANG_Y0, GANG_Y1))


# ------------------------------------------------------------------ rails
def rail_run_x(b, x0, x1, y):
    n = max(1, int(round((x1 - x0) / 180.0)))
    for i in range(n + 1):
        b.cylv("rail_post", MAT["steel"], x0 + (x1 - x0) * i / n, y, DECK, DECK + 105.0, 4.0)
    # Round steel tubes, not boxes: a 7 cm handrail on the posts and a 5 cm mid rail.
    b.seg("rail_top", MAT["steel"], (x0, y, DECK + 108.5), (x1, y, DECK + 108.5), 3.5)
    b.seg("rail_mid", MAT["steel"], (x0, y, DECK + 58.0), (x1, y, DECK + 58.0), 2.5)
    bump("rail_posts", n + 1)


def rail_run_y(b, y0, y1, x):
    n = max(1, int(round((y1 - y0) / 180.0)))
    for i in range(n + 1):
        b.cylv("rail_post", MAT["steel"], x, y0 + (y1 - y0) * i / n, DECK, DECK + 105.0, 4.0)
    b.seg("rail_top", MAT["steel"], (x, y0, DECK + 108.5), (x, y1, DECK + 108.5), 3.5)
    b.seg("rail_mid", MAT["steel"], (x, y0, DECK + 58.0), (x, y1, DECK + 58.0), 2.5)
    bump("rail_posts", n + 1)


def merged_intervals(intervals, join_gap=150.0):
    out = []
    for a, bb in sorted(intervals):
        if out and a - out[-1][1] <= join_gap:
            out[-1] = (out[-1][0], max(out[-1][1], bb))
        else:
            out.append((a, bb))
    return out


def subtract_intervals(intervals, holes):
    out = []
    for a, bb in intervals:
        cuts = [(a, bb)]
        for h0, h1 in holes:
            nxt = []
            for c0, c1 in cuts:
                if h1 <= c0 or h0 >= c1:
                    nxt.append((c0, c1))
                else:
                    if h0 > c0:
                        nxt.append((c0, h0))
                    if h1 < c1:
                        nxt.append((h1, c1))
            cuts = nxt
        out.extend(cuts)
    return [(a, bb) for a, bb in out if bb - a >= 30.0]


def build_railings(b):
    # South edge (y 6620): segmented around the cart bays, whose backs close the edge.
    south_holes = [(x0 - 40.0, x1 + 40.0) for x0, x1, _n, _k in CARTS if seg_built_at((x0 + x1) / 2.0)]
    # North edge (y 7180): segmented around the kiosk bays, whose backs close the edge.
    north_holes = [(x0, x1) for x0, x1, _n, _k in KIOSKS if seg_built_at((x0 + x1) / 2.0)]
    # End posts sit on the deck: runs stop 8 cm short of a cart/kiosk bay and 26 cm
    # short of the deck's own west/east faces, where the end rails' corner posts stand.
    for (a, bb) in merged_intervals(subtract_intervals(list(SEG_BUILT), south_holes)):
        ta = a + (26.0 if a <= S_X0 + 1.0 else 8.0)
        tb = bb - (26.0 if bb >= S_X1 - 1.0 else 8.0)
        if tb > ta:
            rail_run_x(b, ta, tb, S_Y0 + 20.0)
    for (a, bb) in merged_intervals(subtract_intervals(list(SEG_BUILT), north_holes)):
        ta = a + (26.0 if a <= S_X0 + 1.0 else 8.0)
        tb = bb - (26.0 if bb >= S_X1 - 1.0 else 8.0)
        if tb > ta:
            rail_run_x(b, ta, tb, S_Y1 - 20.0)
    # West end, either side of the gangway gap (the first segment only), stopped
    # clear of the gangway plate's edges.
    if seg_built_at(S_X0 + 50.0):
        rail_run_y(b, S_Y0 + 20.0, GANG_Y0 - 10.0, S_X0 + 12.0)
        rail_run_y(b, GANG_Y1 + 10.0, S_Y1 - 20.0, S_X0 + 12.0)
    # East end across the overlook (the last segment only).
    if seg_built_at(S_X1 - 50.0):
        rail_run_y(b, S_Y0 + 20.0, S_Y1 - 20.0, S_X1 - 14.0)
    bump("railings")
    log("railings: both long edges over the water (segmented around cart and kiosk bays), "
        "west end flanking the gangway, east end across the overlook")


# ------------------------------------------------------------------ lamps and festoons
def pier_lamp(b, x, y):
    """The bay's real lamp parts (SM_LampX_*, bottom-origin meshes, under M_Bay_LampPole)
    at the same spot and the same height: chamfered base plate with its four studs, the
    turned foot flare, the tapered pole, the turned collar under the emissive globe, then
    the dark cap disc and finial. The globe bottom embeds into the pole head and the
    festoons still tie at DECK + 306 (the pass keeps every placement)."""
    b.add("lampx_base", LAMPMESH["lampx_base"], MAT["lamppole"], xform(x, y, DECK, sx=0.5))
    b.add("lampx_foot", LAMPMESH["lampx_foot"], MAT["lamppole"], xform(x, y, DECK + 8.0, sx=0.5))
    # Pole: footed on the flare top (DECK + 25), head at the festoon tie height (DECK + 306).
    b.add("lampx_pole", LAMPMESH["lampx_pole"], MAT["lamppole"],
          xform(x, y, DECK + 25.0, sx=0.55, sz=(306.0 - 25.0) / 800.0))
    b.add("lampx_collar", LAMPMESH["lampx_collar"], MAT["lamppole"], xform(x, y, DECK + 294.0, sx=0.7))
    b.ell("lamp_globe", MAT["bulb"], x, y, DECK + 322.0, 17.0, 17.0, 19.0, shadow=False)
    b.cylv("lamp_cap", MAT["darkmetal"], x, y, DECK + 338.0, DECK + 344.0, 23.0)
    b.cone("lamp_finial", MAT["darkmetal"], x, y, DECK + 356.0, 13.0, 24.0)
    bump("lamps")


def festoon(b, ax, ay, bx, by, what):
    """One sagging strand between two lamp tie points at DECK + 306: wire segments
    with a socket and a warm bulb hanging under every ~85 cm of wire."""
    span = math.hypot(bx - ax, by - ay)
    if span < 300.0:
        return
    # Corridor check at wire height, inset 60 cm from the lamp centres at both ends
    # (the lamp claims are 48 cm wide; the checked part starts clear of them).
    ux, uy = (bx - ax) / span, (by - ay) / span
    cx0, cy0 = ax + ux * 60.0, ay + uy * 60.0
    cx1, cy1 = bx - ux * 60.0, by - uy * 60.0
    if not CLEAR.is_clear(min(cx0, cx1) - 8.0, max(cx0, cx1) + 8.0, min(cy0, cy1) - 8.0, max(cy0, cy1) + 8.0,
                          DECK + 262.0, DECK + 320.0, margin=15.0, what=what):
        return
    n = max(2, int(round(span / 85.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        sag = 40.0 * 4.0 * t * (1.0 - t)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, DECK + 306.0 - sag))
    for p0, p1 in zip(pts, pts[1:]):
        b.seg("festoon_wire", MAT["wire"], p0, p1, 1.6, shadow=False)
    for (px, py, pz) in pts[1:-1]:
        b.cylv("festoon_socket", MAT["darkmetal"], px, py, pz - 7.0, pz + 1.0, 2.8, shadow=False)
        b.ell("festoon_bulb", MAT["bulb"], px, py, pz - 12.0, 5.5, 5.5, 6.5, shadow=False)
        bump("festoon_bulbs")
    CLEAR.claim(min(cx0, cx1) - 8.0, max(cx0, cx1) + 8.0, min(cy0, cy1) - 8.0, max(cy0, cy1) + 8.0,
                DECK + 262.0, DECK + 320.0)
    bump("festoon_strands")
    log("%s: strand x %.0f..%.0f at y %.0f, %d bulbs" % (what, ax, bx, ay, max(0, len(pts) - 2)))


def build_lamps_and_festoons(b):
    ok_lamps = []
    for (xs, y, side) in ((SOUTH_LAMPS_X, LAMP_S_Y, "south"), (NORTH_LAMPS_X, LAMP_N_Y, "north")):
        for x in xs:
            if not seg_built_at(x):
                log("lamp at x %.0f (%s edge): its deck segment was not built, skipped" % (x, side))
                continue
            if not on_deck_ok(x - 24.0, x + 24.0, y - 24.0, y + 24.0, DECK + 370.0,
                              "lamp post x %.0f (%s edge)" % (x, side), margin=15.0):
                continue
            ok_lamps.append((x, y, side))
    for (x, y, _side) in ok_lamps:
        pier_lamp(b, x, y)
        CLEAR.claim(x - 24.0, x + 24.0, y - 24.0, y + 24.0, DECK, DECK + 370.0)
    log("lamps: %d of %d posts built" % (len(ok_lamps), len(SOUTH_LAMPS_X) + len(NORTH_LAMPS_X)))
    # Festoon strands between consecutive lamps on the same edge. North-edge strands
    # that would cross a kiosk canopy (canopy top DECK + 300) are left out.
    for side, y in (("south", LAMP_S_Y), ("north", LAMP_N_Y)):
        xs = [x for x, _y, s in ok_lamps if s == side]
        for ax, bx in zip(xs, xs[1:]):
            if side == "north":
                crossed = [n for (x0, x1, n, _k) in KIOSKS if ax < x1 and bx > x0]
                if crossed:
                    log("festoon north strand x %.0f..%.0f: left out, it would cross the "
                          "%s canopy" % (ax, bx, crossed[0]))
                    continue
            festoon(b, ax, y, bx, y, "festoon %s strand" % side)


# ------------------------------------------------------------------ entry sign
def build_entry_sign(b):
    if not seg_built_at(7380.0):
        log("entry sign: first deck segment not built, skipped")
        return
    if not on_deck_ok(7354.0, 7406.0, S_Y0, S_Y1, DECK + 410.0, "entry sign", margin=15.0):
        return
    for py in (S_Y0 + 50.0, S_Y1 - 50.0):
        b.cylv("sign_base", MAT["darkmetal"], 7380.0, py, DECK, DECK + 12.0, 20.0)
        b.cylv("sign_post", MAT["white"], 7380.0, py, DECK, DECK + 360.0, 9.0)
    b.boxr("sign_panel", MAT["black"], 7360.0, 7400.0, S_Y0, S_Y1, DECK + 295.0, DECK + 390.0)
    b.boxr("sign_trim", MAT["white"], 7357.0, 7403.0, S_Y0, S_Y1, DECK + 390.0, DECK + 398.0)
    b.boxr("sign_led", MAT["glowwarm"], 7354.0, 7360.0, S_Y0 + 20.0, S_Y1 - 20.0, DECK + 300.0, DECK + 307.0, shadow=False)
    b.boxr("sign_led", MAT["glowwarm"], 7400.0, 7406.0, S_Y0 + 20.0, S_Y1 - 20.0, DECK + 300.0, DECK + 307.0, shadow=False)
    add_text("entry_w", "MARINA BOARDWALK", 7352.0, (S_Y0 + S_Y1) / 2.0, DECK + 342.0, 180.0, 40.0)
    add_text("entry_e", "MARINA BOARDWALK", 7408.0, (S_Y0 + S_Y1) / 2.0, DECK + 342.0, 0.0, 40.0)
    CLEAR.claim(7354.0, 7406.0, S_Y0, S_Y1, DECK, DECK + 410.0)   # covers panel, trim and LED strips
    bump("entry_signs")
    add_light("entry", 7380.0, (S_Y0 + S_Y1) / 2.0, DECK + 280.0, 60.0, 1100.0)
    log("entry sign at the west end: posts, panel, lit strips, MARINA BOARDWALK on both faces")


# ------------------------------------------------------------------ kiosks and carts
def bottle(b, key, mat_key, x, y, z_top):
    """A bottle standing on z_top: glass body with a neck (par_boardwalk recipe)."""
    b.cylv(key, MAT[mat_key], x, y, z_top, z_top + 24.0, 5.5)
    b.cylv(key, MAT[mat_key], x, y, z_top + 24.0, z_top + 31.0, 2.2)


def citrus_crate(b, x, y, z_top):
    """An open crate on a counter top with a single layer of oranges on its floor."""
    b.boxr("crate_floor", MAT["darkmetal"], x - 35.0, x + 35.0, y - 22.0, y + 22.0, z_top, z_top + 4.0)
    for (cx0, cx1, cy0, cy1) in ((x - 35.0, x + 35.0, y - 22.0, y - 18.0), (x - 35.0, x + 35.0, y + 18.0, y + 22.0),
                                (x - 35.0, x - 31.0, y - 18.0, y + 18.0), (x + 31.0, x + 35.0, y - 18.0, y + 18.0)):
        b.boxr("crate_wall", MAT["darkmetal"], cx0, cx1, cy0, cy1, z_top, z_top + 22.0)
    for dx in (-20.0, 0.0, 20.0):
        for dy in (-10.0, 10.0):
            b.ell("orange", MAT["orange"], x + dx, y + dy, z_top + 4.0 + 8.0, 8.5, 8.5, 8.0, shadow=False)
    bump("crates")


def gelato_tubs(b, x0, x1, y, z_top, kind):
    """A row of gelato tubs (icecream) or bottles (juice) standing on z_top.
    Tub keys carry their material: one Batch key may not mix materials."""
    ak = ("white", "teal", "coral", "white", "teal")
    step = 55.0 if kind == "icecream" else 28.0
    n = max(2, int((x1 - x0) // step))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        if kind == "icecream":
            mk = ak[i % len(ak)]
            b.cylv("tub_" + mk, MAT[mk], x, y, z_top, z_top + 15.0, 13.0, shadow=False)
            b.cylv("tub_rim", MAT["darkmetal"], x, y, z_top + 15.0, z_top + 17.0, 13.5, shadow=False)
        else:
            bottle(b, "bottle_glass", "glass", x, y, z_top)
    bump("counter_stock")


def kiosk(b, x0, x1, name, kind):
    """A serving kiosk on the north edge: back and side walls, a stone-topped counter
    facing south over the walkway with a real vendor aisle behind it (counter, aisle,
    back cabinet), shelves, a slatted pergola canopy on posts standing on the deck and
    on the back cabinet, and a lit sign. The canopy porch covers the serving side."""
    y_front = S_Y1 - 260.0     # 6940: kiosk front (back wall 7188..7200, 2.6 m deep)
    if not on_deck_ok(x0 - 10.0, x1 + 10.0, y_front - 240.0, S_Y1, DECK + 310.0, "kiosk %s" % name, margin=15.0):
        return
    zf = DECK + 12.0
    b.boxr("kiosk_plinth", MAT["stone"], x0 - 10.0, x1 + 10.0, y_front, S_Y1, DECK, zf)
    b.boxr("kiosk_floor", MAT["stone"], x0 + 12.0, x1 - 12.0, y_front + 12.0, S_Y1 - 12.0, zf, zf + 1.0, shadow=False)
    b.boxr("kiosk_back", MAT["white"], x0, x1, S_Y1 - 12.0, S_Y1, zf, DECK + 210.0)
    for sx0, sx1 in ((x0, x0 + 12.0), (x1 - 12.0, x1)):
        b.boxr("kiosk_side", MAT["white"], sx0, sx1, y_front, S_Y1, zf, DECK + 210.0)
    # Counter block (front part only) and stone top overhanging it south and north;
    # the vendor aisle (y 7080..7160) stands between the counter and the back cabinet.
    b.boxr("kiosk_counter", MAT["black"], x0 + 20.0, x1 - 20.0, y_front + 60.0, y_front + 120.0, zf, DECK + 98.0)
    b.boxr("kiosk_top", MAT["stone"], x0 + 10.0, x1 - 10.0, y_front + 40.0, y_front + 140.0, DECK + 98.0, DECK + 108.0)
    b.boxr("kiosk_led", MAT["glowwarm"], x0 + 30.0, x1 - 30.0, y_front + 42.0, y_front + 58.0, DECK + 92.0, DECK + 98.0, shadow=False)
    # Display guard on the counter top: a 2 cm glass panel over the stock on two steel
    # end posts, its south face lit by the warm under-beam strip above it (job 675).
    b.boxr("kiosk_guard", MAT["glass"], x0 + 15.0, x1 - 15.0, y_front + 52.0, y_front + 54.0,
           DECK + 108.0, DECK + 152.0, shadow=False)
    for px in (x0 + 15.0, x1 - 15.0):
        b.cylv("kiosk_guard_post", MAT["steel"], px, y_front + 53.0, DECK + 108.0, DECK + 154.0, 2.0)
    # Low back cabinet under the shelves, its stone top at DECK + 90.
    b.boxr("kiosk_backcab", MAT["white"], x0 + 20.0, x1 - 20.0, S_Y1 - 40.0, S_Y1 - 12.0, zf, DECK + 85.0)
    b.boxr("kiosk_backcab_top", MAT["stone"], x0 + 12.0, x1 - 12.0, S_Y1 - 48.0, S_Y1 - 12.0, DECK + 85.0, DECK + 90.0)
    # Back-bar shelves with stock, on the back wall above the cabinet.
    for z_top in (DECK + 138.0, DECK + 178.0):
        b.boxr("kiosk_shelf", MAT["white"], x0 + 40.0, x1 - 40.0, S_Y1 - 40.0, S_Y1 - 12.0, z_top - 5.0, z_top)
        gelato_tubs(b, x0 + 70.0, x1 - 70.0, S_Y1 - 26.0, z_top, kind)
    # Counter stock: tubs or bottles on the stone top, a napkin box at its west end.
    gelato_tubs(b, x0 + 60.0, x0 + 330.0, y_front + 85.0, DECK + 108.0, kind)
    if kind != "icecream":
        citrus_crate(b, x1 - 120.0, y_front + 100.0, DECK + 108.0)
    b.boxr("kiosk_napkins", MAT["white"], x0 + 30.0, x0 + 58.0, y_front + 95.0, y_front + 125.0,
           DECK + 108.0, DECK + 132.0, shadow=False)
    # Menu board on the west side wall's inner (east) face, with printed lines.
    b.boxr("kiosk_menu", MAT["white"], x0 + 12.0, x0 + 20.0, y_front + 60.0, y_front + 180.0,
           DECK + 120.0, DECK + 185.0, shadow=False)
    for zc in (DECK + 168.0, DECK + 152.0, DECK + 136.0):
        b.boxr("menu_line", MAT["black"], x0 + 20.0, x0 + 24.0, y_front + 75.0, y_front + 165.0, zc - 3.0, zc + 3.0, shadow=False)
    # Pergola: front posts on the deck at the porch edge, back posts bolted through
    # the back cabinet top (flanges on it), clear of the shelf ends.
    for px in (x0 + 30.0, x1 - 30.0):
        b.cylv("kiosk_post", MAT["steel"], px, y_front - 220.0, DECK, DECK + 282.0, 6.0)
        b.cylv("kiosk_post", MAT["steel"], px, S_Y1 - 25.0, DECK + 90.0, DECK + 282.0, 6.0)  # tops at the beam soffit
        b.cylv("kiosk_post_flange", MAT["darkmetal"], px, S_Y1 - 25.0, DECK + 90.0, DECK + 96.0, 11.0)
    b.boxr("kiosk_beam", MAT["steel"], x0 + 10.0, x1 - 10.0, y_front - 240.0, y_front - 200.0, DECK + 282.0, DECK + 292.0)
    b.boxr("kiosk_beam", MAT["steel"], x0 + 10.0, x1 - 10.0, S_Y1 - 60.0, S_Y1 - 20.0, DECK + 282.0, DECK + 292.0)
    x = x0 + 20.0
    while x < x1 - 40.0:
        b.boxr("kiosk_roof", MAT["white"], x, x + 36.0, y_front - 240.0, S_Y1 - 20.0, DECK + 292.0, DECK + 300.0)
        x += 45.0
    b.boxr("kiosk_led2", MAT["glowwarm"], x0 + 40.0, x1 - 40.0, y_front - 222.0, y_front - 202.0, DECK + 276.0, DECK + 282.0, shadow=False)
    # Lit name sign on the front beam, facing south over the walkway.
    b.boxr("kiosk_sign", MAT["black"], x0 + 60.0, x1 - 60.0, y_front - 232.0, y_front - 218.0, DECK + 224.0, DECK + 282.0)
    add_text("kiosk", name, (x0 + x1) / 2.0, y_front - 236.0, DECK + 253.0, 270.0, 34.0)
    CLEAR.claim(x0 - 10.0, x1 + 10.0, y_front - 240.0, S_Y1, DECK, DECK + 310.0)
    bump("kiosks")
    add_light("kiosk_" + name.split()[0].lower(), (x0 + x1) / 2.0, y_front - 160.0, DECK + 240.0, 55.0, 950.0)
    log("kiosk %s: x %.0f..%.0f on the north edge, counter, vendor aisle, pergola, sign" % (name, x0, x1))


def cart(b, x0, x1, name, kind):
    """A serving cart on the south edge: white body on wheels and legs, stone top,
    striped slope canopy on four posts, lit name panel, menu board, and its stock.
    The vendor stands in the strip between the cart back and the south rail."""
    yb, yf = S_Y0 + 90.0, S_Y0 + 180.0       # body 6690..6780, vendor strip 6600..6690
    if not on_deck_ok(x0 - 15.0, x1 + 15.0, S_Y0, yf + 50.0, DECK + 260.0, "cart %s" % name, margin=15.0):
        return
    b.boxr("cart_body", MAT["gelwhite"], x0, x1, yb, yf, DECK + 35.0, DECK + 95.0)
    b.boxr("cart_kick", MAT["lifeblack"], x0 + 8.0, x1 - 8.0, yf - 6.0, yf, DECK + 35.0, DECK + 52.0)
    b.boxr("cart_top", MAT["stone"], x0 - 10.0, x1 + 10.0, yb - 10.0, yf + 10.0, DECK + 95.0, DECK + 103.0)
    # Display guard on the counter top: a 2 cm glass panel over the stock on two steel
    # end posts at the north (customer) edge, under the valance light (job 675).
    b.boxr("cart_guard", MAT["glass"], x0 + 10.0, x1 - 10.0, yf + 2.0, yf + 4.0,
           DECK + 103.0, DECK + 143.0, shadow=False)
    for px in (x0 + 10.0, x1 - 10.0):
        b.cylv("cart_guard_post", MAT["steel"], px, yf + 3.0, DECK + 103.0, DECK + 145.0, 2.0)
    for wx in (x0 + 40.0, x1 - 40.0):
        b.seg("cart_wheel", MAT["lifeblack"], (wx, yb - 18.0, DECK + 28.0), (wx, yb + 2.0, DECK + 28.0), 28.0)
        b.seg("cart_hub", MAT["steel"], (wx, yb - 20.0, DECK + 28.0), (wx, yb - 14.0, DECK + 28.0), 8.0, shadow=False)
    for lx in (x0 + 25.0, x1 - 25.0):
        b.cylv("cart_leg", MAT["darkmetal"], lx, yf - 15.0, DECK, DECK + 37.0, 3.5)
        b.cylv("cart_foot", MAT["darkmetal"], lx, yf - 15.0, DECK, DECK + 4.0, 8.0)
    # Striped slope canopy on four posts standing on the counter top. The back
    # (south) posts are taller than the front ones for the 8 degree slope, so every
    # post top meets its slat (tops embed 1-2 cm into the slats).
    for px in (x0 + 15.0, x1 - 15.0):
        b.cylv("cart_post", MAT["steel"], px, yb + 10.0, DECK + 103.0, DECK + 245.0, 4.5)
        b.cylv("cart_post", MAT["steel"], px, yf - 10.0, DECK + 103.0, DECK + 235.0, 4.5)
    roll = 8.0
    n = 5
    step = (x1 - x0) / float(n)
    for i in range(n):
        key = "cart_canopy_teal" if i % 2 == 0 else "cart_canopy_white"
        mk = "teal" if i % 2 == 0 else "white"
        b.box(key, MAT[mk], x0 + step * (i + 0.5), (yb + yf) / 2.0 + 10.0, DECK + 240.0,
              step - 3.0, 160.0, 6.0, roll=roll)
    b.boxr("cart_valance", MAT["teal"], x0, x1, yf + 22.0, yf + 30.0, DECK + 205.0, DECK + 235.0)
    b.boxr("cart_sign", MAT["black"], x0 + 20.0, x1 - 20.0, yf + 30.0, yf + 38.0, DECK + 208.0, DECK + 232.0)
    add_text("cart", name, (x0 + x1) / 2.0, yf + 42.0, DECK + 220.0, 90.0, 20.0)
    # Menu board on the body front (north) face.
    b.boxr("cart_menu", MAT["white"], x0 + 15.0, x0 + 95.0, yf, yf + 7.0, DECK + 55.0, DECK + 90.0, shadow=False)
    for zc in (DECK + 78.0, DECK + 66.0):
        b.boxr("menu_line", MAT["black"], x0 + 25.0, x0 + 85.0, yf + 7.0, yf + 11.0, zc - 3.0, zc + 3.0, shadow=False)
    if kind == "icecream":
        gelato_tubs(b, x0 + 30.0, x1 - 30.0, yb + 45.0, DECK + 103.0, kind)
    else:
        gelato_tubs(b, x0 + 30.0, x0 + 130.0, yb + 45.0, DECK + 103.0, kind)
        citrus_crate(b, x1 - 55.0, yb + 45.0, DECK + 103.0)
    b.boxr("cart_napkins", MAT["white"], x0 + 12.0, x0 + 38.0, yf - 32.0, yf - 10.0, DECK + 103.0, DECK + 127.0, shadow=False)
    CLEAR.claim(x0 - 15.0, x1 + 15.0, S_Y0, yf + 50.0, DECK, DECK + 260.0)  # y1 covers the rolled canopy
    bump("carts")
    add_light("cart_" + name.split()[0].lower(), (x0 + x1) / 2.0, yf + 60.0, DECK + 200.0, 45.0, 800.0)
    log("cart %s: x %.0f..%.0f on the south edge, wheels, canopy, sign" % (name, x0, x1))


def build_shopfronts(b, items, is_kiosk):
    for (x0, x1, name, kind) in items:
        if not seg_built_at((x0 + x1) / 2.0):
            log("%s: its deck segment was not built, skipped" % name)
            continue
        snap = b.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            if is_kiosk:
                kiosk(b, x0, x1, name, kind)
            else:
                cart(b, x0, x1, name, kind)
        except Exception:  # noqa: BLE001
            b.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            log("%s: builder failed, its pieces were dropped:\n%s" % (name, traceback.format_exc()[-1200:]))


# ------------------------------------------------------------------ benches, planters, bins
def bench(b, cx, cy, dyaw):
    """A modern bench facing dyaw (0 = east, 90 = north, -90 = south), on the real
    ParkX meshes (the par_boardwalk / out_park recipe). Local u forward, v left."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (cx + math.cos(d) * u - math.sin(d) * v, cy + math.sin(d) * u + math.cos(d) * v, z)

    def add(key, mesh, mat, u, v, z, sx=1.0, sy=1.0, sz=1.0):
        px, py, _pz = at(u, v, z)
        b.add(key, mesh, mat, xform(px, py, DECK + z, yaw=dyaw, sx=sx, sy=sy, sz=sz))

    for k in range(5):                       # seat slats, 9 cm wide, 1.5 cm gaps
        add("bench_slat", BENCH_SEAT, MAT["benchslat"], -20.0 + k * 10.5, 0.0, 46.0)
    for k in range(2):                       # back slats (own key: a different mesh)
        add("bench_slat_back", BENCH_BACK, MAT["benchslat"], -26.0, 0.0, 64.0 + k * 11.0)
    for sg in (-1.0, 1.0):
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], 22.0, sg * 80.0, 22.0, 0.04, 0.05, 0.44)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, sg * 80.0, 39.0, 0.04, 0.05, 0.78)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -2.0, sg * 80.0, 42.0, 0.52, 0.04, 0.04)
    add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, 0.0, 76.0, 0.035, 1.68, 0.04)
    bump("benches")


def planter(b, cx, cy):
    """A stone planter with soil, one palm and two shrubs (the promenade meshes)."""
    for (x0, x1, y0, y1) in ((cx - 150.0, cx + 150.0, cy - 150.0, cy - 136.0),
                             (cx - 150.0, cx + 150.0, cy + 136.0, cy + 150.0),
                             (cx - 150.0, cx - 136.0, cy - 136.0, cy + 136.0),
                             (cx + 136.0, cx + 150.0, cy - 136.0, cy + 136.0)):
        b.boxr("planter_wall", MAT["stone"], x0, x1, y0, y1, DECK, DECK + 52.0)
    for (x0, x1, y0, y1) in ((cx - 158.0, cx + 158.0, cy + 136.0, cy + 158.0),
                             (cx - 158.0, cx + 158.0, cy - 158.0, cy - 136.0),
                             (cx - 158.0, cx - 136.0, cy - 136.0, cy + 136.0),
                             (cx + 136.0, cx + 158.0, cy - 136.0, cy + 136.0)):
        b.boxr("planter_cap", MAT["stone"], x0, x1, y0, y1, DECK + 52.0, DECK + 58.0)
    b.boxr("planter_soil", MAT["soil"], cx - 136.0, cx + 136.0, cy - 136.0, cy + 136.0,
           DECK + 42.0, DECK + 50.0, shadow=False)
    yaw = float(int(abs(cx) * 7 + abs(cy) * 13) % 360)
    b.add("palm", PALM, None, xform(cx, cy, DECK + 50.0, yaw=yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-75.0, 75.0):
        b.add("shrub", SHRUB, None, xform(cx + off, cy, DECK + 50.0, yaw=yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def litter_bin(b, x, y):
    b.cylv("bin_body", MAT["darkmetal"], x, y, DECK, DECK + 62.0, 23.0)
    b.cylv("bin_rim", MAT["steel"], x, y, DECK + 62.0, DECK + 70.0, 24.0)
    b.cylv("bin_top", MAT["black"], x, y, DECK + 70.0, DECK + 72.0, 19.0, shadow=False)
    bump("bins")


BENCHES = ((10000.0, 6700.0, -90.0), (13500.0, 6700.0, -90.0), (17500.0, 6700.0, -90.0),
           (13200.0, 7110.0, 90.0), (17000.0, 7110.0, 90.0), (19000.0, 7110.0, 90.0),
           (20700.0, 6750.0, 0.0), (20700.0, 7050.0, 0.0))
PLANTERS = ((7700.0, 6820.0), (15200.0, 7000.0), (20200.0, 6820.0))
BINS = ((11700.0, 6720.0), (12700.0, 6720.0), (15700.0, 6720.0), (16700.0, 6720.0))


def build_dressing(b):
    for (cx, cy, dyaw) in BENCHES:
        if not seg_built_at(cx):
            log("bench at x %.0f: its deck segment was not built, skipped" % cx)
            continue
        snap = b.snapshot()
        cnt_before = dict(CNT)
        try:
            # Bench footprint (180 long across the facing, ~80 deep): an axis box that
            # covers it whichever way it faces, checked on the claimed deck.
            hx = 95.0 if abs(math.sin(math.radians(dyaw))) > 0.5 else 45.0
            hy = 45.0 if abs(math.sin(math.radians(dyaw))) > 0.5 else 95.0
            if not on_deck_ok(cx - hx, cx + hx, cy - hy, cy + hy, DECK + 85.0,
                              "bench x %.0f y %.0f" % (cx, cy), margin=15.0):
                continue
            bench(b, cx, cy, dyaw)
            CLEAR.claim(cx - hx, cx + hx, cy - hy, cy + hy, DECK, DECK + 85.0)
        except Exception:  # noqa: BLE001
            b.rollback(snap)
            CNT.clear()
            CNT.update(cnt_before)
            log("bench x %.0f: builder failed, its pieces were dropped:\n%s" % (cx, traceback.format_exc()[-1200:]))
    for (cx, cy) in PLANTERS:
        if not seg_built_at(cx):
            log("planter at x %.0f: its deck segment was not built, skipped" % cx)
            continue
        snap = b.snapshot()
        cnt_before = dict(CNT)
        try:
            if not on_deck_ok(cx - 165.0, cx + 165.0, cy - 165.0, cy + 165.0, DECK + 70.0,
                              "planter x %.0f y %.0f" % (cx, cy), margin=15.0):
                continue
            planter(b, cx, cy)
            CLEAR.claim(cx - 165.0, cx + 165.0, cy - 165.0, cy + 165.0, DECK, DECK + 70.0)
        except Exception:  # noqa: BLE001
            b.rollback(snap)
            CNT.clear()
            CNT.update(cnt_before)
            log("planter x %.0f: builder failed, its pieces were dropped:\n%s" % (cx, traceback.format_exc()[-1200:]))
    for (x, y) in BINS:
        if not seg_built_at(x):
            continue
        if not on_deck_ok(x - 28.0, x + 28.0, y - 28.0, y + 28.0, DECK + 70.0, "litter bin x %.0f" % x, margin=15.0):
            continue
        litter_bin(b, x, y)
        CLEAR.claim(x - 28.0, x + 28.0, y - 28.0, y + 28.0, DECK, DECK + 70.0)
    log("dressing: benches, palm planters and litter bins on the built segments")


def build_mid_lights():
    for (label, x) in (("midwest", 10000.0), ("mideast", 17500.0)):
        if seg_built_at(x):
            add_light(label, x, (S_Y0 + S_Y1) / 2.0, DECK + 280.0, 55.0, 1000.0)
    if seg_built_at(20500.0):
        add_light("overlook", 20500.0, (S_Y0 + S_Y1) / 2.0, DECK + 280.0, 60.0, 1100.0)


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=238, b=210, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log("text %s: alignment not set (%s)" % (label, ex))
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d lit invented-name signs" % n)


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + "light_" + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s failed: %s" % (label, ex))
    log("lights: %d warm point lights (no shadows)" % n)


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR, SEG_BUILT
    log("par_marina_boardwalk: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (key, path))
    checks = [(PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
              (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
              (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")]
    checks += [(path, key) for key, path in LAMPMESH.items()]
    for path, what in checks:
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (what, path))
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)"
        % (len(prior), P, P))

    build_materials()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    SEG_BUILT = check_segments()
    if not SEG_BUILT:
        log("NO DECK: no segment along the marina south frontage passed every check; nothing built")
        return False
    log("deck segments clear: %d of %d built (x %.0f..%.0f y %.0f..%.0f)"
        % (len(SEG_BUILT), SEG_N, SEG_BUILT[0][0], SEG_BUILT[-1][1], S_Y0, S_Y1))

    gang_ok = gangway_clear()   # before the deck claims: the plate rests on segment 1

    b = Batch()
    build_deck(b)
    build_gangway(b, gang_ok)
    build_railings(b)
    build_lamps_and_festoons(b)
    build_entry_sign(b)
    build_shopfronts(b, KIOSKS, True)
    build_shopfronts(b, CARTS, False)
    build_dressing(b)
    build_mid_lights()

    actors, instances = b.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log("par_marina_boardwalk: done: %d deck segments, %d ISM actors, %d instances, "
        "%d signs, %d lights, %d is_clear refusals"
        % (len(SEG_BUILT), actors, instances, len(TEXTS), len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden, nothing moved, nothing removed except pmbwx_* actors from the "
        "previous run; the landing's east rail still crosses the gangway plate (PC opens a gate)")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PMBWX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    if LOG_PATH:
        try:
            with open(LOG_PATH, "w", encoding="utf-8") as _f:
                _f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass
