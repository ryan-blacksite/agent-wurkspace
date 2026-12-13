"""710. par_marina_restaurants (prefix pmrsx_, folder City/Paradise/MarinaRestaurants).

SWARM.md table row 710, word for word:
    "Waterfront restaurants on the Marina: glass pavilions on the quay, terraces over the
    water, white tablecloths, lanterns, a boat dock | pmrsx_ | City/Paradise/MarinaRestaurants |  | open"


Governing text (SWARM.md): the Dec 13 utopia rule at the top of the file ("the city is a utopia,
a virtual world to hang out in ... tons of places to hang out ... bars, pubs, lounges ... rooftop
terraces ... just add that stuff in everywhere", additions only, never tear out a built building),
the paradise layer-5 rules for 697-716 ("own prefix and folder, city_clear.Clearance before every
piece, stand on clear.ground(x, y), skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. ... Anything in the bay stays clear of every boat lane"), the City build-out rules in
RULES.md (additions only, every spot checked clear with Scripts/city_clear.py), and the
Outside-cleanup look (whites, greys, glass, brushed and dark metal, no browns, real proportions).
No hide-not-delete actors are listed for this job: nothing is hidden, and the only actors ever
destroyed are this job's own pmrsx_* from a previous run.

What it builds and where: three floating waterfront restaurants on the open bay water along the
marina's south frontage, south of job 636's boardwalk (x 7202..20900, y 6600..7200, deck top
z -3700) and clear of job 29's marina core north of it (fixed landing, walkway y 7800..8200,
fingers and superyacht quay), of job 270's sunset deck (x 17406..19606, y 7520..8480), of job
394's harbour water-taxi stop (8600, 4600), of job 372's barge D (20500, 5500) and job 371's
island C (21500, 3500). Preferred centres (11500, 5550), (14600, 5550) and (17400, 5550), each
searched over a small nudge grid at run time: a centre is used only when its whole site box
(deck, piles, finger dock, tender, pavilion roof) passes city_clear.Clearance(allow_water=True),
misses the hard exclusion rectangles below, traces through the water planes to a real seabed at
five points, and sits outside the River Walk keep-out (rw_keepout.py). First clear nudge wins and
is claimed whole; a restaurant with no clear nudge is skipped and logged, piece by piece never
forced. The preferred sites sit at y 4800..6300 for the deck (nudge shifts of up to 12 m can
move them, never into the exclusions), far north of Ryan's tower view strip (y -1400..1400),
south of the port search water (job 61, y >= 11000), west of the far-shore
slab (x 22900) and clear of every boat lane and berth (job 29 fingers/quay, the bay piers at
y 1700 and -4300, the ferry pier at (6500, 2000)).

Each restaurant (26 x 15 m floating pontoon, deck top z -3705, 45 cm over the water like
city_marina's floating decks, four 6.5 m segments with 2 cm expansion joints, dark floats below
the waterline, steel edge fascia, a black rub strip and a warm LED line on the south face, four
steel piles run down to the traced seabed with wet bands and caps, deck bollards with rope lines
to the piles):
- a glass pavilion on the north half of the deck (19 x 6.2 m): pale stone plinth, interior floor,
  full-height translucent glass on all four faces between white mullions, corner piers and a
  transom band, a glazed door in the south face and one in the east face, a white roof slab with
  a deep overhang, dark fascia, a lit cove under the overhang and a lit name sign on the south
  fascia (invented names: GLASS HARBOUR, THE LANTERN QUAY, SALT & CITRUS). Finished roof: HVAC
  box with grille slats and a fan, a vent stack and a hatch. Inside, seen through the glass: a
  bar along the west wall (granite body, marble top, steel foot rail, back bar with a dark-glass
  mirror and two shelves of lit bottles, four stools, pendant globes), a kitchen pass counter
  along the north wall with a heat-lamp canopy, plate stacks and a menu board, four square
  dining tables with white tablecloths, chairs facing them, plates, tumblers and lanterns, a
  host stand by the east door, pendant globes and ceiling light strips, one warm point light.
- a terrace over the water on the south half: glass balustrades in steel channels with handrails
  on the south, west and east edges (a gap in the south rail at the boat-dock finger), three
  white-tablecloth tables for four (two with octagonal umbrellas), a lounge pair facing the
  water, two long planters with shrubs and flowers, potted palms in round planters at the west
  and east ends with uplights, festoon posts at the south corners with a sagging bulb strand
  along the south edge, and one warm point light.
- a boat dock on the south-east of the deck: a finger pier (3 m wide, 6 m long) off the south
  edge with rub strips, cleats, two bollard lights and a ladder down its east face to the water,
  and one tender moored west of the finger on fenders (lofted bay-kit hull, grey sole, console
  with a raked glass screen, bench seats, a bow sunpad, bow rails, an outboard motor, cleats,
  navigation lights red to port (+y) and green to starboard (-y) as fix 165 corrected, a stern
  flag), with bow and stern mooring lines to the finger and deck cleats.
- a gangway plate from the deck's north edge to job 636's boardwalk south edge, built only when
  a ground trace at the boardwalk edge finds that deck within 6 cm of its top (-3700) and the
  gangway box passes clearance; the boardwalk's south rail still crosses the plate (as it crosses
  city_marina's gangways and the bay piers), so the PC opens a gate there (logged, nothing
  existing is touched). Without the boardwalk the restaurant is reached by its boat dock only.

Every piece is instanced (one ISM actor per part and material). Materials and meshes are reused
from the bay, street-life and storefront kits on main (every path verified under unreal/Content/
on this branch and re-checked at run time before any pmrsx_ actor is destroyed, so a missing
asset leaves the old build intact); new flat materials only in
/Game/City/Paradise/MarinaRestaurants (translucent pavilion glass, bottle shells, weave, cushions,
rubber, float, rope, sign panel, nav lights, floor/table cloth tones). No browns anywhere, no
people, no real brands. Lights are warm and shadowless: two per restaurant (pavilion, terrace).

Builders reused under the pmrsx_ prefix (copied, as the other paradise scripts do, because those
scripts run main() on import): Batch/Frame/ism_actor, the furniture (bistro chairs, white-cloth
tables, octagonal umbrellas, lounge chairs, bar stools, lanterns, the bar with lit bottles,
planters, palm planters, festoon strands, signs and lights) from hang_marina.py (job 270); the
floating pontoon deck/float/rub-strip look, piles, bollard lights and 2 cm expansion gaps from
city_marina.py (job 29); the seabed trace, site search and lofted-hull tender pattern from
par_marina_boardwalk.py (job 636) and par_water_taxis.py (job 394).

Run in the live editor (PC session only):
    py "Scripts/par_marina_restaurants.py"
Log: par_marina_restaurants.txt next to this script. Never saves. Safe to re-run: destroys every
pmrsx_* actor first, then rebuilds. Units are cm, z is up. Bay water z -3750, floating deck top
z -3705, boardwalk top z -3700. Frame per restaurant: +lx east, +ly north (toward the boardwalk),
yaw 0. Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402 -- import-safe, defines rw_keepout() only

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pmrsx_"
FOLDER = "City/Paradise/MarinaRestaurants"
ASSETS = "/Game/City/Paradise/MarinaRestaurants"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top (city_marina)
BW_DECK = -3700.0             # job 636 boardwalk top
MARGIN = 50.0                 # whole-site clearance margin, cm

# Deck and site geometry in restaurant-frame cm (lx east, ly north).
DECK_X0, DECK_X1, DECK_Y0, DECK_Y1 = -1300.0, 1300.0, -750.0, 750.0
DECK_SEGS = 4
GAP = 2.0                     # expansion joint between deck segments (city_marina habit)
FINGER_LX0, FINGER_LX1 = 550.0, 850.0
FINGER_LY1 = -1352.0          # finger tip (its root starts 2 cm south of the deck edge)
TENDER_LX, TENDER_LY = -100.0, -1085.0
TEND_L, TEND_B = 800.0, 266.0
# Whole-site box: piles at (+-1310, +-760) r18, tender hull + fenders to about ly -1400, flag to
# lx -540, finger tip ly -1352, gangway excluded (checked separately against the boardwalk).
# Carries every queued piece except the conditional gangway plate.
SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1 = -1420.0, 1420.0, -1420.0, 820.0
SITE_Z0, SITE_Z1 = WZ - 300.0, DECK + 530.0    # pile feet to the HVAC fan hub top
NUDGES = ((0.0, 0.0), (-400.0, 0.0), (400.0, 0.0), (0.0, -400.0), (0.0, 300.0),
          (-800.0, 0.0), (800.0, 0.0), (0.0, -800.0), (-400.0, -400.0), (400.0, -400.0),
          (-800.0, -400.0), (0.0, -1200.0))
SITES = (("r1", "GLASS HARBOUR", 11500.0, 5550.0, "canvas_navy", "weave_cream", "cushion_white"),
         ("r2", "THE LANTERN QUAY", 14600.0, 5550.0, "canvas_cream", "weave_char", "cushion_char"),
         ("r3", "SALT & CITRUS", 17400.0, 5550.0, "canvas_sage", "weave_cream", "cushion_char"))
# Hard exclusion rectangles (x0, x1, y0, y1): fixed neighbours this run must never touch.
EXCL_RECTS = (("boardwalk (job 636)", 7202.0, 20900.0, 6600.0, 7200.0),
              ("marina walkway and fingers (job 29)", 6750.0, 17404.0, 7780.0, 10002.0),
              ("sunset deck (job 270)", 17406.0, 19606.0, 7520.0, 8480.0),
              ("port search water (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
              ("far-shore east slab", 22900.0, 41100.0, -11100.0, 13100.0),
              ("barge D footprint (job 372)", 18850.0, 21950.0, 4750.0, 6250.0),
              ("water-taxi harbour stop (job 394)", 7300.0, 10000.0, 3900.0, 5400.0))

LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pmrsx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pmrsx_Steel", (0.45, 0.46, 0.47), 0.40, 0.85, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pmrsx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": (SF + "MI_SF_BlackMetal", "M_Pmrsx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Pmrsx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "stone": (SF + "MI_SF_PaleStone", "M_Pmrsx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "white": ("/Game/City/Plazas/M_PLZ_White", "M_Pmrsx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "marble": (LX + "M_Lifex_TableTop", "M_Pmrsx_TableTop", (0.72, 0.72, 0.70), 0.35, 0.0, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Pmrsx_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "floor": (None, "M_Pmrsx_Floor", (0.32, 0.32, 0.33), 0.50, 0.0, 0.0),
    "ceiling": (None, "M_Pmrsx_Ceiling", (0.72, 0.72, 0.71), 0.80, 0.0, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pmrsx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "boatglass": ("/Game/Bay/BoatsDetail/M_Boatd_Glass", "M_Pmrsx_BoatGlass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "gelwhite": ("/Game/Bay/BoatsDetail/M_Boatd_GelWhite", "M_Pmrsx_GelWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "gelnavy": ("/Game/Bay/BoatsDetail/M_Boatd_GelNavy", "M_Pmrsx_GelNavy", (0.02, 0.05, 0.13), 0.15, 0.0, 0.0),
    "antifoul": ("/Game/Bay/BoatsDetail/M_Boatd_Antifoul", "M_Pmrsx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "cloth": (None, "M_Pmrsx_TableCloth", (0.88, 0.87, 0.84), 0.85, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Pmrsx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (LX + "M_Lifex_Wire", "M_Pmrsx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Pmrsx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Pmrsx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "soil": (LX + "M_Lifex_Soil", "M_Pmrsx_Soil", (0.020, 0.020, 0.020), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Pmrsx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Pmrsx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "flower_white": (LX + "M_Lifex_FlowerWhite", "M_Pmrsx_FlowerWhite", (0.92, 0.90, 0.84), 0.7, 0.0, 0.0),
    "flower_gold": (LX + "M_Lifex_FlowerGold", "M_Pmrsx_FlowerGold", (0.85, 0.62, 0.18), 0.7, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Pmrsx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Pmrsx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_sage": (LX + "M_Lifex_UmbSage", "M_Pmrsx_CanvasSage", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "flame": (SF + "MI_SF_Amber", "M_Pmrsx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    # new materials (nothing on main fits)
    "weave_cream": (None, "M_Pmrsx_WeaveCream", (0.66, 0.63, 0.56), 0.85, 0.0, 0.0),
    "weave_char": (None, "M_Pmrsx_WeaveCharcoal", (0.06, 0.065, 0.07), 0.85, 0.0, 0.0),
    "cushion_white": (None, "M_Pmrsx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Pmrsx_CushionCharcoal", (0.08, 0.085, 0.09), 0.92, 0.0, 0.0),
    "rubber": (None, "M_Pmrsx_Rubber", (0.015, 0.015, 0.016), 0.75, 0.0, 0.0),
    "float_dark": (None, "M_Pmrsx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "rope": (None, "M_Pmrsx_Rope", (0.45, 0.45, 0.44), 0.90, 0.0, 0.0),
    "sign_panel": (None, "M_Pmrsx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "liquid_amber": (None, "M_Pmrsx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pmrsx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
    "navred": (None, "M_Pmrsx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pmrsx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
    "hull_bottom": "/Game/Bay/BoatsDetail/SM_Boatd_HullBottom",
    "hull_stripe": "/Game/Bay/BoatsDetail/SM_Boatd_HullStripe",
    "hull_top": "/Game/Bay/BoatsDetail/SM_Boatd_HullTopsides",
    "hull_deck": "/Game/Bay/BoatsDetail/SM_Boatd_HullDeck",
}

L = []
STAT = {}
TEXT_Q = []                 # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []           # the bay's water planes: seabed traces look through them
CLEAR = None
MAT = {}
EMISSIVE = set()
SEABED_CACHE = {}


def log(msg):
    L.append(str(msg))
    print("[pmrsx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing (hang_marina.py)
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                               new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None and _m.get_base_material() is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_editor_property("cast_shadow", bool(shadow))
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "glass", "flame", "flower", "liquid",
             "nav", "bottle", "mirror")
NO_SHADOW_KEYS = {"rail_glass", "pav_glass"}


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        self._add(key, mesh, mat, xform(x, y, z, yaw, pitch, s, sy, sz, roll))

    def mesh_t(self, key, mesh, mat, t):
        """A mesh instance at an already-built world transform (boat hulls)."""
        self._add(key, mesh, mat, t)

    def tube(self, key, mat, p, q, r):
        """A round tube between world points p and q (the par_water_taxis recipe)."""
        dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        self._add(key, CYL, mat, xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                                       yaw, pitch, r / 50.0, r / 50.0, ln / 100.0))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in sorted(self.q.items()):
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts,
                      shadow=not (key.startswith(NO_SHADOW) or key.endswith("_led") or key in NO_SHADOW_KEYS
                                  or mat in EMISSIVE))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward (east here), +y to its left (north), z up from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def wp(self, p):
        """Local point (lx, ly, lz) to world (x, y, z)."""
        x, y = self.w(p[0], p[1])
        return (x, y, self.oz + p[2])

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def tube(self, key, mat, a, b, r):
        self.b.tube(key, mat, self.wp(a), self.wp(b), r)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s, sy, sz, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        """normal_deg is the outward normal's angle from local +x (so -ly toward the water is -90)."""
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials (hang_marina pattern)
def make_mat(name, rgb, rough, metal, emit, opacity=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    if emit:
        EMISSIVE.add(m)
    return m


def build_materials():
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        if emit:
            EMISSIVE.add(mat)
        MAT[key] = mat
    # translucent shells the flat spec cannot express: pavilion glass you can see the dining room
    # through, and bottle bodies over the glowing liquid cores (an opaque body hid the liquid)
    MAT["pav_glass"] = make_mat("M_Pmrsx_PavGlass", (0.55, 0.65, 0.68), 0.05, 0.0, 0.0, opacity=0.20)
    MAT["bottle_amber"] = make_mat("M_Pmrsx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    MAT["bottle_green"] = make_mat("M_Pmrsx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    made += 3
    log(f"materials: {reused} reused from the bay, street-life and storefront kits, {made} made in {ASSETS}")
    return MAT


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            raise RuntimeError(f"mesh missing on main: {path} (needed for planters, palms and tenders)")
        G[key] = a
    log(f"meshes: {len(G)} loaded from the bay, exterior and street-life kits")
    return G


# ------------------------------------------------------------------ seabed and site search
def trace_seabed(x, y):
    """Seabed z under open water (the water planes ignored), cached per metre, or None."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key in SEABED_CACHE:
        return SEABED_CACHE[key]
    z = None
    try:
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, WZ + 750.0), unreal.Vector(x, y, WZ - 6000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is not None:
            t = h.to_tuple()
            if t[0]:
                z = t[5].z
    except Exception as e:  # noqa: BLE001
        log(f"  seabed trace failed at ({x:.0f},{y:.0f}): {e}")
    SEABED_CACHE[key] = z
    return z


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[3] < a[2]


def find_site(tag, cx, cy):
    """First clear nudge for a whole restaurant site, or None (skip and log, never forced)."""
    for dx, dy in NUDGES:
        nx, ny = cx + dx, cy + dy
        box = (nx + SITE_LX0, nx + SITE_LX1, ny + SITE_LY0, ny + SITE_LY1)
        refused = None
        for (ename, ex0, ex1, ey0, ey1) in EXCL_RECTS:
            if rects_overlap(box, (ex0, ex1, ey0, ey1)):
                refused = f"touches {ename}"
                break
        if refused is None:
            for (px, py) in ((box[0] + 10.0, box[2] + 10.0), (box[0] + 10.0, box[3] - 10.0),
                             ((box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0),
                             (box[1] - 10.0, box[2] + 10.0), (box[1] - 10.0, box[3] - 10.0)):
                if RWK.rw_keepout(px, py):
                    refused = f"inside the River Walk keep-out at ({px:.0f}, {py:.0f})"
                    break
        if refused is None:
            for (px, py) in ((nx - 1310.0, ny - 760.0), (nx + 1310.0, ny - 760.0),
                             (nx - 1310.0, ny + 760.0), (nx + 1310.0, ny + 760.0), (nx, ny)):
                z = trace_seabed(px, py)
                if z is None or z > WZ - 20.0:
                    refused = f"no open-water seabed at ({px:.0f}, {py:.0f}) (z {z})"
                    break
        if refused is not None:
            log(f"site {tag} at ({nx:.0f},{ny:.0f}): refused: {refused}")
            continue
        if CLEAR.is_clear(box[0], box[1], box[2], box[3], SITE_Z0, SITE_Z1,
                          margin=MARGIN, what=f"restaurant {tag} site ({nx:.0f},{ny:.0f})"):
            # claimed whole at the end of build_restaurant, after its own gangway check,
            # so the gangway box (just north of the deck) never meets this restaurant's claim
            log(f"site {tag}: centre ({nx:.0f},{ny:.0f}) clear")
            return nx, ny
    log(f"site {tag}: no clear spot at any nudge; restaurant skipped")
    return None


# ------------------------------------------------------------------ furniture (hang_marina.py, under pmrsx_)
def bistro_chair(f, M, lx, ly, face, weave):
    """A black aluminium bistro chair with a woven seat and back; it faces `face` (frame degrees)."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["darkmetal"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["darkmetal"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M[weave], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    g.slab("chair_frame", M["darkmetal"], -22.0, 22.0, -22.0, -20.0, 43.0, 47.0)
    g.slab("chair_frame", M["darkmetal"], -22.0, 22.0, 20.0, 22.0, 43.0, 47.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M[weave], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)
    g.box("chair_frame", M["darkmetal"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern: glass chimney, black base and cap, a warm flame inside."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["pav_glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def table_cloth(f, M, lx, ly):
    """A square dining table dressed with a white tablecloth: cloth top with a hanging skirt on all
    four sides, a navy runner, four plates and tumblers, a lantern. Chairs are placed by the caller."""
    g = f.sub(lx, ly)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 70.0, 3.6)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 62.0, 6.0, 2.4)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 6.0, 62.0, 2.4)
    g.slab("table_apron", M["darkmetal"], -40.0, 40.0, -40.0, 40.0, 64.0, 69.0)
    g.slab("cloth_top", M["cloth"], -50.0, 50.0, -50.0, 50.0, 73.0, 76.0)
    for sy in (-48.5, 48.5):      # skirt panels hang from the cloth edge, 47..73
        g.slab("cloth_skirt", M["cloth"], -50.0, 50.0, sy - 1.5, sy + 1.5, 47.0, 73.0)
    for sx in (-48.5, 48.5):
        g.slab("cloth_skirt", M["cloth"], sx - 1.5, sx + 1.5, -47.0, 47.0, 47.0, 73.0)
    g.slab("cloth_runner", M["canvas_navy"], -51.0, 51.0, -11.0, 11.0, 76.0, 77.2)
    for sx in (-28.0, 28.0):
        for sy in (-28.0, 28.0):
            g.cyl("plate", M["gelwhite"], sx, sy, 76.0, 77.6, 10.5)
            g.cyl("glass_tumbler", M["pav_glass"], sx + (10.0 if sx < 0 else -10.0), sy, 76.0, 84.0, 3.4)
    lantern(g, M, 18.0, 0.0, 77.2)      # on the runner (top z 77.2)


def cloth_table_four(f, M, lx, ly, weave):
    """A white-tablecloth table for four: chairs on all four sides, facing in."""
    table_cloth(f, M, lx, ly)
    bistro_chair(f, M, lx + 62.0, ly, 180.0, weave)
    bistro_chair(f, M, lx - 62.0, ly, 0.0, weave)
    bistro_chair(f, M, lx, ly + 62.0, -90.0, weave)
    bistro_chair(f, M, lx, ly - 62.0, 90.0, weave)
    count("cloth_tables4")


def umbrella(f, M, lx, ly, fabric, r=118.0, h=228.0):
    """An octagonal market umbrella: aluminium pole through the table, eight pitched canvas panels,
    ribs, a finial, a valance and warm bulbs under the ribs (hang_marina.py)."""
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 2.0, h + 22.0, 2.4)
    g.cyl("umbrella_base", M["granite"], 0.0, 0.0, 0.0, 6.0, 24.0)
    slope = 15.0
    for k in range(8):
        a = k * 45.0
        apo = r * math.cos(math.radians(22.5))
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(slope))
        x, y = mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a))
        width = 2.0 * r * math.sin(math.radians(22.5)) + 1.0
        g.box("umbrella_canopy", M[fabric], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8, yaw=a,
              pitch=-slope)
        ex, ey = apo * math.cos(math.radians(a)), apo * math.sin(math.radians(a))
        g.box("umbrella_valance", M[fabric], ex, ey, h - 4.0, 1.2, width, 14.0, yaw=a)
        ra = a + 22.5
        rx, ry = r * math.cos(math.radians(ra)), r * math.sin(math.radians(ra))
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h + 16.0), (rx * 0.97, ry * 0.97, h + 3.0), 1.2)
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h - 30.0), (rx * 0.5, ry * 0.5, h + 9.0), 1.0)
        g.ell("bulb", M["bulb"], rx * 0.62, ry * 0.62, h + 6.0, 2.6, 2.6, 3.4)
        g.cyl("bulb_socket", M["black"], rx * 0.62, ry * 0.62, h + 6.0, h + 10.0, 1.1)
    g.cyl("umbrella_finial", M["steel"], 0.0, 0.0, h + 4.0 + apo * math.tan(math.radians(slope)),
          h + 12.0 + apo * math.tan(math.radians(slope)), 7.0)
    apex = h + 4.0 + apo * math.tan(math.radians(slope))
    g.cyl("umbrella_vent", M[fabric], 0.0, 0.0, apex + 0.3, apex + 3.9, 20.0)
    g.cyl("umbrella_vent_cap", M["steel"], 0.0, 0.0, apex + 0.3 + 3.6, apex + 4.9, 8.0)


