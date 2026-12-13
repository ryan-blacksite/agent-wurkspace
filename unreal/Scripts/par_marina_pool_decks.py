"""786. par_marina_pool_decks (prefix pmpdx_, folder City/Paradise/MarinaPoolDecks).

SWARM.md table row 786, word for word:
    "Marina pool decks: a pool deck on the marina edge with loungers, cabanas and a bar
    looking at the yachts | pmpdx_ | City/Paradise/MarinaPoolDecks |  | open"

Governing text (SWARM.md): the Dec 13 utopia rule at the top of the file ("the city is a
utopia, a virtual world to hang out in ... tons of places to hang out ... bars, pubs,
lounges ... pools ... loaded with places to hang out"), the "Passes on 712-751 and
paradise layer 7 (759-796, Dec 13)" section for 777-796 ("add-only hangouts ... own
prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, clear of every earlier job's pieces. Anything in
the bay stays clear of every boat lane"), the City build-out rules in RULES.md
(additions only, every spot checked with Scripts/city_clear.py) and the Outside-cleanup
look (whites, greys, glass, brushed and dark metal, no browns, real proportions).
No hide-not-delete actors are listed for this job: nothing is hidden, and the only actors
ever destroyed are this job's own pmpdx_* from a previous run.

What it builds and where: ONE floating pool deck ("MARINA LIDO", invented name) on open
bay water off the marina's south-east edge, south of job 636's boardwalk (x 7202..20900,
y 6600..7200, deck top -3700) and south of job 710's restaurant row (decks y 4800..6300),
looking north across them to job 29's finger piers and superyacht quay. Preferred centre
(16500, 2300), yaw 0, searched over a nudge grid at run time: a centre is used only when
its whole site box (deck, pool shaft, finger dock, mooring piles, palm crowns) passes
city_clear.Clearance(allow_water=True, own_prefix="pmpdx_"), misses the hard exclusion
rectangles below, traces through the water planes to a real seabed at the pile spots and
centre, and sits outside the River Walk keep-out (rw_keepout.py). First clear nudge wins,
is claimed whole after building, and if no nudge is clear the deck is skipped and logged.
The preferred site sits in open water south-east of the marina: clear of the marina core
(landing/walkway/fingers/quay y 5700..11800), the sunset deck (job 270), the boardwalk,
the restaurants and their tender fingers, pier 1 and its moored boats (y 1200..2300 west
of x 10900), the boat at (13000, 3500), the harbour water-taxi stop, party barge D,
islands B and C, barge A, the far-shore slab (x 22900) and the port search water
(job 61, y >= 11000), and far north of Ryan's tower view strip.

The deck (26 x 14 m pontoon, top z -3705, 45 cm over the water like city_marina's
floating decks, dark floats below the waterline, steel edge fascia, four mooring piles
run down to the traced seabed with wet bands, caps and rope lines to deck cleats):
- a sunken pool basin in the middle (15.4 x 6.8 m opening), built as deck strips round
  the shaft so the water is never buried in a solid slab: stone shaft walls, pale tiled
  floor on support beams, dark waterline tile band, white stone coping ring overhanging
  the water, open water (M_PLZ_Water) 16 cm below deck, three submerged entry steps at
  the west end with stainless handrails both sides, a stainless ladder with grab rails
  at the east end, and two underwater light lenses on the east wall;
- eight sun loungers (four north row facing the yachts, backs to the pool; four south
  row facing north across the pool) with stepped back slats, head pillows, folded towels
  and rolled towels, two canvas umbrellas a row between the lounger pairs, and side
  tables with lanterns at the east ends;
- two curtained cabanas (daybed, pillows, throw, side table and lantern, LED under the
  front roof edge) on the west deck, NW and SW corners, facing east over the pool;
- a bar at the west end facing east over the pool: granite counter with marble top,
  steel reveals and kick plate, foot rail on brackets, LED under the counter top, a back
  bar with a dark-glass mirror, two bottle shelves of lit bottles (translucent shells
  over glowing liquid cores), service bottles and glasses and an ice bucket on the
  counter, five stools with real foot rings, a slatted pergola with a batten, three
  pendant globes, and a lit "MARINA LIDO" sign panel under the front beam facing east;
- a towel bench with folded towel stacks, a deck shower with knob and drain, and two
  potted palms in round planters with uplights on the east deck;
- glass balustrade on the north edge (panels butted between steel posts in a bottom
  channel under a handrail, looking at the yachts), steel post-and-rail on the west,
  east and south edges (a gap in the south rail at the finger dock), festoon strands on
  slim posts along the north, west and east edges (the south edge is left open for the
  dock and the south umbrellas), a lit name sign facing south for arriving boats, and a
  boat finger dock off the south-east edge with rub strips, cleats, bollard lights and a
  boarding ladder down its east face to the bay water. Four warm shadowless point
  lights (bar pergola, pool, two cabanas). No people, no real brands, no browns.

Every piece is instanced (one ISM actor per part and material). Materials and meshes are
reused from the bay, street-life and storefront kits on main (every path verified under
unreal/Content/ on this branch and re-checked at run time before any pmpdx_ actor is
destroyed, so a missing asset leaves the old build intact); new flat materials only in
/Game/City/Paradise/MarinaPoolDecks (cushions, towel, rubber, float, rope, sign panel,
pool tile and floor, rail glass, bottle shells and liquids, drinking glass). Builders
reused under the pmpdx_ prefix (copied, as the other paradise scripts do, because those
scripts run main() on import): Batch/Frame/ism_actor, the bar stools, the octagonal
umbrella, the lantern, the palm planter and the festoon strands from hang_marina.py
(job 270); the floating pontoon deck/float/rub-strip look and 2 cm habits from
city_marina.py (job 29); the whole-site search, seabed trace, mooring piles and bollard
lights from par_marina_restaurants.py (job 710) and par_water_taxis.py (job 394); the
sunken basin with submerged steps from par_infinity_pools.py (job 630).

Run in the live editor (PC session only):
    py "Scripts/par_marina_pool_decks.py"
Log: par_marina_pool_decks.txt next to this script. Never saves. Safe to re-run: destroys
every pmpdx_* actor first, then rebuilds. Units are cm, z is up. Bay water z -3750,
floating deck top z -3705. Frame: +lx east, +ly north (toward the marina), yaw 0.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe, defines rw_keepout() only

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pmpdx_"
FOLDER = "City/Paradise/MarinaPoolDecks"
ASSETS = "/Game/City/Paradise/MarinaPoolDecks"
DECK_NAME = "MARINA LIDO"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top (city_marina)
MARGIN = 50.0                 # whole-site clearance margin, cm

# Deck and pool geometry in deck-frame cm (lx east, ly north, lz up from the deck top).
DECK_LX0, DECK_LX1, DECK_LY0, DECK_LY1 = -1300.0, 1300.0, -700.0, 700.0
POOL_LX0, POOL_LX1, POOL_LY0, POOL_LY1 = -550.0, 950.0, -340.0, 340.0   # the opening in the deck
FINGER_LX0, FINGER_LX1, FINGER_LY1 = 880.0, 1180.0, -1220.0            # boat finger off the south edge
# Whole-site box: piles at (+-1380, +-780) r18, finger tip ly -1220 with bollards and the
# east ladder at lx 1186, palm crowns inside ly 1150 / lx 1700, festoon and pergola tops
# under DECK+850. Carries every queued piece.
SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1 = -1700.0, 1700.0, -1350.0, 1150.0
SITE_Z0, SITE_Z1 = WZ - 1050.0, DECK + 850.0
PREF_X, PREF_Y = 16500.0, 2300.0
NUDGES = ((0.0, 0.0), (400.0, 0.0), (-400.0, 0.0), (0.0, 400.0), (0.0, -400.0),
          (800.0, 0.0), (-800.0, 0.0), (0.0, 800.0), (0.0, -800.0), (800.0, -400.0),
          (-800.0, 400.0), (1200.0, 0.0), (0.0, -1200.0), (800.0, 800.0), (-800.0, -800.0),
          (1600.0, -400.0), (-1200.0, -400.0))
# Hard exclusion rectangles (x0, x1, y0, y1): fixed neighbours this run must never touch.
EXCL_RECTS = (("boardwalk (job 636)", 7202.0, 20900.0, 6600.0, 7200.0),
              ("marina core (job 29)", 6750.0, 17404.0, 7780.0, 11800.0),
              ("sunset deck (job 270)", 17406.0, 19606.0, 7520.0, 8480.0),
              ("restaurant row decks, fingers and tenders (job 710)", 10000.0, 18900.0, 4050.0, 6350.0),
              ("pier 1, its boats and rail (bay)", 6300.0, 10900.0, 1200.0, 2300.0),
              ("pier 2, its boats and rail (bay)", 6300.0, 10100.0, -4600.0, -4000.0),
              ("water-taxi harbour stop (job 394)", 7300.0, 10000.0, 3900.0, 5400.0),
              ("moored boat at (13000, 3500) (bay)", 11800.0, 14200.0, 2550.0, 4450.0),
              ("far-shore east slab", 22900.0, 41100.0, -11100.0, 13100.0),
              ("port search water (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
              ("barge D footprint (job 372)", 18850.0, 21950.0, 4750.0, 6250.0),
              ("island B footprint (job 371)", 17250.0, 22750.0, -3500.0, 500.0),
              ("island C footprint (job 371)", 18750.0, 24250.0, 1500.0, 5500.0),
              ("barge A footprint (job 372)", 20400.0, 23600.0, 1800.0, 3200.0))

LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pmpdx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pmpdx_Steel", (0.45, 0.46, 0.47), 0.40, 0.85, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pmpdx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": (SF + "MI_SF_BlackMetal", "M_Pmpdx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Pmpdx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "stone": (SF + "MI_SF_PaleStone", "M_Pmpdx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "coping": ("/Game/Bay/MI_Bay_StoneWhite", "M_Pmpdx_Coping", (0.80, 0.80, 0.79), 0.45, 0.0, 0.0),
    "white": ("/Game/City/Plazas/M_PLZ_White", "M_Pmpdx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "marble": (LX + "M_Lifex_TableTop", "M_Pmpdx_TableTop", (0.72, 0.72, 0.70), 0.35, 0.0, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Pmpdx_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_Pmpdx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "glass_dark": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pmpdx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "pool_water": ("/Game/City/Plazas/M_PLZ_Water", "M_Pmpdx_PoolWater", (0.02, 0.16, 0.20), 0.08, 0.2, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Pmpdx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (LX + "M_Lifex_Wire", "M_Pmpdx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Pmpdx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Pmpdx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SF + "MI_SF_Amber", "M_Pmpdx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "soil": (LX + "M_Lifex_Soil", "M_Pmpdx_Soil", (0.020, 0.020, 0.020), 0.95, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Pmpdx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Pmpdx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    # new materials (nothing on main fits)
    "cushion_white": (None, "M_Pmpdx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Pmpdx_CushionCharcoal", (0.07, 0.075, 0.08), 0.90, 0.0, 0.0),
    "towel": (None, "M_Pmpdx_TowelCream", (0.82, 0.80, 0.74), 0.95, 0.0, 0.0),
    "pool_floor": (None, "M_Pmpdx_PoolFloor", (0.55, 0.62, 0.63), 0.40, 0.0, 0.0),
    "pool_tile": (None, "M_Pmpdx_PoolTile", (0.02, 0.10, 0.13), 0.25, 0.0, 0.0),
    "rubber": (None, "M_Pmpdx_Rubber", (0.015, 0.015, 0.016), 0.75, 0.0, 0.0),
    "float_dark": (None, "M_Pmpdx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "rope": (None, "M_Pmpdx_Rope", (0.45, 0.45, 0.44), 0.90, 0.0, 0.0),
    "sign_panel": (None, "M_Pmpdx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "liquid_amber": (None, "M_Pmpdx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pmpdx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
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
    print("[pmpdx] " + str(msg))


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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "flame", "liquid", "nav")
NO_SHADOW_KEYS = {"rail_glass", "bottle_body", "bottle_neck", "glass_clear", "pool_water", "glass_mirror"}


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
        """normal_deg is the outward normal's angle from local +x (so -ly toward the lane is -90)."""
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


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
    # translucent shells the flat spec cannot express: rail glass you can see the yachts
    # through, bottle bodies over the emissive liquid cores, and drinking glasses
    MAT["rail_glass"] = make_mat("M_Pmpdx_RailGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.18)
    MAT["bottle_amber"] = make_mat("M_Pmpdx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    MAT["bottle_green"] = make_mat("M_Pmpdx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    MAT["glass_clear"] = make_mat("M_Pmpdx_GlassClear", (0.75, 0.82, 0.85), 0.05, 0.0, 0.0, opacity=0.35)
    made += 4
    log(f"materials: {reused} reused from the bay, street-life and storefront kits, {made} made in {ASSETS}")
    return MAT


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            raise RuntimeError(f"mesh missing on main: {path} (needed for the palm planters)")
        G[key] = a
    log(f"meshes: {len(G)} loaded from the exterior and street-life kits")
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


def find_site(cx, cy):
    """First clear nudge for the whole pool-deck site, or None (skip and log, never forced)."""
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
            for (px, py) in ((nx - 1380.0, ny - 780.0), (nx + 1380.0, ny - 780.0),
                             (nx - 1380.0, ny + 780.0), (nx + 1380.0, ny + 780.0), (nx, ny)):
                z = trace_seabed(px, py)
                if z is None or z > WZ - 20.0:
                    refused = f"no open-water seabed at ({px:.0f}, {py:.0f}) (z {z})"
                    break
        if refused is not None:
            log(f"site at ({nx:.0f},{ny:.0f}): refused: {refused}")
            continue
        if CLEAR.is_clear(box[0], box[1], box[2], box[3], SITE_Z0, SITE_Z1,
                          margin=MARGIN, what=f"pool deck site ({nx:.0f},{ny:.0f})"):
            log(f"site: centre ({nx:.0f},{ny:.0f}) clear")
            return nx, ny
    log("site: no clear spot at any nudge; pool deck skipped")
    return None


# ------------------------------------------------------------------ furniture (hang_marina.py, under pmpdx_)
def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table: glass chimney, black base and cap, a warm candle inside."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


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
    for k in range(12):                                       # a real foot ring: 12 segments on spokes, not a solid disc
        a = math.radians(k * 30.0)
        g.box("stool_footring", M["stainless"], 15.0 * math.cos(a), 15.0 * math.sin(a), 21.2, 7.8, 2.0, 2.2,
              yaw=k * 30.0 + 90.0)
    for k in range(4):
        a = math.radians(k * 90.0)
        g.rod("stool_footring", M["stainless"], (0.0, 0.0, 21.2), (15.0 * math.cos(a), 15.0 * math.sin(a), 21.2), 1.6)
    g.cyl("stool_seat", M["cushion_char"], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_seatrim", M["darkmetal"], 0.0, 0.0, 60.0, 62.4, 21.5)


def umbrella(f, M, lx, ly, fabric, r=118.0, h=228.0):
    """A freestanding octagonal pool umbrella: granite base, aluminium pole, eight pitched
    canvas panels, ribs, a finial, a valance and warm bulbs under the ribs (hang_marina.py)."""
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_pole", M["stainless"], 0.0, 0.0, 2.0, h + 22.0, 2.4)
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
        g.rod("umbrella_rib", M["stainless"], (0.0, 0.0, h + 16.0), (rx * 0.97, ry * 0.97, h + 3.0), 1.2)
        g.rod("umbrella_rib", M["stainless"], (0.0, 0.0, h - 30.0), (rx * 0.5, ry * 0.5, h + 9.0), 1.0)
        g.ell("bulb", M["bulb"], rx * 0.62, ry * 0.62, h + 6.0, 2.6, 2.6, 3.4)
        g.cyl("bulb_socket", M["black"], rx * 0.62, ry * 0.62, h + 6.0, h + 10.0, 1.1)
    g.cyl("umbrella_finial", M["stainless"], 0.0, 0.0, h + 4.0 + apo * math.tan(math.radians(slope)),
          h + 12.0 + apo * math.tan(math.radians(slope)), 7.0)
    _apex = h + 4.0 + apo * math.tan(math.radians(slope))          # the cone's apex at the pole
    g.cyl("umbrella_vent", M[fabric], 0.0, 0.0, _apex + 0.3, _apex + 3.9, 20.0)
    g.cyl("umbrella_vent_cap", M["stainless"], 0.0, 0.0, _apex + 0.3 + 3.6, _apex + 4.9, 8.0)


def sun_lounger(f, M, lx, ly, face, cushion):
    """A resort sun lounger facing `face` (frame degrees): dark metal frame, flat cushion,
    a stepped three-slat backrest on side cheeks with a head pillow, a folded towel and a
    rolled towel at the feet. Local +lx is toward the feet, the head is at -lx."""
    g = f.sub(lx, ly, face)
    for sx in (-80.0, 80.0):                                    # legs on the deck
        for sy in (-30.0, 30.0):
            g.box("lounger_frame", M["darkmetal"], sx, sy, 7.0, 5.0, 5.0, 14.0)
    for sy in (-33.0, 33.0):                                    # side rails on the legs
        g.box("lounger_frame", M["darkmetal"], 0.0, sy, 17.0, 180.0, 6.0, 6.0)
    for sx in (-87.0, 87.0):                                    # end rails between the side rails
        g.box("lounger_frame", M["darkmetal"], sx, 0.0, 17.0, 6.0, 60.0, 6.0)
    g.box("lounger_frame", M["darkmetal"], 0.0, 0.0, 22.0, 176.0, 60.0, 4.0)      # bed panel on the rails
    g.box("lounger_cushion", M[cushion], 14.0, 0.0, 30.0, 148.0, 64.0, 12.0)      # flat cushion lx -60..88
    # stepped backrest: three cushion slats rising back from the head of the flat cushion,
    # carried on stepped side cheeks that stand on the side rails
    for sy in (-34.0, 34.0):
        g.box("lounger_frame", M["darkmetal"], -75.0, sy, 32.0, 34.0, 4.0, 24.0)   # cheek 1: z 20..44
        g.box("lounger_frame", M["darkmetal"], -85.0, sy, 52.0, 30.0, 4.0, 16.0)   # cheek 2: z 44..60
        g.box("lounger_frame", M["darkmetal"], -94.0, sy, 68.0, 28.0, 4.0, 16.0)   # cheek 3: z 60..76
    g.box("lounger_cushion", M[cushion], -75.0, 0.0, 40.0, 34.0, 64.0, 8.0)        # slat 1: lx -92..-58, z 36..44
    g.box("lounger_cushion", M[cushion], -85.0, 0.0, 56.0, 30.0, 64.0, 8.0)        # slat 2: lx -100..-70, z 52..60
    g.box("lounger_cushion", M[cushion], -94.0, 0.0, 72.0, 28.0, 64.0, 8.0)        # slat 3: lx -108..-80, z 68..76
    g.box("lounger_cushion", M["cushion_white"] if cushion != "cushion_white" else M["cushion_char"],
          -94.0, 0.0, 81.0, 20.0, 36.0, 10.0)                                      # head pillow on slat 3
    g.box("towel_flat", M["towel"], 30.0, 0.0, 37.25, 60.0, 36.0, 2.5)             # folded towel on the cushion
    g.tube("towel_roll", M["towel"], (78.0, -16.0, 42.0), (78.0, 16.0, 42.0), 6.0)  # rolled towel at the feet


def bottle_ly(f, M, lx, z, lys, phase):
    """Lit bottles along a line of constant lx: translucent body and neck over a glowing liquid."""
    for i, ly in enumerate(lys):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        body = M["bottle_amber"] if liq.endswith("amber") else M["bottle_green"]
        f.cyl("bottle_body", body, lx, ly, z, z + 20.0, 4.2)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.4)
        f.cyl("bottle_neck", body, lx, ly, z + 20.0, z + 28.0, 1.7)


def palm_planter(f, M, G, lx, ly, yaw):
    """A palm in the real round planter (street_life's lathe-turned mesh) with an in-deck uplight lens."""
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["stone"], lx, ly, 0.0, yaw=0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    count("palm_planters")


# ------------------------------------------------------------------ the deck, pool and dock
def build_deck_pool(f, M, cx, cy):
    """Pontoon deck strips round the pool shaft, fascia, floats, basin walls/floor/coping/
    water/steps/ladder/lights, the finger dock, mooring piles and ropes."""
    # deck strips round the pool opening (tops all at lz 0, edge to edge, no overlap)
    f.slab("deck_pave", M["deck"], DECK_LX0, POOL_LX0, DECK_LY0, DECK_LY1, -18.0, 0.0)          # west
    f.slab("deck_pave", M["deck"], POOL_LX1, DECK_LX1, DECK_LY0, DECK_LY1, -18.0, 0.0)          # east
    f.slab("deck_pave", M["deck"], POOL_LX0, POOL_LX1, POOL_LY1, DECK_LY1, -18.0, 0.0)          # north
    f.slab("deck_pave", M["deck"], POOL_LX0, POOL_LX1, DECK_LY0, POOL_LY0, -18.0, 0.0)          # south
    # dark steel fascia just outside the deck faces, below the top
    f.slab("deck_fascia", M["darkmetal"], DECK_LX0, DECK_LX1, DECK_LY1, DECK_LY1 + 3.0, -16.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_LX0, DECK_LX1, DECK_LY0 - 3.0, DECK_LY0, -16.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_LX1, DECK_LX1 + 3.0, DECK_LY0, DECK_LY1, -16.0, -2.0)
    f.slab("deck_fascia", M["darkmetal"], DECK_LX0 - 3.0, DECK_LX0, DECK_LY0, DECK_LY1, -16.0, -2.0)
    # pontoon floats under the north and south strips (waterline is lz -45)
    for sgn in (-1.0, 1.0):
        f.slab("deck_float", M["float_dark"], -1200.0, 1200.0, sgn * 380.0, sgn * 560.0, -115.0, -18.0)
    # pool floor on two support beams, shaft walls lining the opening
    f.slab("pool_floor", M["pool_floor"], POOL_LX0 - 60.0, POOL_LX1 + 60.0, POOL_LY0 - 60.0, POOL_LY1 + 60.0,
           -150.0, -138.0)
    for sgn in (-1.0, 1.0):
        f.slab("pool_beam", M["float_dark"], -450.0, 850.0, sgn * 170.0, sgn * 230.0, -165.0, -150.0)
    f.slab("pool_wall", M["pool_tile"], POOL_LX0, POOL_LX1, 308.0, POOL_LY1, -138.0, 0.0)        # north shaft wall
    f.slab("pool_wall", M["pool_tile"], POOL_LX0, POOL_LX1, POOL_LY0, -308.0, -138.0, 0.0)      # south
    f.slab("pool_wall", M["pool_tile"], POOL_LX0, -518.0, -308.0, 308.0, -138.0, 0.0)           # west
    f.slab("pool_wall", M["pool_tile"], 918.0, POOL_LX1, -308.0, 308.0, -138.0, 0.0)            # east
    # submerged entry steps at the west end, solid boxes rising from the pool floor
    f.slab("pool_step", M["pool_floor"], -518.0, -390.0, -260.0, 260.0, -138.0, -50.0)
    f.slab("pool_step", M["pool_floor"], -390.0, -262.0, -260.0, 260.0, -138.0, -84.0)
    f.slab("pool_step", M["pool_floor"], -262.0, -134.0, -260.0, 260.0, -138.0, -118.0)
    # waterline tile band just above the water surface, on the inner shaft faces
    f.slab("pool_tileband", M["pool_tile"], -518.0, 918.0, 304.0, 308.0, -16.0, 0.0)
    f.slab("pool_tileband", M["pool_tile"], -518.0, 918.0, -308.0, -304.0, -16.0, 0.0)
    f.slab("pool_tileband", M["pool_tile"], -518.0, -514.0, -304.0, 304.0, -16.0, 0.0)
    f.slab("pool_tileband", M["pool_tile"], 914.0, 918.0, -304.0, 304.0, -16.0, 0.0)
    # open water, top at lz -16 (16 cm below the deck, 22 cm below the coping top)
    f.slab("pool_water", M["pool_water"], -514.0, 914.0, -304.0, 304.0, -20.0, -16.0)
    # coping ring on the deck top, overhanging the opening by 10 cm on every side
    f.slab("pool_coping", M["coping"], POOL_LX0 - 90.0, POOL_LX1 + 90.0, 330.0, 470.0, 0.0, 6.0)
    f.slab("pool_coping", M["coping"], POOL_LX0 - 90.0, POOL_LX1 + 90.0, -470.0, -330.0, 0.0, 6.0)
    f.slab("pool_coping", M["coping"], -720.0, -540.0, -330.0, 330.0, 0.0, 6.0)
    f.slab("pool_coping", M["coping"], 940.0, 1120.0, -330.0, 330.0, 0.0, 6.0)
    # stainless handrails from the west coping down the entry steps, both sides (posts stand
    # on the coping and on the second tread, whose width is ly -260..260)
    for sgn in (-1.0, 1.0):
        f.cyl("pool_rail_post", M["stainless"], -565.0, sgn * 250.0, 6.0, 98.0, 2.2)
        f.tube("pool_rail", M["stainless"], (-565.0, sgn * 250.0, 92.0), (-320.0, sgn * 250.0, -30.0), 2.2)
        f.cyl("pool_rail_post", M["stainless"], -320.0, sgn * 250.0, -88.0, -30.0, 2.2)
    # stainless ladder at the east end: rails in the water, grab tubes over the coping
    for sgn in (-1.0, 1.0):
        f.cyl("pool_ladder_rail", M["stainless"], 912.0, sgn * 120.0, -138.0, 85.0, 2.2)
        f.tube("pool_ladder_grab", M["stainless"], (912.0, sgn * 120.0, 85.0), (1025.0, sgn * 120.0, 85.0), 2.2)
        f.cyl("pool_ladder_post", M["stainless"], 1025.0, sgn * 120.0, 6.0, 85.0, 2.2)
    for rz in (-35.0, -75.0, -115.0):
        f.tube("pool_ladder_rung", M["stainless"], (912.0, -120.0, rz), (912.0, 120.0, rz), 1.8)
    # underwater light lenses on the east shaft wall, clear of the ladder rails
    for ly0, ly1 in ((180.0, 260.0), (-260.0, -180.0)):
        f.slab("lens_pool", M["lens"], 910.0, 918.0, ly0, ly1, -74.0, -62.0)
    # boat finger dock off the south-east edge (north face 4 cm south of the main deck face,
    # 1 cm clear of the south fascia which stands proud of that face)
    f.slab("finger_deck", M["deck"], FINGER_LX0, FINGER_LX1, FINGER_LY1, DECK_LY0 - 4.0, -18.0, 0.0)
    f.slab("finger_float", M["float_dark"], 940.0, 1120.0, -1150.0, -770.0, -115.0, -18.0)
    f.slab("rub_strip", M["rubber"], FINGER_LX1, FINGER_LX1 + 4.0, -1150.0, -770.0, -28.0, -8.0)
    f.slab("rub_strip", M["rubber"], FINGER_LX0 - 4.0, FINGER_LX0, -1150.0, -770.0, -28.0, -8.0)
    for ly in (-850.0, -1100.0):                                   # cleats on the finger deck edges
        f.slab("dock_cleat", M["steel"], FINGER_LX1 - 28.0, FINGER_LX1 - 8.0, ly - 10.0, ly + 10.0, 0.0, 7.0)
        f.slab("dock_cleat", M["steel"], FINGER_LX0 + 8.0, FINGER_LX0 + 28.0, ly - 10.0, ly + 10.0, 0.0, 7.0)
    for bx in (900.0, 1160.0):                                     # bollard lights at the finger tip
        f.cyl("bollard_body", M["darkmetal"], bx, -1180.0, 0.0, 62.0, 8.0)
        f.cyl("bollard_band", M["lens"], bx, -1180.0, 62.0, 70.0, 7.5)
        f.cyl("bollard_cap", M["darkmetal"], bx, -1180.0, 70.0, 75.0, 9.0)
    for sgn in (-1.0, 1.0):                                        # boarding ladder down the finger's east face,
        f.cyl("dock_ladder_rail", M["stainless"], FINGER_LX1 + 6.0, -950.0 + sgn * 25.0, -130.0, 55.0, 2.0)  # rails tangent to the rub strip face
    for rz in (-30.0, -70.0, -110.0):
        f.tube("dock_ladder_rung", M["stainless"], (FINGER_LX1 + 6.0, -975.0, rz),
               (FINGER_LX1 + 6.0, -925.0, rz), 1.6)
    # mooring piles at the four corners, run down to the traced seabed, with rope lines
    for px, py in ((-1380.0, -780.0), (1380.0, -780.0), (-1380.0, 780.0), (1380.0, 780.0)):
        wx, wy = f.w(px, py)
        seabed = trace_seabed(wx, wy)
        if seabed is None or seabed > WZ - 20.0:
            log(f"  mooring pile at local ({px:.0f},{py:.0f}) skipped: no seabed (z {seabed})")
            continue
        zb = seabed - DECK - 20.0                                  # buried 20 cm into the seabed
        f.cyl("mooring_pile", M["steel"], px, py, zb, 55.0, 18.0)
        f.cyl("pile_wetband", M["float_dark"], px, py, -60.0, -30.0, 19.0)   # waterline band (water at -45)
        f.cyl("pile_cap", M["darkmetal"], px, py, 55.0, 63.0, 22.0)
        # cleat inset from the deck corner; the rope line passes under the side rails and
        # clear of the corner posts (checked against the rail post stations)
        cxp, cyp = (1210.0 if px > 0 else -1210.0), (520.0 if py > 0 else -520.0)
        f.slab("dock_cleat", M["steel"], cxp - 12.0, cxp + 12.0, cyp - 5.0, cyp + 5.0, 0.0, 8.0)
        f.rod("mooring_line", M["rope"], (px, py, 50.0), (cxp, cyp, 10.0), 2.5)
        count("mooring_piles")
    count("pool_decks")
    log(f"deck and pool: pontoon {DECK_LX1 - DECK_LX0:.0f} x {DECK_LY1 - DECK_LY0:.0f} cm at ({cx:.0f},{cy:.0f}), "
        f"pool opening {POOL_LX1 - POOL_LX0:.0f} x {POOL_LY1 - POOL_LY0:.0f} cm, water top {DECK - 16:.0f}, "
        f"finger dock south-east")


def build_rails(f, M):
    """Glass balustrade on the north edge (panels butted between posts), steel post-and-rail
    on the west, east and south edges with a gap in the south rail at the finger dock."""
    # corner posts (square, shared by both edges at each corner)
    for px, py in ((-1294.0, -694.0), (1294.0, -694.0), (-1294.0, 694.0), (1294.0, 694.0)):
        f.box("rail_corner_post", M["darkmetal"], px, py, 50.0, 6.0, 6.0, 100.0)
    # north glass: 14 bays between 15 posts, channel + panel + handrail segments butt the posts
    n = 14
    xs = [-1294.0 + i * (2588.0 / n) for i in range(n + 1)]
    for px in xs[1:-1]:
        f.box("rail_post", M["darkmetal"], px, 694.0, 50.0, 6.0, 6.0, 100.0)
    for a, b in zip(xs, xs[1:]):
        cmid, span = (a + b) / 2.0, (b - a) - 6.0
        f.box("rail_channel", M["darkmetal"], cmid, 694.0, 7.0, span, 8.0, 14.0)
        f.box("rail_glass", M["rail_glass"], cmid, 694.0, 53.0, span, 4.0, 78.0)
        f.box("rail_top", M["stainless"], cmid, 694.0, 96.0, span, 10.0, 8.0)
    # west and east steel rails: intermediate round posts, two rails between the corner posts
    for sx in (-1294.0, 1294.0):
        for i in range(1, n):
            f.cyl("rail_post_r", M["stainless"], sx, -694.0 + i * (1388.0 / n), 0.0, 100.0, 3.5)
        for hz in (56.5, 96.5):
            f.box("rail", M["stainless"], sx, 0.0, hz, 5.0, 1382.0, 5.0)      # ly -691..691, between corner posts
    # south steel rails: intermediate posts (none in the finger-dock gap), rails in two segments
    for i in range(1, n):
        px = -1294.0 + i * (2588.0 / n)
        if 860.0 < px < 1200.0:
            continue                                  # the gap in the south rail at the finger dock
        f.cyl("rail_post_r", M["stainless"], px, -694.0, 0.0, 100.0, 3.5)
    for hz in (56.5, 96.5):
        f.box("rail", M["stainless"], (-1291.0 + 870.0) / 2.0, -694.0, hz, 870.0 + 1291.0, 5.0, 5.0)
        f.box("rail", M["stainless"], (1190.0 + 1291.0) / 2.0, -694.0, hz, 1291.0 - 1190.0, 5.0, 5.0)
    count("rail_bays", n)


def festoon_post(f, M, lx, ly):
    f.cyl("festoon_base", M["darkmetal"], lx, ly, 0.0, 2.5, 12.0)
    f.cyl("festoon_post", M["black"], lx, ly, 2.5, 260.0, 2.3)
    f.ell("festoon_cap", M["black"], lx, ly, 261.0, 3.2, 3.2, 3.2)


def strand(b, M, f, a, bb, top=258.0):
    """One sagging festoon strand between two frame-local posts (lx, ly) at height top."""
    ax, ay = f.w(*a)
    bx, by = f.w(*bb)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 16 if span > 2000.0 else 8
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


def build_bar(f, M):
    """The west-end bar facing east over the pool: counter, back bar with lit bottles,
    five stools, a slatted pergola with pendants, and the lit name sign facing east."""
    # counter: granite body, marble top with overhang, steel reveals, kick plate, foot rail
    f.slab("bar_counter", M["granite"], -1040.0, -985.0, -210.0, 210.0, 0.0, 108.0)
    f.slab("bar_counter_top", M["marble"], -1055.0, -970.0, -225.0, 225.0, 108.0, 112.0)
    f.slab("bar_kick", M["darkmetal"], -988.0, -985.0, -210.0, 210.0, 0.0, 12.0)
    for ly in range(-180, 181, 60):
        f.slab("bar_reveal", M["stainless"], -988.0, -985.0, float(ly) - 1.5, float(ly) + 1.5, 14.0, 98.0)
    f.box("bar_led", M["led"], -972.0, 0.0, 106.0, 4.0, 420.0, 4.0)        # under the top's front edge
    f.tube("bar_footrail", M["stainless"], (-945.0, -190.0, 28.0), (-945.0, 190.0, 28.0), 2.0)
    for ly in (-150.0, 0.0, 150.0):
        f.slab("bar_footrail_arm", M["stainless"], -985.0, -945.0, ly - 1.5, ly + 1.5, 25.0, 31.0)
    # decor on the counter top (top surface z 112)
    bottle_ly(f, M, -1035.0, 112.0, [float(v) for v in range(-180, 181, 45)], 1)
    for ly in (-130.0, -50.0, 30.0, 110.0):
        f.cyl("glass_clear", M["glass_clear"], -995.0, ly, 112.0, 121.0, 3.0)
    f.cyl("ice_bucket", M["stainless"], -1015.0, 165.0, 112.0, 134.0, 11.0)
    f.cyl("ice_bucket_rim", M["stainless"], -1015.0, 165.0, 134.0, 137.0, 12.0)
    f.cyl("bottle_body", M["bottle_amber"], -1015.0, 165.0, 130.0, 152.0, 4.0)
    f.cyl("liquid_fill", M["liquid_amber"], -1015.0, 165.0, 131.0, 146.0, 3.3)
    f.cyl("bottle_neck", M["bottle_amber"], -1015.0, 165.0, 152.0, 161.0, 1.6)
    # back bar: cabinet, marble top, dark mirror, posts, two shelves with lit bottles
    f.slab("bar_backcab", M["granite"], -1280.0, -1230.0, -210.0, 210.0, 0.0, 104.0)
    f.slab("bar_backtop", M["marble"], -1290.0, -1220.0, -220.0, 220.0, 104.0, 108.0)
    f.slab("glass_mirror", M["glass_dark"], -1236.0, -1230.0, -200.0, 200.0, 108.0, 221.0)
    for sgn in (-1.0, 1.0):
        f.slab("bar_shelfpost", M["darkmetal"], -1234.0, -1228.0, sgn * 200.0, sgn * 206.0, 108.0, 221.0)
    for z in (140.0, 182.0):
        f.slab("bar_shelf", M["granite"], -1230.0, -1204.0, -200.0, 200.0, z, z + 3.0)
        f.slab("bar_shelf_led", M["led"], -1207.0, -1204.0, -200.0, 200.0, z - 3.0, z)   # strip under the shelf front
    bottle_ly(f, M, -1217.0, 143.0, [float(v) for v in range(-180, 181, 30)], 0)
    bottle_ly(f, M, -1217.0, 185.0, [float(v) for v in range(-180, 181, 30)], 1)
    # five stools on the pool side of the counter
    for ly in (-160.0, -80.0, 0.0, 80.0, 160.0):
        bar_stool(f, M, -925.0, ly)
    # slatted pergola: four posts, side and front beams, slats, a batten under the slats
    for px in (-1210.0, -910.0):
        for py in (-235.0, 235.0):
            f.box("bar_post", M["stone"], px, py, 137.0, 9.0, 9.0, 274.0)
    for py in (-235.0, 235.0):
        f.box("bar_beam", M["stone"], -1060.0, py, 279.0, 310.0, 9.0, 10.0)
    f.box("bar_beam_front", M["stone"], -910.0, 0.0, 279.0, 10.0, 461.0, 10.0)
    ly = -238.0
    while ly <= 238.0:
        f.box("bar_slat", M["stone"], -1060.0, ly, 287.0, 320.0, 12.0, 6.0)
        ly += 28.0
    f.box("bar_batten", M["stone"], -1010.0, 0.0, 281.0, 8.0, 461.0, 6.0)   # ends butt the side beams' inner faces
    # pendant globes over the counter, hanging from the batten
    for ly in (-130.0, 0.0, 130.0):
        f.cyl("bar_pendant_wire", M["black"], -1010.0, ly, 222.0, 278.0, 1.2)
        f.cyl("bar_pendant_cap", M["black"], -1010.0, ly, 218.0, 224.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], -1010.0, ly, 210.0, 7.0, 7.0, 8.0)
    # lit name panel under the front beam, facing east over the pool, with a top LED strip
    f.slab("sign_panel", M["sign_panel"], -912.0, -906.0, -150.0, 150.0, 228.0, 274.0)
    f.slab("sign_led", M["led"], -906.0, -903.0, -150.0, 150.0, 270.0, 274.0)
    f.text("bar_sign", DECK_NAME, -904.0, 0.0, 251.0, 0.0, 16.0, WHITE_TEXT)
    wx, wy = f.w(-1010.0, 0.0)
    LIGHT_Q.append(("bar_pergola", wx, wy, f.oz + 235.0, 900.0, 1300.0))
    count("bars")


def cabana(f, M, cx, cy):
    """A curtained daybed cabana facing east (+lx): four posts, a fascia roof slab with an
    LED under the front edge, fabric back and side curtains, a daybed with pillows and a
    throw, and a side table with a lantern."""
    for dx in (-190.0, 190.0):
        for dy in (-140.0, 140.0):
            f.box("cabana_post", M["stone"], cx + dx, cy + dy, 120.0, 7.0, 7.0, 240.0)
    f.slab("cabana_roof", M["white"], cx - 215.0, cx + 215.0, cy - 165.0, cy + 165.0, 240.0, 248.0)
    f.slab("cabana_fascia", M["darkmetal"], cx + 212.0, cx + 218.0, cy - 165.0, cy + 165.0, 232.0, 240.0)
    f.slab("cabana_fascia", M["darkmetal"], cx - 218.0, cx - 212.0, cy - 165.0, cy + 165.0, 232.0, 240.0)
    f.slab("cabana_fascia", M["darkmetal"], cx - 212.0, cx + 212.0, cy + 162.0, cy + 168.0, 232.0, 240.0)
    f.slab("cabana_fascia", M["darkmetal"], cx - 212.0, cx + 212.0, cy - 168.0, cy - 162.0, 232.0, 240.0)
    f.slab("cabana_led", M["led"], cx + 206.0, cx + 210.0, cy - 150.0, cy + 150.0, 236.0, 240.0)
    # fabric curtains in separate hanging panels (west back in three, each side in two,
    # front open), hems along their bottom edges
    for ly0, ly1 in ((-136.0, -48.0), (-44.0, 44.0), (48.0, 136.0)):
        f.slab("cabana_curtain", M["canvas_navy"], cx - 188.0, cx - 184.0, cy + ly0, cy + ly1, 60.0, 240.0)
    for sgn in (-1.0, 1.0):
        for lx0, lx1 in ((-186.5, -70.0), (-62.0, 60.0)):
            f.slab("cabana_curtain", M["canvas_navy"], cx + lx0, cx + lx1, cy + sgn * 136.0, cy + sgn * 140.0, 60.0, 240.0)
    f.slab("cabana_hem", M["darkmetal"], cx - 188.0, cx - 182.0, cy - 136.0, cy + 136.0, 54.0, 60.0)
    for sgn in (-1.0, 1.0):
        f.slab("cabana_hem", M["darkmetal"], cx - 186.5, cx + 60.0, cy + sgn * 136.0, cy + sgn * 140.0, 54.0, 60.0)
    # daybed: legs, frame, mattress, two pillows at the head (west), a throw at the feet
    for dx in (-150.0, 50.0):
        for dy in (-45.0, 45.0):
            f.box("daybed_leg", M["darkmetal"], cx + dx, cy + dy, 9.0, 5.0, 5.0, 18.0)
    f.slab("daybed_frame", M["darkmetal"], cx - 160.0, cx + 60.0, cy - 55.0, cy + 55.0, 18.0, 26.0)
    f.slab("daybed_mattress", M["cushion_white"], cx - 155.0, cx + 55.0, cy - 50.0, cy + 50.0, 26.0, 40.0)
    for sgn in (-1.0, 1.0):
        f.slab("daybed_pillow", M["canvas_navy"], cx - 150.0, cx - 105.0, cy + sgn * 8.0, cy + sgn * 46.0, 40.0, 52.0)
    f.slab("daybed_throw", M["canvas_cream"], cx - 20.0, cx + 50.0, cy - 50.0, cy + 50.0, 40.0, 43.0)
    # side table with a lantern, east of the daybed inside the cabana
    f.cyl("table_top", M["marble"], cx + 135.0, cy, 44.0, 47.0, 24.0)
    f.cyl("table_frame", M["darkmetal"], cx + 135.0, cy, 2.0, 44.0, 2.8)
    f.cyl("table_frame", M["darkmetal"], cx + 135.0, cy, 0.0, 2.0, 20.0)
    lantern(f, M, cx + 135.0, cy, 47.0)
    count("cabanas")


def build_east_deck(f, M, G):
    """East deck dressing: towel bench with folded stacks, a deck shower, two side tables
    with lanterns (between the east loungers and the palms) and the palm planters."""
    f.slab("towel_bench", M["stone"], 1120.0, 1240.0, -260.0, 260.0, 0.0, 42.0)
    f.slab("towel_bench_top", M["coping"], 1112.0, 1248.0, -268.0, 268.0, 42.0, 48.0)
    for ly in (-170.0, 0.0, 170.0):
        f.slab("towel_stack", M["towel"], 1145.0, 1215.0, ly - 45.0, ly + 45.0, 48.0, 58.0)
        f.slab("towel_stack", M["cushion_white"], 1155.0, 1205.0, ly - 38.0, ly + 38.0, 58.0, 66.0)
    # deck shower in the south-east corner: pipe, arm, head, knob and drain
    f.cyl("shower_pipe", M["stainless"], 1150.0, -500.0, 0.0, 208.0, 3.0)
    f.tube("shower_arm", M["stainless"], (1150.0, -500.0, 204.0), (1150.0, -418.0, 204.0), 2.5)
    f.cyl("shower_head", M["stainless"], 1150.0, -415.0, 194.0, 204.0, 9.0)
    f.slab("shower_knob", M["darkmetal"], 1140.0, 1147.0, -508.0, -496.0, 98.0, 112.0)
    f.cyl("shower_drain", M["darkmetal"], 1150.0, -460.0, 0.0, 1.0, 14.0)
    palm_planter(f, M, G, 1130.0, 580.0, 40.0)
    palm_planter(f, M, G, 1130.0, -580.0, 200.0)
    for ly in (575.0, -575.0):
        side_table(f, M, 1000.0, ly)
        lantern(f, M, 1000.0, ly, 47.0)


def build_entry_sign(f, M):
    """Lit name sign on the south edge facing arriving boats, in the gap between the
    south loungers at lx 480 and 880, west of the finger dock."""
    for px in (610.0, 730.0):
        f.box("entry_post", M["darkmetal"], px, -675.5, 99.0, 5.0, 5.0, 198.0)
        f.cyl("entry_base", M["darkmetal"], px, -675.5, 0.0, 3.0, 11.0)
    f.slab("entry_panel", M["sign_panel"], 595.0, 745.0, -682.0, -678.0, 152.0, 198.0)
    f.slab("entry_led", M["led"], 610.0, 730.0, -683.0, -681.0, 146.0, 152.0)
    f.text("entry_sign", DECK_NAME, 670.0, -684.0, 175.0, -90.0, 13.0, WHITE_TEXT)
    count("signs")


# ------------------------------------------------------------------ the one pool deck
def build_pool_deck(b, M, G, cx, cy):
    f = Frame(b, cx, cy, DECK, 0.0)
    build_deck_pool(f, M, cx, cy)
    build_rails(f, M)
    # loungers: north row facing the yachts, south row facing north across the pool
    for i, lx in enumerate((-320.0, 80.0, 480.0, 880.0)):
        sun_lounger(f, M, lx, 575.0, 90.0, "cushion_white" if i % 2 == 0 else "cushion_char")
        sun_lounger(f, M, lx, -575.0, 90.0, "cushion_char" if i % 2 == 0 else "cushion_white")
    count("loungers", 8)
    # umbrellas between the lounger pairs, cream on the north row, navy on the south;
    # the north pair sits 30 cm south of the lounger centres so their valances
    # (northmost ly 664) stay clear of the festoon strand at ly 675
    umbrella(f, M, -120.0, 545.0, "canvas_cream")
    umbrella(f, M, 280.0, 545.0, "canvas_cream")
    umbrella(f, M, -120.0, -575.0, "canvas_navy")
    umbrella(f, M, 280.0, -575.0, "canvas_navy")
    count("umbrellas", 4)
    cabana(f, M, -950.0, 470.0)
    cabana(f, M, -950.0, -470.0)
    build_bar(f, M)
    build_east_deck(f, M, G)
    build_entry_sign(f, M)
    # festoon posts at the four corners (inside the rails) and strands north, west, east;
    # the north strand runs at ly 675, inboard of the glass handrail (ly 689..699), clear
    # of the cabana roofs (ly <= 635) and the north umbrellas' valances (ly <= 664); the
    # south edge stays open for the finger dock and the south umbrellas
    for px, py in ((-1240.0, 675.0), (1240.0, 675.0), (-1240.0, -620.0), (1240.0, -620.0)):
        festoon_post(f, M, px, py)
    strand(b, M, f, (-1240.0, 675.0), (1240.0, 675.0))
    strand(b, M, f, (-1240.0, -620.0), (-1240.0, 675.0))
    strand(b, M, f, (1240.0, -620.0), (1240.0, 675.0))
    count("string_strands", 3)
    # night lights: pool centre and the two cabanas (the bar adds its own)
    wx, wy = f.w(200.0, 0.0)
    LIGHT_Q.append(("pool_centre", wx, wy, f.oz + 250.0, 700.0, 1600.0))
    for tag, ly in (("cabana_n", 470.0), ("cabana_s", -470.0)):
        wx, wy = f.w(-950.0, ly)
        LIGHT_Q.append((tag, wx, wy, f.oz + 200.0, 500.0, 900.0))
    log(f"{DECK_NAME}: built at centre ({cx:.0f},{cy:.0f}), deck top {DECK:.0f}, "
        f"pool lx -550..950 ly -340..340, bar west, cabanas NW/SW, finger dock south-east")


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    log(f"par_marina_pool_decks: start (prefix {P}, folder {FOLDER})")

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

    spot = find_site(PREF_X, PREF_Y)
    built = 0
    b = Batch()
    if spot is not None:
        build_pool_deck(b, MAT, G, spot[0], spot[1])
        CLEAR.claim(spot[0] + SITE_LX0, spot[0] + SITE_LX1, spot[1] + SITE_LY0, spot[1] + SITE_LY1,
                    SITE_Z0, SITE_Z1)
        built = 1
    else:
        log("par_marina_pool_decks: NO clear site at any nudge; nothing built")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"par_marina_pool_decks: done: {built} of 1 pool decks, "
        f"{STAT.get('instances', 0)} instances in {STAT.get('ism_actors', 0)} ISM actors, "
        f"{STAT.get('texts', 0)} texts, {STAT.get('lights', 0)} lights, "
        f"{CLEAR.skipped} is_clear refusals")
    log(f"counts: {dict(sorted(STAT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pmpdx_* actors from the previous run; "
        "the deck is reached by its finger dock only")
    return built > 0


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PMPDX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    try:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(_lp, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
