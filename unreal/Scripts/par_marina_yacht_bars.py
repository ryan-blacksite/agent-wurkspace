"""907. par_marina_yacht_bars (prefix pmybx_, folder City/Paradise/YachtBars).

Job (unreal/Jobs/SWARM.md, table row 907, word for word): "Yacht club bars on the marina: a
white clubhouse with a terrace bar, flags and a dock lounge | pmybx_ |
City/Paradise/YachtBars | | open".

Governing section (SWARM.md, "Passes on 835-876 and paradise layer 10 (881-917, Dec 13)"),
word for word in short: "898-917 are add-only hangouts for every family, with the same rules
as 739-758: own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass holds.
No final pass." The Dec 13 utopia rule at the top of SWARM.md also governs: this city is a
virtual world loaded with places to hang out (bars, lounges, rooftop views), added on top of
what is built, never replacing it. The City build-out rules (RULES.md) and the Outside
cleanup look (whites, light/mid greys, glass, brushed and dark metal, no browns, real
proportions, invented names) apply throughout.

What it builds (ONE yacht-club bar complex, checked and claimed whole, skipped and logged
when no clear spot is found): a floating club pontoon in open bay water off the south shore
of the Marina pad (jobs 45-47, the pad across the north side of the bay whose waterfront
walk carries job 47's yacht berths), reached by tender the way jobs 29, 270, 372, 557 and
710 already float theirs:
- Main pontoon 28 x 13 m, top z -3705 (45 cm over the water, city_marina's floating level),
  in four segments with 2 cm expansion gaps, dark floats below the waterline, a black rub
  strake on the long faces and warm LED lines under both deck edges, four steel mooring
  piles run down to the traced seabed with wet bands, collars and caps, deck bollards with
  rope lines to the piles, steel tube railings (posts plus top and mid tubes) round every
  edge with boarding gaps in the south rail opposite each tender and at the finger dock.
- White clubhouse at the north-west end (8 x 6 m, one storey): pale stone plinth, white
  corner piers, dark-metal mullions and full-height translucent glass on the south, west,
  north and east faces with glazed doors on the south and east faces, a white frieze and a
  dark shadow band, and a deep-overhang white roof slab with a dark fascia, a lit cove
  under the overhang and a finished roof (membrane, HVAC box with grille slats and fan,
  vent stack, hatch). Inside, seen through the glass: an interior bar along the north wall
  with back-bar shelves and lit bottles, stools and pendants, two sofas facing across a
  coffee table, a dining table for four, a chart-roll rack and a corner planter. The
  club's name, SUNWARD YACHT CLUB (invented), is on a lit panel hung under the roof's
  south overhang, facing the deck, the tenders and arriving boats. A burgee mast stands on
  the roof: a white mast with collar rings, a yard arm with four signal flags, a
  navy-and-white stepped burgee flying east from the masthead, a halyard and a floodlight.
- Terrace bar on a raised stone platform (top 18 cm over the main deck, stepped up on the
  south, east and west edges) between the clubhouse and the east lounge deck: a granite counter
  running north-south with a marble top, steel reveals, a foot rail on brackets and an LED
  line, a back bar with two bottle shelves over a dark-glass mirror and lit bottles, five
  stools, a slatted stone pergola with pendants and a lit TERRACE BAR sign on its front
  beam facing east over the lounge deck, plus an umbrella table for four on the platform's
  south-west corner.
- Dock lounge on a finger pontoon off the south-east edge (6 x 6 m, top 3 cm below the main
  deck, dark floats, rub strakes, two traced-seabed piles): two sofas facing each other
  across a fire pit with side tables and lanterns, bollard lights, a boarding ladder down
  the east face to the bay water with grab rails, cleats for visiting boats, two 5.2 m
  white flagpoles at its south corners flying navy/white/teal ensigns east, festoon strands
  from the pole heads to posts at the finger root, and a lit DOCK LOUNGE sign facing south
  for arriving boats.
- East lounge deck: a lounge-chair pair facing south over the water with a side table, an
  umbrella table for four, a long stone planter with shrubs and flowers along the north
  rail, potted palms in round planters with uplights at the north-east corner and the
  south-west deck, deck bollard lights, and a life-ring cabinet (glass front, red cross
  inside) against the west rail.
- Two club tenders tied at the floats along the south face, 30 cm off the deck on fenders:
  lofted bay-kit hulls (reused, job 1's meshes) with a grey sole, console with a raked
  glass screen, bench seats, a bow sunpad, an outboard motor, cleats, bow rails, port/
  starboard navigation lights (red to +y/port, green to -y/starboard, as fix 165 corrected
  out_ship) and a stern flag; bow and stern mooring lines run from their cleats to deck
  cleats on the pontoon edge. Warm shadowless point lights: clubroom, terrace bar, dock
  lounge, east deck and clubhouse terrace (5 total).

Where: preferred centre (2000, 19200), yaw 0, in the open water of the bay's north-west
basin (city_clear WATER_B) just south of the Marina pad's south shore (slab edge y 24000,
the far-shore north exclusion starts at y 22900), north of job 398's quiet-cove dining deck
B (2500, 9500), west and south-west of job 394's North Basin water-taxi stop (7800, 16000)
and its lounge (job 705), south of job 47's pad harbour walk and berths, clear of job 29's
marina core, job 270's sunset deck, job 557's yacht-club pontoon (21200, 8000) and job 61's
port search water (x 9000..25000, y >= 11000). The whole site box (deck, piles, finger
dock, flagpoles, tenders, masthead) is searched at run time over a nudge grid like
par_water_taxis.py's: every candidate must pass the River Walk keep-out (rw_keepout.py) at
its corners and centre, miss the port search water, the far-shore slabs, the east pad slab,
the marina core, job 270's sunset deck and job 557's pontoon rectangles, trace to open
water at nine points (seabed below the waterline, the water planes ignored) and pass
city_clear.Clearance(own_prefix="pmybx_", allow_water=True) -- so every earlier job's real
pieces (bxnl_ berths and harbour walk, pwtx_/pwtsx_ North Basin stop, pwdx_ cove deck,
boatd_ moored boats ...) block at their actual positions. First clear candidate wins and is
claimed whole; if none is clear the script logs it and builds nothing.

Safety: the only actors ever destroyed are pmybx_* from an earlier run of this script.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job (its section lists no hide-not-delete actors). Every piece stands on the floating
deck (traced water level, deck top -3705) or floats on the water. Materials and meshes
are reused from the bay, street-life and storefront kits on main (every path checked
under unreal/Content/ on this branch) and loaded before anything is destroyed; new flat
materials only in /Game/City/Paradise/YachtBars. No browns anywhere (ropes and soil are
neutral greys, cushions white/charcoal/navy). No people, no real brands.

Builders reused under the pmybx_ prefix (copied, as the other paradise scripts do,
because those scripts run main() on import): Batch/Frame/ism_actor, the furniture
(bistro chairs, tables, umbrella, lounge chairs, sofas, stools, lanterns, fire pit), the
festoon strands, the bars and their bottles, the planters and palm planters, the glazed
fronts and sign patterns from par_yacht_club.py (job 557) and hang_marina.py (job 270);
the floating pontoon deck/float/rub-strip look and 2 cm expansion gaps from
city_marina.py (job 29); the lofted-hull tender with its console, benches, rails, fenders
and nav lights from par_water_taxis.py (job 394) via par_yacht_club.py; the whole-site
search, seabed trace and spot checks from par_water_taxis.py. Signs are lit panels with
TextRender actors just in front of the panel face, facing out.

Run in the live editor (PC session only):  py "Scripts/par_marina_yacht_bars.py"
Log: par_marina_yacht_bars.txt next to this script. Never saves. Safe to re-run: destroys
every pmybx_* actor first, then rebuilds.
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ), floating deck top
-3705. Frame: +lx east, +ly north (toward the Marina pad), yaw 0.
Model: Muse Ember 1.1 Free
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

P = "pmybx_"
FOLDER = "City/Paradise/YachtBars"
ASSETS = "/Game/City/Paradise/YachtBars"
CLUB_NAME = "SUNWARD YACHT CLUB"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top (city_marina)
MARGIN = 50.0                 # whole-site clearance margin, cm
PREF_X, PREF_Y = 2000.0, 19200.0
NUDGES = ((0.0, 0.0), (0.0, -700.0), (700.0, 0.0), (-700.0, 0.0), (0.0, 700.0),
          (-1400.0, 0.0), (1400.0, 0.0), (0.0, -1400.0), (700.0, -700.0), (-700.0, -700.0),
          (-700.0, 700.0), (0.0, 1400.0), (1400.0, -700.0), (-1400.0, -700.0))
# Whole-site box in club-frame coordinates: piles at (+-1520, +-730) and the finger piles
# at ly -1320, tenders to ly -895 (hull) / lx -1288 (outboard), ensign flies to lx 1402,
# burgee fly to lx -1040 on the roof mast. The box carries every piece the club queues.
SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1 = -1600.0, 1600.0, -1420.0, 800.0
SITE_Z0, SITE_Z1 = WZ - 250.0, DECK + 1100.0     # piles' foot to the masthead finial
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)       # port_entry island search (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)         # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)          # far-shore north slab (Marina pad) + margin
EAST_PAD = (23800.0, 41000.0, -10500.0, 12500.0)      # east pad slab (x 24000) + margin
MARINA_CORE = (6500.0, 17600.0, 5600.0, 12100.0)      # city_marina (job 29) footprint area
SUNSET_DECK = (17406.0, 19606.0, 7520.0, 8480.0)      # job 270's sunset deck (hang_marina)
YACHT557 = (19740.0, 22660.0, 7120.0, 8710.0)         # job 557's pontoon site box, preferred
# Tenders: deck-frame centres along the south face (deck edge ly -650, 30 cm fender gap).
TENDER_LX = (-950.0, -150.0)
TENDER_LY = -790.0
TEND_L, TEND_B = 620.0, 210.0
# Finger dock (dock lounge) geometry in deck-frame cm.
FING_LX0, FING_LX1, FING_LY0, FING_LY1, FING_DZ = 750.0, 1350.0, -1250.0, -652.0, -3.0

L = []
STAT = {}
TEXT_Q = []                 # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []           # the bay's water planes: seabed traces look through them
CLEAR = None
EMISSIVE = set()            # materials with an emissive term: their pieces cast no shadow
NO_SHADOW_MATS = set()      # translucent glass/bottle shells: no shadows either


def log(msg):
    L.append(str(msg))
    print("[pmybx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "glass", "flame", "flower", "liquid",
             "nav", "bottle", "mirror")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush.
    box() takes a centre z and full sizes; cyl() takes a centre z and a height
    (par_water_taxis' convention, so its tube() pitch math carries over unchanged)."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, t):
        self._add(key, mesh, mat, t)

    def flush(self):
        names = {}
        n = 0
        for (key, _mesh, mname), (mesh, mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            shadow = not (key.startswith(NO_SHADOW) or mat in EMISSIVE or mat in NO_SHADOW_MATS)
            ism_actor(label, mesh, mat, ts, shadow=shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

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
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, xform(x, y, self.oz + lz, self.yaw + yaw, pitch, s, sy, sz))

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def tube(self, key, mat, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz)): rails and ropes read
        as real tube instead of square bars (par_water_taxis' pitch convention)."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r, self.yaw + yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


# ------------------------------------------------------------------ materials
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
BD = "/Game/Bay/BoatsDetail/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pmybx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "deck_alt": (None, "M_Pmybx_DeckAlt", (0.51, 0.52, 0.53), 0.65, 0.0, 0.0),
    "float_dark": (None, "M_Pmybx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pmybx_Steel", (0.50, 0.51, 0.52), 0.35, 0.9, 0.0),
    "stainless": (BD + "M_Boatd_Stainless", "M_Pmybx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": (SF + "MI_SF_BlackMetal", "M_Pmybx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Pmybx_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "stone": (SF + "MI_SF_PaleStone", "M_Pmybx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "white": (None, "M_Pmybx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "navy": (None, "M_Pmybx_Navy", (0.04, 0.07, 0.13), 0.45, 0.1, 0.0),
    "teal": (None, "M_Pmybx_Teal", (0.03, 0.30, 0.32), 0.60, 0.0, 0.0),
    "composite": (None, "M_Pmybx_Composite", (0.36, 0.37, 0.38), 0.60, 0.0, 0.0),
    "glass_dark": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pmybx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Pmybx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Pmybx_WarmStrip", (1.0, 0.60, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Pmybx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SF + "MI_SF_Amber", "M_Pmybx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "wire": (LX + "M_Lifex_Wire", "M_Pmybx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Pmybx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Pmybx_PlanterStone", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_Pmybx_Soil", (0.020, 0.020, 0.020), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Pmybx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Pmybx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Pmybx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Pmybx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_sage": (LX + "M_Lifex_UmbSage", "M_Pmybx_CanvasSage", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "marble": (None, "M_Pmybx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "cushion_white": (None, "M_Pmybx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Pmybx_CushionCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "cushion_navy": (None, "M_Pmybx_CushionNavy", (0.05, 0.08, 0.14), 0.90, 0.0, 0.0),
    "flower_white": (LX + "M_Lifex_FlowerWhite", "M_Pmybx_FlowerWhite", (0.92, 0.90, 0.84), 0.7, 0.0, 0.0),
    "flower_gold": (LX + "M_Lifex_FlowerGold", "M_Pmybx_FlowerGold", (0.85, 0.62, 0.18), 0.7, 0.0, 0.0),
    "rubber": (None, "M_Pmybx_Rubber", (0.020, 0.020, 0.022), 0.80, 0.0, 0.0),
    "rope": (None, "M_Pmybx_Rope", (0.58, 0.58, 0.56), 0.95, 0.0, 0.0),
    "fender": ("/Game/Bay/M_Bay_BoatWhite", "M_Pmybx_FenderWhite", (0.78, 0.79, 0.80), 0.45, 0.0, 0.0),
    "boatwhite": ("/Game/Bay/M_Bay_BoatWhite", "M_Pmybx_BoatWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "sign_panel": (None, "M_Pmybx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "liquid_amber": (None, "M_Pmybx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pmybx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 1.2),
    "coal": (None, "M_Pmybx_Coal", (0.045, 0.045, 0.045), 0.9, 0.0, 0.0),
    "red": (None, "M_Pmybx_Red", (0.72, 0.07, 0.05), 0.50, 0.0, 0.3),
    "navred": (None, "M_Pmybx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pmybx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
    "gel_white": (BD + "M_Boatd_GelWhite", "M_Pmybx_GelWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "gel_grey": (BD + "M_Boatd_GelGrey", "M_Pmybx_GelGrey", (0.45, 0.47, 0.49), 0.35, 0.0, 0.0),
    "gel_navy": (BD + "M_Boatd_GelNavy", "M_Pmybx_GelNavy", (0.02, 0.05, 0.13), 0.25, 0.0, 0.0),
    "antifoul": (BD + "M_Boatd_Antifoul", "M_Pmybx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "boat_glass": (BD + "M_Boatd_Glass", "M_Pmybx_BoatGlass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "interior_floor": (SF + "MI_SF_InteriorFloor", "M_Pmybx_InteriorFloor", (0.46, 0.47, 0.48), 0.70, 0.0, 0.0),
}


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
    return m


def build_materials():
    M = {}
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
        M[key] = mat
    # translucent shells the flat spec cannot express: clubroom glass (so the interior
    # reads through it) and bottle bodies over the emissive liquid cores.
    M["club_glass"] = make_mat("M_Pmybx_ClubGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.22)
    M["bottle_amber"] = make_mat("M_Pmybx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    M["bottle_green"] = make_mat("M_Pmybx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    NO_SHADOW_MATS.update([M["club_glass"], M["bottle_amber"], M["bottle_green"]])
    made += 3
    log(f"materials: {reused} reused from the bay, street-life and storefront kits, {made} made in {ASSETS}")
    return M


MESH_PATHS = {
    "hull_bottom": BD + "SM_Boatd_HullBottom",
    "hull_stripe": BD + "SM_Boatd_HullStripe",
    "hull_top": BD + "SM_Boatd_HullTopsides",
    "hull_deck": BD + "SM_Boatd_HullDeck",
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": LX + "SM_Lifex_RoundPlanter",
    "leaf_a": LX + "SM_Lifex_LeafA",
    "leaf_b": LX + "SM_Lifex_LeafB",
}


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_marina_yacht_bars)")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh did not load: {path} (needed by par_marina_yacht_bars)")
        G[key] = sm
    log(f"meshes: {len(G)} loaded from the bay boats, exterior and street-life kits")
    return G


# ------------------------------------------------------------------ site checks (par_water_taxis)
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def trace_floor(x, y):
    """Seabed z at x, y traced down from just above the water with the water planes ignored."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ + 60.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE, unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def open_water(x0, x1, y0, y1, margin=200.0):
    """True when the whole footprint is over the bay's water and no traced ground rises
    above the waterline inside it (par_water_taxis' check, reused)."""
    inside = any(x0 >= r[0] + margin and x1 <= r[1] - margin and y0 >= r[2] + margin and y1 <= r[3] - margin
                 for r in CC.WATER)
    if not inside:
        return False, "footprint reaches past the bay's water edge"
    for dx in (x0, (x0 + x1) / 2.0, x1):
        for dy in (y0, (y0 + y1) / 2.0, y1):
            z = trace_floor(dx, dy)
            if z is not None and z > WZ - 10.0:
                return False, f"dry ground at ({dx:.0f},{dy:.0f}) z {z:.0f}"
    return True, "open water"


