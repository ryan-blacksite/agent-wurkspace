"""par_infinity_pools: rooftop infinity pools on the hotel and apartment towers (job 630).

Photoreal pass (job 670, pass_par_infinity_pools): this edits the job 630 script in place, same label
prefix (pinfx_) and folder, per the "Detail and props (94-111)" rules in SWARM.md: real meshes instead
of engine cubes, real thickness and materials, lit glass, no browns, no people. Placements stay where
they were unless they were plainly wrong; every move and fix is in the log and the hand-in note.

SWARM.md job table, row 630, word for word:
"| 630 | `par_infinity_pools` | Rooftop infinity pools on the hotel and apartment towers: a glass-edged
pool that looks like it spills into the sky, a swim-up bar, daybeds, glass balustrades, underwater lights |
`pinfx_` | `City/Paradise/InfinityPools` |  | open |"

SWARM.md job table, row 670, word for word:
"| 670 | `pass_par_infinity_pools` | Photoreal pass on par_infinity_pools.py (job 630) by a different AI
family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker),
edits that script | `pinfx_` | `City/Paradise/InfinityPools` |  | open |"

SWARM.md, "### Passes on 630-661 and paradise layer 5 (670-716, Dec 13)", word for word (the part
that governs this job):
"670-696 are photoreal passes on the 630-661 scripts, all written by Muse models, so SubQ Savant or
Quinn take them, never a Muse worker. ... Every RULES.md pass holds. No final pass."

SWARM.md, "## Wave 2 ... 3. Detail and props (94-111)", word for word:
"photoreal passes on scripts built before the bar. These edit the named script in place (same prefix,
same folder): real meshes instead of engine cubes, real thickness and materials, lit glass, no browns,
no people. Keep what it places where it places it unless something is plainly wrong; log any move."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... just add that stuff in everywhere."

What it builds (label prefix pinfx_, folder City/Paradise/InfinityPools; the project's own SkyPools kit
meshes and materials (City/Paradise/SkyPools), the Downtown cabana/bulb kit and the existing real
palm/shrub/planter meshes, plus existing project materials; no new assets): up to 5 rooftop infinity
pools on hotel and apartment tower roofs in the outskirts districts (ring 1 north/south/northwest/southwest,
ring 2 oldtown/gardens/techpark/wellness/hillside, ring 3 lakeside/campus/fashion/market/music/cinema/resort),
each on a bare flat roof found at run time at least 15 m over street datum:
- a stone paver deck laid on the roof round the open basin (built as strips round the basin shaft so the water
  is never buried in a solid slab, tops 11 cm over the roof);
- a 16 x 10 m basin with a tiled floor, submerged entry steps, a bench ledge, a glass-tile waterline band,
  an 80 cm coping ledge with chamfered coping stones, underwater lights (wall lenses and floor uplights,
  plus a cool point light over the water), a kit ladder, and at the +lx view edge no coping at all: the
  water runs to a frameless glass edge panel in a steel shoe with a lit weir line and a deck drain behind
  it, so the pool looks like it spills into the sky;
- a swim-up bar at the back end under a pergola: a two-level counter (deck-side top, lower slab at the
  water side), three submerged swim-up stools facing it, a back bar with three shelves of necked bottles and
  glow strips, a steel foot rail in the water, an ice bucket and glasses;
- two curtained daybed cabanas and three sun loungers facing the view with side tables and an umbrella;
- frameless glass balustrades round the venue deck edges, round stone planters with real shrubs and a real
  palm in planters at the corners, a planted bed behind the daybeds, festoon strings across the pool and over
  the deck, bollard lights, a lit invented-name sign hanging under the bar pergola, and warm shadowless
  night lights.

What the photoreal pass changed (all real kit meshes, from the project's SkyPools kit unless noted):
- the bar counter and back bar are the kit's bar body/fins/stone top and back frame/shelves/warm strip,
  scaled to the existing 6.6 m run; the stools are the kit's metal/seat at the same submerged seat height;
  the bottles are the kit bottle mesh in three glass tints, with glassware and an ice bucket;
- the sun loungers are kit frames and mattresses, the parasol is the kit base/pole/16-panel canopy, the
  side tables are kit stem/top with a bottle and a tumbler, the planters are kit stone/coping/soil with
  real shrubs, and the festoon bulbs are the Downtown kit's real glass bulbs;
- the balustrades are 3 cm real glass panes between slim steel posts, in a steel shoe under a steel top
  rail with a warm LED line; the infinity edge is a glass pane with a steel shoe and a lit weir line;
- the basin has a tiled floor with open joints, a glass-tile waterline band, chamfered coping stones
  butted end to end, a kit ladder and kit light pucks, and the water is the kit's pool water.

Fixed in the pass (Pass 1 findings, all logged): the third entry step had a negative height (its top was
below the basin floor); the two rail directions each built a corner post, shoe and glass at the four
corners, so they filled the same space; two shrub planters crossed the north balustrade; the pergola
front posts passed through the bar top; the pool-side bar slab ran into the basin wall; the coping
overlapped the basin wall tops; the side waterline band ran past the infinity glass; a folded towel sat
exactly on a side-table top; the rail posts topped out inside the top clamp; the water surface sat 16 cm
under the infinity glass instead of at its weir; the weir slots were at deck level, 70 cm under the water,
so they are now a deck drain with a lit weir line at the waterline; the entry steps filled the swim-up
stools' space (moved to the +ly half of the back wall); the ladder passed through the side coping and the
ledge (moved 30 cm into the basin); the run LED strips were scaled on all three axes, so a 6.6 m light
line was 20 cm tall (now scaled along its run only); the submerged bench floated 50 cm off the wall (now
butted to it); the sign moved off the back-bar panel (where it collided with the frame and shelves) to a
glass sign hanging under the pergola; and the pool had no way in from the deck (stone entry treads added).

Where (found at run time, nothing guessed in advance): every block of the hotel/apartment districts above,
on a 10 m lattice, traced down the way city_rooftops.py does (past HLOD stand-ins and hidden actors). A point
counts as roof when the hit is that district's own tower roof slab (a "<prefix>_...roof.../slab..." part, never
a terrace, deck, bar, pool, lounge, cabana, pergola, plant or rail part), at least 15 m over street datum and
flat around it (six of eight neighbours on the same building's roof within 60 cm). Connected points on one
slab actor form a roof plane; planes under 28 x 20 m are dropped. Planes are tried largest first (one pool per
plane, pools at least 300 m apart). A pool spot must pass, in order: a
dense support grid over the whole venue plus a 2 m ring outside it landing on the same building's bare roof at
the one height; no dressed-roof piece (hangout, amenity, night-light, paradise or city_rooftops prefix) within
2 m; and city_clear.Clearance.is_clear over the venue box, claimed afterwards. Anything failing a test is
skipped and logged. Ryan's tower is never a candidate (its district prefixes are not scanned, and the clearance
protected area covers it anyway). The scan areas sit west of x -7330, clear of the River Walk keep-out and the
port search box by construction.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pinfx_, and nothing else. It
  never moves, rotates, rescales, re-materials, hides or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials and meshes are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material). Deck heights
  come from traced roofs only (clear.ground is not used for heights here; every support sample is a traced roof
  hit), never a guessed height; paver tops sit 11 cm over the roof, basin, ledge and coping above that, so no
  new visible surface is coplanar with the roof or with another new surface.
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns (bark and planter
  soil only, inside planters). Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_infinity_pools.py"
Log: par_infinity_pools.txt next to this script. Safe to re-run: same roofs, same pieces.
Model: SubQ Savant 1.4 Free
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pinfx_"
FOLDER = "City/Paradise/InfinityPools"

STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 200.0           # keep 2 m clear of rooftop plant, parapets, cores and hatches
CHECK_TOP = 800.0        # clearance height over the roof (pergola and festoons top out under 340)
MAX_POOLS = 5
MIN_SEP = 30000.0        # pools at least 300 m apart, spread across districts

# hotel and apartment district building prefixes (their own scripts own these actors)
HOTEL_PREFIXES = ("onorx_", "osoux_", "onwx_", "oswx_",
                  "otwx_", "gdnx_", "tchx_", "wlnx_", "hilx_",
                  "lakx_", "cmpx_", "fshx_", "mktx_", "musx_", "cinx_", "rsrx_")
# surfaces that are already a finished top (a dressed roof, a deck, furniture), never a bare roof slab to build on
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana", "pergola", "lawn", "green",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign", "vent",
                "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop", "crown", "fin", "mast",
                "gantry", "couch", "sofa", "table", "chair", "bed", "kitchen", "dining")
# prefixes of jobs that dress roofs (hangout layer, amenities, night lights, paradise, city_rooftops): a pool
# never lands within 2 m of one of their pieces, so it never shares a roof another job already dressed
DressedBox = None  # filled in run(): [(box, label)] for those prefixes, from the Clearance scan
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "paqx_", "pirx_", "pgkx_", "plhx_", "pawx_", "prgx_", "pbwx_", "pobx_",
    "pwtx_", "phsx_", "pcdx_", "pspfx_", "pwdx_", "pfsx_", "pdix_", "pglx_", "pnax_", "pspdx_", "pbvx_",
    "pbcx_", "plux_", "ptpx_", "pkyx_", "pscx_", "ptgx_", "padx_", "pbfx_", "potx_", "pbsx_", "phgx_",
    "pmbx_", "pplx_", "pclx_", "pssx_", "pdvx_", "pwbx_", "pbvx_", "pbfpx_", "pfcx_", "pspx_", "pdgx_",
    "psgx_", "pchx_", "pbtx_", "porx_", "psqx_", "pfgx_", "prbx_", "ppcx_", "psgdx_", "plvx_", "pfhx_",
    "pcrx_", "pscfx_", "plwx_", "ptcx_", "pdrx_", "pkbx_", "prkx_", "pcgdx_", "phpx_", "pcpx_", "pjzx_",
    "ptkx_", "psfx_", "plrx_", "pcgx_", "plbx_", "prtx_", "pycx_", "pkrx_", "pbwlx_", "pcmx_", "pwnx_",
    "pfcx_", "pspx_", "psgx_", "pssq_", "pstx_", "ppbx_", "pdcx_", "prhtx_", "pfnsx_", "psrfx_", "pwkx_",
    "pgrtx_", "pboax_", "paqbx_", "pfwx_", "phspx_", "pthx_", "pdjx_", "pmbwx_", "pwvx_", "pcix_",
    "pspix_", "pgmzx_", "poatx_", "pgsbx_", "picbx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
)

ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)")

# venue footprint (w along the pool axis, d across); the whole venue (glass ring, bar, coping) fits
# inside x -1400..+1400, y -1000..+1000, so one 28 x 20 m size keeps every piece on the deck and
# inside the checked box
SIZES = [(2800.0, 2000.0)]
# basin (fixed 16 x 10 m size)
BASIN_LX0, BASIN_LX1 = -600.0, 1000.0   # 16 m along +lx; the +lx edge is the glass infinity edge
BASIN_LY = 500.0                        # 10 m across
FLOOR_TOP = 14.0        # basin floor top, local z (paver tops are at 11)
WATER_BOT, WATER_TOP = 90.0, 100.0   # water surface at 100, 2 cm under the glass weir top (102)
PAVER_TOP = 10.0        # furniture datum, 1 cm under the paver tops so nothing is coplanar with them

NAMES = ["SKYLINE EDGE POOL", "AZURE VEIL", "MERIDIAN INFINITY", "HALCYON EDGE", "LUMEN SKY POOL"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    # structural stone and metal (existing project materials)
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "basin": ["/Game/City/Plazas/M_PLZ_White"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    # the SkyPools kit's own materials (City/Paradise/SkyPools, built by par_sky_pools.py): the venue's
    # glass, water, glow and bottle finishes, with a project material as the fallback if one is absent
    "glass": ["/Game/City/Paradise/SkyPools/M_Pskx_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "poolglass": ["/Game/City/Paradise/SkyPools/M_Pskx_PoolGlass", "/Game/City/Rooftops/M_Roof_Glass"],
    "water": ["/Game/City/Paradise/SkyPools/M_Pskx_PoolWater", "/Game/City/Plazas/M_PLZ_Water"],
    "glow_warm": ["/Game/City/Paradise/SkyPools/M_Pskx_GlowWarm", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow_teal": ["/Game/City/Paradise/SkyPools/M_Pskx_GlowTeal", "/Game/City/Signage/M_SGN_GlowCool"],
    "steelkit": ["/Game/City/Paradise/SkyPools/M_Pskx_Steel", "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "darkkit": ["/Game/City/Paradise/SkyPools/M_Pskx_DarkMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "blackkit": ["/Game/City/Paradise/SkyPools/M_Pskx_Black", "/Game/City/Storefronts/M_SF_Black"],
    "fabrickit": ["/Game/City/Paradise/SkyPools/M_Pskx_Fabric", "/Game/City/StreetLife/M_Lifex_UmbCream"],
    "stonekit": ["/Game/City/Paradise/SkyPools/M_Pskx_WhiteStone", "/Game/City/Plazas/M_PLZ_White"],
    "deckkit": ["/Game/City/Paradise/SkyPools/M_Pskx_DeckStone", "/Game/City/Plazas/M_PLZ_Stone"],
    "deckdark": ["/Game/City/Paradise/SkyPools/M_Pskx_DeckDark", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "planterkit": ["/Game/City/Paradise/SkyPools/M_Pskx_PlanterStone", "/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soilkit": ["/Game/City/Paradise/SkyPools/M_Pskx_Soil", "/Game/City/StreetLife/M_Lifex_Soil"],
    "bottlegreen": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleGreen", "/Game/City/Storefronts/M_SF_Bottle"],
    "bottleblue": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleBlue", "/Game/City/Storefronts/M_SF_Bottle"],
    "bottleclear": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleClear", "/Game/City/Storefronts/M_SF_Bottle"],
}

# Real kit meshes (one material each): the venue is made from these, not engine cubes, wherever the
# project has one. Every path checked under unreal/Content on this branch before anything is destroyed.
SKY = "/Game/City/Paradise/SkyPools/"
HGR = "/Game/City/Hangout/Downtown/"
MESH = {
    "bar_body": SKY + "SM_Pskx_BarBody", "bar_fins": SKY + "SM_Pskx_BarFins",
    "bar_top": SKY + "SM_Pskx_BarTop",
    "back_frame": SKY + "SM_Pskx_BackFrame", "back_shelf": SKY + "SM_Pskx_BackShelf",
    "back_strip": SKY + "SM_Pskx_BackStrip",
    "stool_metal": SKY + "SM_Pskx_StoolMetal", "stool_seat": SKY + "SM_Pskx_StoolSeat",
    "lounge_frame": SKY + "SM_Pskx_LoungeFrame", "lounge_fabric": SKY + "SM_Pskx_LoungeFabric",
    "stable_stem": SKY + "SM_Pskx_StableStem", "stable_top": SKY + "SM_Pskx_StableTop",
    "umb_base": SKY + "SM_Pskx_UmbBase", "umb_pole": SKY + "SM_Pskx_UmbPole",
    "umb_canopy": SKY + "SM_Pskx_UmbCanopy",
    "planter_stone": SKY + "SM_Pskx_PlanterStone", "planter_cope": SKY + "SM_Pskx_PlanterCope",
    "planter_soil": SKY + "SM_Pskx_PlanterSoil",
    "bottle": SKY + "SM_Pskx_Bottle",
    "pane": SKY + "SM_Pskx_Pane", "edge_beam": SKY + "SM_Pskx_EdgeBeam",
    "led": SKY + "SM_Pskx_Led", "puck": SKY + "SM_Pskx_Puck",
    "ladder": SKY + "SM_Pskx_Ladder", "coping": SKY + "SM_Pskx_Coping",
    "sign_panel": SKY + "SM_Pskx_SignPanel", "mullion": SKY + "SM_Pskx_Mullion",
    "cab_post": HGR + "SM_Hrtx_CabPost", "cab_roof": HGR + "SM_Hrtx_CabRoof",
    "cab_curtain": HGR + "SM_Hrtx_CabCurtain", "cab_bed": HGR + "SM_Hrtx_CabBed",
    "cab_matt": HGR + "SM_Hrtx_CabMatt", "bulb": HGR + "SM_Hrtx_Bulb",
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                      # ~1 m strap-leaf shrub, pivot at the soil
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only; anything with no loadable path stops the run before any destroy."""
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
    missing = [f"{k} {p}" for k, p in MESH.items() if not eal.does_asset_exist(p)]
    missing += [f"{k} {p}" for k, p in (("palm", PALM), ("shrub", SHRUB), ("text", TEXT_MAT))
                if not eal.does_asset_exist(p)]
    if missing:
        raise RuntimeError("required assets missing: " + ", ".join(missing))
    log(f"materials: {len(M)} existing assets loaded, none created; {len(MESH)} kit meshes, palm, shrub, "
        "planter and text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pinfx_ actor to clean up next run
    a.set_folder_path(FOLDER)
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "water", "bulb", "cool", "glass", "warm", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (MESH[key]); s scales x, sy/sz default to s."""
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self._put(label, MESH[key], mk, xform(x, y, z, yaw, pitch, roll, s, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local offset (lx forward along the pool axis, ly left) on an object at (ox, oy) turned yaw."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward along the pool axis (+lx toward the infinity edge), ly left, local z from oz."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def raw(self, label, mesh_path, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
        """One instance of a mesh given by path (palm, shrub)."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh_path, mk, xform(x, y, self.oz + z, self.yaw + yaw, pitch, roll, s, s, s))

    def mesh(self, label, key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (MESH[key]) at (lx, ly, z local); the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, s, sy, sz)

    def palm(self, label, lx, ly, z, s=0.85, yaw=0.0):
        self.raw(label, PALM, None, lx, ly, z, yaw=yaw, s=s)
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.9):
        """One real SM_ext_shrub at the soil; yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.raw(label, SHRUB, None, lx, ly, z, yaw=yaw, s=s)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, actor label) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_prefix(label):
    for p in HOTEL_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A hotel/apartment tower's bare roof or slab surface (never a dressed top or furniture part)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def hotel_blocks():
    """Every block of the hotel/apartment districts, as [(district, block name)]."""
    out = []
    for dist in ("north", "south", "northwest", "southwest"):
        for b in OP.district_blocks(dist):
            out.append((dist, b))
    for ring, table in ((2, OP.DISTRICTS_RING2), (3, OP.DISTRICTS_RING3)):
        for dist in sorted(table):
            if dist in ("sports", "estates"):
                continue    # the arena/sports halls and the mansion lots have no hotel/apartment towers
            dd = table[dist]
            for c in dd["cols"]:
                for r in dd["rows"]:
                    out.append((dist, f"{c}-{r}"))
    return out


def scan_block(clear, dist, block):
    """Flat roof points on one block, grouped into connected planes (same slab actor, same height)."""
    x0, x1, y0, y1 = OP.block(block)
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_candidate(wn) \
                        and roof_prefix(wn) == roof_prefix(who):
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    seen = set()
    out = []
    for key0 in sorted(pts):
        if key0 in seen:
            continue
        stack = [key0]
        seen.add(key0)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < 2800.0 or min(bw, bh) < 2000.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "district": dist, "block": block})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece (hangout, amenity, night-light, paradise or city_rooftops prefix) within 2 m
    of the footprint, or None."""
    if not DressedBox:
        return None
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_TOP and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a 2 m ring outside it: every sample must land on this
    building's bare roof surface at the one height, so parapet tops, plant bases and slab edges reject."""
    pts = []
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 - 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    lx = -w / 2 + 75
    while lx <= w / 2 - 74:
        ly = -d / 2 + 75
        while ly <= d / 2 - 74:
            pts.append((lx, ly))
            ly += 150.0
        lx += 150.0
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - cluster["z"]) > FLAT_TOL or roof_prefix(who) != cluster["prefix"] \
                or not is_roof_candidate(who):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=30):
    """Centre-out search inside the traced roof plane for one validated pool spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    bx0, bx1, by0, by1 = OP.block(cluster["block"])
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = max(bb[0] + fw / 2, bx0 + fw / 2), min(bb[1] - fw / 2, bx1 - fw / 2)
    cy0, cy1 = max(bb[2] + fd / 2, by0 + fd / 2), min(bb[3] - fd / 2, by1 - fd / 2)
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    z = cluster["z"]
    for _dist, gx, gy in cands[:tries]:
        x0f, x1f, y0f, y1f = footprint_aabb(gx, gy, w, d, yaw)
        why = clear.blocked_by(x0f, x1f, y0f, y1f, z + 1, z + CHECK_TOP, margin=MARGIN)
        if why is not None:
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, w, d, yaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ venue pieces (local z from the roof top)
def venue_strips(w, d):
    """The four paver strips (lx0, lx1, ly0, ly1) round the basin hole, which butts the basin floor's
    outer faces exactly (the floor runs 2 cm proud of the walls, so no two visible faces are coplanar)."""
    x0, x1, y0, y1 = -w / 2.0, w / 2.0, -d / 2.0, d / 2.0
    h0, h1, hy = -616.0, 1016.0, 516.0
    return [(x0, h0, y0, y1), (h1, x1, y0, y1), (h0, h1, hy, y1), (h0, h1, y0, -hy)]


def build_deck(f, tag, w, d):
    """Stone paver deck round the open basin, tops 11 cm over the roof (1 cm over the furniture
    datum), individual pavers with open joints and a pale border course at the venue edge."""
    x0, x1, y0, y1 = -w / 2.0, w / 2.0, -d / 2.0, d / 2.0
    for (sx0, sx1, sy0, sy1) in venue_strips(w, d):
        f.box(f"{tag}_paver_base", "deckdark", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, 0.0, 7.0,
              sx1 - sx0, sy1 - sy0)
        nx = max(1, int(round((sx1 - sx0) / 112.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                px = sx0 + (i + 0.5) * (sx1 - sx0) / nx
                py = sy0 + (j + 0.5) * (sy1 - sy0) / ny
                border = min(px - x0, x1 - px, py - y0, y1 - py) < 40.0
                f.boxc(f"{tag}_paver", "stonelight" if border else "deckkit", px, py, 8.5,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 5.0)
    bump("deck strips")


def glass_ring(f, tag, hw, hh, ztop):
    """Frameless glass balustrade round a hw x hh rectangle on the deck at ztop: 3 cm real glass
    panes between slim steel posts, a steel shoe under them and a steel top rail with a warm LED
    line under it. The x runs own the four corners; the y runs butt between them, so no two pieces
    fill the same space."""
    z0 = ztop
    runs = [("x", -hw, hw, -hh, True), ("x", -hw, hw, hh, True),
            ("y", -hh + 7.0, hh - 7.0, -hw, False), ("y", -hh + 7.0, hh - 7.0, hw, False)]
    for axis, a0, a1, c, ends in runs:
        ln = a1 - a0
        if ln < 60.0:
            continue
        mid = (a0 + a1) / 2.0
        yaw = 0.0 if axis == "x" else 90.0

        def put(label, key, mk, t, zc, sx=1.0, sy=None, sz=None, o=0.0):
            if axis == "x":
                f.mesh(label, key, mk, t, c + o, zc, yaw=yaw, s=sx, sy=sy, sz=sz)
            else:
                f.mesh(label, key, mk, c + o, t, zc, yaw=yaw, s=sx, sy=sy, sz=sz)

        put(f"{tag}_shoe", "edge_beam", "steelkit", mid, z0 + 5.0,
            sx=ln / 100.0, sy=1.0, sz=10.0 / 21.5)
        put(f"{tag}_rail", "edge_beam", "steelkit", mid, z0 + 107.0,
            sx=ln / 100.0, sy=0.57, sz=10.0 / 21.5)
        put(f"{tag}_led", "led", "glow_warm", mid, z0 + 100.5,
            sx=ln / 100.0, sy=1.0, sz=1.0, o=2.5)
        n = max(1, int(round(ln / 180.0)))
        for i in range(0 if ends else 1, n + (1 if ends else 0)):
            put(f"{tag}_post", "mullion", "steelkit", a0 + ln * i / n, z0 + 56.0,
                sx=1.0, sy=1.0, sz=0.92)
        for i in range(n):
            ta, tb = a0 + ln * i / n, a0 + ln * (i + 1) / n
            put(f"{tag}_pane", "pane", "glass", (ta + tb) / 2.0, z0 + 56.0,
                sx=(tb - ta - 12.0) / 100.0, sy=1.0, sz=0.92)
    bump("glass rail runs", 4)


def build_basin(f, tag):
    """The open basin: a tiled floor with open joints, stone walls with a glass-tile waterline band,
    the coping ledge with chamfered coping stones, the glass infinity edge at the +lx view end with a
    steel shoe and a lit weir line, entry steps, a bench ledge, a kit ladder and underwater lights."""
    cx = (BASIN_LX0 + BASIN_LX1) / 2.0
    bw = BASIN_LX1 - BASIN_LX0
    # Floor: dark bedding, then 1 m tiles with 1 cm open joints, top at FLOOR_TOP.
    f.box(f"{tag}_basin_bed", "wetstone", cx, 0.0, 0.0, FLOOR_TOP - 0.8, bw + 32.0, 2 * BASIN_LY + 32.0)
    ntx, nty = 16, 10
    tw, th = (bw + 32.0) / ntx, (2 * BASIN_LY + 32.0) / nty
    for i in range(ntx):
        for j in range(nty):
            f.box(f"{tag}_floor_tile", "basin", -616.0 + (i + 0.5) * tw, -516.0 + (j + 0.5) * th,
                  FLOOR_TOP - 0.8, FLOOR_TOP, tw - 1.0, th - 1.0)
    bump("basin floor tiles", ntx * nty)
    # Walls (14 cm, butting the floor's outer faces) up to just over the water, and a glass-tile
    # waterline band 1 cm proud of each inner face, crossing the water surface.
    f.box(f"{tag}_basin_wall_bk", "basin", BASIN_LX0 - 7.0, 0.0, 0.0, 102.0, 14.0, 2 * BASIN_LY + 28.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_sd", "basin", cx + 7.0, s * (BASIN_LY + 7.0), 0.0, 102.0, bw + 14.0, 14.0)
    f.box(f"{tag}_wl_bk", "poolglass", BASIN_LX0 + 0.5, 0.0, WATER_TOP - 16.0, WATER_TOP + 1.0, 1.0,
          2 * BASIN_LY - 4.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wl_sd", "poolglass", 204.5, s * (BASIN_LY - 0.5), WATER_TOP - 16.0,
              WATER_TOP + 1.0, 1591.0, 1.0)
    # Water slab at the surface, spanning wall face to wall face and dying into the infinity glass.
    f.box(f"{tag}_pool_water", "water", 200.5, 0.0, WATER_BOT, WATER_TOP, 1599.0, 2 * BASIN_LY - 2.0)
    # Infinity edge (+lx view end): a real glass pane in a steel shoe, the water 1 cm under its top,
    # a lit weir line outside it and a linear deck drain behind.
    f.mesh(f"{tag}_inf_glass", "pane", "poolglass", 1001.5, 0.0, 62.5, yaw=90.0,
           s=10.0, sy=1.0, sz=0.77)
    f.mesh(f"{tag}_inf_shoe", "edge_beam", "steelkit", 1001.0, 0.0, 19.0, yaw=90.0,
           s=10.0, sy=1.0, sz=10.0 / 21.5)
    f.mesh(f"{tag}_inf_lit", "led", "glow_teal", 1003.5, 0.0, 98.5, yaw=90.0,
           s=9.8, sy=1.0, sz=1.0)
    f.box(f"{tag}_drain", "darkkit", 1024.0, 0.0, 11.0, 11.6, 10.0, 2 * BASIN_LY - 40.0)
    for i in range(12):
        f.box(f"{tag}_drain_bar", "steelkit", 1024.0, -480.0 + (i + 0.5) * 960.0 / 12, 11.6, 12.0,
              12.0, 4.0)
    # Coping ledge (80 cm wide) sitting on the wall tops, and real chamfered coping stones along its
    # inner edge, butted end to end with 1 cm joints. The side ledge stops at the infinity glass.
    f.box(f"{tag}_ledge_bk", "stonekit", -625.0, 0.0, 102.0, 110.0, 80.0, 2 * BASIN_LY + 130.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_ledge_sd", "stonekit", 205.5, s * 525.0, 102.0, 110.0, 1581.0, 80.0)
    n = 11
    for i in range(n):
        seg = (2 * BASIN_LY + 130.0) / n
        f.mesh(f"{tag}_cope_bk", "coping", "stonelight", -594.0, -565.0 + (i + 0.5) * seg, 112.0,
               yaw=90.0, s=(seg - 1.0) / 100.0, sy=1.0, sz=0.4)
    n = 16
    for i in range(n):
        seg = 1581.0 / n
        for s in (1.0, -1.0):
            f.mesh(f"{tag}_cope_sd", "coping", "stonelight", -585.0 + (i + 0.5) * seg,
                   s * 500.0, 112.0, s=(seg - 1.0) / 100.0, sy=1.0, sz=0.4)
    bump("coping stones", 11 + 32)
    # Submerged entry steps at the back wall (treads stepping down into the water) and a bench
    # ledge along the +ly wall.
    for k, top in enumerate((72.0, 43.0)):
        f.box(f"{tag}_pool_step", "basin", BASIN_LX0 + 27.0 + k * 36.0, 340.0, FLOOR_TOP, top,
              36.0, 280.0)
    f.box(f"{tag}_pool_ledge", "basin", cx, BASIN_LY - 105.0, FLOOR_TOP, 55.0, 700.0, 210.0)
    # Outer face of the raised pool: stone cladding stopping 2 cm under the ledge, so the ledge
    # reads as an overhang over a shadow reveal instead of a bare white tank wall.
    f.box(f"{tag}_outer_bk", "stonelight", BASIN_LX0 - 14.5, 0.0, 14.0, 100.0, 1.0, 2 * BASIN_LY + 30.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_outer_sd", "stonelight", 200.0, s * (BASIN_LY + 14.5), 14.0, 100.0,
              1628.0, 1.0)
    # Kit ladder on the -ly wall near the view end, and light pucks: wall lenses under the surface
    # (back and -ly walls) and floor uplights.
    f.mesh(f"{tag}_ladder", "ladder", "steelkit", 800.0, -BASIN_LY + 30.0, FLOOR_TOP,
           yaw=90.0, s=1.0, sy=0.25, sz=1.2)
    for ly in (-420.0, -260.0, -120.0):
        f.mesh(f"{tag}_uw_bk", "puck", "glow_teal", BASIN_LX0 + 1.0, ly, 50.0, pitch=90.0, s=0.8)
    for lx in (-100.0, 200.0, 500.0):
        f.mesh(f"{tag}_uw_sd", "puck", "glow_teal", lx, -BASIN_LY + 1.0, 50.0, pitch=-90.0, s=0.8)
    for lx in (100.0, 500.0):
        for ly in (-300.0, 100.0):
            f.mesh(f"{tag}_uw_floor", "puck", "glow_teal", lx, ly, FLOOR_TOP, s=1.0)
    bump("underwater lights", 10)
    bump("basins")


def pergola(f, tag, cx, cy, d, post_tops):
    """Posts (lx, ly, z0, z1) from the kit's slim steel section, perimeter beams and open slats from
    its chamfered beam section, and a warm LED strip under the front beam."""
    for (lx, ly, z0, z1) in post_tops:
        f.cyl(f"{tag}_foot", "steelkit", lx, ly, z0, z0 + 1.0, 12.0)
        f.mesh(f"{tag}_post", "mullion", "darkkit", lx, ly, (z0 + 1.0 + z1) / 2.0,
               sz=(z1 - z0 - 1.0) / 100.0)
    for x in (post_tops[0][0], post_tops[2][0]):
        f.mesh(f"{tag}_beam_y", "edge_beam", "darkkit", x, cy, 288.0, yaw=90.0,
               s=(d + 16.0) / 100.0, sy=1.14, sz=16.0 / 21.5)
    side_len = abs(post_tops[2][0] - post_tops[0][0]) - 16.0
    for sy in (-1.0, 1.0):
        f.mesh(f"{tag}_beam_x", "edge_beam", "darkkit", cx, cy + sy * d / 2.0, 288.0,
               s=side_len / 100.0, sy=1.14, sz=16.0 / 21.5)
    x = post_tops[0][0]
    while x <= post_tops[2][0] + 1.0:
        f.mesh(f"{tag}_slat", "edge_beam", "darkkit", x + 4.5, cy, 300.0, yaw=90.0,
               s=(d + 16.0) / 100.0, sy=0.5, sz=0.19)
        x += 42.0
    f.mesh(f"{tag}_strip", "led", "glow_warm", post_tops[2][0], cy, 276.5, yaw=90.0,
           s=(d - 90.0) / 100.0, sy=1.0, sz=1.0)


def build_bar(f, tag, w):
    """The swim-up bar at the back (-lx) end under the pergola: the kit's counter body, fins and stone
    top scaled to the existing run, a low pool-side slab with a chamfered nosing, kit stools submerged
    at the same seat height, a steel foot rail in the water, the kit back bar with bottles, glassware
    and lit strips, and the invented name on a lit panel hanging under the pergola."""
    cy = 0.0
    back_x, front_x = -w / 2.0 + 80.0, -690.0
    slab_top = 42.0
    # Pergola: all four posts on the deck (the old front posts passed through the counter top),
    # beams and slats over the bar.
    pergola(f, tag + "_barpg", (back_x + front_x) / 2.0, cy, 740.0, [
        (back_x, -370.0, PAVER_TOP, 280.0), (back_x, 370.0, PAVER_TOP, 280.0),
        (front_x, -370.0, PAVER_TOP, 280.0), (front_x, 370.0, PAVER_TOP, 280.0)])
    # Deck-side counter: the kit's dark body, steel fins and stone top, 6.6 m (the kit is 5 m along y).
    sy = 660.0 / 500.0
    f.mesh(f"{tag}_bar_body", "bar_body", "darkkit", -830.0, cy, PAVER_TOP, sy=sy)
    f.mesh(f"{tag}_bar_fins", "bar_fins", "steelkit", -830.0, cy, PAVER_TOP, sy=sy)
    f.mesh(f"{tag}_bar_top", "bar_top", "stonekit", -830.0, cy, PAVER_TOP, sy=sy)
    f.mesh(f"{tag}_bar_led", "led", "glow_warm", -873.0, cy, 112.5, yaw=90.0, s=6.6, sy=1.0, sz=1.0)
    # Pool-side slab, stopping at the basin wall's outer face (it used to run into the wall), carried
    # on slim steel posts, with a chamfered nosing along its pool edge.
    f.box(f"{tag}_bar_slab", "stonekit", -703.0, cy, 34.0, slab_top, 174.0, 540.0)
    for ly in (-230.0, 230.0):
        f.mesh(f"{tag}_bar_post", "mullion", "steelkit", -640.0, ly, 22.0, sz=0.24)
    f.mesh(f"{tag}_bar_nose", "coping", "stonekit", -621.5, cy, 44.0, yaw=90.0,
           s=5.2, sy=1.0, sz=0.4)
    # Foot rail in the water on brackets off the wall face.
    f.rod(f"{tag}_footrail", "steelkit", -570.0, cy, 20.0, 540.0, 3.0, roll=90.0)
    for ly in (-230.0, 230.0):
        f.rod(f"{tag}_footrail_arm", "steelkit", -585.0, ly, 20.0, 30.0, 2.2, pitch=90.0)
    # Submerged swim-up stools (kit metal and seat, no back so nothing breaks the surface), their
    # seats 12-20 cm under the water.
    for ly in (-150.0, 0.0, 150.0):
        f.mesh(f"{tag}_swim_metal", "stool_metal", "steelkit", -520.0, ly, 4.0)
        f.mesh(f"{tag}_swim_seat", "stool_seat", "teal", -520.0, ly, 4.0)
    bump("swim-up stools", 3)
    # On the counter: kit bottles, an ice bucket and tumblers.
    for ly in (-200.0, -50.0, 100.0):
        f.mesh(f"{tag}_ctop_bottle", "bottle", "bottlegreen", -850.0, ly, 121.0, s=0.9)
    f.cyl(f"{tag}_ice_bucket", "steelkit", -820.0, -200.0, 121.0, 141.0, 16.0)
    for ly in (190.0, 240.0):
        f.cyl(f"{tag}_drink", "glass", -820.0, ly, 121.0, 130.0, 4.0)
    # Back bar: the kit's frame, shelves and warm strip, 6.6 m, with kit bottles in three glass tints.
    f.mesh(f"{tag}_bb_frame", "back_frame", "darkkit", -1356.0, cy, PAVER_TOP, sy=1.32)
    f.mesh(f"{tag}_bb_shelf", "back_shelf", "steelkit", -1356.0, cy, PAVER_TOP, sy=1.32)
    f.mesh(f"{tag}_bb_strip", "back_strip", "glow_warm", -1356.0, cy, PAVER_TOP, sy=1.32)
    for si, z in enumerate((72.0, 122.0, 172.0)):
        for j in range(9):
            mk = ("bottlegreen", "bottleblue", "bottleclear")[(j + si) % 3]
            f.mesh(f"{tag}_bb_bottle", "bottle", mk, -1367.5, -230.0 + j * 57.5, z, s=0.9)
    # The invented name: a dark panel with a glass face, a warm LED edge and the lit text, hanging
    # under the pergola's front beam (clear of the back bar and the bottles).
    f.mesh(f"{tag}_sign_panel", "sign_panel", "darkkit", -690.0, cy, 200.0, sy=1.32)
    f.mesh(f"{tag}_sign_glass", "pane", "poolglass", -684.5, cy, 213.0, yaw=90.0,
           s=6.2, sy=1.0, sz=0.9)
    f.mesh(f"{tag}_sign_led", "led", "glow_warm", -690.0, cy, 166.5, yaw=90.0, s=6.1, sy=1.0, sz=1.0)
    for ly in (-200.0, 200.0):
        f.cyl(f"{tag}_sign_rod", "steelkit", -690.0, ly, 264.0, 280.0, 1.2)
    bump("pool bars")


def lounger(f, tag, lx, ly, ztop, yaw=0.0, mk="cream"):
    """A real chaise lounger (kit frame and mattress) facing local +x turned yaw, with a folded
    throw over the foot."""
    g = f.sub(lx, ly, yaw, ztop)
    g.mesh(f"{tag}_frame", "lounge_frame", "steelkit", 0.0, 0.0, 0.0)
    g.mesh(f"{tag}_pad", "lounge_fabric", "fabrickit", 0.0, 0.0, 0.0)
    g.box(f"{tag}_throw", mk, 55.0, 0.0, 38.5, 42.0, 70.0, 50.0)
    bump("loungers")


def daybed_cabana(f, tag, lx, ly, ztop, yaw=0.0):
    """A real curtained cabana (kit posts, roof, curtains, daybed and mattress), with a teal throw
    and a warm lantern glow under the roof."""
    g = f.sub(lx, ly, yaw, ztop)
    g.mesh(f"{tag}_post", "cab_post", "darkkit", 0.0, 0.0, 0.0)
    g.mesh(f"{tag}_roof", "cab_roof", "fabrickit", 0.0, 0.0, 0.0)
    g.mesh(f"{tag}_curtain", "cab_curtain", "navy", 0.0, 0.0, 0.0)
    g.mesh(f"{tag}_bed", "cab_bed", "stonekit", 0.0, 0.0, 0.0)
    g.mesh(f"{tag}_matt", "cab_matt", "fabrickit", 0.0, 0.0, 0.0)
    g.box(f"{tag}_throw", "teal", 46.0, 0.0, 42.5, 45.5, 80.0, 130.0)
    g.mesh(f"{tag}_pendant", "bulb", "glow_warm", 0.0, 0.0, 210.0)
    g.cyl(f"{tag}_shade", "darkkit", 0.0, 0.0, 222.5, 228.0, 12.0)
    g.cyl(f"{tag}_cord", "darkkit", 0.0, 0.0, 228.0, 232.0, 0.8)
    bump("daybed cabanas")


def side_table(f, tag, lx, ly, ztop):
    """A kit stone-top side table with a kit bottle and a tumbler on it."""
    f.mesh(f"{tag}_stem", "stable_stem", "darkkit", lx, ly, ztop)
    f.mesh(f"{tag}_top", "stable_top", "stonekit", lx, ly, ztop)
    f.mesh(f"{tag}_bottle", "bottle", "bottleblue", lx + 9.0, ly - 8.0, ztop + 56.5, s=0.8)
    f.cyl(f"{tag}_glass", "glass", lx - 9.0, ly + 8.0, ztop + 56.5, ztop + 65.5, 3.4)
    bump("side tables")


def umbrella(f, tag, lx, ly, ztop):
    """A real parasol: kit base, pole and 16-panel canopy."""
    f.mesh(f"{tag}_base", "umb_base", "blackkit", lx, ly, ztop)
    f.mesh(f"{tag}_pole", "umb_pole", "steelkit", lx, ly, ztop)
    f.mesh(f"{tag}_canopy", "umb_canopy", "fabrickit", lx, ly, ztop)
    bump("umbrellas")


def bollard(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_body", "blackkit", lx, ly, ztop - 1.0, ztop + 62.0, 9.0)
    f.mesh(f"{tag}_lens", "puck", "glow_warm", lx, ly, ztop + 62.0, s=1.0)
    f.cyl(f"{tag}_cap", "steelkit", lx, ly, ztop + 65.0, ztop + 71.0, 10.0)
    bump("bollards")


def palm_planter(f, tag, lx, ly, ztop):
    """A real palm in the kit's square stone planter (coping and soil), turn deterministic per spot."""
    f.mesh(f"{tag}_pot", "planter_stone", "planterkit", lx, ly, ztop)
    f.mesh(f"{tag}_cope", "planter_cope", "stonekit", lx, ly, ztop)
    f.mesh(f"{tag}_soil", "planter_soil", "soilkit", lx, ly, ztop)
    f.palm(tag + "_palm", lx, ly, ztop + 52.0, 0.85, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, ztop, big=False):
    """One real SM_ext_shrub in the kit's stone planter, soil just under the coping."""
    s = 1.0 if big else 0.8
    f.mesh(f"{tag}_pot", "planter_stone", "planterkit", lx, ly, ztop, s=s)
    f.mesh(f"{tag}_cope", "planter_cope", "stonekit", lx, ly, ztop, s=s)
    f.mesh(f"{tag}_soil", "planter_soil", "soilkit", lx, ly, ztop, s=s)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + 52.0 * s, 1.0 if big else 0.8)
    bump("planters")


