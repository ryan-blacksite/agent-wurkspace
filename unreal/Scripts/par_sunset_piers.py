"""639. par_sunset_piers (label prefix pspix_, folder City/Paradise/SunsetPiers).

SWARM.md table row 639, word for word:
    "Sunset piers on the west-facing shores: a long timber pier, benches, lamp posts,
     a round platform at the end with a small bar | pspix_ | City/Paradise/SunsetPiers | | open"

Governing rules (SWARM.md intro + RULES.md city build-out): additions only; every spot
checked with city_clear.Clearance before anything is placed and claimed after; stand on
clear.ground(x, y), never a guessed height; invented names only, no people, no real
brands; no browns on anything new (so "timber" here is weathered grey timber planking,
the par_boardwalk grey-composite precedent, not saturated brown wood); never build on
Ryan's tower or inside another job's footprint - skip and log instead; stay off the
River Walk keep-out (rw_keepout.py), the shipping lanes, the port search water and the
marina berths. Ryan's utopia rule (Dec 13): tons of places to hang out and enjoy the
ambiance - a sunset pier with benches, lamps and a small bar is exactly that.

What it builds and where (runtime-checked, nothing guessed in advance): up to two
sunset piers off the east pad's west waterfront (bay_slab_e, x 24000..40000,
y -10000..12000 - the pad's west face looks west over the bay water, so both piers face
the sunset). Each pier is a long timber pier running west from the slab face
(world x 24000): a flat root landing butting the coping, four steps up to a planked
stem 6 m wide at 1.4 m over the water, steel piles to the traced seabed, railings both
edges, globe lamp posts with festoon strings across the stem, benches facing the water,
an entry sign at the root ("WESTLIGHT" / "EMBER COVE"), and a round platform
(14 m across) at the end with a small bar on its north side (counter, stools, back-bar
shelves with bottles, a slatted pergola roof, lit name sign), benches round the rim
facing the sunset, a coin telescope, planters, railing round the rim (open only where
the stem lands) and warm shadowless point lights.

Site search: candidate pier centres along the west waterfront are tried in a fixed
order (north stretch first at y 8200, south stretch at y -5500, then fallbacks),
built centres keep at least 45 m apart, and the first two candidates that pass every
check win. Each candidate is refused, with the reason logged, when any of these fail:
the traced root ground on the waterfront walk is not flat at coping height; the traced
floor under the stem/platform is not open water; any footprint sample is inside the
River Walk keep-out or the north-east ship-channel wedge; the stem or platform
rectangle touches the canal mouth corridor east of the pad (y -2100..2100 west of the
face), the three par_island_clubs islands or the four par_party_barges (the boardwalk
job's expanded exclusion rectangles, centres and sizes from those scripts), or the
port_entry search water (district_plan.PORT_SEARCH); or city_clear reports the stem,
platform, bar or entry-sign box blocked (allow_water=True, as every over-water job
here does: the bay water rectangle is waived, real obstacles are not). If no candidate
passes, nothing is built and the log says so.

Safety: the ONLY actors ever destroyed are pspix_* from a previous run of this script;
nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.
Every reused mesh/material path was verified under unreal/Content/ on this branch and
is re-checked at run time before the old build is touched, so a missing asset leaves a
previous build intact. New flat materials (weathered grey deck planks, dark substrate)
go in /Game/City/Paradise/SunsetPiers. All pieces are instanced (one ISM actor per
part and material). The walkway rail round the east pad's edge still runs across each
pier root exactly as the bay rail crosses the existing bay piers and the job 392
boardwalk pier (the PC opens a gate there; this script touches nothing existing).

Photoreal pass (job 678, pass_par_sunset_piers, SubQ Savant 1.4 Free): the same prefix,
folder and piers, raised to the photoreal bar with real kit meshes that already
exist on main; every swap keeps its built piece as the fallback when a mesh does not
load, so a stale Content folder never costs the old build:
  * railings: 3 cm glass infill panels in a steel shoe between the posts (the flat
    mid-rail is gone) along the stem and round the platform rim;
  * lamps: the real tapered LampX pole on its base plate and foot flare, and the globe
    is lit glass now - a clear glass shell with a warm bulb inside (it was an opaque
    glowing ball); the same posts stand in the same places;
  * bar: the real 6 m counter (body, steel fins, stone top), the real back bar with its
    shelves and warm strip, real counter stools, real lathed glass bottles, a real sign
    panel and LED lines under the counter top and shelves;
  * planter boxes: the real chamfered stone planter with coping and soil;
  * telescope: the real telescope kit;
  * festoon bulbs: the real bulb mesh, and the stem fascia is the real chamfered
    steel edge-beam section;
  * the root landing is over the water too and had no guard rail at all: both of its
    sides now have posts, a top rail and glass infill, with a sloped handrail up the
    steps to the stem rail.
Moved, and logged: the 3 stools 30 cm toward the counter (they stood 70 cm off it),
the menu board to a hanger under the back pergola beam on the real back bar (the real
shelves run the old cabinet face's full width) and the bottles onto the real shelves;
the real back bar is scaled to 480 cm so its ends stay inside the platform guard
rail (the 600 cm kit reaches past it). Nothing is hidden; the only actors destroyed
are pspix_* from a previous run.

Run in the live editor (PC session only):
    py "Scripts/par_sunset_piers.py"
Log: par_sunset_piers.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750 (tower_city_bay.WZ); pier deck top 140 cm
over it (the par_overwater_dining deck height).
Local frame per pier: origin at (24000, cy) on the slab's west face, +lx west over
the water toward the sunset, +ly south along the shore, lz up from the deck top.
Model: SubQ Savant 1.4 Free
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

P = "pspix_"
FOLDER = "City/Paradise/SunsetPiers"
GAME = "/Game/City/Paradise/SunsetPiers"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)
PT = WZ + 140.0              # stem/platform deck top: 1.4 m over the water
ROOT_X = 24000.0             # east pad slab west face; piers start here and run west
PAD_Y = (-10000.0, 12000.0)  # bay_slab_e y range (root landing must land on it)
ROOT_G_BAND = (-3726.0, -3712.0)   # traced walk/coping top band (blocks json: coping -3719)

STEM_HALF = 300.0            # stem half width (6 m stem)
STEM_LX1 = 3400.0            # stem substrate/planks end here (disc tangent point)
PLAT_LX = 4100.0             # round platform centre, lx from the slab face
PLAT_R = 700.0               # round platform radius (14 m across)
STEP_LX0 = 500.0             # root landing runs lx 0..500 at coping height
STEP_RUN = 35.0              # per tread (4 treads up to the plateau)
N_STEPS = 4
MAX_PIERS = 2
MIN_SEP = 4500.0             # built pier centres keep this far apart along y

# Candidate pier centres (world y) along the east pad's west waterfront, tried in
# order. 8200 (north stretch) and -5500 (the gap between the VELVET CURRENT and
# GOLDEN WAKE barges) go first; the rest are fallbacks if those spots are blocked
# on the day (a beach-club walk piece at the root, a swim platform in the water).
CANDIDATES = (8200.0, -5500.0, 9400.0, -4900.0, 10200.0, -6100.0, 7000.0, -6700.0,
              8800.0, -4300.0, 7600.0, -7500.0, 6200.0, -3500.0, 10800.0, -8300.0)
PIER_NAMES = ("WESTLIGHT", "EMBER COVE")
BAR_NAMES = ("WESTLIGHT BAR", "EMBER COVE BAR")

# Hard exclusion rectangles (world x0, x1, y0, y1) for neighbouring waters, each
# expanded past the built piece it protects (the par_boardwalk.py set, verified
# against par_island_clubs.py preferred centres 15000/-5500, 20000/-1500, 21500/3500
# with 2750x2000 sand half-extents and par_party_barges.py centres/sizes, plus the
# canal mouth west of the east pad, corridor y -2000..2000 per bayx_east_towers.py).
EXCL_RECTS = [
    ("canal mouth", 18500.0, 24250.0, -2100.0, 2100.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
]

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "glassclear": "/Game/City/Paradise/SkyPools/M_Pskx_Glass",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"    # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"    # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"          # 100 x 100 x 100 chamfered bar, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing real kit meshes the photoreal pass swaps in (every path checked under
# unreal/Content on this branch). A missing mesh is logged once at load and its
# builder keeps the built piece, so a stale Content folder never stops the run.
KIT_PATHS = {
    "pane": "/Game/City/Paradise/SkyPools/SM_Pskx_Pane",              # 100 x 3 x 100 glass sheet, centred
    "led": "/Game/City/Paradise/SkyPools/SM_Pskx_Led",                # 100 x 2 x 3 light line, centred
    "edge_beam": "/Game/City/Paradise/SkyPools/SM_Pskx_EdgeBeam",     # 100 x 14 x 21.5 steel fascia, centred
    "planter_stone": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterStone",  # 95 square, z 0..52
    "planter_cope": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterCope",    # coping ring, z 52..58
    "planter_soil": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterSoil",    # soil pad, z 48..54
    "bottle": "/Game/City/Paradise/SkyPools/SM_Pskx_Bottle",          # 32 cm lathed bottle, base pivot
    "sign_panel": "/Game/City/Paradise/SkyPools/SM_Pskx_SignPanel",    # 8 x 500 x 60, base pivot
    "bar_body": "/Game/City/Hangout/Hillside/SM_Hhlx_BarBody600",     # 70 deep x 600 long, z 0..104
    "bar_fins": "/Game/City/Hangout/Hillside/SM_Hhlx_BarFins600",
    "bar_top": "/Game/City/Hangout/Hillside/SM_Hhlx_BarTop600",       # 92 x 612 x 7, z 104..111
    "back_frame": "/Game/City/Hangout/Hillside/SM_Hhlx_BackFrame600",  # 40 x 600, z 0..214
    "back_shelf": "/Game/City/Hangout/Hillside/SM_Hhlx_BackShelf600",
    "back_strip": "/Game/City/Hangout/Hillside/SM_Hhlx_BackStrip600",
    "stool_metal": "/Game/City/Hangout/Hillside/SM_Hhlx_StoolMetal",   # base to z 106
    "stool_seat": "/Game/City/Hangout/Hillside/SM_Hhlx_StoolSeat",
    "stool_back": "/Game/City/Hangout/Hillside/SM_Hhlx_StoolBack",
    "tel_base": "/Game/City/Hangout/Hillside/SM_Hhlx_TelBase",
    "tel_post": "/Game/City/Hangout/Hillside/SM_Hhlx_TelPost",
    "tel_yoke": "/Game/City/Hangout/Hillside/SM_Hhlx_TelYoke",
    "tel_tube": "/Game/City/Hangout/Hillside/SM_Hhlx_TelTube",
    "bulb": "/Game/City/Hangout/Hillside/SM_Hhlx_Bulb",               # 13 cm bulb, base pivot
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",               # 90 x 90 x 16 plate
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",               # 34 cm foot flare
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",               # 800 cm tapered pole
}
KIT = {}

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED_CACHE = {}


def log(msg):
    L.append(str(msg))
    print("[pspix] " + str(msg))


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
        raise RuntimeError(f"mesh for {label} did not load")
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
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError(f"pspix part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"pspix part {key} mixes materials")
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log(f"actor {P}{key}: {len(ts)} instances")
        self.q = {}
        return actors, instances


class Frame:
    """Local frame: lx west over the water (world -x), ly south along the shore (world -y),
    lz up from the plateau deck top PT. Built at yaw 180 so the boardwalk recipes turn
    with it: local +lx is the sunset direction, local -ly is the shore's north side."""

    def __init__(self, bt, ox, oy, oz, yaw=180.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = bt, ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def pt3(self, lx, ly, lz):
        x, y = self.pt(lx, ly)
        return (x, y, self.oz + lz)

    def boxr(self, key, mat_key, lx0, lx1, ly0, ly1, lz0, lz1, shadow=True):
        """A box from local ranges (centre placed through the frame, yaw kept)."""
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        lz0, lz1 = sorted((lz0, lz1))
        sx, sy, sz = lx1 - lx0, ly1 - ly0, lz1 - lz0
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def boxc(self, key, mat_key, lx, ly, lz, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at a local point; sizes along the frame axes turned by dyaw."""
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r):
        """A vertical cylinder from lz0 to lz1 at (lx, ly), radius r."""
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0))

    def ell(self, key, mat_key, lx, ly, lz, rx, ry, rz, dyaw=0.0, shadow=True):
        """An ellipsoid (engine sphere scaled) centred at a local point."""
        x, y = self.pt(lx, ly)
        self.b.add(key, SPHERE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def cone(self, key, mat_key, lx, ly, lz, r, h):
        """An engine cone centred at a local point (base down, apex up)."""
        x, y = self.pt(lx, ly)
        self.b.add(key, CONE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw,
                         sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0))

    def mesh(self, key, kit_key, lx, ly, lz, dyaw=0.0, s=1.0, sy=None, sz=None,
             mat_key=None, shadow=True):
        """One instance of a real kit mesh at a local point; False (nothing added) when
        that mesh is not loaded, so the caller can queue its built fallback instead."""
        sm = KIT.get(kit_key)
        if sm is None:
            return False
        x, y = self.pt(lx, ly)
        self.b.add(key, sm, MAT[mat_key] if mat_key else None,
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=s, sy=s if sy is None else sy, sz=s if sz is None else sz), shadow)
        return True

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
        """A round bar between local points p0 and p1 (the out_park.py cylinder recipe)."""
        a = self.pt3(*p0)
        b = self.pt3(*p1)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            bump("degenerate_skipped")
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.add(key, CYL, MAT[mat_key],
                   xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                         yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0), shadow)


def add_text(f, label, text, lx, ly, lz, face_deg, size):
    """face_deg is the local direction the lettering faces: 0 = +lx (west, the sunset),
    90 = +ly (south), 180 = -lx (back toward the pad), -90 = -ly (north)."""
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + face_deg, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 205, 150)):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))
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
    """A flat material in this job's folder, loaded if it exists (the beach_bayfront recipe)."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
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
    # Weathered grey timber decking (no saturated brown: the city no-browns rule),
    # three close tones hashed per plank segment so no stripe runs the pier's length.
    MAT["deck_a"] = make_mat("M_Pspix_DeckA", (0.34, 0.34, 0.33), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pspix_DeckB", (0.25, 0.25, 0.26), rough=0.85)
    MAT["deck_c"] = make_mat("M_Pspix_DeckC", (0.29, 0.29, 0.30), rough=0.78)
    MAT["deck_dark"] = make_mat("M_Pspix_DeckDark", (0.08, 0.08, 0.09), rough=0.9, metal=0.2)
    bump("materials_made", 4)
    log(f"materials: {CNT.get('materials_reused', 0)} reused from main, 4 made in {GAME}")


def load_kit():
    """The existing real kit meshes, loaded before anything is destroyed; a missing one
    keeps its built piece (logged), so a stale Content folder never costs the old build."""
    KIT.clear()
    for key, path in KIT_PATHS.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"kit mesh {key} missing ({path}): its built piece is kept")
            continue
        KIT[key] = sm
    log(f"kit meshes: {len(KIT)} of {len(KIT_PATHS)} loaded from main")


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


def pile(f, lx, ly, top_lz):
    """One steel pile from the traced seabed up to a substrate underside at top_lz."""
    wx, wy = f.pt(lx, ly)
    zb = seabed_at(wx, wy)
    f.cylv("pile", "steel", lx, ly, zb - 60.0 - f.oz, top_lz, 24.0)
    bump("piles")


# ------------------------------------------------------------------ site search
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def footprint_points(cy):
    """Sample points over the stem and platform (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 1000.0, 1900.0, 2800.0, 3350.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X - lx, cy - ly))
    for (lx, ly) in ((PLAT_LX, 0.0), (PLAT_LX + PLAT_R, 0.0), (PLAT_LX - PLAT_R, 0.0),
                     (PLAT_LX, PLAT_R), (PLAT_LX, -PLAT_R)):
        pts.append((ROOT_X - lx, cy - ly))
    return pts


def check_candidate(cy):
    """(True, gz) when a pier centred at cy fits, else (False, reason). gz is the traced
    root-landing top on the waterfront walk (the steps rise from there to PT)."""
    if cy - STEM_HALF < PAD_Y[0] + 100.0 or cy + STEM_HALF > PAD_Y[1] - 100.0:
        return False, "pier root runs off the east pad"
    # Root ground: flat, dry waterfront walk at coping height (never a guessed z).
    samples = [(24250.0, cy - 250.0), (24250.0, cy + 250.0),
               (24450.0, cy - 250.0), (24450.0, cy + 250.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)   # trace from just above the walk, never from the sky
        if z is None:
            return False, f"no ground traced at ({x:.0f}, {y:.0f})"
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 6.0 or not (ROOT_G_BAND[0] <= ghi <= ROOT_G_BAND[1]):
        return False, f"root ground {glo:.1f}..{ghi:.1f} is not the flat waterfront walk"
    gz = ghi
    # Open water under the pier: the traced floor must sit at bay-floor depth, never on
    # an island, a barge, the slab or dry land (the par_island_clubs spot test).
    for (wx, wy) in ((22500.0, cy), (21000.0, cy), (ROOT_X - PLAT_LX, cy),
                     (ROOT_X - PLAT_LX - PLAT_R + 100.0, cy), (ROOT_X - 1500.0, cy - 300.0),
                     (ROOT_X - 1500.0, cy + 300.0)):
        zb = _trace_floor(wx, wy)
        if zb is not None and zb > WZ - 20.0:
            return False, f"not open water at ({wx:.0f}, {wy:.0f}): traced floor {zb:.0f}"
    # River Walk keep-out over the whole footprint.
    for (x, y) in footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, f"inside the River Walk keep-out ({'+'.join(why)}) at ({x:.0f}, {y:.0f})"
    # Ship channel (city_ocean.py: heading 40 deg, half width 12 + falloff 10, ramp from
    # 40000 cm): refuse any sample far out inside the widened wedge (par_boardwalk test).
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, f"inside the north-east ship channel wedge at ({x:.0f}, {y:.0f})"
    # Hard exclusions for the neighbouring jobs' built pieces and waters.
    stem_rect = (ROOT_X - STEM_LX1, ROOT_X, cy - STEM_HALF, cy + STEM_HALF)
    plat_rect = (ROOT_X - PLAT_LX - PLAT_R, ROOT_X - PLAT_LX + PLAT_R, cy - PLAT_R, cy + PLAT_R)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(plat_rect, (x0, x1, y0, y1)):
            return False, f"footprint touches {name}"
    # city_clear boxes: stem/platform footprints checked edge-on (margin 0: the root
    # butts the slab face at x 24000 exactly); inset copies at the usual 50 cm margin
    # catch anything standing close alongside, over the water or on the walk.
    # allow_water=True (made in run) waives only the coarse bay-water plan rectangle.
    checks = [
        ("stem footprint", ROOT_X - STEM_LX1, ROOT_X, cy - STEM_HALF, cy + STEM_HALF,
         WZ - 300.0, PT + 400.0, 0.0),
        ("platform footprint", ROOT_X - PLAT_LX - PLAT_R, ROOT_X - PLAT_LX + PLAT_R, cy - PLAT_R, cy + PLAT_R,
         WZ - 300.0, PT + 460.0, 0.0),
        ("stem near-miss", ROOT_X - STEM_LX1 + 60.0, ROOT_X - 60.0, cy - STEM_HALF + 60.0, cy + STEM_HALF - 60.0,
         WZ - 300.0, PT + 400.0, 50.0),
        ("platform near-miss", ROOT_X - PLAT_LX - PLAT_R + 60.0, ROOT_X - PLAT_LX + PLAT_R - 60.0,
         cy - PLAT_R + 60.0, cy + PLAT_R - 60.0, WZ - 300.0, PT + 460.0, 50.0),
        ("bar box", ROOT_X - 4450.0, ROOT_X - 3750.0, cy + 330.0, cy + 640.0, PT, PT + 360.0, 50.0),
        ("entry sign", ROOT_X - 150.0, ROOT_X - 90.0, cy - 280.0, cy + 280.0, gz, gz + 410.0, 50.0),
    ]
    for (what, x0, x1, y0, y1, z0, z1, margin) in checks:
        if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=f"candidate y {cy:.0f} {what}"):
            return False, f"{what} blocked (see skip line above)"
    return True, gz


def claim_pier(cy, gz):
    """Claim a built pier's stem, platform, bar and root boxes so later checks (this
    run's next pier, and any later script's) never land inside it."""
    CLEAR.claim(ROOT_X - STEM_LX1, ROOT_X, cy - STEM_HALF, cy + STEM_HALF, WZ - 800.0, PT + 410.0)
    CLEAR.claim(ROOT_X - PLAT_LX - PLAT_R, ROOT_X - PLAT_LX + PLAT_R, cy - PLAT_R, cy + PLAT_R,
                WZ - 800.0, PT + 470.0)
    CLEAR.claim(ROOT_X - 4450.0, ROOT_X - 3750.0, cy + 330.0, cy + 640.0, PT, PT + 360.0)
    CLEAR.claim(ROOT_X - 150.0, ROOT_X, cy - STEM_HALF, cy + STEM_HALF, gz - 200.0, gz + 410.0)


# ------------------------------------------------------------------ deck planks
def _plank_tone(row_i, seg_i):
    h = (row_i * 37 + seg_i * 17) % 23
    if h < 2:
        return "deck_b"
    if h < 8:
        return "deck_c"
    return "deck_a"


def plank_field(f, lx0, lx1, top_lz, seg_len, row_offset=0):
    """Stem/root deck planks: 28 cm boards on a 30 cm pitch, 2 cm gaps, butt-jointed
    segments along lx with the joint staggered per row (the par_boardwalk recipe)."""
    for j in range(20):
        y0 = -STEM_HALF + j * 30.0 + 1.0
        offset = (j * 137 + row_offset * 59) % int(seg_len)
        first = seg_len - offset if offset else seg_len
        cur = lx0
        seg_i = 0
        flen = first
        while cur < lx1 - 1.0:
            end = min(lx1, cur + flen)
            if end - (cur + 1.0) > 4.0:
                f.boxr("plank_" + _plank_tone(j, seg_i), _plank_tone(j, seg_i),
                       cur + 1.0, end - 1.0, y0, y0 + 28.0, top_lz - 9.0, top_lz, shadow=False)
                bump("planks")
            cur = end
            seg_i += 1
            flen = seg_len


def platform_planks(f):
    """Round-platform planks: chord strips on the same 30 cm row grid as the stem
    (-689 + 30k, so stem rows line up), each strip ending 1 cm inside the disc rim,
    butt-jointed every 280 cm. Strips the stem reaches (|ly| < 300) get junction
    planks filling lx 3400..disc, so the stem and the disc meet with no hole and no
    overlapping plank (junction substrate is laid in build_deck)."""
    for i in range(46):
        y0 = -689.0 + 30.0 * i
        y1 = y0 + 28.0
        lyc = (y0 + y1) / 2.0
        outer = max(abs(y0), abs(y1))
        if outer >= PLAT_R:
            continue
        half = math.sqrt(PLAT_R * PLAT_R - outer * outer)
        lx_min = PLAT_LX - half + 1.0
        lx_max = PLAT_LX + half - 1.0
        if lx_max - lx_min < 20.0:
            continue
        if abs(lyc) < STEM_HALF and lx_min > STEM_LX1 + 2.0:
            f.boxr("plank_" + _plank_tone(i, 3), _plank_tone(i, 3),
                   STEM_LX1, lx_min, y0, y1, -9.0, 0.0, shadow=False)
            bump("junction_planks")
        offset = (i * 89) % 280
        first = 280.0 - offset if offset else 280.0
        cur = lx_min
        seg_i = 0
        flen = first
        while cur < lx_max - 1.0:
            end = min(lx_max, cur + flen)
            if end - (cur + 1.0) > 4.0:
                f.boxr("plank_" + _plank_tone(i, seg_i), _plank_tone(i, seg_i),
                       cur + 1.0, end - 1.0, y0, y1, -9.0, 0.0, shadow=False)
                bump("planks")
            cur = end
            seg_i += 1
            flen = 280.0


# ------------------------------------------------------------------ the pier deck
def build_deck(f, gz_pt):
    """Root landing at coping height gz_pt (lz, negative), four steps up to the plateau
    at lz 0, stem substrate/fascia/beams/piles, platform disc substrate, rim and radial
    beams, ring piles, junction substrates, and the plank fields on top."""
    rise = -gz_pt                      # total rise from the root landing to the plateau
    # Root + step-zone substrate (touching the slab face at lx 0, over the water).
    f.boxr("substrate_root", "deck_dark", 0.0, 640.0, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           gz_pt - 34.0, gz_pt - 9.0, shadow=False)
    for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 8.0), (STEM_HALF - 8.0, STEM_HALF)):
        f.boxr("fascia_root", "deck_dark", 0.0, 640.0, ly0, ly1, gz_pt - 34.0, gz_pt - 9.0)
    # Solid steps (treads in the darker plank tone) with stepped side cheeks flush with
    # the deck edges, each tread butt-jointed to the next and to the stem planks.
    for i in range(1, N_STEPS + 1):
        top_i = gz_pt + i * rise / N_STEPS
        lx0 = STEP_LX0 + (i - 1) * STEP_RUN
        f.boxr("step", "deck_b", lx0, lx0 + STEP_RUN, -STEM_HALF + 18.0, STEM_HALF - 18.0,
               gz_pt - 9.0, top_i)
        for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 18.0), (STEM_HALF - 18.0, STEM_HALF)):
            f.boxr("step_cheek", "deck_dark", lx0, lx0 + STEP_RUN, ly0, ly1, gz_pt - 9.0, top_i)
        bump("steps")
    # Stem substrate + edge fascia (inset 8 cm so fascia faces are single surfaces).
    f.boxr("substrate", "deck_dark", 640.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           -34.0, -9.0, shadow=False)
    for side in (-1.0, 1.0):
        # Real chamfered steel fascia (14 x 21.5 cm section) on the stem edge; the built
        # dark box is the fallback. Same plane as before, just a real profile.
        if not f.mesh("fascia_steel", "edge_beam", (640.0 + STEM_LX1) / 2.0, side * (STEM_HALF - 7.0),
                      -21.25, s=(STEM_LX1 - 640.0) / 100.0, mat_key="steel"):
            f.boxr("fascia", "deck_dark", 640.0, STEM_LX1, side * 292.0, side * 300.0, -34.0, -9.0)
    # Platform substrate disc + junction substrates filling the stem-to-disc triangles.
    f.cylv("platform_sub", "deck_dark", PLAT_LX, 0.0, -34.0, -9.0, PLAT_R)
    for i in range(46):
        y0 = -689.0 + 30.0 * i
        y1 = y0 + 28.0
        lyc = (y0 + y1) / 2.0
        outer = max(abs(y0), abs(y1))
        if outer >= PLAT_R or abs(lyc) >= STEM_HALF:
            continue
        half = math.sqrt(PLAT_R * PLAT_R - outer * outer)
        lx_min = PLAT_LX - half + 1.0
        if lx_min > STEM_LX1 + 2.0:
            f.boxr("substrate_junction", "deck_dark", STEM_LX1, lx_min, y0, y1, -34.0, -9.0,
                   shadow=False)
            bump("junction_substrates")
    # Beams and piles: root, step zone, stem transverses + edges, platform rim/radial.
    for lx in (150.0, 450.0, 600.0):
        f.boxr("beam_root", "darkmetal", lx - 25.0, lx + 25.0, -260.0, 260.0, gz_pt - 115.0, gz_pt - 34.0)
        for ly in (-250.0, 250.0):
            pile(f, lx, ly, gz_pt - 34.0)
    for lx in (900.0, 1450.0, 2000.0, 2550.0, 3100.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -260.0, 260.0, -115.0, -34.0)
        for ly in (-250.0, 250.0):
            pile(f, lx, ly, -34.0)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 640.0, STEM_LX1, side * 260.0 - 25.0, side * 260.0 + 25.0,
               -115.0, -34.0)
    for k in range(24):
        a = math.radians(15.0 * k)
        f.boxc("rim_beam", "darkmetal", PLAT_LX + 650.0 * math.cos(a), 650.0 * math.sin(a), -74.5,
               170.0, 50.0, 81.0, dyaw=math.degrees(a) + 90.0)
    for k in range(8):
        a = math.radians(45.0 * k)
        f.boxc("radial_beam", "darkmetal", PLAT_LX + 325.0 * math.cos(a), 325.0 * math.sin(a), -74.5,
               650.0, 40.0, 81.0, dyaw=math.degrees(a))
        pa = a + math.radians(22.5)
        pile(f, PLAT_LX + 620.0 * math.cos(pa), 620.0 * math.sin(pa), -34.0)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        pile(f, PLAT_LX + 180.0 * math.cos(a), 180.0 * math.sin(a), -34.0)
    # Planks: root landing, stem, then the round platform (junction planks inside).
    plank_field(f, 0.0, STEP_LX0, gz_pt, 500.0)
    plank_field(f, 640.0, STEM_LX1, 0.0, 900.0, row_offset=1)
    platform_planks(f)
    log(f"deck: root landing lx 0..{STEP_LX0:.0f} at traced walk top, {N_STEPS} steps up "
        f"{rise:.0f} cm to the plateau, stem lx 640..{STEM_LX1:.0f} x {2 * STEM_HALF:.0f}, "
        f"round platform centre lx {PLAT_LX:.0f} r {PLAT_R:.0f}, piles to the traced seabed")


# ------------------------------------------------------------------ rails and lamps
def rail_post_at(f, lx, ly, top_z=105.0, base_z=0.0):
    f.cylv("rail_post", "steel", lx, ly, base_z, top_z, 4.0)
    bump("rail_posts")


def glass_panel(f, x0, y0, x1, y1, z0=15.0, z1=105.0):
    """A glass infill panel between two local points: the real 3 cm glass sheet along the
    chord in a steel shoe, a thin glass box as the fallback. No mid rail any more."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 30.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    f.boxc("rail_shoe", "steel", mx, my, z0 - 7.5, ln - 8.0, 8.0, 15.0, dyaw=yaw)
    if not f.mesh("rail_glass", "pane", mx, my, (z0 + z1) / 2.0, dyaw=yaw,
                  s=(ln - 10.0) / 100.0, sz=(z1 - z0) / 100.0, mat_key="glassclear", shadow=False):
        f.boxc("rail_glass_box", "glassclear", mx, my, (z0 + z1) / 2.0,
               ln - 10.0, 3.0, z1 - z0, dyaw=yaw, shadow=False)
    bump("glass_panels")


def build_railings(f, gz_pt):
    # Root landing (it is over the water too, at the walk level gz_pt below the
    # plateau): guard rails on both sides with glass infill, and a sloped handrail up
    # the steps that meets the stem rail. It had no rail at all.
    for side in (-1.0, 1.0):
        ly = side * (STEM_HALF - 15.0)
        for i in range(4):
            rail_post_at(f, 20.0 + 480.0 * i / 3.0, ly, top_z=gz_pt + 105.0, base_z=gz_pt)
        f.boxr("rail_top_root", "steel", 20.0, 500.0, ly - 3.5, ly + 3.5, gz_pt + 105.0, gz_pt + 112.0)
        for i in range(3):
            glass_panel(f, 20.0 + 480.0 * i / 3.0, ly, 20.0 + 480.0 * (i + 1) / 3.0, ly,
                        z0=gz_pt + 15.0, z1=gz_pt + 105.0)
        f.seg("rail_top_step", "steel", (500.0, ly, gz_pt + 108.5), (670.0, ly, 108.5), 3.5)
    # Stem rails: posts every ~180 cm, top rail on the post tops, glass infill in a steel
    # shoe between the posts (the flat mid rail is gone: real glass instead).
    for side in (-1.0, 1.0):
        ly = side * (STEM_HALF - 15.0)
        n = max(1, int(round((STEM_LX1 - 670.0) / 180.0)))
        for i in range(n + 1):
            rail_post_at(f, 670.0 + (STEM_LX1 - 670.0) * i / n, ly)
        f.boxr("rail_top", "steel", 670.0, STEM_LX1, ly - 3.5, ly + 3.5, 105.0, 112.0)
        for i in range(n):
            x0 = 670.0 + (STEM_LX1 - 670.0) * i / n
            x1 = 670.0 + (STEM_LX1 - 670.0) * (i + 1) / n
            glass_panel(f, x0, ly, x1, ly)
    # Platform rim rail: posts on r 660 every 15 deg, chord rails between neighbours,
    # omitted across the stem junction (the -lx side, |angle-180| < 30 deg). Junction
    # chords run from the stem rail ends to the first kept rim posts each side.
    kept = []
    for k in range(24):
        deg = 15.0 * k
        if abs(deg - 180.0) < 30.0:
            continue
        a = math.radians(deg)
        lx = PLAT_LX + 660.0 * math.cos(a)
        ly = 660.0 * math.sin(a)
        kept.append((deg, lx, ly))
        rail_post_at(f, lx, ly)
    for (d0, x0, y0), (d1, x1, y1) in zip(kept, kept[1:]):
        if d1 - d0 > 16.0:      # the junction gap: no chord across it
            continue
        f.seg("rail_rim", "steel", (x0, y0, 108.0), (x1, y1, 108.0), 3.5)
        glass_panel(f, x0, y0, x1, y1)
    for side in (-1.0, 1.0):
        a = math.radians(180.0 - side * 30.0)
        ex = PLAT_LX + 660.0 * math.cos(a)
        ey = 660.0 * math.sin(a)
        sy = side * (STEM_HALF - 15.0)
        f.seg("rail_rim", "steel", (STEM_LX1, sy, 108.0), (ex, ey, 108.0), 3.5)
        glass_panel(f, STEM_LX1, sy, ex, ey)
    bump("railings")
    log("railings: both stem edges and round the platform rim, glass infill, open only at the stem junction")


def pier_lamp(f, lx, ly):
    # The real LampX pole assembly when it loads (base plate, foot flare, tapered pole);
    # the built cylinders are the fallback. Same post positions as before.
    if not f.mesh("lamp_base", "lamp_base", lx, ly, 0.0, mat_key="black"):
        f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    if KIT.get("lamp_foot") is not None:
        f.mesh("lamp_foot", "lamp_foot", lx, ly, 8.0, mat_key="black")
    if not f.mesh("lamp_post", "lamp_pole", lx, ly, 10.0, sz=296.0 / 800.0, mat_key="black"):
        f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    # The globe is lit glass now: a clear glass shell with a warm bulb inside (it was an
    # opaque glowing ball).
    f.ell("lamp_globe", "glassclear", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.ell("lamp_bulb", "bulb", lx, ly, 322.0, 7.5, 7.5, 9.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def build_lamps(f):
    for lx in (1100.0, 2000.0, 2900.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
    # Platform lamps clear of the bar roof (north lamp east of it at (4550,-420)).
    pier_lamp(f, PLAT_LX + 450.0, -420.0)
    pier_lamp(f, PLAT_LX + 450.0, 420.0)
    # Festoon strings across the stem between each lamp pair: a sagging wire on five
    # points with warm bulbs hanging at the three inner points.
    for lx in (1100.0, 2000.0, 2900.0):
        pts = [(lx, -255.0, 300.0), (lx, -127.5, 278.0), (lx, 0.0, 270.0),
               (lx, 127.5, 278.0), (lx, 255.0, 300.0)]
        for p0, p1 in zip(pts, pts[1:]):
            f.seg("festoon_wire", "black", p0, p1, 1.6, shadow=False)
        for (bx, by, bz) in pts[1:-1]:
            # The real bulb mesh hangs from the wire (base at the wire); the ellipsoid is
            # the fallback.
            if not f.mesh("festoon_bulb", "bulb", bx, by, bz - 13.0, mat_key="bulb", shadow=False):
                f.ell("festoon_bulb", "bulb", bx, by, bz - 7.0, 5.0, 5.0, 6.0, shadow=False)
        bump("festoons")
    log("lamps: globe posts in pairs along the stem and on the platform, festoon strings across")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f, gz_pt, name):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 240.0, gz_pt, gz_pt + 12.0, 20.0)
        # Posts run up into the cap trim (the panel top is gz+390): they used to stop
        # 30 cm short, leaving the top of the panel unsupported.
        f.cylv("sign_post", "white", 120.0, side * 240.0, gz_pt, gz_pt + 392.0, 9.0)
    f.boxr("sign_panel", "black", 100.0, 140.0, -270.0, 270.0, gz_pt + 295.0, gz_pt + 390.0)
    f.boxr("sign_trim", "white", 97.0, 143.0, -270.0, 270.0, gz_pt + 390.0, gz_pt + 398.0)
    f.boxr("sign_led", "glowwarm", 97.0, 103.0, -250.0, 250.0, gz_pt + 300.0, gz_pt + 307.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 137.0, 143.0, -250.0, 250.0, gz_pt + 300.0, gz_pt + 307.0, shadow=False)
    add_text(f, "entry_land", name, 94.0, 0.0, gz_pt + 342.0, 180.0, 54.0)
    add_text(f, "entry_pier", name, 146.0, 0.0, gz_pt + 342.0, 0.0, 54.0)
    bump("entry_signs")
    log(f"entry sign at the pier root: {name} on both faces, posts on the root landing")


# ------------------------------------------------------------------ furniture
def bench(f, lx, ly, dyaw):
    """A bench facing dyaw (local degrees from +lx; 0 = west over the water) on the
    real ParkX slat/bar meshes (the par_boardwalk bench recipe). Local u forward,
    v left; seat slats span v, the back stands at u -26."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (lx + math.cos(d) * u - math.sin(d) * v, ly + math.sin(d) * u + math.cos(d) * v, z)

    def add(key, mesh, mat, u, v, z, sx=1.0, sy=1.0, sz=1.0):
        px, py, _pz = at(u, v, z)
        wx, wy = f.pt(px, py)
        f.b.add(key, mesh, mat, xform(wx, wy, f.oz + z, yaw=f.yaw + dyaw, sx=sx, sy=sy, sz=sz))

    for k in range(5):                       # seat slats, 9 cm wide, 1.5 cm gaps
        add("bench_slat", BENCH_SEAT, MAT["benchslat"], -20.0 + k * 10.5, 0.0, 46.0)
    for k in range(2):                       # back slats (own key: a different mesh)
        add("bench_slat_back", BENCH_BACK, MAT["benchslat"], -26.0, 0.0, 62.0 + k * 10.0)
    for sg in (-1.0, 1.0):
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], 22.0, sg * 80.0, 22.0, 0.04, 0.05, 0.44)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, sg * 80.0, 39.0, 0.04, 0.05, 0.78)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -2.0, sg * 80.0, 42.0, 0.52, 0.04, 0.04)
    add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, 0.0, 76.0, 0.035, 1.68, 0.04)
    bump("benches")


def planter(f, lx, ly, base_lz, size, with_palm):
    """A stone planter with shrubs, and a palm at the root: the real chamfered Paradise
    planter, coping and soil when they load (scaled in plan to the same 240 box, same
    height), the built walls as the fallback. Soil top: 54 real, 50 built."""
    yaw = float(int(abs(lx) * 7 + abs(ly) * 13) % 360)
    s = size / 95.0
    if all(KIT.get(k) is not None for k in ("planter_stone", "planter_cope", "planter_soil")):
        f.mesh("planter_stone", "planter_stone", lx, ly, base_lz, s=s, sy=s, sz=1.0, mat_key="stone")
        f.mesh("planter_cope", "planter_cope", lx, ly, base_lz, s=s, sy=s, sz=1.0, mat_key="white")
        f.mesh("planter_soil", "planter_soil", lx, ly, base_lz, s=s, sy=s, sz=1.0, mat_key="soil")
        soil_top = base_lz + 54.0
    else:
        half = size / 2.0
        t = 14.0
        for (lx0, lx1, ly0, ly1) in (
                (lx - half, lx + half, ly - half, ly - half + t),
                (lx - half, lx + half, ly + half - t, ly + half),
                (lx - half, lx - half + t, ly - half + t, ly + half - t),
                (lx + half - t, lx + half, ly - half + t, ly + half - t)):
            f.boxr("planter_wall", "stone", lx0, lx1, ly0, ly1, base_lz, base_lz + 52.0)
        for (lx0, lx1, ly0, ly1) in (
                (lx - half - 8.0, lx + half + 8.0, ly + half - t, ly + half + 8.0),
                (lx - half - 8.0, lx + half + 8.0, ly - half - 8.0, ly - half + t),
                (lx - half - 8.0, lx - half + t, ly - half + t, ly + half - t),
                (lx + half - t, lx + half + 8.0, ly - half + t, ly + half - t)):
            f.boxr("planter_cap", "stone", lx0, lx1, ly0, ly1, base_lz + 52.0, base_lz + 58.0)
        f.boxr("planter_soil", "soil", lx - half + t, lx + half - t, ly - half + t, ly + half - t,
               base_lz + 42.0, base_lz + 50.0, shadow=False)
        soil_top = base_lz + 50.0
    # Bases sink 2 cm into the soil: no coplanar faces where trunk meets soil.
    if with_palm:
        wx, wy = f.pt(lx, ly)
        f.b.add("palm", PALM, None, xform(wx, wy, f.oz + soil_top - 2.0, yaw=f.yaw + yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-0.22 * size, 0.22 * size):
        sx_, sy_ = f.pt(lx + off, ly)
        f.b.add("shrub", SHRUB, None,
                xform(sx_, sy_, f.oz + soil_top - 2.0, yaw=f.yaw + yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def telescope(f, lx, ly):
    """A coin telescope on the platform rim, tube raised toward the sunset (+lx): the
    real telescope kit when it loads, the built scope otherwise."""
    if all(KIT.get(k) is not None for k in ("tel_base", "tel_post", "tel_yoke", "tel_tube")):
        f.mesh("scope_base", "tel_base", lx, ly, 0.0, mat_key="black")
        f.mesh("scope_post", "tel_post", lx, ly, 0.0, mat_key="black")
        f.mesh("scope_yoke", "tel_yoke", lx, ly, 0.0, mat_key="black")
        f.mesh("scope_tube", "tel_tube", lx, ly, 0.0, mat_key="steel")
    else:
        f.cylv("scope_base", "darkmetal", lx, ly, 0.0, 10.0, 16.0)
        f.cylv("scope_post", "steel", lx, ly, 10.0, 108.0, 7.0)
        f.boxc("scope_yoke", "darkmetal", lx, ly, 114.0, 30.0, 24.0, 14.0)
        f.seg("scope_tube", "steel", (lx - 6.0, ly, 118.0), (lx + 54.0, ly, 146.0), 8.0)
        f.ell("scope_lens", "glassclear", lx + 54.0, ly, 146.0, 7.0, 7.0, 7.0, shadow=False)
        f.ell("scope_eye", "black", lx - 8.0, ly, 117.0, 5.0, 5.0, 5.0, shadow=False)
    bump("telescopes")


def build_furniture(f, gz_pt):
    # Stem benches against each rail, facing out over the water (north = -ly).
    bench(f, 1800.0, -(STEM_HALF - 65.0), -90.0)
    bench(f, 1800.0, STEM_HALF - 65.0, 90.0)
    # Platform benches facing the sunset and the south-west/south-east rim.
    bench(f, PLAT_LX + 500.0, 0.0, 0.0)
    bench(f, PLAT_LX + 368.0, 368.0, 45.0)
    bench(f, PLAT_LX - 368.0, 368.0, 135.0)
    # Planters: a palm planter on the root landing, a shrub planter on the platform.
    planter(f, 320.0, 150.0, gz_pt, 240.0, with_palm=True)
    planter(f, PLAT_LX + 100.0, 430.0, 0.0, 240.0, with_palm=False)
    telescope(f, PLAT_LX + 480.0, -300.0)
    log("furniture: 5 benches (2 stem, 3 platform), 2 planters, 1 telescope")


# ------------------------------------------------------------------ the small bar
def bottle_at(f, lx, ly, z):
    """A bar bottle standing at z: the real lathed glass bottle when it loads, else a
    lit glass cylinder with a neck."""
    if f.mesh("bottle", "bottle", lx, ly, z, mat_key="glassclear", shadow=False):
        return
    f.cylv("bottle_glass", "glass", lx, ly, z, z + 28.0, 6.0)
    f.cylv("bottle_glass", "glass", lx, ly, z + 28.0, z + 37.0, 2.3)


def stool_at(f, lx, ly):
    """A counter stool on the bar mat (top z 4), back at +ly behind the sitter: the real
    kit when it loads, else the built drum at the same seat line."""
    if all(KIT.get(k) is not None for k in ("stool_metal", "stool_seat", "stool_back")):
        f.mesh("stool_metal", "stool_metal", lx, ly, 4.0, dyaw=-90.0, mat_key="steel")
        f.mesh("stool_seat", "stool_seat", lx, ly, 4.0, dyaw=-90.0, mat_key="white")
        f.mesh("stool_back", "stool_back", lx, ly, 4.0, dyaw=-90.0, mat_key="black")
        return
    f.cylv("stool_base", "darkmetal", lx, ly, 4.0, 10.0, 18.0)
    f.cylv("stool_post", "darkmetal", lx, ly, 10.0, 72.0, 4.0)
    f.cylv("stool_footring", "darkmetal", lx, ly, 24.0, 27.0, 19.0)
    f.cylv("stool_seat", "white", lx, ly, 72.0, 80.0, 22.0)


def build_bar(f, bar_name):
    """The small bar on the platform's north side (local -ly), front facing the
    platform centre (+ly) so the stem-to-rim walkway stays clear, on real
    Paradise/Hillside kit: a 6 m counter, a back bar with lit shelves, stools,
    bottles, a slatted pergola on four posts and a lit name sign. Every real piece
    has its built fallback."""
    # Stone floor mat inside the disc (corners checked: worst r 680 < 700); it reaches
    # ly -320 so the stools stand on it, not half on the planks.
    f.boxr("bar_floor", "stone", PLAT_LX - 300.0, PLAT_LX + 300.0, -610.0, -320.0, 0.0, 4.0, shadow=False)
    # Counter: the real 6 m bar (its long axis is local y, so turned 90 deg; its front
    # faces +ly, the customers) with the stone top at z 115; built plinth and top otherwise.
    real_bar = all(KIT.get(k) is not None for k in ("bar_body", "bar_fins", "bar_top"))
    if real_bar:
        f.mesh("bar_body", "bar_body", PLAT_LX, -427.5, 4.0, dyaw=90.0, mat_key="black")
        f.mesh("bar_fins", "bar_fins", PLAT_LX, -427.5, 4.0, dyaw=90.0, mat_key="steel")
        f.mesh("bar_top", "bar_top", PLAT_LX, -427.5, 4.0, dyaw=90.0, mat_key="stone")
        top_z, top_bot = 115.0, 108.0
    else:
        f.boxr("bar_counter", "black", PLAT_LX - 300.0, PLAT_LX + 300.0, -460.0, -390.0, 4.0, 100.0)
        f.boxr("bar_top", "stone", PLAT_LX - 310.0, PLAT_LX + 310.0, -475.0, -380.0, 100.0, 110.0)
        top_z, top_bot = 110.0, 100.0
    # Back bar against the north rim chord, shelves facing the counter: the real frame,
    # shelves and warm strip, or the built cabinet with its teal panel.
    real_back = all(KIT.get(k) is not None for k in ("back_frame", "back_shelf", "back_strip"))
    if real_back:
        # Shortened to 480 cm (scale 0.8 along its length): the 600 cm kit reaches
        # r 681 at its ends, outside the r 660 platform guard rail that it would cut
        # through; 480 keeps the corners at r 656, inside it. Same line, same depth.
        f.mesh("bar_back", "back_frame", PLAT_LX, -590.0, 4.0, dyaw=90.0, sy=0.8, mat_key="black")
        f.mesh("bar_shelf", "back_shelf", PLAT_LX, -590.0, 4.0, dyaw=90.0, sy=0.8, mat_key="steel")
        f.mesh("bar_back_strip", "back_strip", PLAT_LX, -590.0, 4.0, dyaw=90.0, sy=0.8,
               mat_key="glowwarm", shadow=False)
        shelf_z, shelf_y = (62.0, 112.0, 162.0), -589.0
    else:
        f.boxr("bar_back", "white", PLAT_LX - 300.0, PLAT_LX + 300.0, -610.0, -570.0, 4.0, 205.0)
        f.boxr("bar_back_panel", "teal", PLAT_LX - 280.0, PLAT_LX + 280.0, -574.0, -566.0, 120.0, 200.0,
               shadow=False)
        for z_top in (138.0, 178.0):
            f.boxr("bar_shelf", "white", PLAT_LX - 260.0, PLAT_LX + 140.0, -570.0, -545.0,
                   z_top - 5.0, z_top)
        shelf_z, shelf_y = (138.0, 178.0), -557.0
    # Bottles standing on the shelves: the real lathed bottle.
    for z in shelf_z:
        for k in range(-4, 5):
            bottle_at(f, PLAT_LX + k * 55.0, shelf_y, z)
    # Menu board: on the real back bar it hangs under the back pergola beam (the real
    # shelves run the old cabinet face's full width); the fallback keeps the old spot.
    if real_back:
        f.boxr("bar_menu", "white", PLAT_LX - 260.0, PLAT_LX - 60.0, -552.0, -548.0, 195.0, 275.0,
               shadow=False)
        for i, zc in enumerate((255.0, 235.0, 215.0)):
            f.boxr("bar_menu_line", "black", PLAT_LX - 240.0 + i * 8.0, PLAT_LX - 90.0, -548.0, -545.5,
                   zc - 3.0, zc + 3.0, shadow=False)
        for lx in (PLAT_LX - 250.0, PLAT_LX - 70.0):
            f.boxr("bar_menu_rod", "steel", lx - 2.0, lx + 2.0, -556.0, -548.0, 272.0, 284.0)
    else:
        f.boxr("bar_menu", "white", PLAT_LX + 160.0, PLAT_LX + 280.0, -566.0, -558.0, 124.0, 196.0,
               shadow=False)
        for i, zc in enumerate((172.0, 154.0, 136.0)):
            f.boxr("bar_menu_line", "black", PLAT_LX + 185.0, PLAT_LX + 255.0 - i * 30.0, -558.0, -554.0,
                   zc - 3.0, zc + 3.0, shadow=False)
    # Counter props: bottles, a napkin box and cups on the stone top.
    for lx in (-200.0, 200.0):
        bottle_at(f, PLAT_LX + lx, -430.0, top_z)
    f.boxc("bar_napkins", "white", PLAT_LX, -430.0, top_z + 12.0, 34.0, 24.0, 24.0)
    for lx in (240.0, 270.0):
        f.cylv("bar_cup", "white", PLAT_LX + lx, -430.0, top_z, top_z + 14.0, 7.0)
    # Stools: 30 cm back from where they stood (70 cm off the counter was too far for a
    # bar stool; a sitter's knees go under the overhang).
    for lx in (-150.0, 0.0, 150.0):
        stool_at(f, PLAT_LX + lx, -350.0)
    if not real_bar:
        f.seg("bar_footrail", "steel", (PLAT_LX - 280.0, -355.0, 28.0), (PLAT_LX + 280.0, -355.0, 28.0), 4.0)
        for lx in (-150.0, 0.0, 150.0):
            f.seg("bar_rail_bracket", "steel", (PLAT_LX + lx, -390.0, 28.0), (PLAT_LX + lx, -355.0, 28.0), 3.0)
    # Lit lines: under the counter top and under each back shelf (the strip lights the top).
    if KIT.get("led") is not None:
        f.mesh("bar_led_top", "led", PLAT_LX, -383.0, top_bot - 1.5, s=6.0, mat_key="glowwarm", shadow=False)
        for z in shelf_z:
            f.mesh("bar_led_shelf", "led", PLAT_LX, shelf_y + 16.0 if real_back else -545.0, z - 5.5,
                   s=5.6, mat_key="glowwarm", shadow=False)
    # Pergola: four posts in the bartender gap, beams, slatted roof, LED, name sign.
    for lx in (PLAT_LX - 280.0, PLAT_LX + 280.0):
        f.cylv("bar_post", "steel", lx, -495.0, 4.0, 290.0, 6.0)
        f.cylv("bar_post", "steel", lx, -560.0, 4.0, 290.0, 6.0)
    f.boxr("bar_beam", "steel", PLAT_LX - 300.0, PLAT_LX + 300.0, -501.0, -489.0, 282.0, 292.0)
    f.boxr("bar_beam", "steel", PLAT_LX - 300.0, PLAT_LX + 300.0, -566.0, -554.0, 282.0, 292.0)
    x = PLAT_LX - 340.0
    while x < PLAT_LX + 320.0:
        f.boxr("bar_roof", "white", x, min(x + 36.0, PLAT_LX + 340.0), -605.0, -475.0, 292.0, 300.0)
        x += 45.0
    # Warm LED line under the front beam (the real 2 x 3 cm LED section), else a glow box.
    if not f.mesh("bar_led", "led", PLAT_LX, -495.0, 279.0, s=5.2, mat_key="glowwarm", shadow=False):
        f.boxr("bar_led", "glowwarm", PLAT_LX - 260.0, PLAT_LX + 260.0, -499.0, -491.0, 276.0, 282.0,
               shadow=False)
    # Name sign: the real 8 x 500 x 60 panel when it loads (scaled to 360 wide), else a box.
    if not f.mesh("bar_sign", "sign_panel", PLAT_LX, -484.0, 224.0, dyaw=90.0, sy=0.72, mat_key="black"):
        f.boxr("bar_sign", "black", PLAT_LX - 180.0, PLAT_LX + 180.0, -488.0, -480.0, 224.0, 282.0)
    for lx in (-170.0, 170.0):
        f.boxr("bar_sign_rod", "steel", PLAT_LX + lx - 3.0, PLAT_LX + lx + 3.0, -502.0, -478.0, 272.0, 292.0)
    add_text(f, "bar_sign", bar_name, PLAT_LX, -477.0, 253.0, 90.0, 30.0)
    bump("bars")
    log(f"small bar {bar_name}: platform north side, real counter/back bar/stools where the kit loads, "
        "pergola, sign; the 3 stools moved 30 cm to the counter")


# ------------------------------------------------------------------ one pier
def build_pier(bt, cy, gz, tag, pier_name, bar_name):
    """Queue one whole pier into the batch (caller snapshots/rolls back on failure)."""
    gz_pt = gz - PT
    f = Frame(bt, ROOT_X, cy, PT, 180.0)
    build_deck(f, gz_pt)
    build_railings(f, gz_pt)
    build_lamps(f)
    build_entry_sign(f, gz_pt, pier_name)
    build_furniture(f, gz_pt)
    build_bar(f, bar_name)
    add_light(f, tag + "_entry", 300.0, 0.0, gz_pt + 280.0, 70.0, 1100.0)
    add_light(f, tag + "_stem", 2000.0, 0.0, 300.0, 60.0, 1000.0)
    add_light(f, tag + "_platform", PLAT_LX, 0.0, 300.0, 70.0, 1100.0)
    add_light(f, tag + "_bar", PLAT_LX, -480.0, 235.0, 55.0, 900.0)
    bump("piers_queued")
    log(f"pier {pier_name} queued at centre y {cy:.0f}: root top traced {gz:.1f}, "
        f"steps up {-gz_pt:.0f} cm, bar {bar_name}")


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log(f"text material {TEXT_MAT} missing: signs use the default text material")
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
                log(f"text {label}: alignment not set ({ex})")
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"text {label} not made: {ex}")
    log(f"texts: {n} lit invented-name signs")


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + label)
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
            log(f"light {label} failed: {ex}")
    log(f"lights: {n} warm point lights (no shadows)")


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    log("par_sunset_piers: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{key}: {path}")
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
                       (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{what}: {path}")
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))
    load_kit()

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed; nothing is hidden)")

    build_materials()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    bt = Batch()
    built = []          # (cy, pier_name)
    for cy in CANDIDATES:
        if len(built) >= MAX_PIERS:
            break
        if any(abs(cy - b) < MIN_SEP for (b, _n) in built):
            log(f"site candidate y {cy:.0f}: refused, within {MIN_SEP:.0f} cm of a built pier; next")
            bump("candidates_separation")
            continue
        ok, info = check_candidate(cy)
        if not ok:
            bump("candidates_rejected")
            log(f"site candidate y {cy:.0f}: refused, {info}; next")
            continue
        idx = len(built)
        tag = ("a", "b")[idx]
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_pier(bt, cy, info, tag, PIER_NAMES[idx], BAR_NAMES[idx])
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            bump("piers_failed")
            log(f"pier at y {cy:.0f}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue
        claim_pier(cy, info)
        built.append((cy, PIER_NAMES[idx]))
        bump("piers_built")
        log(f"pier {PIER_NAMES[idx]} built: centre y {cy:.0f}, root x {ROOT_X:.0f}, "
            f"platform centre x {ROOT_X - PLAT_LX:.0f}, deck top {PT:.0f}, root top traced {info:.2f}")

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    if not built:
        log("ERROR: no pier built - every candidate centre along the east pad's west waterfront was refused (see skip lines above)")
    elif len(built) < MAX_PIERS:
        log(f"WARNING: only {len(built)} of {MAX_PIERS} piers built ({', '.join(n for _c, n in built)}); "
            f"the remaining candidates were all refused (see skip lines above)")
    log(f"par_sunset_piers: done: {len(built)} pier(s) built "
        f"({', '.join('%s y %.0f' % (n, c) for c, n in built) or 'none'}), "
        f"{actors} ISM actors, {instances} instances, {len(TEXTS)} signs, {len(LIGHTS)} lights, "
        f"{CLEAR.skipped} is_clear refusals during the site search")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log(f"photoreal pass: {len(KIT)} of {len(KIT_PATHS)} real kit meshes used where they load; "
        "nothing existing hidden or moved; only pspix_* actors from the previous run were removed; "
        "any waterfront rail at the slab edge still crosses each pier root as it crosses the bay piers (PC opens a gate)")
    return bool(built)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PSPIX FAILED\n" + traceback.format_exc()[-2500:])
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
