"""557. par_yacht_club (prefix pycx_, folder City/Paradise/YachtClub).

Job (unreal/Jobs/SWARM.md, table row 557, word for word): "A yacht club on the marina: a
clubhouse with a wraparound deck, a burgee mast, a dock bar, sun loungers, tenders tied at
the floats | pycx_ | City/Paradise/YachtClub | | open".

Governing section (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"), word for
word in short: "Same rules as 418-423: additions only, your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, never inside another job's footprint, and keep clear of
every earlier paradise and hangout job's pieces (read their prefixes at run time)." The
418-423 rules it cites are the same: additions only, Clearance before every piece, stand
on the traced ground (the water's surface for a floating piece), skip and log, invented
names, no people, no real brands, no browns on furniture, never inside another job's
footprint. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check
by another AI family). No final pass.

What it builds (ONE yacht club, checked and claimed whole, skipped and logged when no
clear spot is found): a floating club pontoon in open bay water east of job 29's marina
and east of job 270's sunset deck, reached by tender (the party-barge pattern, job 372):
- Pontoon deck 24 x 12 m, top z -3705 (45 cm over the water, city_marina's floating
  level), in three segments with 2 cm expansion gaps, dark floats below the waterline,
  a black rub strake on both long faces, a warm LED line under both deck edges, four
  steel mooring piles with wet bands, collars and caps, deck bollards with rope lines
  to the piles, steel tube railings (posts plus top and mid tubes) round every edge,
  with boarding gaps in the south rail opposite each tender.
- Clubhouse at the east end (8 x 8 m, one storey): a pale stone plinth, white corner
  piers, dark-metal mullions and full-height translucent glass on the south, north and
  east faces with a glazed door on the west face facing the dock bar, a white frieze
  and dark shadow band, and a deep-overhang white roof slab with a dark fascia, a lit
  cove under the overhang and a finished roof (membrane, HVAC box with grille slats
  and fan, vent stack, hatch). Inside, seen through the glass: an interior bar with
  back-bar shelves and lit bottles, stools and pendants, a lounge group (two sofas
  facing across a coffee table), a dining table for four, a chart-roll rack and a
  corner planter. A wraparound deck runs round the east, south and north walls between
  the walls and a low stone curb: sun loungers facing the water on all three sides,
  side tables, flower boxes on the curb and festoon strands overhead.
- A burgee mast on the east terrace: a 9.5 m white mast with collar rings, a yard arm
  with four signal flags hanging from it, a navy-and-white stepped burgee flying east
  from the masthead, a halyard and a floodlight head at its base. Festoon strands run
  from the masthead down to four festoon posts at the deck corners, with warm bulbs.
- A dock bar at the west end: granite counter with a marble top, steel reveals, a
  foot rail on brackets and an LED line, a back bar with two bottle shelves over a
  dark-glass mirror, five stools, lit bottles on the counter, a slatted stone
  pergola with pendants, and a lit DOCK BAR sign on its front beam facing the club.
  The club's name, COMPASS ROSE YACHT CLUB (invented), is on a lit panel hung under
  the clubhouse roof's south overhang, facing the water and the tenders.
- West-deck life: a fire-pit lounge in the south-west corner, two lounge chairs with
  a side table amidships, an umbrella table for four, a long planter with shrubs on
  the north side, potted palms in round planters at the north-west and south-west
  corners with uplights, deck bollard lights, and a life-ring cabinet (glass front,
  red cross inside) against the west rail.
- Three tenders tied at the floats along the south face, 30 cm off the deck on
  fenders: lofted bay-kit hulls (reused, job 1's meshes) with a grey sole, console
  with a raked glass screen, bench seats, a bow sunpad, an outboard motor, cleats,
  bow rails, port/starboard navigation lights (red to +y/port, green to -y/starboard,
  as fix 165 corrected out_ship) and a stern flag; bow and stern mooring lines run
  from their cleats to deck cleats on the club deck edge. Warm shadowless point
  lights: clubroom, dock bar, south terrace and mast flood (4 total).

Where: preferred centre (21200, 8000), yaw 0, in the open water east of job 270's
sunset deck (x 17406..19606, y 7520..8480) and of the fuel dock, south of the port
search water (job 61 needs y >= 11000 there), west of the far-shore east slab
(x 22900), clear of job 372's barge D (20500, 5500), job 371's island C (21500, 3500),
job 394's taxi stops, job 397's swim platforms and job 1's moored boats. The whole
site box (deck, piles, tenders, masthead) is searched at run time over a nudge grid
like par_water_taxis.py's: every candidate must pass the River Walk keep-out
(rw_keepout.py) at its corners and centre, miss the port search water, the far-shore
slabs, the east pad slab and the marina core rectangle, trace to open water at nine
points (seabed below the waterline, the water planes ignored), and pass
city_clear.Clearance(own_prefix="pycx_", allow_water=True) -- so every earlier job's
real pieces (marx_, hmrx_, pbgx_, pisx_, pwtx_, pspfx_, boatd_ ...) block at their
actual positions. First clear candidate wins and is claimed whole; if none is clear
the script logs it and builds nothing. Job 85 (marina_infill) already built a yacht
club ON the north pad and job 270 a yacht-club lounge on the fixed landing: this job
builds neither again -- it floats east of the marina the way jobs 29, 270, 372 and
394 already do.

Safety: the only actors ever destroyed are pycx_* from an earlier run of this script.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job (its section lists no hide-not-delete actors). Every piece stands on the floating
deck (traced water level, deck top -3705) or floats on the water. Materials and meshes
are reused from the bay, street-life and storefront kits on main (every path checked
under unreal/Content/ on this branch) and loaded before anything is destroyed; new flat
materials only in /Game/City/Paradise/YachtClub. No browns anywhere (ropes and soil are
neutral greys, cushions white/charcoal/navy). No people, no real brands.

Builders reused under the pycx_ prefix (copied, as the other paradise scripts do,
because those scripts run main() on import): Batch/Frame/ism_actor, the furniture
(bistro chairs, tables, umbrella, lounge chairs, stools, lanterns, fire pit), the
festoon strands, the bar and its bottles, the planters and palm planters, the glazed
fronts and sign patterns from hang_marina.py (job 270, photoreal-passed); the floating
pontoon deck/float/rub-strip look and 2 cm expansion gaps from city_marina.py (job 29);
the lofted-hull tender with its console, benches, rails, fenders and nav lights from
par_water_taxis.py (job 394); the whole-site search, seabed trace and spot checks from
par_water_taxis.py; the mooring piles and bollard lights from city_marina.py. Signs are
lit panels with TextRender actors just in front of the panel face, facing out.

Run in the live editor (PC session only):  py "Scripts/par_yacht_club.py"
Log: par_yacht_club.txt next to this script. Never saves. Safe to re-run: destroys
every pycx_* actor first, then rebuilds.
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ), floating deck top
-3705. Frame: +lx east (toward the open bay), +ly north (toward the quay), yaw 0.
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

P = "pycx_"
FOLDER = "City/Paradise/YachtClub"
ASSETS = "/Game/City/Paradise/YachtClub"
CLUB_NAME = "COMPASS ROSE YACHT CLUB"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top (city_marina)
MARGIN = 50.0                 # whole-site clearance margin, cm
PREF_X, PREF_Y = 21200.0, 8000.0
NUDGES = ((0.0, 0.0), (0.0, -700.0), (0.0, 700.0), (-700.0, 0.0), (700.0, 0.0),
          (0.0, -1400.0), (0.0, 1400.0), (-700.0, -700.0), (700.0, -700.0),
          (-700.0, 700.0), (700.0, 700.0), (0.0, -2100.0), (-1400.0, 0.0))
# Whole-site box in club-frame coordinates: piles at (+-1380, +-680), tender hulls to
# ly -840, burgee fly to lx +1273; the box carries every piece the club will queue.
SITE_LX0, SITE_LX1, SITE_LY0, SITE_LY1 = -1460.0, 1460.0, -880.0, 710.0
SITE_Z0, SITE_Z1 = WZ - 250.0, DECK + 990.0     # piles' foot to the masthead finial
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)       # port_entry island search (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)         # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)          # far-shore north slab + apron + margin
EAST_PAD = (23800.0, 41000.0, -10500.0, 12500.0)      # east pad slab (x 24000) + margin
MARINA_CORE = (6500.0, 17600.0, 5600.0, 12100.0)      # city_marina (job 29) footprint area
# Tenders: deck-frame centres along the south face (deck edge ly -600, 30 cm fender gap).
TENDER_LX = (-800.0, 0.0, 800.0)
TENDER_LY = -735.0
TEND_L, TEND_B = 620.0, 210.0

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
    print("[pycx] " + str(msg))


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
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pycx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "deck_alt": (None, "M_Pycx_DeckAlt", (0.51, 0.52, 0.53), 0.65, 0.0, 0.0),
    "float_dark": (None, "M_Pycx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pycx_Steel", (0.50, 0.51, 0.52), 0.35, 0.9, 0.0),
    "stainless": (BD + "M_Boatd_Stainless", "M_Pycx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "darkmetal": (SF + "MI_SF_BlackMetal", "M_Pycx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Pycx_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "stone": (SF + "MI_SF_PaleStone", "M_Pycx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "white": (None, "M_Pycx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "navy": (None, "M_Pycx_Navy", (0.04, 0.07, 0.13), 0.45, 0.1, 0.0),
    "composite": (None, "M_Pycx_Composite", (0.36, 0.37, 0.38), 0.60, 0.0, 0.0),
    "glass_dark": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pycx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Pycx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Pycx_WarmStrip", (1.0, 0.60, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Pycx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SF + "MI_SF_Amber", "M_Pycx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "wire": (LX + "M_Lifex_Wire", "M_Pycx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Pycx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Pycx_PlanterStone", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_Pycx_Soil", (0.020, 0.020, 0.020), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Pycx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Pycx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Pycx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Pycx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_sage": (LX + "M_Lifex_UmbSage", "M_Pycx_CanvasSage", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "marble": (None, "M_Pycx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "cushion_white": (None, "M_Pycx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Pycx_CushionCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "cushion_navy": (None, "M_Pycx_CushionNavy", (0.05, 0.08, 0.14), 0.90, 0.0, 0.0),
    "flower_white": (LX + "M_Lifex_FlowerWhite", "M_Pycx_FlowerWhite", (0.92, 0.90, 0.84), 0.7, 0.0, 0.0),
    "flower_gold": (LX + "M_Lifex_FlowerGold", "M_Pycx_FlowerGold", (0.85, 0.62, 0.18), 0.7, 0.0, 0.0),
    "rubber": (None, "M_Pycx_Rubber", (0.020, 0.020, 0.022), 0.80, 0.0, 0.0),
    "rope": (None, "M_Pycx_Rope", (0.58, 0.58, 0.56), 0.95, 0.0, 0.0),
    "fender": ("/Game/Bay/M_Bay_BoatWhite", "M_Pycx_FenderWhite", (0.78, 0.79, 0.80), 0.45, 0.0, 0.0),
    "boatwhite": ("/Game/Bay/M_Bay_BoatWhite", "M_Pycx_BoatWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "sign_panel": (None, "M_Pycx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "liquid_amber": (None, "M_Pycx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pycx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 1.2),
    "coal": (None, "M_Pycx_Coal", (0.045, 0.045, 0.045), 0.9, 0.0, 0.0),
    "red": (None, "M_Pycx_Red", (0.72, 0.07, 0.05), 0.50, 0.0, 0.3),
    "navred": (None, "M_Pycx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pycx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
    "gel_white": (BD + "M_Boatd_GelWhite", "M_Pycx_GelWhite", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "gel_grey": (BD + "M_Boatd_GelGrey", "M_Pycx_GelGrey", (0.45, 0.47, 0.49), 0.35, 0.0, 0.0),
    "gel_navy": (BD + "M_Boatd_GelNavy", "M_Pycx_GelNavy", (0.02, 0.05, 0.13), 0.25, 0.0, 0.0),
    "antifoul": (BD + "M_Boatd_Antifoul", "M_Pycx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "boat_glass": (BD + "M_Boatd_Glass", "M_Pycx_BoatGlass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "interior_floor": (SF + "MI_SF_InteriorFloor", "M_Pycx_InteriorFloor", (0.46, 0.47, 0.48), 0.70, 0.0, 0.0),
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
    M["club_glass"] = make_mat("M_Pycx_ClubGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.22)
    M["bottle_amber"] = make_mat("M_Pycx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    M["bottle_green"] = make_mat("M_Pycx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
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
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_yacht_club)")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh did not load: {path} (needed by par_yacht_club)")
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


def spot_ok(nx, ny, x0, x1, y0, y1):
    """River Walk keep-out, port search water, far-shore slabs, east pad and the marina core."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    if rects_overlap(box, PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
        return False, "inside the far-shore slab water"
    if rects_overlap(box, EAST_PAD):
        return False, "inside the east pad slab water"
    if rects_overlap(box, MARINA_CORE):
        return False, "inside the marina core (job 29)"
    return True, "clear of the keep-out, the port, the far shore and the marina core"