def planter_bed(f, tag, lx, ly, ztop, length_ly):
    """The long planted bed behind the daybeds as a row of real kit planters with shrubs."""
    n = max(1, int(length_ly // 100.0))
    for i in range(n):
        py = ly - (n - 1) * 50.0 + i * 100.0
        shrub_planter(f, f"{tag}{i}", lx, py, ztop, big=True)
    bump("planter beds")


def festoon(f, tag, p0, p1):
    """A sagging lit wire between two local points (lx, ly, z): thin dark segments overlapping at
    the joints and real kit bulbs hanging from the wire."""
    span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(span / 85.0))
    prev = None
    for i in range(n + 1):
        t = i / float(n)
        sag = 60.0 * 4.0 * t * (1.0 - t)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag)
        if prev is not None:
            mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
            ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
            ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
            f.boxc(f"{tag}_wire", "blackmetal", mx, my, mz, ln + 18.0, 3.0, 3.0, yaw=ang)
        if 0 < i < n and i % 2 == 0:
            f.mesh(f"{tag}_bulb", "bulb", "glow_warm", p[0], p[1], p[2] - 13.5, s=1.0)
        prev = p
    bump("festoons")


def festoon_pole(f, tag, lx, ly, ztop, h=330.0):
    f.cyl(f"{tag}_foot", "steelkit", lx, ly, ztop, ztop + 6.0, 12.0)
    f.mesh(f"{tag}_pole", "mullion", "darkkit", lx, ly, ztop + 6.0 + (h - 6.0) / 2.0,
           sz=(h - 6.0) / 100.0)
    f.mesh(f"{tag}_cap", "puck", "glow_warm", lx, ly, ztop + h, s=0.9)
    bump("festoon poles")


