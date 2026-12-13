"""par_infinity_pools: rooftop infinity pools on the hotel and apartment towers (job 630).

SWARM.md job table, row 630, word for word:
"| 630 | `par_infinity_pools` | Rooftop infinity pools on the hotel and apartment towers: a glass-edged
pool that looks like it spills into the sky, a swim-up bar, daybeds, glass balustrades, underwater lights |
`pinfx_` | `City/Paradise/InfinityPools` |  | open |"

SWARM.md, "### Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for word (the part that
governs this job):
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. ... Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... just add that stuff in everywhere."

What it builds (label prefix pinfx_, folder City/Paradise/InfinityPools; engine shapes and existing
materials plus the existing real palm/shrub/planter meshes only, no new assets): up to 5 rooftop infinity
pools on hotel and apartment tower roofs in the outskirts districts (ring 1 north/south/northwest/southwest,
ring 2 oldtown/gardens/techpark/wellness/hillside, ring 3 lakeside/campus/fashion/market/music/cinema/resort),
each on a bare flat roof found at run time at least 15 m over street datum:
- a stone paver deck laid on the roof round the open basin (built as strips round the basin shaft so the water
  is never buried in a solid slab, tops 10 cm over the roof);
- a 16 x 10 m basin with a pale tiled floor, submerged entry steps, a submerged bench ledge, dark wet
  waterline bands, limestone coping on three sides, underwater lights (wall lenses and floor uplights under
  the surface, plus a cool point light over the water), a steel ladder, and at the +lx view edge no coping at
  all: the water runs to a frameless glass edge panel in a steel shoe with a top clamp and weir slots in the
  rim deck behind it, so the pool looks like it spills into the sky;
- a swim-up bar at the back end under a pergola: a two-level counter (deck-side top, lower slab over the
  water), three submerged swim-up stools facing it, a back bar with three shelves of necked bottles and glow
  strips, a brass foot rail in the water, an ice bucket and glasses;
- two curtained daybed cabanas and three sun loungers facing the view with side tables and an umbrella;
- frameless glass balustrades round the venue deck edges, round stone planters with real shrubs and a real
  palm in planters at the corners, a planted bed behind the daybeds, festoon strings across the pool and over
  the deck, bollard lights, a lit invented-name sign on the back-bar panel, and warm shadowless night lights.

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
  hit), never a guessed height; paver tops sit 10 cm over the roof, basin and coping above that, so no new
  visible surface is coplanar with the roof or with another new surface.
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns (bark and planter
  soil only, inside planters). Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_infinity_pools.py"
Log: par_infinity_pools.txt next to this script. Safe to re-run: same roofs, same pieces.
Model: Muse Spark 1.3 (Meta family)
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

# venue footprint (w along the pool axis, d across); the whole bar/basin/coping assembly needs
# x -1130..+1090, so a single 28 x 20 m size keeps every piece on the deck and inside the checked box
SIZES = [(2800.0, 2000.0)]
# basin (fixed 16 x 10 m size)
BASIN_LX0, BASIN_LX1 = -600.0, 1000.0   # 16 m along +lx; the +lx edge is the glass infinity edge
BASIN_LY = 500.0                        # 10 m across
FLOOR_TOP = 14.0        # basin floor top, local z (paver tops are at 10)
WATER_BOT, WATER_TOP = 76.0, 86.0
PAVER_TOP = 10.0

NAMES = ["SKYLINE EDGE POOL", "AZURE VEIL", "MERIDIAN INFINITY", "HALCYON EDGE", "LUMEN SKY POOL"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "basin": ["/Game/City/Plazas/M_PLZ_White"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/Storefronts/M_SF_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "coollight": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                      # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"    # foot z 0, rim top z 50, r 61 at scale 1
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text material present")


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


NO_SHADOW = ("glow", "water", "bulb", "cool", "glass", "warm")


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

    def mesh(self, label, mesh, mk, lx, ly, z, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, z local); the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def palm(self, label, lx, ly, z, s=0.85, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, self.oz + z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.9):
        """One real SM_ext_shrub at the soil; yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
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
    """Stone pavers round the open basin, tops 10 cm over the roof, with individual joints showing."""
    for (sx0, sx1, sy0, sy1) in venue_strips(w, d):
        f.box(f"{tag}_paver_base", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, 0.0, 7.0, sx1 - sx0, sy1 - sy0)
        nx = max(1, int(round((sx1 - sx0) / 112.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "stonelight", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, 8.5,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 5.0)
    bump("deck strips")


def glass_rail_x(f, tag, lx0, lx1, ly, step=200.0):
    """Frameless glass balustrade along local x at ly: steel shoe, glass panel, dark posts, top clamp."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, PAVER_TOP, PAVER_TOP + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, PAVER_TOP, PAVER_TOP + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "glass", (lx0 + lx1) / 2.0, ly, PAVER_TOP + 12.0, PAVER_TOP + 105.0,
          abs(lx1 - lx0), 4.0)
    f.box(f"{tag}_clamp", "blackmetal", (lx0 + lx1) / 2.0, ly, PAVER_TOP + 105.0, PAVER_TOP + 112.0,
          abs(lx1 - lx0), 12.0)


def glass_rail_y(f, tag, lx, ly0, ly1, step=200.0):
    """Frameless glass balustrade along local y at lx."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, PAVER_TOP, PAVER_TOP + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, PAVER_TOP, PAVER_TOP + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, PAVER_TOP + 12.0, PAVER_TOP + 105.0,
          4.0, abs(ly1 - ly0))
    f.box(f"{tag}_clamp", "blackmetal", lx, (ly0 + ly1) / 2.0, PAVER_TOP + 105.0, PAVER_TOP + 112.0,
          12.0, abs(ly1 - ly0))


def build_basin(f, tag):
    """The open basin: tiled floor and walls, water slab, wet bands, coping on three sides, the glass
    infinity edge at the +lx view end, entry steps, bench ledge, ladder, underwater lights."""
    cx = (BASIN_LX0 + BASIN_LX1) / 2.0
    bw = BASIN_LX1 - BASIN_LX0
    # Floor (runs 2 cm proud of the walls all round, so its edge reads as a plinth lip and no two
    # visible faces are coplanar) and walls, butted at the corners.
    f.box(f"{tag}_basin_floor", "basin", cx, 0.0, 0.0, FLOOR_TOP, bw + 32.0, 2 * BASIN_LY + 32.0)
    f.box(f"{tag}_basin_wall_bk", "basin", BASIN_LX0 - 7.0, 0.0, 0.0, 110.0, 14.0, 2 * BASIN_LY + 28.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_sd", "basin", cx + 7.0, s * (BASIN_LY + 7.0), 0.0, 110.0, bw + 14.0, 14.0)
    # Water: a slab at the surface over the light floor, spanning wall face to wall face and dying
    # into the glass edge panel's inner face, so the floor, steps and underwater lights read through it.
    f.box(f"{tag}_pool_water", "water", 200.0, 0.0, WATER_BOT, WATER_TOP, 1600.0, 2 * BASIN_LY)
    # Dark wet bands just proud of the inside faces, crossing the waterline.
    f.box(f"{tag}_wet_bk", "wetstone", BASIN_LX0, 0.0, WATER_BOT - 4.0, WATER_TOP + 4.0, 2.0, 2 * BASIN_LY)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_sd", "wetstone", cx + 7.0, s * BASIN_LY, WATER_BOT - 4.0, WATER_TOP + 4.0, bw, 2.0)
    # Infinity edge (+lx view end): frameless glass panel in place of the wall, steel shoe at the
    # waterline and a top clamp, then weir slots in the rim deck behind it. No coping on this side.
    f.box(f"{tag}_inf_glass", "glass", BASIN_LX1 + 4.0, 0.0, 0.0, 102.0, 8.0, 2 * BASIN_LY)
    f.box(f"{tag}_inf_shoe", "steel", BASIN_LX1 + 4.0, 0.0, WATER_BOT - 10.0, WATER_BOT + 2.0, 16.0, 2 * BASIN_LY)
    f.box(f"{tag}_inf_clamp", "steel", BASIN_LX1 + 4.0, 0.0, 98.0, 102.0, 16.0, 2 * BASIN_LY)
    for i in range(4):
        f.box(f"{tag}_weir_slot", "darkstone", BASIN_LX1 + 54.0, -750.0 + i * 500.0, PAVER_TOP, PAVER_TOP + 3.0,
              28.0, 300.0)
    # Coping on the back and sides, butted at the corners (the side runs stop at the back coping's
    # front face, so no two coping tops overlap), 8 cm over the pavers.
    f.box(f"{tag}_coping_bk", "limestone", BASIN_LX0 - 25.0, 0.0, 100.0, 118.0, 80.0, 2 * BASIN_LY + 130.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_coping_sd", "limestone", 214.5, s * (BASIN_LY + 25.0), 100.0, 118.0, 1599.0, 80.0)
    # Submerged entry steps at the back wall, treads stepping down into the water off the back deck.
    for k, top in enumerate((72.0, 38.0, 4.0)):
        f.box(f"{tag}_pool_step", "basin", BASIN_LX0 + 27.0 + k * 36.0, 0.0, FLOOR_TOP, top, 36.0, 420.0)
    # Submerged bench ledge along the +ly side wall.
    f.box(f"{tag}_pool_ledge", "basin", cx, BASIN_LY - 155.0, FLOOR_TOP, 40.0, 700.0, 210.0)
    # Underwater lights: steel-rimmed lenses on the back wall under the surface (beside the entry
    # steps, ly -500..-60) and on the -ly side wall (clear of the steps and the ladder), floor uplights.
    for ly in (-420.0, -260.0, -120.0):
        f.box(f"{tag}_uw_rim", "steel", BASIN_LX0, ly, 18.0, 30.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", BASIN_LX0 + 1.0, ly, 21.0, 27.0, 8.0, 28.0)
    for lx in (-100.0, 200.0, 500.0):
        f.box(f"{tag}_uw_rim", "steel", lx, -BASIN_LY, 18.0, 30.0, 36.0, 6.0)
        f.box(f"{tag}_uw_lens", "coollight", lx, -BASIN_LY - 1.0, 21.0, 27.0, 28.0, 8.0)
    for lx in (100.0, 500.0):
        for ly in (-300.0, 100.0):
            f.cyl(f"{tag}_uw_floor", "coollight", lx, ly, FLOOR_TOP, FLOOR_TOP + 2.0, 10.0)
    bump("underwater lights", 3 + 3 + 4)
    # Steel ladder on the -ly side wall near the view end: rails inside the basin from the floor to
    # above the coping, rungs between them, grab rails running back over the coping to footed posts on
    # the side deck.
    for lx in (760.0, 840.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx, -BASIN_LY + 28.0, FLOOR_TOP - 1.0, 168.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", lx, -BASIN_LY - 20.0, 168.0, 120.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", lx, -BASIN_LY - 80.0, PAVER_TOP, 168.0, 2.6)
        f.cyl(f"{tag}_ladder_foot", "steel", lx, -BASIN_LY - 80.0, PAVER_TOP, PAVER_TOP + 3.0, 8.0)
    for z in (-20.0, 20.0, 60.0, 100.0):
        f.rod(f"{tag}_ladder_rung", "steel", 800.0, -BASIN_LY + 28.0, z, 80.0, 2.0, pitch=90.0)
    bump("basins")


def pergola(f, tag, cx, cy, d, post_tops):
    """Posts (lx, ly, z0, z1), perimeter beams and open slats; beams sit at the post tops (280)."""
    for (lx, ly, z0, z1) in post_tops:
        f.box(f"{tag}_post", "blackmetal", lx, ly, z0, z1, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", post_tops[2][0], cy, 280.0, 296.0, 16.0, d + 16.0)
    f.box(f"{tag}_beam_b", "blackmetal", post_tops[0][0], cy, 280.0, 296.0, 16.0, d + 16.0)
    side_len = abs(post_tops[2][0] - post_tops[0][0]) - 16.0
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_beam_s", "blackmetal", cx, cy + sy * d / 2.0, 280.0, 296.0, side_len, 16.0)
    x = post_tops[0][0]
    while x <= post_tops[2][0] + 1.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, 296.0, 304.0, 9.0, d + 16.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", post_tops[2][0], cy, 273.0, 280.0, 6.0, d - 90.0)


def build_bar(f, tag, w):
    """The swim-up bar at the back (-lx) end: pergola (front posts on the deck pavers, back posts on the
    deck too), two-level counter, submerged swim-up stools and foot rail, back bar with bottle shelves.
    The lit name sits on the back panel, facing the deck and pool (+lx)."""
    cy = 0.0
    back_x, front_x = -w / 2.0 + 80.0, -690.0
    pergola(f, tag + "_barpg", (back_x + front_x) / 2.0, cy, 740.0, [
        (back_x, -370.0, PAVER_TOP, 280.0), (back_x, 370.0, PAVER_TOP, 280.0),
        (front_x, -370.0, PAVER_TOP, 280.0), (front_x, 370.0, PAVER_TOP, 280.0)])
    # Deck-side counter cabinet and its high top; the bartender works between this and the back bar.
    f.box(f"{tag}_bar_cab", "blackmetal", -830.0, cy, PAVER_TOP, 108.0, 140.0, 600.0)
    f.box(f"{tag}_bar_cabpanel", "stonelight", -765.0, cy, 22.0, 96.0, 14.0, 540.0)
    f.box(f"{tag}_bar_top", "stonelight", -810.0, cy, 108.0, 116.0, 260.0, 660.0)
    # Step panel down to the low pool-side slab, which runs over the coping into the water on steel posts.
    f.box(f"{tag}_bar_step", "stone", -684.0, cy, 42.0, 108.0, 8.0, 540.0)
    f.box(f"{tag}_bar_sup", "blackmetal", -720.0, cy, PAVER_TOP, 34.0, 80.0, 540.0)
    for ly in (-230.0, 230.0):
        f.cyl(f"{tag}_bar_post", "steel", -640.0, ly, PAVER_TOP, 34.0, 6.0)
    f.box(f"{tag}_bar_ptop", "stonelight", -705.0, cy, 34.0, 42.0, 210.0, 540.0)
    f.box(f"{tag}_bar_pstrip", "bulb", -606.0, cy, 32.0, 38.0, 6.0, 460.0)
    # Foot rail in the water on the swimmer side, tied back to the counter posts with short arms
    # that stop clear of the basin wall.
    f.rod(f"{tag}_footrail", "brass", -570.0, cy, 20.0, 540.0, 3.0, roll=90.0)
    for ly in (-230.0, 230.0):
        f.rod(f"{tag}_footrail_arm", "brass", -580.0, ly, 20.0, 30.0, 2.2, pitch=90.0)
    # Submerged swim-up stools facing the counter (-lx): base disc on the floor, post, foot disc, seat.
    for ly in (-150.0, 0.0, 150.0):
        f.cyl(f"{tag}_swim_base", "steel", -520.0, ly, FLOOR_TOP, FLOOR_TOP + 7.0, 18.0)
        f.cyl(f"{tag}_swim_post", "steel", -520.0, ly, FLOOR_TOP + 7.0, 52.0, 4.0)
        f.cyl(f"{tag}_swim_foot", "steel", -520.0, ly, 28.0, 32.0, 22.0)
        f.cyl(f"{tag}_swim_seat", "navy", -520.0, ly, 52.0, 60.0, 26.0)
    bump("swim-up stools", 3)
    # Drinks on the counters: bottles at the back of the high top, ice bucket and glasses on the pool slab.
    for ly in (-200.0, -50.0, 100.0):
        f.cyl(f"{tag}_ctop_bottle", "bottle", -900.0, ly, 116.0, 143.0, 5.0)
        f.cyl(f"{tag}_ctop_neck", "bottle", -900.0, ly, 143.0, 151.0, 2.0)
    f.cyl(f"{tag}_ice_bucket", "steel", -680.0, -200.0, 42.0, 62.0, 16.0)
    f.cyl(f"{tag}_ice_rim", "steel", -680.0, -200.0, 58.0, 64.0, 17.5)
    for ly in (190.0, 240.0):
        f.cyl(f"{tag}_drink", "warm", -680.0, ly, 42.0, 52.0, 4.0)
    # Back bar: dark panel on pilasters, three shelves with necked bottles, glow strips under the shelves.
    f.box(f"{tag}_bb_panel", "darkstone", -w / 2 + 40.0, cy, PAVER_TOP, 285.0, 8.0, 660.0)
    for ly in (-310.0, 310.0):
        f.box(f"{tag}_bb_pilaster", "blackmetal", -w / 2 + 42.0, ly, PAVER_TOP, 285.0, 12.0, 12.0)
    for z in (70.0, 120.0, 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -w / 2 + 64.0, cy, z, z + 5.0, 40.0, 560.0)
        f.box(f"{tag}_bb_strip", "bulb", -w / 2 + 81.0, cy, z - 6.0, z, 4.0, 500.0)
        for j in range(9):
            ly = -230.0 + j * 57.5
            f.cyl(f"{tag}_bb_bottle", "bottle", -w / 2 + 64.0, ly, z + 5.0, z + 32.0, 5.0)
            f.cyl(f"{tag}_bb_neck", "bottle", -w / 2 + 64.0, ly, z + 32.0, z + 40.0, 2.0)
    f.box(f"{tag}_bb_topglow", "glow", -w / 2 + 44.0, cy, 272.0, 278.0, 4.0, 560.0)
    bump("pool bars")


def lounger(f, tag, lx, ly, ztop, yaw=0.0, mk="cream"):
    """A sun lounger facing local +x turned yaw: black frame and legs, fabric cushion, hinged raised
    back at -x, folded towel on the seat."""
    g = f.sub(lx, ly, yaw, ztop)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            g.box(f"{tag}_leg", "blackmetal", dx, dy, 0.0, 18.0, 4.0, 4.0)
    g.box(f"{tag}_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    g.boxc(f"{tag}_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=-40.0)
    g.rod(f"{tag}_hinge", "blackmetal", -35.0, 0.0, 40.0, 70.0, 3.0, roll=90.0)
    g.box(f"{tag}_towel", "teal", 55.0, 0.0, 38.0, 41.0, 70.0, 50.0)
    bump("loungers")


def daybed_cabana(f, tag, lx, ly, ztop, yaw=0.0):
    """A curtained daybed cabana: four posts, a flat fabric roof with a valance, tied-back curtains on
    the back corners, a cushioned daybed with pillows, a soft lantern glow under the roof."""
    g = f.sub(lx, ly, yaw, ztop)
    for (px, py) in ((-140.0, -140.0), (-140.0, 140.0), (140.0, -140.0), (140.0, 140.0)):
        g.box(f"{tag}_post", "blackmetal", px, py, 0.0, 250.0, 12.0, 12.0)
    g.box(f"{tag}_roof", "cream", 0.0, 0.0, 250.0, 262.0, 320.0, 320.0)
    for s in (1.0, -1.0):
        g.box(f"{tag}_valance", "cream", 0.0, s * 154.0, 232.0, 250.0, 320.0, 4.0)
        g.box(f"{tag}_curtain", "navy", -120.0, s * 138.0, 60.0, 232.0, 40.0, 24.0)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, 40.0, 62.0, 260.0, 220.0)
    for py in (-70.0, 70.0):
        g.boxc(f"{tag}_pillow", "teal", -95.0, py, 72.0, 50.0, 60.0, 18.0, pitch=-18.0)
    g.box(f"{tag}_throw", "navy", 60.0, 0.0, 62.0, 66.0, 90.0, 180.0)
    g.ell(f"{tag}_lantern", "bulb", 0.0, 0.0, 228.0, 9.0, 9.0, 14.0)
    bump("daybed cabanas")


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, ztop + 6.0, ztop + 42.0, 3.0)
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 42.0, ztop + 46.0, 22.0)
    bump("side tables")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A round poolside umbrella: weighted base, steel pole, hub and finial, eight drooping panels
    whose inner edges meet at the hub."""
    f.cyl(f"{tag}_base", "black", lx, ly, ztop, ztop + 8.0, 22.0)
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop + 8.0, ztop + 250.0, 2.5)
    f.cyl(f"{tag}_hub", "steel", lx, ly, ztop + 238.0, ztop + 252.0, 6.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 248.0, ztop + 262.0, 4.0)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc(f"{tag}_panel", mk, cx, cy, ztop + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    bump("umbrellas")


def bollard(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_body", "black", lx, ly, ztop - 1.0, ztop + 70.0, 9.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, ztop + 70.0, ztop + 84.0, 9.0)
    f.cyl(f"{tag}_cap", "black", lx, ly, ztop + 84.0, ztop + 90.0, 10.0)
    bump("bollards")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the lathe-turned round planter scaled to r 95 (rim top z 78), soil disc just under
    the rim, the palm pivot sunk 2 cm into it; turn is deterministic per spot."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.85, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, ztop, big=False):
    """One real SM_ext_shrub in the round planter scaled to r, soil disc just under the rim."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + rim - 6.0, ztop + rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


def planter_bed(f, tag, lx, ly, ztop, length_ly):
    """A long low stone planter behind the daybeds: four walls (hollow, so the soil shows), soil
    below the rim, real shrubs along it."""
    w_lx = 120.0
    f.box(f"{tag}_wall_f", "planter", lx, ly + length_ly / 2.0 - 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    f.box(f"{tag}_wall_b", "planter", lx, ly - length_ly / 2.0 + 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_s", "planter", lx + s * (w_lx / 2.0 - 6.0), ly, ztop, ztop + 50.0, 12.0,
              length_ly - 24.0)
    f.box(f"{tag}_soil", "soil", lx, ly, ztop + 36.0, ztop + 44.0, w_lx - 24.0, length_ly - 24.0)
    for i, off in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
        f.shrub(f"{tag}_shrub{i}", lx, ly + off, ztop + 42.0, 0.95)
    bump("planter beds")


def festoon(f, tag, p0, p1):
    """A sagging lit wire between two local points (lx, ly, z): dark segments overlapping at the
    joints and globe bulbs hanging on the wire, tops meeting it."""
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
            f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
        prev = p


def festoon_pole(f, tag, lx, ly, ztop, h=330.0):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 10.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + h, 4.5)
    f.boxc(f"{tag}_cap", "bulb", lx, ly, ztop + h + 4.0, 10.0, 10.0, 8.0)


def build_pool(b, tag, plan, name, w, d):
    """Queue one whole rooftop infinity pool for a passed candidate. Nothing is spawned until flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["z"], plan["yaw"])
    build_deck(f, tag, w, d)
    build_basin(f, tag)
    build_bar(f, tag, w)
    # Glass balustrades round the venue deck edges (corners butt edge to edge).
    glass_rail_x(f, tag + "_rail_s", -w / 2 + 14.0, w / 2 - 14.0, -d / 2 + 14.0)
    glass_rail_x(f, tag + "_rail_n", -w / 2 + 14.0, w / 2 - 14.0, d / 2 - 14.0)
    glass_rail_y(f, tag + "_rail_w", -w / 2 + 14.0, -d / 2 + 14.0, d / 2 - 14.0)
    glass_rail_y(f, tag + "_rail_e", w / 2 - 14.0, -d / 2 + 14.0, d / 2 - 14.0)
    # Daybed cabanas on the +ly side facing the pool (-ly), loungers on the -ly side facing the
    # pool (+ly, heads south and feet to the water).
    daybed_cabana(f, tag + "_cab0", 150.0, 740.0, PAVER_TOP, yaw=-90.0)
    daybed_cabana(f, tag + "_cab1", 600.0, 740.0, PAVER_TOP, yaw=-90.0)
    shrub_planter(f, tag + "_ps_n0", -150.0, 920.0, PAVER_TOP)
    shrub_planter(f, tag + "_ps_n1", 950.0, 920.0, PAVER_TOP)
    planter_bed(f, tag + "_bed", 1250.0, 0.0, PAVER_TOP, 640.0)
    for i, lx in enumerate((-450.0, -150.0, 150.0)):
        lounger(f, f"{tag}_lgr{i}", lx, -700.0, PAVER_TOP, yaw=90.0, mk=("cream", "navy", "cream")[i])
    umbrella(f, tag + "_umb", -300.0, -860.0, PAVER_TOP, "cream")
    side_table(f, tag + "_st1", 0.0, -700.0, PAVER_TOP)
    f.box(f"{tag}_towels", "cream", 0.0, -700.0, 46.0, 56.0, 36.0, 28.0)
    # Planting: big shrub planters at the back corners inside the rails, palms flanking the front deck.
    shrub_planter(f, tag + "_ps_w", -w / 2 + 130.0, -d / 2 + 130.0, PAVER_TOP, big=True)
    shrub_planter(f, tag + "_ps_e", w / 2 - 130.0, -d / 2 + 130.0, PAVER_TOP, big=True)
    palm_planter(f, tag + "_pf_w", 1250.0, -550.0, PAVER_TOP)
    palm_planter(f, tag + "_pf_e", 1250.0, 550.0, PAVER_TOP)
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
    # Lit invented name on the back-bar panel, facing the deck and pool (+lx), clear of the top shelf.
    f.text(tag + "_sign", name, -w / 2 + 46.0, 0.0, 248.0, 36.0, (255, 214, 160))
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