EXCL_RECT = (
    ("port search water (job 61)", PORT_EXCL),
    ("far-shore east slab", FAR_E),
    ("far-shore north slab / Marina pad", FAR_N),
    ("east pad slab", EAST_PAD),
    ("marina core (job 29)", MARINA_CORE),
    ("sunset deck (job 270)", SUNSET_DECK),
    ("yacht club pontoon (job 557, preferred site)", YACHT557),
)


def spot_ok(nx, ny, x0, x1, y0, y1):
    """River Walk keep-out, port search water, far-shore slabs, east pad, marina core,
    job 270's sunset deck and job 557's pontoon."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    for name, rect in EXCL_RECT:
        if rects_overlap(box, rect):
            return False, f"inside {name}"
    return True, "clear of the keep-out, the port, the far shore and the marina core"


def pile_bottom(f, lx, ly):
    """Relative z for a mooring pile's foot at this spot: 5 cm into the traced seabed,
    never shallower than 120 cm below the deck top."""
    wx, wy = f.w(lx, ly)
    z = trace_floor(wx, wy)
    if z is None:
        return -400.0
    return min(z - DECK - 5.0, -120.0)


# ------------------------------------------------------------------ furniture (hang_marina, under pmybx_)
def bistro_chair(f, M, lx, ly, face):
    """A black aluminium bistro chair with a woven seat and back; it faces `face`."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["darkmetal"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["darkmetal"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["cushion_char"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    g.slab("chair_frame", M["darkmetal"], -22.0, 22.0, -22.0, -20.0, 43.0, 47.0)
    g.slab("chair_frame", M["darkmetal"], -22.0, 22.0, 20.0, 22.0, 43.0, 47.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darkmetal"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["cushion_char"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)
    g.box("chair_frame", M["darkmetal"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=32.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.4, r + 0.8)
    g.cyl("table_apron", M["darkmetal"], 0.0, 0.0, 64.0, 69.0, r * 0.52)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 69.0, 72.0, r * 0.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 69.0, 3.2)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["darkmetal"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table: translucent glass, black base and cap, warm flame."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("glass_lantern", M["club_glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("flame_candle", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def umbrella(f, M, lx, ly, fabric, r=110.0, h=228.0):
    """An octagonal market umbrella: pole, eight pitched canvas panels, ribs, valance,
    finial, vent and warm bulbs under the ribs (hang_marina's umbrella)."""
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
        g.box("umbrella_canopy", M[fabric], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8,
              yaw=a, pitch=-slope)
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
    apex = h + 4.0 + apo * math.tan(math.radians(slope))
    g.cyl("umbrella_vent", M[fabric], 0.0, 0.0, apex + 0.3, apex + 3.9, 20.0)
    g.cyl("umbrella_vent_cap", M["stainless"], 0.0, 0.0, apex + 3.6, apex + 4.9, 8.0)


def lounge_chair(f, M, lx, ly, face, cushion):
    """A low outdoor lounge chair, feet on the frame's deck: frame, arms, deep cushions."""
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


def sofa(f, M, lx, ly, face, cushion):
    """A two-seat outdoor sofa facing `face`: dark frame, arms on posts, split seat cushions."""
    g = f.sub(lx, ly, face)
    for sx in (-85.0, 85.0):
        for sy in (-32.0, 32.0):
            g.box("sofa_leg", M["darkmetal"], sx, sy, 9.0, 6.0, 6.0, 18.0)
    g.box("sofa_base", M["darkmetal"], 0.0, 0.0, 24.0, 190.0, 84.0, 12.0)
    for sy in (-32.0, 32.0):
        g.box("sofa_post", M["darkmetal"], -88.0, sy, 45.0, 6.0, 6.0, 54.0)
    g.box("sofa_backrail", M["darkmetal"], -88.0, 0.0, 68.0, 6.0, 76.0, 8.0)
    g.box("sofa_backcushion", M[cushion], -79.0, 0.0, 52.0, 10.0, 76.0, 36.0)
    for sy in (-20.0, 20.0):
        g.box("sofa_seatcushion", M[cushion], -8.0, sy, 35.0, 124.0, 38.0, 10.0)
    for sy in (-37.0, 37.0):
        g.box("sofa_armpost", M["darkmetal"], 82.0, sy, 46.0, 6.0, 6.0, 32.0)
        g.box("sofa_arm", M["darkmetal"], 0.0, sy, 65.0, 180.0, 10.0, 6.0)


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
    for k in range(12):                                     # a real foot ring: segments on spokes
        a = math.radians(k * 30.0)
        g.box("stool_footring", M["stainless"], 15.0 * math.cos(a), 15.0 * math.sin(a), 21.2, 7.8, 2.0, 2.2,
              yaw=k * 30.0 + 90.0)
    for k in range(4):
        a = math.radians(k * 90.0)
        g.rod("stool_footring", M["stainless"], (0.0, 0.0, 21.2), (15.0 * math.cos(a), 15.0 * math.sin(a), 21.2), 1.6)
    g.cyl("stool_seat", M["cushion_char"], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_seatrim", M["darkmetal"], 0.0, 0.0, 60.0, 62.4, 21.5)


def fire_pit(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("fire_bowl", M["darkmetal"], 0.0, 0.0, 4.0, 30.0, 47.0)
    g.cyl("fire_rimband", M["granite"], 0.0, 0.0, 28.0, 33.0, 50.0)
    g.cyl("fire_base", M["darkmetal"], 0.0, 0.0, 0.0, 5.0, 30.0)
    g.cyl("fire_coals", M["coal"], 0.0, 0.0, 30.0, 32.5, 34.0)
    g.ell("flame_coals", M["flame"], 0.0, 0.0, 34.0, 17.0, 17.0, 3.0)
    for a in (20.0, 80.0, 140.0):
        dx, dy = 30.0 * math.cos(math.radians(a)), 30.0 * math.sin(math.radians(a))
        g.rod("fire_log", M["coal"], (-dx, -dy, 35.0), (dx, dy, 35.0), 6.0)


def bottle_row_x(f, M, ly, z, xs, phase):
    """Lit bottles along lx at a fixed ly (interior back-bar shelves)."""
    for i, lx in enumerate(xs):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        body = M["bottle_amber"] if liq.endswith("amber") else M["bottle_green"]
        f.cyl("bottle_body", body, lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", body, lx, ly, z + 21.0, z + 29.0, 1.7)


def bottle_row_y(f, M, lx, z, ys, phase):
    """Lit bottles along ly at a fixed lx (terrace-bar shelves)."""
    for i, ly in enumerate(ys):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        body = M["bottle_amber"] if liq.endswith("amber") else M["bottle_green"]
        f.cyl("bottle_body", body, lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", body, lx, ly, z + 21.0, z + 29.0, 1.7)


# ------------------------------------------------------------------ deck pieces
def rail_run(f, M, a, b, skip_first=False, skip_last=False):
    """Posts every ~170 cm along a straight local run plus top and mid tubes.
    skip flags drop an end post a neighbouring run already placed (deck corners)."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(round(ln / 170.0)))
    for i in range(n + 1):
        if (i == 0 and skip_first) or (i == n and skip_last):
            continue
        t = i / float(n)
        lx, ly = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        f.box("rail_post", M["steel"], lx, ly, 52.0, 4.0, 4.0, 104.0)
        f.cyl("rail_base", M["steel"], lx, ly, 0.0, 2.0, 7.0)
    for hz, r in ((98.0, 1.6), (56.0, 1.3)):
        f.tube("rail", M["steel"], (a[0], a[1], hz), (b[0], b[1], hz), r)
    count("rail_runs")


def cleat_x(f, M, lx, ly):
    """A deck-edge mooring cleat, bar along lx: base plate, two horns, top bar."""
    f.slab("cleat_base", M["stainless"], lx - 13.0, lx + 13.0, ly - 6.0, ly + 6.0, 0.0, 2.4)
    for sx in (-8.0, 8.0):
        f.box("cleat_horn", M["stainless"], lx + sx, ly, 5.4, 6.0, 10.0, 6.0)
    f.box("cleat_bar", M["stainless"], lx, ly, 9.9, 22.0, 4.0, 3.0)
    count("cleats")


def bollard_light(f, M, lx, ly):
    """A 75 cm deck bollard light: dark body, warm band under its cap."""
    f.cyl("bollard_body", M["darkmetal"], lx, ly, 0.0, 62.0, 9.0)
    f.cyl("lens_band", M["lens"], lx, ly, 62.0, 70.0, 8.5)
    f.cyl("bollard_cap", M["darkmetal"], lx, ly, 70.0, 76.0, 10.5)


def festoon_post(f, M, lx, ly):
    f.cyl("festoon_base", M["darkmetal"], lx, ly, 0.0, 2.5, 12.0)
    f.cyl("festoon_post", M["black"], lx, ly, 2.5, 258.0, 2.3)
    f.ell("festoon_cap", M["black"], lx, ly, 260.0, 3.2, 3.2, 3.2)


def strand3(f, M, a, b):
    """One sagging festoon strand between two frame-local 3D points, bulbs along it."""
    span = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
    sag = min(0.045 * span, 55.0)
    n = max(8, int(span // 170))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                    a[2] + (b[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        f.tube("wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            f.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            f.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")
    count("string_strands")


def planter_lx(f, M, G, cx, cy, length):
    """A hollow stone planter 60 cm wide running along lx, with shrubs and flowers."""
    hw = length / 2.0
    f.box("planter_wall", M["planter"], cx, cy - 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["planter"], cx, cy + 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["planter"], cx - hw + 2.0, cy, 28.0, 4.0, 40.0, 56.0)
    f.box("planter_wall", M["planter"], cx + hw - 2.0, cy, 28.0, 4.0, 40.0, 56.0)
    f.slab("planter_soil", M["soil"], cx - hw + 4.0, cx + hw - 4.0, cy - 16.0, cy + 16.0, 42.0, 48.0)
    f.box("planter_coping", M["granite"], cx, cy - 18.0, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], cx, cy + 18.0, 58.0, length + 4.0, 7.0, 4.0)
    for i, dx in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        leaf = G["leaf_a"] if i % 2 == 0 else G["leaf_b"]
        key = "leaf_shrub_a" if i % 2 == 0 else "leaf_shrub_b"
        f.mesh(key, leaf, M["leaf2"], cx + dx, cy, 52.0, yaw=(i * 120.0 + 35.0) % 360.0, s=0.46, sz=0.34)
    for i, dx in enumerate((-hw + 45.0, -hw / 6.0, hw / 6.0, hw - 45.0)):
        f.ell("flower_dot", M["flower_white" if i % 2 else "flower_gold"],
              cx + dx, cy + (10.0 if i % 2 else -10.0), 56.0, 3.2, 3.2, 2.6)
    count("planters")


def palm_planter(f, M, G, lx, ly, yaw):
    """A palm in the real round planter (street_life's lathe-turned mesh) with an uplight."""
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["planter"], lx, ly, 0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    count("palm_planters")


def life_cabinet(f, M, cx, cy):
    """A life-ring station against the west rail, facing east: hollow white cabinet on a
    post, glass front, red cross inside, pull handle on two mounts."""
    f.box("life_post", M["darkmetal"], cx, cy, 30.0, 14.0, 14.0, 60.0)
    f.box("life_back", M["white"], cx - 14.0, cy, 115.0, 8.0, 70.0, 110.0)
    f.box("life_top", M["white"], cx, cy, 167.0, 36.0, 70.0, 6.0)
    f.box("life_bottom", M["white"], cx, cy, 63.0, 36.0, 70.0, 6.0)
    for sy in (-32.0, 32.0):
        f.box("life_side", M["white"], cx, cy + sy, 115.0, 36.0, 6.0, 98.0)
    f.box("glass_life", M["club_glass"], cx + 17.25, cy, 115.0, 1.5, 58.0, 86.0)
    f.box("life_cross", M["red"], cx - 9.0, cy, 115.0, 2.0, 16.0, 62.0)
    f.box("life_cross", M["red"], cx - 9.0, cy, 115.0, 2.0, 48.0, 16.0)
    f.cyl("life_handle", M["stainless"], cx + 21.0, cy + 25.0, 100.0, 130.0, 1.5)
    for hz in (105.0, 125.0):
        f.box("life_handle_mount", M["stainless"], cx + 20.0, cy + 25.0, hz, 4.0, 2.0, 3.0)


def mooring_pile(f, M, px, py, bx, by):
    """One steel mooring pile outside a deck corner, run down to the traced seabed,
    with wet band, collar, cap, its inboard deck bollard and the rope between them."""
    zb = pile_bottom(f, px, py)
    f.cyl("pile", M["darkmetal"], px, py, zb, 115.0, 16.0)
    f.cyl("pile_wet", M["rubber"], px, py, -60.0, 15.0, 16.8)
    f.cyl("pile_collar", M["darkmetal"], px, py, 103.0, 109.0, 18.5)
    f.cyl("pile_cap", M["darkmetal"], px, py, 109.0, 115.0, 19.0)
    f.ell("pile_cap_top", M["darkmetal"], px, py, 115.0, 19.0, 19.0, 4.0)
    f.cyl("bollard", M["darkmetal"], bx, by, 0.0, 55.0, 11.0)
    f.cyl("bollard_cap", M["darkmetal"], bx, by, 55.0, 60.0, 13.0)
    f.tube("rope", M["rope"], (bx, by, 58.0), (px, py, 106.0), 1.3)
    count("piles")


# ------------------------------------------------------------------ the pontoon deck
def build_deck(f, M):
    """Deck segments, floats, rub strakes, LED edges, piles, bollards, rails, cleats."""
    segs = ((-1400.0, -702.0, 0), (-700.0, -2.0, 1), (0.0, 698.0, 0), (700.0, 1400.0, 1))
    for x0, x1, alt in segs:                                   # 2 cm expansion gaps
        f.slab("deck", M["deck_alt"] if alt else M["deck"], x0, x1, -650.0, 650.0, -45.0, 0.0)
        f.slab("deck_float", M["float_dark"], x0 + 40.0, x1 - 40.0, -590.0, 590.0, -165.0, -45.0)
    for sy in (-1.0, 1.0):                                   # rub strake + lit edge line
        f.slab("rub_strake", M["rubber"], -1400.0, 1400.0, sy * 650.0, sy * 658.0, -55.0, -35.0)
        f.slab("led_edge", M["led"], -1400.0, 1400.0, sy * 650.0, sy * 654.0, -6.0, -3.0)
    f.slab("rub_strake", M["rubber"], 1400.0, 1408.0, -650.0, 650.0, -55.0, -35.0)
    f.slab("rub_strake", M["rubber"], -1408.0, -1400.0, -650.0, 650.0, -55.0, -35.0)
    for px, py, bx, by in ((-1520.0, -730.0, -1280.0, -560.0), (-1520.0, 730.0, -1320.0, 560.0),
                           (1520.0, -730.0, 1280.0, -560.0), (1520.0, 730.0, 1240.0, 590.0)):
        mooring_pile(f, M, px, py, bx, by)
    # railings: south edge with boarding gaps opposite each tender and at the finger dock,
    # full north edge, east/west edges without their own corner posts (N/S runs put them)
    gaps = sorted([(tcx - 110.0, tcx + 110.0) for tcx in TENDER_LX] + [(FING_LX0, FING_LX1)])
    sx = -1394.0
    for gx0, gx1 in gaps:
        rail_run(f, M, (sx, -644.0), (gx0, -644.0))
        sx = gx1
    rail_run(f, M, (sx, -644.0), (1394.0, -644.0))
    rail_run(f, M, (-1394.0, 644.0), (1394.0, 644.0))
    rail_run(f, M, (1394.0, -644.0), (1394.0, 644.0), skip_first=True, skip_last=True)
    rail_run(f, M, (-1394.0, -644.0), (-1394.0, 644.0), skip_first=True, skip_last=True)
    for tcx in TENDER_LX:                                   # deck cleats for the tender lines
        cleat_x(f, M, tcx - 330.0, -618.0)
        cleat_x(f, M, tcx + 330.0, -618.0)
    for lx, ly in ((-550.0, -610.0), (550.0, -610.0), (-450.0, 610.0), (1350.0, 610.0)):
        bollard_light(f, M, lx, ly)
    life_cabinet(f, M, -1352.0, -300.0)
    count("deck")


def build_finger(f, M):
    """The dock-lounge finger pontoon off the south-east edge: deck segments 3 cm below
    the main deck, floats, rub strakes, two traced-seabed piles, rails with a gap at the
    east boarding ladder, cleats, bollard lights, the ladder and the south sign."""
    g = f.sub(0.0, 0.0, 0.0, FING_DZ)
    for y0, y1, alt in ((FING_LY0, -952.0, 0), (-950.0, FING_LY1, 1)):   # 2 cm gap
        g.slab("finger_deck", M["deck_alt"] if alt else M["deck"],
               FING_LX0, FING_LX1, y0, y1, -45.0, 0.0)
        g.slab("finger_float", M["float_dark"], FING_LX0 + 40.0, FING_LX1 - 40.0,
               y0 + 40.0, y1 - 40.0, -162.0, -45.0)
    g.slab("finger_rub", M["rubber"], FING_LX0 - 8.0, FING_LX0, FING_LY0, FING_LY1, -52.0, -35.0)
    g.slab("finger_rub", M["rubber"], FING_LX1, FING_LX1 + 8.0, FING_LY0, FING_LY1, -52.0, -35.0)
    g.slab("finger_rub", M["rubber"], FING_LX0, FING_LX1, FING_LY0 - 8.0, FING_LY0, -52.0, -35.0)
    g.slab("led_finger", M["led"], FING_LX1, FING_LX1 + 4.0, FING_LY0, FING_LY1, -6.0, -3.0)
    for px, py, bx, by in ((680.0, -1320.0, 860.0, -1180.0), (1420.0, -1320.0, 1240.0, -1180.0)):
        mooring_pile(g, M, px, py, bx, by)
    # rails: west side full, east side with a gap opposite the ladder, south end full
    rail_run(g, M, (FING_LX0 + 6.0, FING_LY1), (FING_LX0 + 6.0, FING_LY0 + 6.0), skip_first=True)
    rail_run(g, M, (FING_LX1 - 6.0, FING_LY0 + 6.0), (FING_LX1 - 6.0, -1140.0))
    rail_run(g, M, (FING_LX1 - 6.0, -960.0), (FING_LX1 - 6.0, FING_LY1), skip_last=True)
    rail_run(g, M, (FING_LX0 + 6.0, FING_LY0 + 6.0), (FING_LX1 - 6.0, FING_LY0 + 6.0),
             skip_first=True, skip_last=True)
    for ly in (-820.0, -1080.0):                            # visiting-boat cleats, east edge
        f.slab("cleat_base_e", M["stainless"], FING_LX1 - 26.0, FING_LX1 - 14.0,
               ly - 13.0, ly + 13.0, FING_DZ, FING_DZ + 2.4)
        g.box("cleat_bar_e", M["stainless"], FING_LX1 - 20.0, ly, 9.9, 4.0, 22.0, 3.0)
        for sy in (-8.0, 8.0):
            g.box("cleat_horn_e", M["stainless"], FING_LX1 - 20.0, ly + sy, 5.4, 10.0, 6.0, 6.0)
    for lx, ly in ((790.0, -980.0), (1310.0, -700.0)):
        bollard_light(g, M, lx, ly)
    # boarding ladder down the east face, in the rail gap: two stiles, rungs, grab rails
    for ly in (-1130.0, -1070.0):
        g.tube("ladder_stile", M["stainless"], (FING_LX1 + 16.0, ly, 85.0), (FING_LX1 + 16.0, ly, -130.0), 1.6)
        g.tube("ladder_grab", M["stainless"], (FING_LX1 + 16.0, ly, 85.0), (FING_LX1 - 6.0, ly, 85.0), 1.6)
    for lz in (-110.0, -75.0, -40.0, -5.0, 30.0, 65.0):
        g.tube("ladder_rung", M["stainless"], (FING_LX1 + 16.0, -1130.0, lz),
               (FING_LX1 + 16.0, -1070.0, lz), 1.4)
    # lit DOCK LOUNGE sign on two posts at the south end, facing south over the water
    for px in (900.0, 1200.0):
        g.box("docksign_post", M["darkmetal"], px, -1222.0, 75.0, 6.0, 6.0, 150.0)
    g.box("docksign_panel", M["sign_panel"], 1050.0, -1222.0, 122.0, 310.0, 4.0, 50.0)
    g.box("led_docksign", M["led"], 1050.0, -1224.8, 99.0, 290.0, 1.6, 2.0)
    g.text("docklounge_sign", "DOCK LOUNGE", 1050.0, -1228.0, 122.0, -90.0, 19.0, WHITE_TEXT)
    count("finger_dock")


def flagpole(f, M, lx, ly, top_z, bands):
    """A white flagpole with a ball finial and a three-band ensign flying east (+lx)."""
    f.cyl("flagpole_base", M["darkmetal"], lx, ly, 0.0, 14.0, 13.0)
    f.cyl("flagpole", M["white"], lx, ly, 14.0, top_z, 3.2)
    f.ell("flagpole_finial", M["stainless"], lx, ly, top_z + 5.0, 5.0, 5.0, 5.0)
    for k, mk in enumerate(bands):
        f.box("ensign", M[mk], lx + 47.0, ly, top_z - 22.0 - 14.0 * k, 90.0, 1.6, 13.0)
    f.box("ensign_hoist", M["white"], lx + 2.0, ly, top_z - 29.0, 4.0, 2.4, 42.0)
    count("flagpoles")


def build_dock_lounge(f, M):
    """Sofas facing each other across a fire pit on the finger, side tables, bollard
    lights, the two flagpoles and festoon strands to the finger-root posts."""
    g = f.sub(0.0, 0.0, 0.0, FING_DZ)
    sofa(g, M, 1050.0, -790.0, -90.0, "cushion_white")        # facing south
    sofa(g, M, 1050.0, -1070.0, 90.0, "cushion_white")        # facing north
    fire_pit(g, M, 1050.0, -930.0)
    side_table(g, M, 825.0, -930.0)
    side_table(g, M, 1275.0, -930.0)
    lantern(g, M, 825.0, -930.0, 47.0)
    lantern(g, M, 1275.0, -930.0, 47.0)
    flagpole(g, M, 795.0, -1190.0, 520.0, ("navy", "white", "teal"))
    flagpole(g, M, 1305.0, -1190.0, 520.0, ("navy", "white", "teal"))
    festoon_post(f, M, 720.0, -600.0)
    festoon_post(f, M, 1390.0, -600.0)
    # strands in main-deck frame heights (finger top is 3 cm below it)
    strand3(f, M, (795.0, -1190.0, FING_DZ + 508.0), (720.0, -600.0, 255.0))
    strand3(f, M, (1305.0, -1190.0, FING_DZ + 508.0), (1390.0, -600.0, 255.0))
    strand3(f, M, (795.0, -1190.0, FING_DZ + 508.0), (1305.0, -1190.0, FING_DZ + 508.0))
    count("dock_lounge")


# ------------------------------------------------------------------ the clubhouse
def build_clubhouse(f, M):
    """Glass clubroom on a stone plinth at the north-west end, deep-overhang white roof,
    finished roof plant, the roof burgee mast and the lit name panel on the south face."""
    f.slab("club_plinth", M["stone"], -1270.0, -450.0, -70.0, 570.0, 0.0, 12.0)
    f.slab("club_floor", M["interior_floor"], -1228.0, -472.0, -28.0, 528.0, 12.0, 13.0)
    # sills (z 12..30, sitting on the plinth top) and transoms (z 302..320) round the glass
    for ly in (-50.0, 550.0):
        f.box("club_sill", M["darkmetal"], -850.0, ly, 21.0, 800.0, 8.0, 18.0)
        f.box("club_transom", M["darkmetal"], -850.0, ly, 311.0, 800.0, 8.0, 18.0)
    f.box("club_sill", M["darkmetal"], -1250.0, 250.0, 21.0, 8.0, 600.0, 18.0)
    f.box("club_transom", M["darkmetal"], -1250.0, 250.0, 311.0, 8.0, 600.0, 18.0)
    f.box("club_transom", M["darkmetal"], -450.0, 250.0, 311.0, 8.0, 600.0, 18.0)
    for ly0, ly1 in ((-50.0, 195.0), (305.0, 550.0)):       # east sill, leaving the door gap
        f.box("club_sill", M["darkmetal"], -450.0, (ly0 + ly1) / 2.0, 21.0, 8.0, abs(ly1 - ly0), 18.0)
    for lx0, lx1 in ((-1250.0, -905.0), (-795.0, -450.0)):  # south sill, leaving the door gap
        f.box("club_sill", M["darkmetal"], (lx0 + lx1) / 2.0, -50.0, 21.0, abs(lx1 - lx0), 8.0, 18.0)
    # glass panes between piers, translucent so the clubroom and its lights read through
    spans = ((-1241.0, -1045.0), (-1035.0, -845.0), (-835.0, -645.0), (-635.0, -459.0))
    for x0, x1 in spans:                                   # north face: no door
        f.box("glass_club", M["glass_club"], (x0 + x1) / 2.0, 550.0, 166.0, x1 - x0, 2.0, 272.0)
    for x0, x1 in ((-1241.0, -910.0), (-790.0, -459.0)):   # south face: gap at the door
        f.box("glass_club", M["glass_club"], (x0 + x1) / 2.0, -50.0, 166.0, x1 - x0, 2.0, 272.0)
    for y0, y1 in ((-41.0, 195.0), (305.0, 541.0)):
        f.box("glass_club", M["glass_club"], -450.0, (y0 + y1) / 2.0, 166.0, 2.0, y1 - y0, 272.0)
    for y0, y1 in ((-41.0, 245.0), (255.0, 541.0)):
        f.box("glass_club", M["glass_club"], -1250.0, (y0 + y1) / 2.0, 166.0, 2.0, y1 - y0, 272.0)
    # glazed doors: south face (main entrance onto the west deck) and east face (to terrace)
    f.box("glass_door", M["glass_club"], -850.0, -50.0, 117.0, 104.0, 2.0, 210.0)
    f.box("glass_club", M["glass_club"], -850.0, -50.0, 262.0, 104.0, 2.0, 80.0)
    f.cyl("door_pull", M["stainless"], -812.0, -56.0, 90.0, 150.0, 1.5)
    for hz in (100.0, 140.0):
        f.box("door_pull_mount", M["stainless"], -812.0, -54.0, hz, 2.0, 3.0, 4.0)
    f.box("glass_door", M["glass_club"], -450.0, 250.0, 117.0, 2.0, 104.0, 210.0)
    f.box("glass_club", M["glass_club"], -450.0, 250.0, 262.0, 2.0, 104.0, 80.0)
    f.cyl("door_pull", M["stainless"], -444.0, 288.0, 90.0, 150.0, 1.5)
    for hz in (100.0, 140.0):
        f.box("door_pull_mount", M["stainless"], -446.0, 288.0, hz, 3.0, 2.0, 4.0)
    # corner piers (white, proud of both faces), dark mullions and door jambs
    for px, py in ((-1250.0, -50.0), (-1250.0, 550.0), (-450.0, -50.0), (-450.0, 550.0)):
        f.box("club_cornerpier", M["white"], px, py, 166.0, 18.0, 18.0, 308.0)
    for px in (-1040.0, -840.0, -640.0):
        f.box("club_mullion", M["darkmetal"], px, 550.0, 166.0, 10.0, 16.0, 308.0)
    for px in (-1040.0, -640.0):                            # south mullions miss the door
        f.box("club_mullion", M["darkmetal"], px, -50.0, 166.0, 10.0, 16.0, 308.0)
    for py in (70.0, 250.0, 430.0):
        f.box("club_mullion", M["darkmetal"], -1250.0, py, 166.0, 16.0, 10.0, 308.0)
    for py in (70.0, 430.0):
        f.box("club_mullion", M["darkmetal"], -450.0, py, 166.0, 16.0, 10.0, 308.0)
    for sx in (-905.0, -795.0):
        f.box("club_jamb", M["darkmetal"], sx, -50.0, 118.0, 10.0, 16.0, 212.0)
    for sy in (195.0, 305.0):
        f.box("club_jamb", M["darkmetal"], -450.0, sy, 118.0, 16.0, 10.0, 212.0)
    # frieze band, dark shadow band, interior ceiling with warm discs
    for ly in (-50.0, 550.0):
        f.box("club_frieze", M["white"], -850.0, ly, 330.0, 818.0, 16.0, 20.0)
    f.box("club_frieze", M["white"], -1250.0, 250.0, 330.0, 16.0, 618.0, 20.0)
    f.box("club_frieze", M["white"], -450.0, 250.0, 330.0, 16.0, 618.0, 20.0)
    f.slab("club_shadowband", M["darkmetal"], -1230.0, -470.0, -60.0, 560.0, 340.0, 353.0)
    f.slab("club_ceiling", M["white"], -1210.0, -490.0, -20.0, 520.0, 328.0, 341.0)
    for px, py in ((-1050.0, 100.0), (-1050.0, 400.0), (-650.0, 100.0), (-650.0, 400.0)):
        f.cyl("lens_disc", M["lens"], px, py, 324.0, 328.0, 26.0)
    # roof: white slab with overhang, dark fascia on its faces, lit cove underneath
    f.slab("club_roof", M["white"], -1360.0, -340.0, -160.0, 660.0, 353.0, 377.0)
    f.slab("club_fascia", M["darkmetal"], -1360.0, -340.0, -168.0, -160.0, 357.0, 373.0)
    f.slab("club_fascia", M["darkmetal"], -1360.0, -340.0, 660.0, 668.0, 357.0, 373.0)
    f.slab("club_fascia", M["darkmetal"], -340.0, -332.0, -160.0, 660.0, 357.0, 373.0)
    f.slab("club_fascia", M["darkmetal"], -1368.0, -1360.0, -160.0, 660.0, 357.0, 373.0)
    f.box("led_cove", M["led"], -850.0, -140.0, 351.0, 940.0, 4.0, 4.0)
    f.box("led_cove", M["led"], -850.0, 640.0, 351.0, 940.0, 4.0, 4.0)
    f.box("led_cove", M["led"], -360.0, 250.0, 351.0, 4.0, 760.0, 4.0)
    f.box("led_cove", M["led"], -1340.0, 250.0, 351.0, 4.0, 760.0, 4.0)
    f.slab("roof_membrane", M["composite"], -1320.0, -380.0, -120.0, 620.0, 377.0, 378.0)
    # roof plant: HVAC box with south grille slats and a fan, a vent stack, a roof hatch
    f.box("hvac_body", M["darkmetal"], -1050.0, 380.0, 433.0, 180.0, 120.0, 110.0)
    for hz in (401.0, 426.0, 451.0, 476.0):
        f.box("hvac_grille", M["black"], -1050.0, 318.0, hz, 120.0, 4.0, 5.0)
    f.cyl("hvac_fan", M["black"], -1050.0, 380.0, 488.0, 494.0, 34.0)
    f.cyl("hvac_hub", M["darkmetal"], -1050.0, 380.0, 494.0, 499.0, 9.0)
    f.cyl("vent_stack", M["steel"], -600.0, 80.0, 378.0, 463.0, 12.0)
    f.cyl("vent_collar", M["steel"], -600.0, 80.0, 448.0, 454.0, 16.0)
    f.cyl("vent_cap", M["darkmetal"], -600.0, 80.0, 463.0, 469.0, 19.0)
    f.box("roof_hatch", M["white"], -750.0, 420.0, 388.0, 90.0, 90.0, 20.0)
    f.box("roof_hatch_lid", M["darkmetal"], -750.0, 420.0, 400.0, 100.0, 100.0, 4.0)
    f.box("roof_hatch_handle", M["darkmetal"], -750.0, 420.0, 404.0, 20.0, 20.0, 4.0)
    # burgee mast on the roof, north-west corner: collars, yard with signal flags,
    # a stepped navy-and-white burgee flying east, a halyard and a floodlight head
    f.cyl("mast_base", M["white"], -1220.0, 540.0, 378.0, 404.0, 20.0)
    f.cyl("mast", M["white"], -1220.0, 540.0, 404.0, 1000.0, 7.0)
    for hz in (620.0, 820.0):
        f.cyl("mast_collar", M["darkmetal"], -1220.0, 540.0, hz, hz + 8.0, 9.5)
    f.tube("mast_yard", M["white"], (-1220.0, 365.0, 925.0), (-1220.0, 715.0, 925.0), 3.5)
    for ly, mk in ((405.0, "canvas_navy"), (495.0, "canvas_cream"), (585.0, "canvas_sage"), (675.0, "canvas_navy")):
        f.box("signal_flag", M[mk], -1220.0, ly, 906.0, 2.0, 55.0, 40.0)
    for k in range(16):                                     # stepped pennant: 5 cm bands, triangular fly
        zc = 937.5 + 5.0 * k
        ln = max(18.0, 175.0 * (1.0 - abs(zc - 975.0) / 42.0))
        mk = "white" if abs(zc - 975.0) < 14.0 else "navy"
        f.box("burgee", M[mk], -1212.0 + ln / 2.0, 540.0, zc, ln, 2.0, 5.0)
    f.ell("mast_finial", M["stainless"], -1220.0, 540.0, 1008.0, 8.0, 8.0, 8.0)
    f.tube("halyard", M["darkmetal"], (-1210.0, 540.0, 935.0), (-1210.0, 540.0, 420.0), 1.0)
    f.box("flood_head", M["darkmetal"], -1198.0, 540.0, 470.0, 10.0, 22.0, 12.0)
    f.box("lens_flood", M["lens"], -1192.0, 540.0, 470.0, 2.0, 16.0, 8.0)
    # lit name panel hung under the south overhang, facing the deck and the tenders
    f.box("sign_panel", M["sign_panel"], -850.0, -134.0, 322.0, 580.0, 4.0, 44.0)
    for hx in (-1080.0, -850.0, -620.0):
        f.cyl("sign_hanger", M["darkmetal"], hx, -134.0, 344.0, 353.0, 1.6)
    f.box("led_sign", M["led"], -850.0, -136.8, 305.0, 560.0, 1.6, 2.0)
    f.text("club_sign", CLUB_NAME, -850.0, -139.0, 322.0, -90.0, 30.0, WHITE_TEXT)
    count("clubhouse")


def build_interior(fi, M, G):
    """The clubroom inside the glass (fi at the clubhouse centre, oz = floor top):
    bar along the north wall, sofas across a coffee table, dining for four, chart rack
    on the west glass and a corner planter."""
    f = fi
    # interior bar along the north glass, stools to its south
    f.box("ibar_counter", M["granite"], 0.0, 255.0, 52.0, 380.0, 52.0, 104.0)
    f.box("ibar_top", M["marble"], 0.0, 255.0, 106.0, 410.0, 68.0, 4.0)
    f.box("ibar_footrail", M["stainless"], 0.0, 213.0, 27.0, 360.0, 3.0, 3.0)
    for bx in (-120.0, 0.0, 120.0):
        f.box("ibar_footrail_arm", M["stainless"], bx, 222.5, 27.0, 3.0, 17.0, 2.0)
    f.box("ibar_backpanel", M["darkmetal"], 0.0, 288.0, 157.0, 380.0, 6.0, 106.0)
    f.box("glass_mirror", M["glass_dark"], 0.0, 284.3, 163.0, 380.0, 1.4, 90.0)
    for hz in (138.0, 178.0):
        f.slab("ibar_shelf", M["granite"], -180.0, 180.0, 262.0, 286.0, hz, hz + 3.0)
        f.box("led_shelf", M["led"], 0.0, 261.2, hz - 1.0, 360.0, 1.6, 2.0)
    bottle_row_x(f, M, 274.0, 141.0, [float(v) for v in range(-160, 161, 24)], 0)
    bottle_row_x(f, M, 274.0, 181.0, [float(v) for v in range(-160, 161, 24)], 1)
    bottle_row_x(f, M, 255.0, 108.0, [float(v) for v in range(-150, 151, 60)], 2)
    for sx in (-120.0, 0.0, 120.0):
        bar_stool(f, M, sx, 183.0)
    for px in (-100.0, 0.0, 100.0):                     # pendants over the bar
        f.cyl("pendant_wire", M["black"], px, 255.0, 228.0, 315.0, 1.0)
        f.cyl("pendant_cap", M["black"], px, 255.0, 222.0, 228.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], px, 255.0, 215.0, 7.0, 7.0, 8.0)
    # lounge group: two sofas facing each other across a coffee table (north-south pair,
    # clear of the dining chairs to the south-east and the bar stools to the north)
    sofa(f, M, 0.0, -150.0, 90.0, "cushion_navy")
    sofa(f, M, 0.0, 70.0, -90.0, "cushion_navy")
    g = f.sub(0.0, -40.0)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 42.0, 45.0, 38.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 43.8, 44.4, 38.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 42.0, 2.8)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)
    lantern(f, M, 0.0, -40.0, 45.0)
    # dining table for four in the south-east of the room
    table_round(f, M, 230.0, -200.0, r=50.0)
    bistro_chair(f, M, 158.0, -200.0, 0.0)
    bistro_chair(f, M, 302.0, -200.0, 180.0)
    bistro_chair(f, M, 230.0, -128.0, -90.0)
    bistro_chair(f, M, 230.0, -272.0, 90.0)
    lantern(f, M, 242.0, -192.0, 75.0)
    # chart-roll rack against the west glass, north of the door swing
    f.box("chart_cheek", M["darkmetal"], -360.0, 60.0, 75.0, 36.0, 6.0, 150.0)
    f.box("chart_cheek", M["darkmetal"], -360.0, 280.0, 75.0, 36.0, 6.0, 150.0)
    f.slab("chart_shelf", M["darkmetal"], -378.0, -342.0, 60.0, 280.0, 0.0, 6.0)
    for hz in (55.0, 90.0, 125.0):
        f.tube("chart_roll", M["fender"], (-360.0, 63.0, hz), (-360.0, 277.0, hz), 5.0)
    # corner planter in the north-east of the room
    f.box("int_planter", M["planter"], 330.0, 240.0, 21.0, 110.0, 90.0, 42.0)
    f.slab("int_planter_soil", M["soil"], 282.0, 378.0, 200.0, 280.0, 42.0, 45.0)
    f.ell("leaf_shrub", M["leaf"], 330.0, 240.0, 70.0, 26.0, 22.0, 24.0)
    f.ell("leaf_shrub", M["leaf2"], 295.0, 222.0, 62.0, 18.0, 16.0, 18.0)
    count("interior")


# ------------------------------------------------------------------ the terrace bar
def build_terrace_bar(f, M):
    """Raised stone platform east of the clubhouse with a north-south bar counter facing
    east, back bar and bottle shelves to its west, five stools, a slatted pergola with
    pendants, a lit TERRACE BAR sign and an umbrella table on its south-west corner."""
    f.slab("terrace_base", M["composite"], -400.0, 500.0, -550.0, 550.0, 0.0, 14.0)
    f.slab("terrace_top", M["stone"], -400.0, 500.0, -550.0, 550.0, 14.0, 18.0)
    f.slab("terrace_step", M["stone"], -400.0, 500.0, -595.0, -550.0, 0.0, 9.0)
    f.slab("terrace_step", M["stone"], 500.0, 545.0, -550.0, 550.0, 0.0, 9.0)
    f.slab("terrace_step", M["stone"], -450.0, -400.0, -550.0, 550.0, 0.0, 9.0)
    t = f.sub(0.0, 0.0, 0.0, 18.0)                       # terrace top as the local deck
    # counter facing east, back bar west of it (bartender's gap between the two)
    t.box("bar_counter", M["granite"], 180.0, 0.0, 52.0, 60.0, 640.0, 104.0)
    t.box("bar_counter_top", M["marble"], 180.0, 0.0, 106.0, 76.0, 672.0, 4.0)
    t.box("bar_kick", M["black"], 212.0, 0.0, 6.0, 4.0, 600.0, 12.0)
    for ly in range(-306, 307, 34):                      # steel reveals on the front face
        t.box("bar_reveal", M["stainless"], 210.8, float(ly), 54.0, 1.6, 3.0, 96.0)
    t.box("bar_footrail", M["stainless"], 246.0, 0.0, 27.0, 3.0, 440.0, 3.0)
    for ly in (-170.0, 0.0, 170.0):
        t.box("bar_footrail_arm", M["stainless"], 227.0, ly, 27.0, 38.0, 3.0, 2.0)
    t.box("led_counter", M["led"], 218.8, 0.0, 101.0, 1.6, 640.0, 1.8)
    # back bar: cabinet, shelving panel with a dark-glass mirror, two lit shelves
    t.box("bar_backcab", M["granite"], 30.0, 0.0, 52.0, 50.0, 560.0, 104.0)
    t.box("bar_backtop", M["marble"], 30.0, 0.0, 105.75, 60.0, 580.0, 3.5)
    t.box("bar_shelfpanel", M["darkmetal"], 3.0, 0.0, 163.0, 6.0, 520.0, 118.0)
    t.box("glass_mirror", M["glass_dark"], 6.7, 0.0, 163.0, 1.4, 500.0, 100.0)
    for hz in (140.0, 182.0):
        t.slab("bar_shelf", M["granite"], 6.0, 38.0, -255.0, 255.0, hz, hz + 3.0)
        t.box("led_shelf", M["led"], 38.8, 0.0, hz - 1.0, 1.6, 500.0, 2.0)
    ys = [float(v) for v in range(-228, 229, 24)]
    bottle_row_y(t, M, 22.0, 143.0, ys, 1)
    bottle_row_y(t, M, 22.0, 185.0, ys, 2)
    bottle_row_y(t, M, 30.0, 107.5, ys[::2], 0)
    for ly in (-240.0, -120.0, 0.0, 120.0, 240.0):
        bar_stool(t, M, 292.0, ly)
    # slatted pergola over counter and back bar, pendants, lit front sign facing east
    for px in (40.0, 320.0):
        for py in (-350.0, 350.0):
            t.box("bar_post", M["stone"], px, py, 142.0, 8.0, 8.0, 284.0)
    for py in (-350.0, 350.0):
        t.box("bar_beam", M["stone"], 180.0, py, 280.0, 322.0, 9.0, 10.0)
    t.box("bar_beam_front", M["stone"], 330.0, 0.0, 280.0, 9.0, 710.0, 10.0)
    px = 48.0
    while px <= 312.0:
        t.box("bar_slat", M["stone"], px, 0.0, 278.0, 12.0, 710.0, 6.0)
        px += 28.0
    t.box("led_beam", M["led"], 330.0, 0.0, 273.5, 6.0, 640.0, 2.0)
    for ly in (-200.0, 0.0, 200.0):
        t.cyl("pendant_wire", M["black"], 180.0, ly, 228.0, 275.0, 1.0)
        t.cyl("pendant_cap", M["black"], 180.0, ly, 220.0, 228.0, 3.0)
        t.ell("bulb_pendant", M["bulb"], 180.0, ly, 212.0, 7.0, 7.0, 8.0)
    t.box("sign_panel", M["sign_panel"], 330.0, 0.0, 237.0, 4.0, 480.0, 54.0)
    for ly in (-210.0, 210.0):
        t.box("sign_hanger", M["darkmetal"], 330.0, ly, 269.5, 3.0, 3.0, 11.0)
    t.box("led_sign", M["led"], 332.8, 0.0, 214.0, 1.6, 460.0, 2.0)
    t.text("terracebar_sign", "TERRACE BAR", 335.0, 0.0, 237.0, 0.0, 20.0, WHITE_TEXT)
    # umbrella table for four on the platform's south-west corner
    table_round(t, M, -210.0, -440.0, r=34.0)
    bistro_chair(t, M, -152.0, -440.0, 180.0)
    bistro_chair(t, M, -268.0, -440.0, 0.0)
    bistro_chair(t, M, -210.0, -382.0, -90.0)
    bistro_chair(t, M, -210.0, -498.0, 90.0)
    lantern(t, M, -200.0, -430.0, 75.0)
    umbrella(t, M, -210.0, -440.0, "canvas_cream")
    count("terrace_bars")
    count("umbrellas")


# ------------------------------------------------------------------ east and west deck life
def build_deck_life(f, M, G):
    """East lounge deck (lounge pair, umbrella table, north planter, palm) and the
    south-west deck planter by the clubhouse door."""
    lounge_chair(f, M, 800.0, 260.0, -90.0, "cushion_navy")
    lounge_chair(f, M, 1020.0, 260.0, -90.0, "cushion_navy")
    side_table(f, M, 910.0, 260.0)
    lantern(f, M, 910.0, 260.0, 47.0)
    table_round(f, M, 1080.0, -180.0, r=34.0)
    bistro_chair(f, M, 1022.0, -180.0, 0.0)
    bistro_chair(f, M, 1138.0, -180.0, 180.0)
    bistro_chair(f, M, 1080.0, -122.0, -90.0)
    bistro_chair(f, M, 1080.0, -238.0, 90.0)
    lantern(f, M, 1090.0, -170.0, 75.0)
    umbrella(f, M, 1080.0, -180.0, "canvas_navy")
    count("umbrellas")
    planter_lx(f, M, G, 850.0, 540.0, 480.0)
    palm_planter(f, M, G, 1310.0, 500.0, 30.0)
    palm_planter(f, M, G, -1280.0, -430.0, 200.0)
    planter_lx(f, M, G, -900.0, -560.0, 520.0)
    count("deck_life")


# ------------------------------------------------------------------ tenders (par_water_taxis hulls)
HW = 16.5
TAPER_AT = 70.0
SHEER = 30.0
SHEER_FROM = 0.30
HEX_ZWL = 20.0


def outline_half(x):
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def tend_half(t):
    return 0.5 * TEND_B * outline_half(100.0 * t) / HW


def tend_sheer(t):
    return max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2


def tend_hull_h():
    return min(260.0, max(90.0, 0.11 * TEND_L)) * 0.85


def tend_deck_z(t):
    """Absolute deck-line z of a tender at fraction t (0 stern .. 1 bow)."""
    hh = tend_hull_h()
    z_keel = WZ - hh * HEX_ZWL / 100.0
    return z_keel + hh * (100.0 + SHEER * tend_sheer(t)) / 100.0


def tend_lx(t):
    return -TEND_L / 2.0 + t * TEND_L


def bench_row(g, M, lx, width, z, back_aft=True):
    """A tender bench: pedestal base, cushion, backrest on the aft edge (facing forward),
    or on the forward edge when back_aft is False (the stern bench, facing aft)."""
    g.box("bench_base", M["darkmetal"], lx, 0.0, z + 19.0, 44.0, width, 38.0)
    g.box("bench_cushion", M["cushion_white"], lx, 0.0, z + 42.0, 46.0, width + 4.0, 8.0)
    g.box("bench_back", M["cushion_white"], lx - 25.0 if back_aft else lx + 25.0, 0.0, z + 66.0,
          7.0, width + 4.0, 42.0, pitch=-8.0)
    for sx in (-19.0, 19.0):
        g.box("bench_leg", M["stainless"], lx + sx, 0.0, z + 8.0, 3.0, width - 12.0, 16.0)


def build_tender(b, M, G, idx, tx, ty):
    """One club tender tied along the south face, bow east: lofted hull, grey sole,
    console with raked screen, benches, sunpad, outboard, cleats, fenders to the deck
    side (+ly), bow rails and nav lights (red port/+y, green starboard/-y)."""
    hh = tend_hull_h()
    z_keel = WZ - hh * HEX_ZWL / 100.0
    zd = z_keel + hh
    colours = (("gel_white", "gel_navy"), ("gel_grey", "gel_white"))
    top_mat, stripe_mat = colours[idx % 2]
    # the unit hull meshes start at the transom, so the transform sits at the stern point
    ht = xform(tx - TEND_L / 2.0, ty, z_keel, 0.0, 0.0, TEND_L / 100.0, TEND_B / 33.0, hh / 100.0)
    b.mesh("tender_hull_bottom", G["hull_bottom"], M["antifoul"], ht)
    b.mesh("tender_hull_stripe", G["hull_stripe"], M[stripe_mat], ht)
    b.mesh("tender_hull_top", G["hull_top"], M[top_mat], ht)
    b.mesh("tender_hull_deck", G["hull_deck"], M["boatwhite"], ht)

    g = Frame(b, tx, ty, 0.0, 0.0)          # tender local: lx from the stern, z absolute
    # grey composite sole over the aft deck with a dark perimeter nosing
    g.slab("tender_sole", M["composite"], tend_lx(0.06), tend_lx(0.45), -0.40 * TEND_B, 0.40 * TEND_B, zd - 2.0, zd + 1.2)
    sw = 0.43 * TEND_B
    x0s, x1s = tend_lx(0.06), tend_lx(0.45)
    for ax0, ax1, ay0, ay1 in ((x0s, x0s + 6.0, -sw, sw), (x1s - 6.0, x1s, -sw, sw),
                               (x0s, x1s, -sw, -sw + 6.0), (x0s, x1s, sw - 6.0, sw)):
        g.slab("tender_sole_edge", M["darkmetal"], ax0, ax1, ay0, ay1, zd - 2.0, zd + 2.0)
    # console with a raked screen, dash and throttle
    cz = tend_deck_z(0.52)
    g.box("tender_console", M["boatwhite"], tend_lx(0.52), 0.0, cz + 27.0, 52.0, 96.0, 54.0)
    g.box("tender_dash", M["darkmetal"], tend_lx(0.52) + 2.0, 0.0, cz + 56.0, 48.0, 92.0, 8.0, pitch=-12.0)
    g.box("glass_screen", M["boat_glass"], tend_lx(0.56), 0.0, cz + 82.0, 2.0, 104.0, 46.0, pitch=-24.0)
    for sy in (-50.0, 50.0):
        g.box("screen_post", M["stainless"], tend_lx(0.555), sy, cz + 80.0, 2.5, 2.5, 48.0, pitch=-24.0)
    g.box("tender_throttle", M["stainless"], tend_lx(0.52), -50.0, cz + 62.0, 16.0, 4.0, 12.0, pitch=18.0)
    # bench seats: one facing aft at the transom, two facing forward
    bench_row(g, M, tend_lx(0.075), 0.58 * TEND_B, zd + 1.0, back_aft=False)
    bench_row(g, M, tend_lx(0.19), 0.62 * TEND_B, zd + 1.0)
    bench_row(g, M, tend_lx(0.30), 0.62 * TEND_B, tend_deck_z(0.30) + 1.0)
    # bow sunpad following the sheer rise
    g.box("tender_sunpad", M["cushion_white"], tend_lx(0.78), 0.0, tend_deck_z(0.78) + 4.0, 120.0, 110.0, 10.0, pitch=4.0)
    # outboard motor on the transom
    g.box("outboard_bracket", M["darkmetal"], -315.0, 0.0, WZ + 55.0, 14.0, 36.0, 70.0)
    g.box("outboard_cowl", M["darkmetal"], -338.0, 0.0, zd + 18.0, 42.0, 34.0, 52.0)
    g.box("outboard_top", M["boatwhite"], -338.0, 0.0, zd + 46.0, 34.0, 28.0, 6.0)
    g.box("outboard_shaft", M["darkmetal"], -338.0, 0.0, WZ - 10.0, 10.0, 12.0, 140.0)
    g.box("outboard_fin", M["darkmetal"], -338.0, 0.0, WZ - 70.0, 30.0, 3.0, 18.0)
    # cleats on both gunwales
    for t in (0.10, 0.36, 0.82):
        for sy in (-1.0, 1.0):
            lx, ly = tend_lx(t), sy * 0.84 * tend_half(t)
            g.box("boat_cleat", M["stainless"], lx, ly, tend_deck_z(t) + 3.0, 26.0, 5.0, 5.0)
            g.box("boat_cleat_base", M["stainless"], lx, ly, tend_deck_z(t) + 1.0, 8.0, 8.0, 3.0)
    # fenders hanging on the deck side (+ly), in the 30 cm gap to the club deck
    for t in (0.25, 0.45, 0.65):
        lx, ly = tend_lx(t), tend_half(t) + 11.0
        z = tend_deck_z(t)
        g.cyl("tender_fender", M["fender"], lx, ly, z - 42.0, z + 2.0, 11.0)
        g.cyl("fender_line", M["rope"], lx, ly, z + 2.0, z + 10.0, 1.2)
    # navigation lights at the bow quarters: red to port (+y), green to starboard (-y)
    g.box("nav_port", M["navred"], tend_lx(0.62), 0.88 * tend_half(0.62), tend_deck_z(0.62) + 8.0, 6.0, 5.0, 4.0)
    g.box("nav_starboard", M["navgreen"], tend_lx(0.62), -0.88 * tend_half(0.62), tend_deck_z(0.62) + 8.0, 6.0, 5.0, 4.0)
    # stern flag on a staff
    g.cyl("flag_pole", M["stainless"], tend_lx(0.04), 0.0, zd, zd + 95.0, 1.4)
    g.box("flag", M["navy"], tend_lx(0.04) - 14.0, 0.0, zd + 88.0, 24.0, 1.0, 16.0)
    # bow rails following the sheer, closing at the pulpit
    for sy in (-1.0, 1.0):
        feet = [(tend_lx(t), sy * 0.88 * tend_half(t), tend_deck_z(t)) for t in (0.68, 0.80, 0.90)]
        for lx, ly, z in feet:
            g.cyl("boat_rail_post", M["stainless"], lx, ly, z - 1.0, z + 52.0, 1.3)
        feet.append((tend_lx(0.98), 0.0, tend_deck_z(0.98)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (52.0, 28.0):
                g.tube("boat_rail", M["stainless"], (lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 1.1)
    count("tenders")


# ------------------------------------------------------------------ the club (one site, searched)
def build_club(b, M, G, clear, cx, cy):
    """Check the whole club site at (cx, cy), then build it and claim the box.
    Nothing is queued before the checks pass, so a blocked candidate leaves nothing."""
    f = Frame(b, cx, cy, DECK, 0.0)
    x0, x1, y0, y1 = f.aabb(SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1)
    what = f"yacht club bars at ({cx:.0f},{cy:.0f})"
    ok, why = spot_ok(cx, cy, x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    ok, why = open_water(x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    if not clear.is_clear(x0, x1, y0, y1, SITE_Z0, SITE_Z1, margin=MARGIN, what=what):
        return False
    seabed = trace_floor(cx, cy)
    log(f"{what}: open water, seabed at centre z {seabed if seabed is None else round(seabed)}")
    build_deck(f, M)
    build_finger(f, M)
    build_clubhouse(f, M)
    build_interior(f.sub(-850.0, 250.0, 0.0, 13.0), M, G)
    build_terrace_bar(f, M)
    build_dock_lounge(f, M)
    build_deck_life(f, M, G)
    # tenders tied at the floats, with bow and stern lines to the deck cleats
    for idx, tcx in enumerate(TENDER_LX):
        build_tender(b, M, G, idx, cx + tcx, cy + TENDER_LY)
        bow_a = (tcx + tend_lx(0.82), TENDER_LY + 0.84 * tend_half(0.82), tend_deck_z(0.82) + 5.0 - DECK)
        stern_a = (tcx + tend_lx(0.10), TENDER_LY + 0.84 * tend_half(0.10), tend_deck_z(0.10) + 5.0 - DECK)
        f.tube("rope", M["rope"], bow_a, (tcx + 330.0, -612.0, 11.0), 1.3)
        f.tube("rope", M["rope"], stern_a, (tcx - 330.0, -612.0, 11.0), 1.3)
    # warm shadowless lights: clubroom, terrace bar, dock lounge, east deck, club terrace
    for label, lx, ly, lz, inten, rad in (
            ("clubroom", -850.0, 250.0, 253.0, 900.0, 1000.0),
            ("terracebar", 240.0, 0.0, 253.0, 900.0, 1200.0),
            ("docklounge", 1050.0, -930.0, 200.0, 600.0, 1000.0),
            ("eastdeck", 1050.0, 40.0, 240.0, 500.0, 1100.0),
            ("clubterrace", -850.0, -320.0, 200.0, 400.0, 900.0)):
        wx, wy = f.w(lx, ly)
        LIGHT_Q.append((label, wx, wy, f.oz + lz, inten, rad))
    clear.claim(x0, x1, y0, y1, SITE_Z0, SITE_Z1)
    count("clubs")
    log(f"{CLUB_NAME}: built at ({cx:.0f},{cy:.0f}), deck top {DECK:.0f}, "
        f"2 tenders on the south face, roof burgee masthead z {DECK + 1008:.0f}")
    return True


# ------------------------------------------------------------------ texts and lights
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


# ------------------------------------------------------------------ run
def clear_old():
    """Destroy only this job's own pmybx_* actors from an earlier run; nothing else."""
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, WATER_IGNORE, CLEAR
    log(f"par_marina_yacht_bars: start (prefix {P}, folder {FOLDER})")
    # every material and mesh is loaded and checked before anything is destroyed
    M = build_materials()
    G = load_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run; the only actors this script ever destroys)")
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for dx, dy in NUDGES:
        if build_club(b, M, G, CLEAR, PREF_X + dx, PREF_Y + dy):
            made += 1
            break
    if not made:
        log("par_marina_yacht_bars: no clear spot in the search grid south of the Marina pad; "
            "nothing built (logged per candidate above)")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"par_marina_yacht_bars: done: {made} yacht club built; {STAT.get('instances', 0)} instanced pieces "
        f"in {STAT.get('ism_actors', 0)} actors, {STAT.get('texts', 0)} signs, {STAT.get('lights', 0)} "
        f"point lights, {CLEAR.skipped} spots skipped (blocked); tenders {STAT.get('tenders', 0)}, "
        f"second pass notes in the hand-in; nothing hidden, nothing destroyed except {P}")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_marina_yacht_bars")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pmybx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