def lounge_chair(f, M, lx, ly, face, cushion):
    """A low outdoor lounge chair: black aluminium frame, deep cushions (hang_marina.py)."""
    g = f.sub(lx, ly, face)
    for sx in (-33.0, 33.0):
        for sy in (-32.0, 32.0):
            g.box("lounge_frame", M["darkmetal"], sx, sy, 11.0, 5.0, 5.0, 22.0)
    g.slab("lounge_frame", M["darkmetal"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for s in (-1.0, 1.0):
        g.slab("lounge_frame", M["darkmetal"], -36.0, 36.0, s * 31.5, s * 38.0, 50.0, 56.0)
        for sx in (-33.0, 33.0):
            g.box("lounge_frame", M["darkmetal"], sx, s * 34.75, 36.0, 5.0, 5.0, 28.0)
    for s in (-1.0, 1.0):
        g.slab("lounge_frame", M["darkmetal"], -38.0, -34.0, s * 28.0, s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["darkmetal"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M[cushion], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M[cushion], -28.0, 0.0, 54.0, 12.0, 66.0, 34.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 45.8, 46.4, 26.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 44.0, 2.8)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["darkmetal"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["stainless"], 0.0, 0.0, 2.5, 62.0, 2.6)
    for k in range(12):
        a = math.radians(k * 30.0)
        g.box("stool_footring", M["stainless"], 15.0 * math.cos(a), 15.0 * math.sin(a), 21.2, 7.8, 2.0, 2.2,
              yaw=k * 30.0 + 90.0)
    for k in range(4):
        a = math.radians(k * 90.0)
        g.rod("stool_footring", M["stainless"], (0.0, 0.0, 21.2), (15.0 * math.cos(a), 15.0 * math.sin(a), 21.2), 1.6)
    g.cyl("stool_seat", M["cushion_char"], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_seatrim", M["darkmetal"], 0.0, 0.0, 60.0, 62.4, 21.5)


def bottle_at(f, M, lx, ly, z, phase):
    """One lit bottle: translucent shell over an amber or green liquid core."""
    liq = "liquid_amber" if phase % 3 else "liquid_green"
    body = M["bottle_amber" if liq.endswith("amber") else "bottle_green"]
    f.cyl("bottle_body", body, lx, ly, z, z + 21.0, 4.4)
    f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
    f.cyl("bottle_neck", body, lx, ly, z + 21.0, z + 29.0, 1.7)


def planter_x(f, M, G, lx, ly, length, seed):
    """A hollow stone planter along x (walls, soil, granite coping) with shrubs and flowers."""
    hw = length / 2.0
    f.box("planter_wall", M["stone"], lx, ly - 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["stone"], lx, ly + 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["stone"], lx - hw + 2.0, ly, 28.0, 4.0, 40.0, 56.0)
    f.box("planter_wall", M["stone"], lx + hw - 2.0, ly, 28.0, 4.0, 40.0, 56.0)
    f.slab("planter_soil", M["soil"], lx - hw + 4.0, lx + hw - 4.0, ly - 16.0, ly + 16.0, 42.0, 48.0)
    for sy in (-18.0, 18.0):
        f.box("planter_coping", M["granite"], lx, ly + sy, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], lx - hw + 2.0, ly, 58.0, 7.0, 47.0, 4.0)
    f.box("planter_coping", M["granite"], lx + hw - 2.0, ly, 58.0, 7.0, 47.0, 4.0)
    for i, dx in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        leaf = G["leaf_a"] if (i + seed) % 2 else G["leaf_b"]
        f.mesh("leaf_shrub", leaf, M["leaf2"], lx + dx, ly, 52.0, yaw=(i * 120.0 + seed * 35.0) % 360.0,
               s=0.46, sz=0.34)
    for i, dx in enumerate((-hw + 45.0, -hw / 6.0, hw / 6.0, hw - 45.0)):
        f.ell("flower_dot", M["flower_white" if i % 2 else "flower_gold"], lx + dx, ly + (10.0 if i % 2 else -10.0),
              56.0, 3.2, 3.2, 2.6)
    count("planters")


def palm_planter(f, M, G, lx, ly, yaw):
    """A palm in the real round planter (street_life's lathe-turned mesh) with an in-deck uplight."""
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["stone"], lx, ly, 0.0, yaw=0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    count("palm_planters")


def festoon_post(f, M, lx, ly):
    f.cyl("festoon_base", M["darkmetal"], lx, ly, 0.0, 2.5, 12.0)
    f.cyl("festoon_post", M["black"], lx, ly, 2.5, 260.0, 2.3)
    f.ell("festoon_cap", M["black"], lx, ly, 261.0, 3.2, 3.2, 3.2)
    count("festoon_posts")


def strand(b, M, f, a, b2, top_a=258.0, top_b=258.0):
    """One sagging festoon strand between two frame-local points a and b2 (lx, ly), bulb every ~180 cm."""
    pa = f.wp((a[0], a[1], top_a))
    pb = f.wp((b2[0], b2[1], top_b))
    span = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    sag = min(0.045 * span, 34.0)
    n = max(4, int(span // 90.0))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t,
                    pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        b.tube("wire", M["wire"], pts[j], pts[j + 1], 0.55)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")
    count("string_strands")


def bollard_light(f, M, lx, ly):
    """A 75 cm dock bollard light: dark body, a glowing band under its cap."""
    f.cyl("bollard_body", M["darkmetal"], lx, ly, 0.0, 62.0, 8.0)
    f.cyl("bollard_band", M["lens"], lx, ly, 62.0, 70.0, 7.5)
    f.cyl("bollard_cap", M["darkmetal"], lx, ly, 70.0, 75.0, 9.0)


def bollard(f, M, lx, ly):
    f.cyl("dock_bollard", M["darkmetal"], lx, ly, 0.0, 68.0, 9.0)
    f.cyl("dock_bollard_cap", M["darkmetal"], lx, ly, 68.0, 76.0, 11.0)


# ------------------------------------------------------------------ the floating deck
def pile_at(b, f, M, lx, ly):
    wx, wy = f.w(lx, ly)
    zb = trace_seabed(wx, wy)
    if zb is None or zb > WZ - 20.0:
        zb = WZ - 800.0
        log(f"  pile at ({wx:.0f},{wy:.0f}): no seabed traced, pile foot at {zb:.0f}")
    b.cyl("pile", M["steel"], wx, wy, zb - 60.0, DECK - 15.0, 18.0)
    b.cyl("pile_wet", M["float_dark"], wx, wy, WZ - 25.0, WZ + 8.0, 18.8)
    b.cyl("pile_cap", M["darkmetal"], wx, wy, DECK - 34.0, DECK - 30.0, 24.0)
    count("piles")


def build_deck(b, f, M):
    seg_len = (DECK_X1 - DECK_X0) / DECK_SEGS
    for i in range(DECK_SEGS):
        x0 = DECK_X0 + i * seg_len
        x1 = DECK_X1 if i == DECK_SEGS - 1 else x0 + seg_len - GAP
        f.slab("deck_slab", M["deck"], x0, x1, DECK_Y0, DECK_Y1, -15.0, 0.0)
    # floats below the waterline, inset 50 cm from the deck edges
    f.slab("deck_float", M["float_dark"], -1250.0, 1250.0, -700.0, 700.0, -85.0, -15.0)
    # steel edge fascia (proud 8 cm faces) and the south rub strip + LED line under its edge
    f.slab("deck_fascia", M["darkmetal"], DECK_X0, DECK_X1, DECK_Y0 - 8.0, DECK_Y0, -15.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_X0, DECK_X1, DECK_Y1, DECK_Y1 + 8.0, -15.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_X0 - 8.0, DECK_X0, DECK_Y0, DECK_Y1, -15.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_X1, DECK_X1 + 8.0, DECK_Y0, DECK_Y1, -15.0, -2.0)
    f.slab("rub_strip", M["rubber"], -1200.0, 1200.0, DECK_Y0 - 14.0, DECK_Y0 - 8.0, -34.0, -14.0)
    f.slab("deck_led", M["led"], -1200.0, 1200.0, DECK_Y0 - 10.0, DECK_Y0 - 8.0, -8.0, -6.0)
    # spud piles just outside the four deck corners, tops touching the deck slab corners
    for (px, py) in ((-1310.0, -760.0), (1310.0, -760.0), (-1310.0, 760.0), (1310.0, 760.0)):
        pile_at(b, f, M, px, py)
    for (px, py) in ((-1120.0, -560.0), (1120.0, -560.0), (-1120.0, 560.0), (1120.0, 560.0)):
        bollard(f, M, px, py)
        wx, wy = f.w(px, py)
        pilex, piley = (1310.0 if px > 0 else -1310.0), (760.0 if py > 0 else -760.0)
        b.tube("mooring_rope", M["rope"], (wx, wy, DECK + 62.0), f.wp((pilex, piley, -40.0)), 1.8)
        count("mooring_ropes")
    count("deck_segments", DECK_SEGS)


# ------------------------------------------------------------------ glass pavilion and interior
def build_pavilion(b, f, M, tag, name):
    # plinth and interior floor (floor top z 13.5)
    f.slab("pav_plinth", M["stone"], -1120.0, 820.0, 110.0, 730.0, 0.0, 12.0)
    f.slab("pav_floor", M["floor"], -1090.0, 790.0, 140.0, 700.0, 12.0, 13.5)
    gz0, gz1 = 14.0, 300.0           # glass bottom / top
    # glass panes, 2 cm thick, 3 cm in from the plinth edge; door gaps: south lx 560..700, east ly 320..460
    f.slab("pav_glass", M["pav_glass"], -1120.0, 560.0, 113.0, 115.0, gz0, gz1)
    f.slab("pav_glass", M["pav_glass"], 700.0, 820.0, 113.0, 115.0, gz0, gz1)
    f.slab("pav_glass", M["pav_glass"], 560.0, 700.0, 113.0, 115.0, 224.0, gz1)     # over the south door
    f.slab("pav_glass", M["pav_glass"], -1120.0, 820.0, 725.0, 727.0, gz0, gz1)     # north
    f.slab("pav_glass", M["pav_glass"], -1118.0, -1116.0, 115.0, 725.0, gz0, gz1)   # west
    f.slab("pav_glass", M["pav_glass"], 815.0, 817.0, 115.0, 320.0, gz0, gz1)       # east, south of door
    f.slab("pav_glass", M["pav_glass"], 815.0, 817.0, 460.0, 725.0, gz0, gz1)       # east, north of door
    f.slab("pav_glass", M["pav_glass"], 815.0, 817.0, 320.0, 460.0, 224.0, gz1)     # over the east door
    # glazed door leaves just inside the openings, with steel pulls
    f.slab("pav_door", M["pav_glass"], 566.0, 694.0, 117.0, 119.0, gz0 + 1.0, 222.0)
    f.box("door_pull", M["stainless"], 576.0, 115.0, 135.0, 3.0, 3.0, 70.0)
    f.slab("pav_door", M["pav_glass"], 811.0, 813.0, 326.0, 454.0, gz0 + 1.0, 222.0)
    f.box("door_pull", M["stainless"], 815.0, 336.0, 135.0, 3.0, 3.0, 70.0)
    # mullions: corners, jambs and every ~155 cm along each face; a transom band at door-head height
    def mull_x(x):
        f.box("pav_mullion", M["white"], x, 114.0, (gz0 + gz1) / 2.0, 8.0, 8.0, gz1 - gz0)
        f.box("pav_mullion", M["white"], x, 726.0, (gz0 + gz1) / 2.0, 8.0, 8.0, gz1 - gz0)

    xs = [-1116.0]
    x = -1116.0
    while x < 816.0:
        x += 155.0
        xs.append(min(x, 816.0))
    for mx in xs:
        if 560.0 < mx < 700.0:
            continue
        mull_x(mx)
    for mx in (556.0, 704.0):
        mull_x(mx)
    ys = [119.0]
    y = 119.0
    while y < 721.0:
        y += 151.0
        ys.append(min(y, 721.0))
    for my in ys:
        f.box("pav_mullion", M["white"], -1117.0, my, (gz0 + gz1) / 2.0, 8.0, 8.0, gz1 - gz0)
        if 320.0 < my < 460.0:
            continue
        f.box("pav_mullion", M["white"], 816.0, my, (gz0 + gz1) / 2.0, 8.0, 8.0, gz1 - gz0)
    for my in (316.0, 464.0):
        f.box("pav_mullion", M["white"], 816.0, my, (gz0 + gz1) / 2.0, 8.0, 8.0, gz1 - gz0)
    for (lx, ly, sx, sy) in ((0.0, 114.0, 1944.0, 8.0), (0.0, 726.0, 1944.0, 8.0),
                             (-1117.0, 420.0, 8.0, 614.0), (816.0, 420.0, 8.0, 614.0)):
        f.box("pav_transom", M["white"], lx + (-150.0 if sx > 100 else 0.0), ly, 227.0, sx, sy, 6.0)
    # corner piers and the white frieze band above the glass
    for (px, py) in ((-1117.0, 114.0), (817.0, 114.0), (-1117.0, 726.0), (817.0, 726.0)):
        f.box("pav_corner", M["white"], px, py, 165.0, 14.0, 14.0, 306.0)
    f.slab("pav_frieze", M["white"], -1124.0, 824.0, 106.0, 122.0, gz1, 318.0)
    f.slab("pav_frieze", M["white"], -1124.0, 824.0, 718.0, 734.0, gz1, 318.0)
    f.slab("pav_frieze", M["white"], -1124.0, -1108.0, 122.0, 718.0, gz1, 318.0)
    f.slab("pav_frieze", M["white"], 808.0, 824.0, 122.0, 718.0, gz1, 318.0)
    # roof slab with deep overhang, dark fascia bands and a lit cove under the south/east/west edges
    f.slab("pav_roof", M["white"], -1200.0, 900.0, 30.0, 810.0, 318.0, 346.0)
    f.slab("roof_fascia", M["darkmetal"], -1200.0, 900.0, 28.0, 38.0, 330.0, 342.0)
    f.slab("roof_fascia", M["darkmetal"], -1200.0, 900.0, 802.0, 812.0, 330.0, 342.0)
    f.slab("roof_fascia", M["darkmetal"], 892.0, 902.0, 38.0, 802.0, 330.0, 342.0)
    f.slab("roof_fascia", M["darkmetal"], -1202.0, -1192.0, 38.0, 802.0, 330.0, 342.0)
    f.slab("roof_cove", M["led"], -1180.0, 880.0, 44.0, 50.0, 316.0, 318.0)
    f.slab("roof_cove", M["led"], 874.0, 880.0, 50.0, 796.0, 316.0, 318.0)
    f.slab("roof_cove", M["led"], -1180.0, -1174.0, 50.0, 796.0, 316.0, 318.0)
    # lit name sign on the south fascia, facing the water (-ly), hung off two brackets
    f.slab("sign_panel", M["sign_panel"], -700.0, 300.0, 23.0, 29.0, 232.0, 288.0)
    for hx in (-600.0, 200.0):
        f.box("sign_hanger", M["darkmetal"], hx, 32.0, 303.0, 6.0, 8.0, 30.0)
    f.text(f"{tag}_sign", name, -200.0, 21.0, 260.0, -90.0, 30.0, WHITE_TEXT)
    count("signs")
    # finished roof: HVAC box with grille slats and a fan, a vent stack and a hatch
    f.slab("roof_hvac", M["darkmetal"], -950.0, -650.0, 350.0, 590.0, 346.0, 486.0)
    for i in range(5):
        f.slab("hvac_grille", M["black"], -930.0, -670.0, 340.0, 350.0, 368.0 + i * 22.0, 378.0 + i * 22.0)
    f.cyl("hvac_fan", M["black"], -800.0, 470.0, 486.0, 504.0, 55.0)
    f.cyl("hvac_fan_hub", M["darkmetal"], -800.0, 470.0, 504.0, 514.0, 16.0)
    f.cyl("roof_vent", M["steel"], 600.0, 600.0, 346.0, 470.0, 16.0)
    f.cyl("roof_vent_cap", M["darkmetal"], 600.0, 600.0, 470.0, 482.0, 24.0)
    f.slab("roof_hatch", M["white"], 350.0, 470.0, 180.0, 300.0, 346.0, 358.0)
    f.box("hatch_handle", M["darkmetal"], 410.0, 240.0, 362.0, 40.0, 6.0, 4.0)
    count("pavilions")


def build_interior(b, f, M, tag, weave):
    zf = 13.5                     # interior floor top
    # bar along the west wall: counter facing east, back bar against the glass, stools in front
    f.slab("bar_backcab", M["granite"], -1112.0, -1062.0, 190.0, 650.0, zf, zf + 100.0)
    f.slab("glass_mirror", M["dglass"], -1068.0, -1066.0, 200.0, 640.0, zf + 100.0, zf + 224.0)
    for z in (zf + 126.0, zf + 168.0):
        f.slab("bar_shelf", M["granite"], -1060.0, -1010.0, 200.0, 640.0, z, z + 3.0)
        f.slab("bar_shelf_led", M["led"], -1062.0, -1060.0, 210.0, 630.0, z - 2.0, z)
    for i, by in enumerate(range(220, 640, 48)):
        bottle_at(f, M, -1035.0, float(by), zf + 129.0, i)
        bottle_at(f, M, -1035.0, float(by) + 12.0, zf + 171.0, i + 1)
    f.slab("bar_counter", M["granite"], -920.0, -740.0, 180.0, 660.0, zf, zf + 100.0)
    f.slab("bar_counter_top", M["marble"], -935.0, -715.0, 165.0, 675.0, zf + 100.0, zf + 104.0)
    f.slab("bar_led", M["led"], -740.0, -738.0, 190.0, 650.0, zf + 90.0, zf + 92.0)
    f.box("bar_footrail", M["stainless"], -712.0, 420.0, zf + 27.0, 3.0, 400.0, 3.0)
    for fy in (260.0, 420.0, 580.0):
        f.box("bar_footrail_arm", M["stainless"], -726.0, fy, zf + 27.0, 28.0, 3.0, 2.0)
    for i, by in enumerate(range(240, 620, 60)):
        bottle_at(f, M, -890.0, float(by), zf + 104.0, i + 2)
    for sy in (260.0, 380.0, 500.0, 620.0):
        g = f.sub(-665.0, sy, dz=zf)
        # bar stool standing on the interior floor (frame oz is the deck, so dz lifts it)
        bar_stool(g, M, 0.0, 0.0)
    for py in (260.0, 420.0, 580.0):
        f.tube("pendant_wire", M["black"], (-830.0, py, 296.0), (-830.0, py, 244.0), 1.2)
        f.cyl("pendant_cap", M["black"], -830.0, py, 238.0, 244.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], -830.0, py, 230.0, 7.0, 7.0, 8.0)
    # kitchen pass along the north wall: counter, heat-lamp canopy, plate stacks, menu board
    f.slab("kitchen_counter", M["stone"], -700.0, 400.0, 620.0, 700.0, zf, zf + 90.0)
    f.slab("kitchen_top", M["marble"], -715.0, 415.0, 605.0, 705.0, zf + 90.0, zf + 94.0)
    f.slab("heat_canopy", M["darkmetal"], -650.0, 350.0, 640.0, 690.0, zf + 176.0, zf + 184.0)
    for hx in (-600.0, 300.0):      # canopy hangers back up to the north wall
        f.tube("heat_hanger", M["darkmetal"], (hx, 685.0, zf + 182.0), (hx, 722.0, zf + 208.0), 1.8)
    f.slab("heat_led", M["led"], -640.0, 340.0, 655.0, 675.0, zf + 172.0, zf + 176.0)
    for px in (-500.0, -100.0, 300.0):
        f.cyl("plate_stack", M["gelwhite"], px, 660.0, zf + 94.0, zf + 104.0, 14.0)
    f.slab("kitchen_shelf", M["darkmetal"], -650.0, 350.0, 700.0, 720.0, zf + 196.0, zf + 200.0)
    f.slab("menu_board", M["sign_panel"], -300.0, 100.0, 712.0, 718.0, zf + 136.0, zf + 196.0)
    f.text(f"{tag}_menu", "MENU", -100.0, 710.0, zf + 166.0, -90.0, 16.0, WHITE_TEXT)
    # four white-tablecloth dining tables, chairs facing in, standing on the floor (dz = floor top)
    for (tx, ty) in ((-500.0, 320.0), (-60.0, 320.0), (380.0, 320.0), (-60.0, 500.0)):
        g = f.sub(tx, ty, dz=zf)
        cloth_table_four(g, M, 0.0, 0.0, weave)
    # ceiling panel with two light strips and two pendant globes over the dining room
    f.slab("pav_ceiling", M["ceiling"], -1080.0, 780.0, 150.0, 690.0, 294.0, 298.0)
    for cy in (280.0, 520.0):
        f.slab("ceiling_led", M["led"], -1000.0, 700.0, cy - 3.0, cy + 3.0, 292.0, 294.0)
    for (px, py) in ((-260.0, 410.0), (120.0, 410.0)):
        f.tube("pendant_wire", M["black"], (px, py, 294.0), (px, py, 248.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], px, py, 240.0, 9.0, 9.0, 10.0)
    # host stand by the east door
    f.box("host_post", M["darkmetal"], 1050.0, 640.0, 55.0, 8.0, 8.0, 110.0)
    f.box("host_top", M["marble"], 1050.0, 640.0, 112.0, 70.0, 50.0, 4.0, pitch=-12.0)
    f.box("host_base", M["darkmetal"], 1050.0, 640.0, 2.0, 46.0, 34.0, 4.0)
    wx, wy = f.w(-150.0, 420.0)
    LIGHT_Q.append((f"{tag}_pavilion", wx, wy, DECK + 255.0, 1200.0, 1500.0))
    count("pavilion_bars")
    count("kitchen_passes")


# ------------------------------------------------------------------ terrace over the water
def glass_rail(b, f, M, a, b2):
    """Glass balustrade between frame points a and b2 (lx, ly) on the deck edge: steel bottom
    channel, a translucent pane, steel posts and a handrail."""
    pa, pb = f.w(*a), f.w(*b2)
    ln = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    n = max(1, int(ln // 185.0))
    for i in range(n + 1):
        t = i / float(n)
        px, py = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t
        # posts are world boxes at the deck level (frame oz is DECK)
        b.box("rail_post", M["steel"], px, py, DECK + 50.0, 5.0, 5.0, 100.0)
    mid = ((pa[0] + pb[0]) / 2.0, (pa[1] + pb[1]) / 2.0)
    yaw = (f.yaw + math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))) % 360.0
    b.box("rail_channel", M["darkmetal"], mid[0], mid[1], DECK + 7.0, ln, 10.0, 14.0, yaw=yaw)
    b.box("rail_glass", M["pav_glass"], mid[0], mid[1], DECK + 55.0, ln, 2.0, 82.0, yaw=yaw)
    b.box("rail_top", M["steel"], mid[0], mid[1], DECK + 100.0, ln, 8.0, 6.0, yaw=yaw)
    count("glass_rail_runs")


def build_terrace(b, f, M, G, tag, fabric, weave, cushion, seed):
    cloth_table_four(f, M, -820.0, -350.0, weave)
    umbrella(f, M, -820.0, -350.0, fabric)
    cloth_table_four(f, M, -80.0, -350.0, weave)
    cloth_table_four(f, M, 640.0, -350.0, weave)
    umbrella(f, M, 640.0, -350.0, fabric)
    count("umbrellas", 2)
    # lounge pair side by side facing the water at the west end, side table and lantern between
    lounge_chair(f, M, -1200.0, -460.0, -90.0, cushion)
    lounge_chair(f, M, -960.0, -460.0, -90.0, cushion)
    side_table(f, M, -1080.0, -460.0)
    lantern(f, M, -1080.0, -460.0, 47.0)
    count("lounge_pairs")
    # planters along the south rail between the tables, palms at the west and east ends
    planter_x(f, M, G, -450.0, -655.0, 420.0, seed)
    planter_x(f, M, G, 280.0, -655.0, 420.0, seed + 1)
    palm_planter(f, M, G, -1210.0, -300.0, (seed * 47.0) % 360.0)
    palm_planter(f, M, G, 1210.0, -300.0, (seed * 91.0 + 40.0) % 360.0)
    # glass balustrades: south edge in two runs (gap at the finger), west and east edges, north
    # edge either side of the gangway landing (lx 940..1100)
    glass_rail(b, f, M, (-1290.0, -735.0), (545.0, -735.0))
    glass_rail(b, f, M, (855.0, -735.0), (1290.0, -735.0))
    glass_rail(b, f, M, (-1290.0, -735.0), (-1290.0, 112.0))
    glass_rail(b, f, M, (-1290.0, 112.0), (-1290.0, 735.0))
    glass_rail(b, f, M, (1290.0, -735.0), (1290.0, 735.0))
    glass_rail(b, f, M, (-1290.0, 735.0), (925.0, 735.0))
    glass_rail(b, f, M, (1115.0, 735.0), (1290.0, 735.0))
    # festoon posts at the south corners with one strand along the south edge
    festoon_post(f, M, -1250.0, -680.0)
    festoon_post(f, M, 1250.0, -680.0)
    strand(b, M, f, (-1250.0, -680.0), (1250.0, -680.0))
    wx, wy = f.w(0.0, -450.0)
    LIGHT_Q.append((f"{tag}_terrace", wx, wy, DECK + 240.0, 700.0, 1300.0))


# ------------------------------------------------------------------ boat dock and tender
HW = 16.5
TAPER_AT = 70.0
SHEER = 30.0


def outline_half(x):
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    return 0.5 * beam * outline_half(100.0 * t) / HW


def tender_z(t, length):
    """Deck-line z (world) at fraction t along the tender, hull squatted like par_water_taxis'."""
    Hh = min(260.0, max(90.0, 0.11 * length)) * 0.85
    z_keel = WZ - Hh * 0.20
    sheer = max(0.0, (t - 0.30) / 0.70) ** 2
    return z_keel + Hh * (100.0 + SHEER * sheer) / 100.0


def build_tender(b, f, M, G, cx, cy):
    """One tender moored west of the finger dock: lofted bay-kit hull, console, benches, sunpad,
    bow rails, outboard, fenders on the deck side, nav lights (red port +y, green starboard -y)."""
    length, beam = TEND_L, TEND_B
    Hh = min(260.0, max(90.0, 0.11 * length)) * 0.85
    z_keel = WZ - Hh * 0.20
    stern_x = cx - length / 2.0
    ht = xform(stern_x, cy, z_keel, 0.0, 0.0, length / 100.0, beam / 33.0, Hh / 100.0)
    b.mesh_t("tender_hull_bottom", G["hull_bottom"], M["antifoul"], ht)
    b.mesh_t("tender_hull_stripe", G["hull_stripe"], M["gelnavy"], ht)
    b.mesh_t("tender_hull_top", G["hull_top"], M["gelwhite"], ht)
    b.mesh_t("tender_hull_deck", G["hull_deck"], M["gelwhite"], ht)
    g = Frame(b, cx, cy, 0.0, 0.0)          # boat frame: lx from centre, z absolute world
    lx_at = lambda t: -length / 2.0 + t * length  # noqa: E731
    zd = tender_z(0.0, length)
    # grey sole over the level aft deck, 1.2 cm proud of the white deck
    g.slab("tender_sole", M["stone"],
           lx_at(0.04), lx_at(0.30), -0.40 * beam, 0.40 * beam, zd - 2.0, zd + 1.2)
    # console with a raked glass screen amidships
    cz = tender_z(0.44, length)
    g.box("tender_console", M["gelwhite"], lx_at(0.44), 0.0, cz + 27.0, 52.0, 96.0, 54.0)
    g.box("tender_dash", M["black"], lx_at(0.44) + 2.0, 0.0, cz + 56.0, 48.0, 92.0, 8.0, pitch=-12.0)
    g.box("tender_screen", M["boatglass"], lx_at(0.48), 0.0, cz + 80.0, 2.0, 104.0, 44.0, pitch=-24.0)
    for sy in (-50.0, 50.0):
        g.box("tender_screen_post", M["stainless"], lx_at(0.475), sy, cz + 78.0, 2.5, 2.5, 46.0, pitch=-24.0)
    # bench seats facing forward and a bow sunpad
    for t in (0.16, 0.28):
        bz = tender_z(t, length)
        g.box("tender_bench", M["cushion_white"], lx_at(t), 0.0, bz + 34.0, 40.0, 0.58 * beam, 10.0)
        g.box("tender_bench_back", M["cushion_white"], lx_at(t) - 22.0, 0.0, bz + 56.0, 7.0, 0.58 * beam, 38.0,
              pitch=8.0)
        g.box("tender_bench_base", M["darkmetal"], lx_at(t), 0.0, bz + 14.0, 36.0, 0.5 * beam, 28.0)
    g.box("tender_sunpad", M["cushion_white"], lx_at(0.77), 0.0, tender_z(0.77, length) + 2.0,
          lx_at(0.88) - lx_at(0.66), 0.84 * beam, 8.0, pitch=3.0)
    # bow rails following the sheer, closing at the pulpit
    for sgn in (-1.0, 1.0):
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t, beam), tender_z(t, length))
                for t in (0.55, 0.68, 0.80, 0.90, 0.97)]
        for (lx, ly, z) in feet:
            g.cyl("tender_rail_post", M["stainless"], lx, ly, z - 1.0, z + 55.0, 1.4)
        feet.append((lx_at(1.0), 0.0, tender_z(1.0, length)))
        for (a, bb) in zip(feet, feet[1:]):
            for h in (55.0, 28.0):
                g.tube("tender_rail", M["stainless"], (a[0], a[1], a[2] + h), (bb[0], bb[1], bb[2] + h), 1.1)
    # outboard motor at the transom
    g.box("outboard", M["black"], lx_at(0.0) - 22.0, 0.0, zd + 34.0, 30.0, 34.0, 52.0)
    g.box("outboard_shaft", M["darkmetal"], lx_at(0.0) - 30.0, 0.0, zd - 26.0, 10.0, 12.0, 70.0)
    # cleats, fenders on the deck (+y) side, nav lights, stern flag
    for t in (0.10, 0.34, 0.70):
        for sgn in (-1.0, 1.0):
            lx, ly = lx_at(t), sgn * 0.84 * half_beam(t, beam)
            g.box("tender_cleat", M["stainless"], lx, ly, tender_z(t, length) + 3.0, 24.0, 5.0, 5.0)
    for t in (0.14, 0.26, 0.38):
        lx, ly = lx_at(t), half_beam(t, beam) + 12.0     # +y side faces the restaurant deck
        z = tender_z(t, length)
        g.cyl("tender_fender", M["gelwhite"], lx, ly, z - 40.0, z + 2.0, 11.0)
        g.cyl("tender_fender_line", M["black"], lx, ly, z + 2.0, z + 10.0, 1.2)
    g.box("nav_port", M["navred"], lx_at(0.58), 0.95 * half_beam(0.58, beam),
          tender_z(0.58, length) + 8.0, 6.0, 5.0, 4.0)
    g.box("nav_starboard", M["navgreen"], lx_at(0.58), -0.95 * half_beam(0.58, beam),
          tender_z(0.58, length) + 8.0, 6.0, 5.0, 4.0)
    g.cyl("flag_pole", M["stainless"], lx_at(0.03), 0.0, zd, zd + 105.0, 1.4)
    g.box("flag", M["gelnavy"], lx_at(0.03) - 14.0, 0.0, zd + 92.0, 24.0, 1.0, 15.0)
    count("tenders")


def build_dock(b, f, M, G):
    # finger pier off the south edge, 2 cm clear of the deck, same floating level
    f.slab("finger_deck", M["deck"], FINGER_LX0, FINGER_LX1, FINGER_LY1, DECK_Y0 - GAP, -15.0, 0.0)
    f.slab("finger_float", M["float_dark"], FINGER_LX0 + 40.0, FINGER_LX1 - 40.0, FINGER_LY1 + 50.0,
           DECK_Y0 - 90.0, -85.0, -15.0)
    f.slab("finger_rub", M["rubber"], FINGER_LX0 - 6.0, FINGER_LX0, FINGER_LY1 + 10.0, DECK_Y0 - 12.0, -34.0, -14.0)
    f.slab("finger_rub", M["rubber"], FINGER_LX1, FINGER_LX1 + 6.0, FINGER_LY1 + 10.0, DECK_Y0 - 12.0, -34.0, -14.0)
    for cy in (-1000.0, -1250.0):
        for cx in (FINGER_LX0 + 4.0, FINGER_LX1 - 4.0):     # half embedded in the finger edge
            f.slab("dock_cleat", M["stainless"], cx - 14.0, cx + 14.0, cy - 5.0, cy + 5.0, 0.0, 7.0)
    f.slab("deck_cleat", M["stainless"], -378.0, -322.0, -752.0, -738.0, 0.0, 7.0)   # for the tender's stern line
    bollard_light(f, M, 700.0, FINGER_LY1 + 60.0)
    bollard_light(f, M, 700.0, -1050.0)
    # ladder down the east face: two rails standing 80 cm proud of the deck, rungs to below the waterline
    for ly in (-1220.0, -1080.0):
        f.tube("dock_ladder_rail", M["stainless"], (FINGER_LX1 + 14.0, ly, -150.0), (FINGER_LX1 + 14.0, ly, 82.0), 2.0)
        f.tube("dock_ladder_link", M["stainless"], (FINGER_LX1, ly, 0.0), (FINGER_LX1 + 14.0, ly, 0.0), 1.6)
    for lz in (-120.0, -85.0, -50.0, -15.0, 20.0):
        f.tube("dock_ladder_rung", M["stainless"], (FINGER_LX1 + 14.0, -1220.0, lz), (FINGER_LX1 + 14.0, -1080.0, lz), 1.6)
    count("finger_docks")
    # the tender west of the finger, on fenders, with bow and stern lines to finger/deck cleats
    tx, ty = f.w(TENDER_LX, TENDER_LY)
    build_tender(b, f, M, G, tx, ty)
    bow = f.wp((TENDER_LX + TEND_L * 0.30, TENDER_LY + 0.84 * half_beam(0.80, TEND_B), 0.0))
    bow = (bow[0], bow[1], tender_z(0.80, TEND_L) + 5.0)
    finger_cleat = f.wp((FINGER_LX0 + 4.0, -1000.0, 7.0))
    b.tube("mooring_line", M["rope"], bow, finger_cleat, 1.8)
    stern = f.wp((TENDER_LX - TEND_L * 0.40, TENDER_LY + 0.84 * half_beam(0.10, TEND_B), 0.0))
    stern = (stern[0], stern[1], tender_z(0.10, TEND_L) + 5.0)
    deck_cleat = f.wp((-350.0, -745.0, 7.0))
    b.tube("mooring_line", M["rope"], stern, deck_cleat, 1.8)
    count("mooring_lines", 2)


def build_gangway(b, f, M, tag):
    """Gangway plate to job 636's boardwalk, only when that deck is really there (traced within
    6 cm of -3700 at the boardwalk's south edge) and the plate box passes clearance. Tries three
    landing centres inside the gap left in this deck's north rail (lx 925..1115), so a boardwalk
    rail post or lamp at one centre does not lose the gangway."""
    bw_y = 6650.0                                  # 50 cm inside the boardwalk's south edge (6600)
    for centre_lx in (1020.0, 990.0, 1050.0):
        half_w = 65.0
        gx0, gx1 = centre_lx - half_w, centre_lx + half_w
        wx, wy_edge = f.w(centre_lx, DECK_Y1)
        z = CLEAR.ground(wx, bw_y)
        if z is None or abs(z - BW_DECK) > 6.0:
            log(f"restaurant {tag}: no boardwalk deck traced at ({wx:.0f},{bw_y:.0f}) (z {z})")
            continue
        if not CLEAR.is_clear(wx - half_w, wx + half_w, wy_edge, bw_y + 40.0, DECK, DECK + 120.0,
                              margin=5.0, what=f"restaurant {tag} gangway"):
            continue
        length = (bw_y + 40.0) - wy_edge
        ly_end = DECK_Y1 + length                  # frame ly of the plate's boardwalk end
        f.slab("gangway", M["steel"], gx0, gx1, DECK_Y1 - 20.0, ly_end, 1.0, 6.0)
        for side_lx in (gx0 + 6.0, gx1 - 6.0):     # handrail posts at both ends + a top tube each side
            f.cyl("gangway_post", M["stainless"], side_lx, DECK_Y1 + 10.0, 0.0, 100.0, 2.2)
            f.cyl("gangway_post", M["stainless"], side_lx, ly_end - 10.0, 0.0, 100.0, 2.2)
            f.tube("gangway_rail", M["stainless"], (side_lx, DECK_Y1 + 10.0, 100.0),
                   (side_lx, ly_end - 10.0, 100.0), 2.2)
        count("gangways")
        log(f"restaurant {tag}: gangway plate to the boardwalk at world x {wx - half_w:.0f}..{wx + half_w:.0f} "
            f"(boardwalk rail still crosses it; PC opens a gate there)")
        return
    log(f"restaurant {tag}: gangway skipped at every landing centre; boat-dock access only")


# ------------------------------------------------------------------ one restaurant
def build_restaurant(b, M, G, tag, name, cx, cy, fabric, weave, cushion):
    f = Frame(b, cx, cy, DECK, 0.0)
    build_deck(b, f, M)
    build_pavilion(b, f, M, tag, name)
    build_interior(b, f, M, tag, weave)
    build_terrace(b, f, M, G, tag, fabric, weave, cushion, seed=sum(tag.encode()))
    build_dock(b, f, M, G)
    build_gangway(b, f, M, tag)
    CLEAR.claim(cx + SITE_LX0, cx + SITE_LX1, cy + SITE_LY0, cy + SITE_LY1, SITE_Z0, SITE_Z1)
    count("restaurants")
    log(f"{name} ({tag}): built at centre ({cx:.0f},{cy:.0f}), deck top {DECK:.0f}, "
        f"pavilion lx -1120..820 ly 110..730, terrace south, finger dock + tender south-east")


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    log(f"par_marina_restaurants: start (prefix {P}, folder {FOLDER})")

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, (path, _name, *_rest) in MAT_SPEC.items():
        if path and not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append(f"material {key}: {path}")
    for key, path in MESH_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append(f"mesh {key}: {path}")
    for path, what in ((CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append(what)
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed; nothing is hidden)")

    build_materials()
    G = load_meshes()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    b = Batch()
    built = 0
    for (tag, name, cx, cy, fabric, weave, cushion) in SITES:
        spot = find_site(tag, cx, cy)
        if spot is None:
            continue
        build_restaurant(b, M=MAT, G=G, tag=tag, name=name, cx=spot[0], cy=spot[1],
                         fabric=fabric, weave=weave, cushion=cushion)
        built += 1
    if built == 0:
        log("par_marina_restaurants: NO restaurant site passed every check; nothing built")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"par_marina_restaurants: done: {built} of {len(SITES)} restaurants, "
        f"{STAT.get('instances', 0)} instances in {STAT.get('ism_actors', 0)} ISM actors, "
        f"{STAT.get('texts', 0)} texts, {STAT.get('lights', 0)} lights, "
        f"{CLEAR.skipped} is_clear refusals")
    log(f"counts: {dict(sorted(STAT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pmrsx_* actors from the previous run; "
        "the boardwalk's south rail still crosses each gangway plate (PC opens a gate at each)")
    return built > 0


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PMRSX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