def pool_entry(f, tag, lx, ly, ztop):
    """Three stone treads up the outside of the pool wall to the coping ledge (the pool was 1 m up
    with no way in from the deck)."""
    for k, top in enumerate((ztop + 25.0, ztop + 50.0, ztop + 75.0)):
        f.box(f"{tag}_tread", "stonelight", lx, ly + 15.0 + (2 - k) * 30.0, ztop - 1.0, top, 200.0, 30.0)
    bump("pool entry treads", 3)


def build_pool(b, tag, plan, name, w, d):
    """Queue one whole rooftop infinity pool for a passed candidate. Nothing is spawned until flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["z"], plan["yaw"])
    build_deck(f, tag, w, d)
    build_basin(f, tag)
    build_bar(f, tag, w)
    # Glass balustrade ring round the venue deck edge, 14 cm in from it.
    glass_ring(f, tag + "_rail", w / 2 - 14.0, d / 2 - 14.0, PAVER_TOP)
    # Daybed cabanas on the +ly side facing the pool (-ly), loungers on the -ly side facing the
    # pool (+ly, heads south and feet to the water).
    daybed_cabana(f, tag + "_cab0", 150.0, 740.0, PAVER_TOP, yaw=-90.0)
    daybed_cabana(f, tag + "_cab1", 600.0, 740.0, PAVER_TOP, yaw=-90.0)
    # Shrub planters moved 50 cm inboard: at ly 920 their rims crossed the north balustrade shoe.
    shrub_planter(f, tag + "_ps_n0", -150.0, 870.0, PAVER_TOP)
    shrub_planter(f, tag + "_ps_n1", 950.0, 870.0, PAVER_TOP)
    planter_bed(f, tag + "_bed", 1250.0, 0.0, PAVER_TOP, 640.0)
    for i, lx in enumerate((-450.0, -150.0, 150.0)):
        lounger(f, f"{tag}_lgr{i}", lx, -700.0, PAVER_TOP, yaw=90.0, mk=("cream", "navy", "cream")[i])
    # moved 60 cm inboard so the parasol canopy stays inside the venue footprint
    umbrella(f, tag + "_umb", -300.0, -800.0, PAVER_TOP)
    side_table(f, tag + "_st1", 0.0, -700.0, PAVER_TOP)
    # Planting: big shrub planters at the back corners inside the rails, palms flanking the front deck.
    shrub_planter(f, tag + "_ps_w", -w / 2 + 130.0, -d / 2 + 130.0, PAVER_TOP, big=True)
    shrub_planter(f, tag + "_ps_e", w / 2 - 130.0, -d / 2 + 130.0, PAVER_TOP, big=True)
    palm_planter(f, tag + "_pf_w", 1250.0, -550.0, PAVER_TOP)
    palm_planter(f, tag + "_pf_e", 1250.0, 550.0, PAVER_TOP)
    pool_entry(f, tag + "_entry", -300.0, 565.0, PAVER_TOP)
    # Bollards at the front corners inside the rails; festoons across the front deck and from the bar
    # pergola to the back-west pole.
    bollard(f, tag + "_bol_w", w / 2 - 70.0, -d / 2 + 70.0, PAVER_TOP)
    bollard(f, tag + "_bol_e", w / 2 - 70.0, d / 2 - 70.0, PAVER_TOP)
    festoon_pole(f, tag + "_fp1", w / 2 - 280.0, -d / 2 + 120.0, PAVER_TOP)
    festoon_pole(f, tag + "_fp2", w / 2 - 280.0, d / 2 - 120.0, PAVER_TOP)
    festoon(f, tag + "_fest_pool", (w / 2 - 280.0, -d / 2 + 120.0, PAVER_TOP + 330.0),
            (w / 2 - 280.0, d / 2 - 120.0, PAVER_TOP + 330.0))
    festoon_pole(f, tag + "_fp3", -w / 2 + 120.0, d / 2 - 120.0, PAVER_TOP, h=320.0)
    festoon(f, tag + "_fest_deck", (-690.0, -370.0, 282.0),
            (-w / 2 + 120.0, d / 2 - 120.0, PAVER_TOP + 320.0))
    # Lit invented name on the glass sign face under the bar pergola, facing the deck and pool (+lx).
    f.text(tag + "_sign", name, -681.5, 0.0, 216.0, 36.0, (255, 214, 160))
    # Night lights: cool over the water (the underwater lenses' glow), warm at the bar and the deck.
    f.light(f"{tag}_water_light", 250.0, 0.0, 220.0, 600.0, 1800.0, (205, 230, 255))
    f.light(f"{tag}_bar_light", -800.0, 0.0, 260.0, 900.0, 2400.0)
    f.light(f"{tag}_deck_light", 375.0, 0.0, 290.0, 450.0, 2000.0)
    bump("pools")


# ------------------------------------------------------------------ run
def main():
    global DressedBox
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    _IGN.extend(hidden_actors())
    log(f"ignoring {len(_IGN)} fully-hidden actors in roof traces")

    DressedBox = []
    for (box, _who), ref in zip(clear.boxes, clear.refs):
        if box is None or ref is None:
            continue
        a = ref[0]
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(DRESSED_PREFIXES):
            DressedBox.append((box, label))
    log(f"dressed-roof pieces from other jobs: {len(DressedBox)} boxes")

    b = Batch()
    built = 0
    centres = []
    blocks = hotel_blocks()
    log(f"scanning {len(blocks)} hotel/apartment district blocks on a 10 m lattice")
    planes = []
    for dist, block in blocks:
        try:
            found = scan_block(clear, dist, block)
        except Exception as e:  # noqa: BLE001
            log(f"scan failed on {block} ({dist}): {e}")
            continue
        planes.extend(found)
    log(f"roof planes: {len(planes)} bare hotel/apartment tower roofs >= 28 x 20 m and >= 15 m up")
    for c in planes:
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"plane {c['area'] / 1e6:.0f} sqm on {c['block']} ({c['district']})")
    planes.sort(key=lambda c: -c["area"])

    yaw = 0.0
    for cl in planes:
        if built >= MAX_POOLS:
            break
        if any(math.hypot(cl["bbox"][0] - bx, cl["bbox"][2] - by) < MIN_SEP for (bx, by) in centres):
            continue
        w, d = SIZES[0]
        spot, yaw = None, 0.0
        for wyaw in (0.0, 90.0):
            got = try_spot(clear, cl, w, d, wyaw)
            if got is not None:
                spot, yaw = got, wyaw
                break
        if spot is None:
            log(f"skip roof {cl['label']} on {cl['block']}: no validated {w / 100:.0f} x {d / 100:.0f} m "
                "spot on the bare roof")
            continue
        gx, gy = spot
        x0, x1, y0, y1 = footprint_aabb(gx, gy, w, d, yaw)
        z0, z1 = cl["z"], cl["z"] + CHECK_TOP
        tag = f"p{built:02d}_"
        name = NAMES[built % len(NAMES)]
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, MARGIN,
                              what=f"{tag} {name} rooftop infinity pool on {cl['block']}"):
            continue
        plan = {"x": gx, "y": gy, "z": cl["z"], "yaw": yaw,
                "label": f"{cl['district']} {cl['block']}"}
        build_pool(b, tag, plan, name, w, d)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((gx, gy))
        built += 1
        bump("built pools")
        log(f"built {name} at ({gx:.0f}, {gy:.0f}) facing {yaw:.0f} deg on {cl['block']} ({cl['district']}, "
            f"{cl['label']}, roof {cl['z']:.0f} = {(cl['z'] - CP.G) / 100:.0f} m up, venue {w / 100:.0f} x "
            f"{d / 100:.0f} m)")

    b.flush()
    log(f"done: {built} rooftop infinity pools, {COUNT}")
    if not built:
        log("WARNING: no roof passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_INFINITY_POOLS DONE")