# ------------------------------------------------------------------ furniture (hang_marina, under pycx_)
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
    """Lit bottles along ly at a fixed lx (dock-bar shelves)."""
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


# ------------------------------------------------------------------ the pontoon deck
def build_deck(f, M):
    """Deck segments, floats, rub strakes, LED edges, piles, bollards, rails, cleats."""
    segs = ((-1200.0, -402.0, 0), (-400.0, 398.0, 1), (400.0, 1200.0, 0))   # 2 cm expansion gaps
    for x0, x1, alt in segs:
        f.slab("deck", M["deck_alt"] if alt else M["deck"], x0, x1, -600.0, 600.0, -15.0, 0.0)
        f.slab("deck_float", M["float_dark"], x0 + 40.0, x1 - 40.0, -540.0, 540.0, -165.0, -15.0)
    for sy in (-1.0, 1.0):                                   # rub strake + lit edge line
        f.slab("rub_strake", M["rubber"], -1200.0, 1200.0, sy * 600.0, sy * 608.0, -55.0, -35.0)
        f.slab("led_edge", M["led"], -1200.0, 1200.0, sy * 600.0, sy * 604.0, -6.0, -3.0)
    for px, py in ((-1380.0, -680.0), (-1380.0, 680.0), (1380.0, -680.0), (1380.0, 680.0)):
        f.cyl("pile", M["darkmetal"], px, py, -230.0, 115.0, 16.0)
        f.cyl("pile_wet", M["rubber"], px, py, -60.0, 15.0, 16.8)
        f.cyl("pile_collar", M["darkmetal"], px, py, 103.0, 109.0, 18.5)
        f.cyl("pile_cap", M["darkmetal"], px, py, 109.0, 115.0, 19.0)
        f.ell("pile_cap_top", M["darkmetal"], px, py, 115.0, 19.0, 19.0, 4.0)
        bx = 1080.0 if px > 0 else -950.0                    # its deck bollard, inboard
        by = (490.0 if px > 0 else 480.0) if py > 0 else (-490.0 if px > 0 else -480.0)
        f.cyl("bollard", M["darkmetal"], bx, by, 0.0, 55.0, 11.0)
        f.cyl("bollard_cap", M["darkmetal"], bx, by, 55.0, 60.0, 13.0)
        f.tube("rope", M["rope"], (bx, by, 58.0), (px, py, 106.0), 1.3)
        count("piles")
    # railings: south edge with a boarding gap opposite each tender, full north edge,
    # east/west edges without their own corner posts (the N/S runs already put them)
    gaps = [(tcx - 100.0, tcx + 100.0) for tcx in TENDER_LX]
    sx = -1194.0
    for gx0, _gx1 in gaps:
        rail_run(f, M, (sx, -594.0), (gx0, -594.0))
        sx = _gx1
    rail_run(f, M, (sx, -594.0), (1194.0, -594.0))
    rail_run(f, M, (-1194.0, 594.0), (1194.0, 594.0))
    rail_run(f, M, (1194.0, -594.0), (1194.0, 594.0), skip_first=True, skip_last=True)
    rail_run(f, M, (-1194.0, -594.0), (-1194.0, 594.0), skip_first=True, skip_last=True)
    for tcx in TENDER_LX:                                   # deck cleats for the tender lines
        cleat_x(f, M, tcx - 330.0, -575.0)
        cleat_x(f, M, tcx + 330.0, -575.0)
    for lx, ly in ((-550.0, -560.0), (550.0, -560.0), (-450.0, 560.0), (450.0, 560.0)):
        bollard_light(f, M, lx, ly)
    life_cabinet(f, M, -1158.0, -410.0)
    count("deck")


# ------------------------------------------------------------------ the clubhouse
def build_clubhouse(f, M):
    """Glass clubroom on a stone plinth with a wraparound terrace curb, deep-overhang
    roof, finished roof plant and the lit name panel under the south overhang."""
    f.slab("club_plinth", M["stone"], 180.0, 1020.0, -420.0, 420.0, 0.0, 12.0)
    f.slab("club_floor", M["interior_floor"], 202.0, 998.0, -398.0, 398.0, 12.0, 13.0)
    # wraparound-terrace curb: a low stone ring 40 cm wide, 50 cm clear of the walls
    f.slab("terrace_curb", M["stone"], 140.0, 1060.0, -470.0, -430.0, 0.0, 8.0)
    f.slab("terrace_curb", M["stone"], 140.0, 1060.0, 430.0, 470.0, 0.0, 8.0)
    f.slab("terrace_curb", M["stone"], 140.0, 180.0, -430.0, 430.0, 0.0, 8.0)
    f.slab("terrace_curb", M["stone"], 1020.0, 1060.0, -430.0, 430.0, 0.0, 8.0)
    # sills (z 12..30, sitting on the plinth top) and transoms (z 302..320) round the glass
    for sy in (-400.0, 400.0):
        f.box("club_sill", M["darkmetal"], 600.0, sy, 21.0, 800.0, 8.0, 18.0)
        f.box("club_transom", M["darkmetal"], 600.0, sy, 311.0, 800.0, 8.0, 18.0)
    f.box("club_sill", M["darkmetal"], 1000.0, 0.0, 21.0, 8.0, 800.0, 18.0)
    f.box("club_transom", M["darkmetal"], 1000.0, 0.0, 311.0, 8.0, 800.0, 18.0)
    f.box("club_transom", M["darkmetal"], 200.0, 0.0, 311.0, 8.0, 800.0, 18.0)
    for sy0, sy1 in ((-400.0, -60.0), (60.0, 400.0)):
        f.box("club_sill", M["darkmetal"], 200.0, (sy0 + sy1) / 2.0, 21.0, 8.0, abs(sy1 - sy0), 18.0)
    # glass panes between piers, translucent so the clubroom and its lights read through
    spans = ((209.0, 445.0), (455.0, 645.0), (655.0, 845.0), (855.0, 991.0))
    for x0, x1 in spans:
        for sy in (-400.0, 400.0):
            f.box("glass_club", M["club_glass"], (x0 + x1) / 2.0, sy, 166.0, x1 - x0, 2.0, 272.0)
    for y0, y1 in ((-391.0, -5.0), (5.0, 391.0)):
        f.box("glass_club", M["club_glass"], 1000.0, (y0 + y1) / 2.0, 166.0, 2.0, y1 - y0, 272.0)
    for y0, y1 in ((-391.0, -65.0), (65.0, 391.0)):
        f.box("glass_club", M["club_glass"], 200.0, (y0 + y1) / 2.0, 166.0, 2.0, y1 - y0, 272.0)
    f.box("glass_club", M["club_glass"], 200.0, 0.0, 262.0, 2.0, 110.0, 80.0)   # over the door
    # glazed west door, slightly inset, with a pull handle on two mounts
    f.box("glass_door", M["club_glass"], 200.0, 0.0, 117.0, 2.0, 104.0, 210.0)
    f.cyl("door_pull", M["stainless"], 196.0, 38.0, 90.0, 150.0, 1.5)
    for hz in (100.0, 140.0):
        f.box("door_pull_mount", M["stainless"], 197.5, 38.0, hz, 3.0, 2.0, 4.0)
    # corner piers (white, proud of both faces) and dark mullion piers
    for px, py in ((200.0, -400.0), (200.0, 400.0), (1000.0, -400.0), (1000.0, 400.0)):
        f.box("club_cornerpier", M["white"], px, py, 166.0, 18.0, 18.0, 308.0)
    for px in (450.0, 650.0, 850.0):
        for sy in (-400.0, 400.0):
            f.box("club_mullion", M["darkmetal"], px, sy, 166.0, 10.0, 16.0, 308.0)
    f.box("club_mullion", M["darkmetal"], 1000.0, 0.0, 166.0, 16.0, 10.0, 308.0)
    for sy in (-60.0, 60.0):
        f.box("club_jamb", M["darkmetal"], 200.0, sy, 118.0, 16.0, 10.0, 212.0)
    # frieze band, dark shadow band, interior ceiling with warm discs
    for sy in (-400.0, 400.0):
        f.box("club_frieze", M["white"], 600.0, sy, 330.0, 818.0, 16.0, 20.0)
    f.box("club_frieze", M["white"], 1000.0, 0.0, 330.0, 16.0, 784.0, 20.0)
    f.box("club_frieze", M["white"], 200.0, 0.0, 330.0, 16.0, 784.0, 20.0)
    f.slab("club_shadowband", M["darkmetal"], 220.0, 980.0, -410.0, 410.0, 340.0, 352.0)
    f.slab("club_ceiling", M["white"], 240.0, 960.0, -380.0, 380.0, 328.0, 340.0)
    for px, py in ((450.0, -180.0), (450.0, 180.0), (750.0, -180.0), (750.0, 180.0)):
        f.cyl("lens_disc", M["lens"], px, py, 324.0, 328.0, 26.0)
    # roof: white slab with overhang, dark fascia on its faces, lit cove underneath
    f.slab("club_roof", M["white"], 90.0, 1110.0, -510.0, 510.0, 352.0, 376.0)
    f.slab("club_fascia", M["darkmetal"], 90.0, 1110.0, -518.0, -510.0, 356.0, 372.0)
    f.slab("club_fascia", M["darkmetal"], 90.0, 1110.0, 510.0, 518.0, 356.0, 372.0)
    f.slab("club_fascia", M["darkmetal"], 1110.0, 1118.0, -510.0, 510.0, 356.0, 372.0)
    f.slab("club_fascia", M["darkmetal"], 82.0, 90.0, -510.0, 510.0, 356.0, 372.0)
    f.box("led_cove", M["led"], 600.0, -490.0, 350.0, 940.0, 4.0, 4.0)
    f.box("led_cove", M["led"], 600.0, 490.0, 350.0, 940.0, 4.0, 4.0)
    f.box("led_cove", M["led"], 1094.0, 0.0, 350.0, 4.0, 940.0, 4.0)
    f.box("led_cove", M["led"], 106.0, 0.0, 350.0, 4.0, 940.0, 4.0)
    f.slab("roof_membrane", M["composite"], 130.0, 1070.0, -470.0, 470.0, 376.0, 377.0)
    # roof plant: HVAC box with south grille slats and a fan, a vent stack, a roof hatch
    f.box("hvac_body", M["darkmetal"], 450.0, 230.0, 432.0, 180.0, 120.0, 110.0)
    for hz in (400.0, 425.0, 450.0, 475.0):
        f.box("hvac_grille", M["black"], 450.0, 168.0, hz, 120.0, 4.0, 5.0)
    f.cyl("hvac_fan", M["black"], 450.0, 230.0, 487.0, 493.0, 34.0)
    f.cyl("hvac_hub", M["darkmetal"], 450.0, 230.0, 493.0, 498.0, 9.0)
    f.cyl("vent_stack", M["steel"], 850.0, -260.0, 377.0, 462.0, 12.0)
    f.cyl("vent_collar", M["steel"], 850.0, -260.0, 447.0, 453.0, 16.0)
    f.cyl("vent_cap", M["darkmetal"], 850.0, -260.0, 462.0, 468.0, 19.0)
    f.box("roof_hatch", M["white"], 700.0, 300.0, 387.0, 90.0, 90.0, 20.0)
    f.box("roof_hatch_lid", M["darkmetal"], 700.0, 300.0, 399.0, 100.0, 100.0, 4.0)
    f.box("roof_hatch_handle", M["darkmetal"], 700.0, 300.0, 403.0, 20.0, 20.0, 4.0)
    # lit name panel hung under the south overhang, facing the water and the tenders
    f.box("sign_panel", M["sign_panel"], 550.0, -484.0, 322.0, 580.0, 4.0, 44.0)
    for hx in (320.0, 550.0, 780.0):
        f.cyl("sign_hanger", M["darkmetal"], hx, -484.0, 344.0, 352.0, 1.6)
    f.box("led_sign", M["led"], 550.0, -487.2, 305.0, 560.0, 1.6, 2.0)
    f.text("club_sign", CLUB_NAME, 550.0, -489.0, 322.0, -90.0, 30.0, WHITE_TEXT)
    count("clubhouse")


def build_interior(fi, M, G):
    """The clubroom inside the glass (fi oz = club floor top): bar and shelves to the
    north, a sofa lounge group, a dining table, a chart rack and a corner planter."""
    # interior bar along the north glass, stools to its south
    f = fi
    f.box("ibar_counter", M["granite"], 600.0, 300.0, 52.0, 380.0, 52.0, 104.0)
    f.box("ibar_top", M["marble"], 600.0, 300.0, 106.0, 410.0, 68.0, 4.0)
    f.box("ibar_footrail", M["stainless"], 600.0, 258.0, 27.0, 360.0, 3.0, 3.0)
    for bx in (480.0, 600.0, 720.0):
        f.box("ibar_footrail_arm", M["stainless"], bx, 267.5, 27.0, 3.0, 17.0, 2.0)
    f.box("ibar_backpanel", M["darkmetal"], 600.0, 368.0, 157.0, 380.0, 6.0, 106.0)
    f.box("glass_mirror", M["glass_dark"], 600.0, 371.7, 163.0, 380.0, 1.4, 90.0)
    for hz in (138.0, 178.0):
        f.slab("ibar_shelf", M["granite"], 420.0, 780.0, 340.0, 366.0, hz, hz + 3.0)
        f.box("led_shelf", M["led"], 600.0, 339.2, hz - 1.0, 360.0, 1.6, 2.0)
    bottle_row_x(f, M, 353.0, 141.0, [float(v) for v in range(440, 761, 24)], 0)
    bottle_row_x(f, M, 353.0, 181.0, [float(v) for v in range(440, 761, 24)], 1)
    bottle_row_x(f, M, 300.0, 108.0, [float(v) for v in range(450, 761, 60)], 2)
    for sx in (480.0, 600.0, 720.0):
        bar_stool(f, M, sx, 228.0)
    for px in (500.0, 600.0, 700.0):                     # pendants over the bar
        f.cyl("pendant_wire", M["black"], px, 300.0, 228.0, 315.0, 1.0)
        f.cyl("pendant_cap", M["black"], px, 300.0, 222.0, 228.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], px, 300.0, 215.0, 7.0, 7.0, 8.0)
    # lounge group: two sofas facing across a coffee table
    sofa(f, M, 465.0, -100.0, 0.0, "cushion_navy")
    sofa(f, M, 735.0, -100.0, 180.0, "cushion_navy")
    g = f.sub(600.0, -100.0)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 42.0, 45.0, 38.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 43.8, 44.4, 38.6)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 2.0, 42.0, 2.8)
    g.cyl("table_frame", M["darkmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)
    lantern(f, M, 600.0, -100.0, 45.0)
    # dining table for four in the south-west of the room
    table_round(f, M, 380.0, -280.0, r=50.0)
    bistro_chair(f, M, 308.0, -280.0, 0.0)
    bistro_chair(f, M, 452.0, -280.0, 180.0)
    bistro_chair(f, M, 380.0, -208.0, -90.0)
    bistro_chair(f, M, 380.0, -352.0, 90.0)
    lantern(f, M, 392.0, -272.0, 75.0)
    # chart-roll rack against the west glass, south of the door swing
    f.box("chart_cheek", M["darkmetal"], 240.0, -350.0, 75.0, 36.0, 6.0, 150.0)
    f.box("chart_cheek", M["darkmetal"], 240.0, -130.0, 75.0, 36.0, 6.0, 150.0)
    f.slab("chart_shelf", M["darkmetal"], 222.0, 258.0, -350.0, -130.0, 0.0, 6.0)
    for hz in (55.0, 90.0, 125.0):
        f.tube("chart_roll", M["fender"], (240.0, -347.0, hz), (240.0, -133.0, hz), 5.0)
    # corner planter in the north-east of the room
    f.box("int_planter", M["planter"], 880.0, 330.0, 21.0, 110.0, 90.0, 42.0)
    f.slab("int_planter_soil", M["soil"], 832.0, 928.0, 290.0, 370.0, 42.0, 45.0)
    f.ell("leaf_shrub", M["leaf"], 880.0, 330.0, 70.0, 26.0, 22.0, 24.0)
    f.ell("leaf_shrub", M["leaf2"], 845.0, 312.0, 62.0, 18.0, 16.0, 18.0)
    count("interior")


# ------------------------------------------------------------------ the dock bar
def build_dockbar(f, M):
    """Bar at the west end: counter facing east, back bar and bottle shelves at the
    west rail, five stools, a slatted pergola with pendants and a lit front sign."""
    f.box("bar_counter", M["granite"], -920.0, 0.0, 54.0, 55.0, 560.0, 108.0)
    f.box("bar_counter_top", M["marble"], -920.0, 0.0, 110.0, 71.0, 590.0, 4.0)
    for ly in range(-255, 256, 34):
        f.box("bar_reveal", M["stainless"], -891.7, float(ly), 54.0, 1.6, 3.0, 96.0)
    f.box("bar_footrail", M["stainless"], -876.0, 0.0, 27.0, 3.0, 380.0, 3.0)
    for ly in (-150.0, 0.0, 150.0):
        f.box("bar_footrail_arm", M["stainless"], -885.0, ly, 27.0, 16.0, 3.0, 2.0)
    f.box("led_counter", M["led"], -891.7, 0.0, 105.0, 1.6, 560.0, 1.8)
    # back bar: cabinet, shelving panel with a dark-glass mirror, two lit shelves
    f.box("bar_backcab", M["granite"], -1115.0, 0.0, 52.0, 50.0, 420.0, 104.0)
    f.box("bar_backtop", M["marble"], -1115.0, 0.0, 105.75, 60.0, 440.0, 3.5)
    f.box("bar_shelfpanel", M["darkmetal"], -1135.0, 0.0, 163.0, 6.0, 420.0, 118.0)
    f.box("glass_mirror", M["glass_dark"], -1131.3, 0.0, 163.0, 1.4, 400.0, 100.0)
    for hz in (140.0, 182.0):
        f.slab("bar_shelf", M["granite"], -1132.0, -1100.0, -205.0, 205.0, hz, hz + 3.0)
        f.box("led_shelf", M["led"], -1099.2, 0.0, hz - 1.0, 1.6, 400.0, 2.0)
    ys = [float(v) for v in range(-180, 181, 24)]
    bottle_row_y(f, M, -1116.0, 143.0, ys, 1)
    bottle_row_y(f, M, -1116.0, 185.0, ys, 2)
    bottle_row_y(f, M, -1115.0, 107.5, ys[::2], 0)
    for ly in (-200.0, -100.0, 0.0, 100.0, 200.0):
        bar_stool(f, M, -845.0, ly)
    # slatted pergola over counter and back bar, pendants, lit front sign
    for px in (-870.0, -1175.0):
        for py in (-215.0, 215.0):
            f.box("bar_post", M["stone"], px, py, 142.0, 8.0, 8.0, 284.0)
    for py in (-215.0, 215.0):
        f.box("bar_beam", M["stone"], -1022.5, py, 280.0, 322.0, 9.0, 10.0)
    px = -1168.0
    while px <= -878.0:
        f.box("bar_slat", M["stone"], px, 0.0, 278.0, 12.0, 480.0, 6.0)
        px += 28.0
    f.box("led_beam", M["led"], -868.0, 0.0, 275.0, 6.0, 410.0, 2.0)
    for ly in (-120.0, 0.0, 120.0):
        f.cyl("pendant_wire", M["black"], -904.0, ly, 228.0, 275.0, 1.0)
        f.cyl("pendant_cap", M["black"], -904.0, ly, 220.0, 228.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], -904.0, ly, 212.0, 7.0, 7.0, 8.0)
    f.box("sign_panel", M["sign_panel"], -860.0, 0.0, 237.0, 4.0, 400.0, 54.0)
    for ly in (-170.0, 170.0):
        f.box("sign_hanger", M["darkmetal"], -860.0, ly, 269.5, 3.0, 3.0, 11.0)
    f.box("led_sign", M["led"], -857.2, 0.0, 214.0, 1.6, 380.0, 2.0)
    f.text("dockbar_sign", "DOCK BAR", -855.0, 0.0, 237.0, 0.0, 20.0, WHITE_TEXT)
    count("dock_bars")


# ------------------------------------------------------------------ terrace and west deck
def build_terrace(f, M, G):
    """Wraparound-terrace loungers, flower boxes on the curb, the west-deck furniture:
    fire-pit lounge, lounge pair, umbrella table, north planter and two palm planters."""
    # sun loungers on the wraparound deck, facing out over the water on three sides
    for lx in (450.0, 650.0, 850.0):
        lounge_chair(f, M, lx, -515.0, -90.0, "cushion_white")
    for lx in (350.0, 550.0, 750.0):
        lounge_chair(f, M, lx, 515.0, 90.0, "cushion_white")
    lounge_chair(f, M, 1120.0, 170.0, 0.0, "cushion_white")
    lounge_chair(f, M, 1120.0, -170.0, 0.0, "cushion_white")
    for lx, ly in ((550.0, -515.0), (750.0, -515.0), (450.0, 515.0), (650.0, 515.0), (1150.0, 0.0)):
        side_table(f, M, lx, ly)
    lantern(f, M, 1150.0, 0.0, 47.0)
    count("sun_loungers", 8)
    # flower boxes sitting on the south curb, flowers to the terrace
    for fx0, fx1 in ((350.0, 550.0), (650.0, 850.0)):
        fcx = (fx0 + fx1) / 2.0
        f.box("flowerbox_body", M["white"], fcx, -448.0, 19.0, fx1 - fx0, 40.0, 22.0)
        f.slab("flowerbox_soil", M["soil"], fx0 + 4.0, fx1 - 4.0, -464.0, -432.0, 30.0, 33.0)
        for i, lx in enumerate((fx0 + 40.0, fcx, fx1 - 40.0)):
            f.ell("flowerbox_leaf", M["leaf"], lx, -448.0, 42.0, 18.0, 15.0, 13.0)
            f.ell("flower_dot", M["flower_white" if i % 2 else "flower_gold"], lx + 8.0, -458.0, 46.0, 3.2, 3.2, 2.6)
    # west deck: fire-pit lounge in the south-west corner
    fire_pit(f, M, -850.0, -410.0)
    lounge_chair(f, M, -690.0, -410.0, 180.0, "cushion_char")
    lounge_chair(f, M, -1010.0, -410.0, 0.0, "cushion_char")
    lounge_chair(f, M, -850.0, -540.0, 90.0, "cushion_char")
    # a lounge pair amidships facing the tenders, umbrella table behind it
    lounge_chair(f, M, -650.0, -300.0, -90.0, "cushion_navy")
    lounge_chair(f, M, -450.0, -300.0, -90.0, "cushion_navy")
    side_table(f, M, -550.0, -300.0)
    lantern(f, M, -550.0, -300.0, 47.0)
    table_round(f, M, -450.0, 120.0, r=34.0)
    bistro_chair(f, M, -392.0, 120.0, 180.0)
    bistro_chair(f, M, -508.0, 120.0, 0.0)
    bistro_chair(f, M, -450.0, 178.0, -90.0)
    bistro_chair(f, M, -450.0, 62.0, 90.0)
    lantern(f, M, -440.0, 130.0, 75.0)
    umbrella(f, M, -450.0, 120.0, "canvas_cream")
    count("umbrellas")
    # long planter along the north side and palms at the west corners
    planter_lx(f, M, G, -350.0, 520.0, 700.0)
    palm_planter(f, M, G, -1080.0, 500.0, 30.0)
    palm_planter(f, M, G, -1065.0, -505.0, 200.0)
    count("terrace")


# ------------------------------------------------------------------ burgee mast
def build_mast(f, M):
    """The burgee mast on the east terrace: collars, yard with signal flags, a stepped
    navy-and-white burgee at the masthead, a halyard and a floodlight head."""
    f.cyl("mast_base", M["white"], 1100.0, 0.0, 0.0, 26.0, 20.0)
    f.cyl("mast", M["white"], 1100.0, 0.0, 26.0, 950.0, 7.0)
    for hz in (300.0, 600.0):
        f.cyl("mast_collar", M["darkmetal"], 1100.0, 0.0, hz, hz + 8.0, 9.5)
    f.tube("mast_yard", M["white"], (1100.0, -175.0, 875.0), (1100.0, 175.0, 875.0), 3.5)
    for ly, mk in ((-135.0, "canvas_navy"), (-45.0, "canvas_cream"), (45.0, "canvas_sage"), (135.0, "canvas_navy")):
        f.box("signal_flag", M[mk], 1100.0, ly, 856.0, 2.0, 55.0, 40.0)
    for k in range(16):                                     # stepped pennant: 5 cm bands, triangular fly
        zc = 887.5 + 5.0 * k
        ln = max(18.0, 175.0 * (1.0 - abs(zc - 925.0) / 42.0))
        mk = "white" if abs(zc - 925.0) < 14.0 else "navy"
        f.box("burgee", M[mk], 1108.0 + ln / 2.0, 0.0, zc, ln, 2.0, 5.0)
    f.ell("mast_finial", M["stainless"], 1100.0, 0.0, 958.0, 8.0, 8.0, 8.0)
    f.tube("halyard", M["darkmetal"], (1110.0, 0.0, 885.0), (1110.0, 0.0, 60.0), 1.0)
    f.box("flood_head", M["darkmetal"], 1122.0, 0.0, 120.0, 10.0, 22.0, 12.0)
    f.box("lens_flood", M["lens"], 1128.0, 0.0, 120.0, 2.0, 16.0, 8.0)
    count("burgee_masts")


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
    colours = (("gel_white", "gel_navy"), ("gel_grey", "gel_white"), ("gel_white", "gel_navy"))
    top_mat, stripe_mat = colours[idx % 3]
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
    what = f"yacht club at ({cx:.0f},{cy:.0f})"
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
    build_deck(f, M)
    build_clubhouse(f, M)
    build_interior(f.sub(0.0, 0.0, 0.0, 13.0), M, G)
    build_dockbar(f, M)
    build_terrace(f, M, G)
    build_mast(f, M)
    # festoon posts and the strands from the masthead down to them
    posts = ((1100.0, 530.0), (1100.0, -530.0), (-1150.0, 380.0), (-1150.0, -300.0))
    for px, py in posts:
        festoon_post(f, M, px, py)
    for px, py in posts:
        strand3(f, M, (1100.0, 0.0, 935.0), (px, py, 258.0))
    # tenders tied at the floats, with bow and stern lines to the deck cleats
    for idx, tcx in enumerate(TENDER_LX):
        build_tender(b, M, G, idx, cx + tcx, cy + TENDER_LY)
        bow_a = (tcx + tend_lx(0.82), TENDER_LY + 0.84 * tend_half(0.82), tend_deck_z(0.82) + 5.0 - DECK)
        stern_a = (tcx + tend_lx(0.10), TENDER_LY + 0.84 * tend_half(0.10), tend_deck_z(0.10) + 5.0 - DECK)
        f.tube("rope", M["rope"], bow_a, (tcx + 330.0, -575.0, 11.0), 1.3)
        f.tube("rope", M["rope"], stern_a, (tcx - 330.0, -575.0, 11.0), 1.3)
    # warm shadowless lights: clubroom, dock bar, south terrace, mast flood
    for label, lx, ly, lz, inten, rad in (
            ("clubroom", 600.0, 0.0, 260.0, 1200.0, 1100.0),
            ("dockbar", -1020.0, 0.0, 235.0, 900.0, 1200.0),
            ("terrace", 700.0, -560.0, 240.0, 600.0, 1200.0),
            ("mastflood", 1150.0, 0.0, 130.0, 400.0, 800.0)):
        wx, wy = f.w(lx, ly)
        LIGHT_Q.append((label, wx, wy, f.oz + lz, inten, rad))
    clear.claim(x0, x1, y0, y1, SITE_Z0, SITE_Z1)
    count("clubs")
    log(f"{CLUB_NAME}: built at ({cx:.0f},{cy:.0f}), deck top {DECK:.0f}, "
        f"3 tenders on the south face, burgee masthead z {DECK + 965:.0f}")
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
    """Destroy only this job's own pycx_* actors from an earlier run; nothing else."""
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, WATER_IGNORE, CLEAR
    log(f"par_yacht_club: start (prefix {P}, folder {FOLDER})")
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
        log("par_yacht_club: no clear spot in the search grid east of the marina; "
            "nothing built (logged per candidate above)")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"par_yacht_club: done: {made} yacht club built; {STAT.get('instances', 0)} instanced pieces "
        f"in {STAT.get('ism_actors', 0)} actors, {STAT.get('texts', 0)} signs, {STAT.get('lights', 0)} "
        f"point lights, {CLEAR.skipped} spots skipped (blocked); tenders {STAT.get('tenders', 0)}, "
        f"second pass notes in the hand-in; nothing hidden, nothing destroyed except {P}")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_yacht_club")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pycx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
