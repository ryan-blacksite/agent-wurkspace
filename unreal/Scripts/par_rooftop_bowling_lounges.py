"""par_rooftop_bowling_lounges: open-air rooftop bowling lounges (job 945 of the office swarm).

SWARM.md job table, row 945, word for word:
"| 945 | `par_rooftop_bowling_lounges` | Rooftop bowling lounges: open-air rooftop lanes with sofas, a bar and string lights | `prblx_` | `City/Paradise/RooftopBowling` |  | open |"

Governing text (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"), word for
word: "941-958 are add-only hangouts for every family: own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces and every boat lane. The rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be
usable by the user. Every merge gate and RULES.md rule holds. No final pass."
This job is not rideable and builds nothing in the bay.

What it builds (label prefix prblx_, folder City/Paradise/RooftopBowling; existing materials and
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to 3 open-air rooftop bowling lounges on flat bare roofs found the way par_rooftop_tennis.py
  (job 746) finds roofs: a downward trace past HLOD stand-ins and hidden actors that lands on a bare
  roof or slab surface of a downtown podium building (hqk_/bldk_/entx_/shopx_) or a ring 2 / ring 3
  district building, at least 12 m over the street datum, flat around it. One lounge per roof plane,
  lounges at least 120 m apart.
- Each lounge, on a jointed stone paver deck with a granite border on a screed laid over the roof slab
  (nothing cut into the building), with a glass balustrade round the edge (gate gap in the south rail,
  warm cap lights on the gate posts, a small BOWL UP board just inside the gate): two open-air lanes
  running toward the west end (pale lane surfaces with dark gutters, arrows and dots where bowlers read
  them, pin decks with ten shaped pins each, masking units with glow strips and lane lights, a hooded
  ball return between the lanes with glossy balls, a scoring console), a dark back wall behind the pins
  carrying the lounge's invented name in lit letters under a neon strip, lounge sofas and armchairs with
  coffee tables facing the lanes, a long bar on the south strip (counter with stools, brass footrail and
  taps, glasses and bottles on the top, a back bar with lit bottle shelves against a warm glow panel and
  a lit fascia name facing the lanes), corner planters with real shrub plants, festoon poles with sagging
  string-light wires and warm bulbs over the seats, and two low warm point lights per lounge (no shadows,
  capped at six). Invented names only, no people, no real brands, no browns.
- Every lounge is validated centre-out: a dense trace grid over the whole deck plus a 2 m ring outside
  it must land on the same building's roof surface at the one height (parapets, plant, cores and slab
  edges reject the spot); `city_clear.Clearance` must be clear over the footprint with a 4 m margin; no
  hangout / amenity / night / paradise / rtopx_ piece may sit within 4 m of it. Anything not validated
  is skipped and logged; a lounge that fails mid-build is kept whole or not at all.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_bowling_lounges.py"
Log: par_rooftop_bowling_lounges.txt next to this script. Safe to re-run: it destroys every prblx_
actor first (after every reused asset path has been loaded, so a missing asset stops the run before
anything is destroyed) and then rebuilds the same lounges.
Model: Muse Spark 1.3 Contributor
"""

import math
import os
import random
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "prblx_"
FOLDER = "City/Paradise/RooftopBowling"

# Existing materials and meshes only, first choice first. Every path below was checked under
# unreal/Content/ on this branch; load_materials() stops the run before anything is destroyed
# when a key has nothing loadable (RULES.md checklist item 8).
MATS = {
    "pave": ["/Game/City/Plazas/M_PLZ_Stone"],
    "border": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stonewhite": ["/Game/Bay/MI_Bay_StoneWhite"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "amber": ["/Game/City/Storefronts/M_SF_Amber"],
    "screenface": ["/Game/City/StreetLife/M_Lifex_Black"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "neon_cyan": ["/Game/City/Storefronts/M_SF_NeonCyan"],
    "neon_pink": ["/Game/City/Storefronts/M_SF_NeonPink"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "sage": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

VENUES = ["KINGPIN SKY LANES", "SPARE PARTS ROOF", "THE GUTTER CLUB"]
MORE_STEMS = ["Kingpin", "Spare", "Gutter", "Strike", "Turkey", "Brooklyn",
              "Pocket", "Anchor", "Lantern", "Velvet", "Cloud", "Neon"]
MORE_TAILS = ["Lanes", "Alley", "Social", "Club", "Room", "House", "Deck"]
NEONS = ["neon_cyan", "neon_pink", "glow_warm"]

# Downtown buildings with podium / tower roofs plus every ring 2 / ring 3 district
# (the same host set par_rooftop_tennis.py builds on).
ROOF_PREFIXES = ("hqk_", "bldk_", "entx_", "shopx_",
                 "otwx_", "sptx_", "gdnx_", "tchx_", "hilx_", "wlnx_",
                 "lakx_", "cmpx_", "estx_", "fshx_", "mktx_", "musx_",
                 "cinx_", "rsrx_")
ROOF_WORD = re.compile(r"roof|slab|podium", re.IGNORECASE)
# Surfaces that are already a finished top (a dressed roof, a deck, furniture),
# never a bare roof slab to build on.
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana",
                "pergola", "lawn", "green", "plant", "glass", "rib", "edge",
                "parapet", "planter", "shrub", "light", "sign", "vent", "pipe",
                "rail", "canopy", "screen", "stage", "cafe", "halltop", "court",
                "turf", "fence", "net", "chair", "sofa", "table", "tent")
# Prefixes of jobs that dress roofs or hangouts: a lounge never lands within 4 m of
# one of their pieces, so it never shares a roof another job already dressed.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_",
    "hartx_", "hnwx_", "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_",
    "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_",
    "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_",
    "amupx_", "amdtx_", "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_",
    "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_",
    "pskbx_", "pbdx_", "pcwx_", "pcbx_", "pmgx_", "pnmx_", "prgx_", "prkx_",
    "pinfx_", "pdjx_", "prhtx_", "prtx_", "ptcx_", "prtnx_", "prkdx_",
    "prdfx_", "pdvx_", "pjrfx_", "prcx_", "prwbx_", "prtk_", "prhdx_",
    "pprcx_", "prmgx_", "prcpx_", "prbqx_", "prghx_", "pyogx_", "prlwx_",
    "psrex_", "pctbx_", "pgrbx_", "pnscx_", "pebrx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_",
    "nl338x_", "nr3lx_", "rtopx_",
)
DressedBox = None  # filled in run(): [(box, label)] for those prefixes

STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1200.0        # a roof must be at least this far above street datum G (12 m: podiums count)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 700.0          # clearance height over the deck (back wall top at deck + ~430)
MAX_LOUNGES = 3
MAX_LIGHTS = 6           # two per lounge
MIN_SEP = 12000.0        # lounges at least 120 m apart
SEED = 94531

# Two lanes running toward -lx: pins, lane, approach, seats behind.
LANES = 2
LANE_W = 220.0           # one lane plus its share of gutter/return, centre to centre
LANE_SURF = 106.0        # the pale lane surface
LANE_LEN = 1850.0        # the lane surface itself
APPR = 480.0             # the approach bowlers walk on
PIN_D = 340.0            # the pin deck past the lane end
DECKS = [(3800.0, 2100.0)]  # one proven size: (w along lanes, d across)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_IGN = []
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, n) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prblx_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glass", "roofglass", "warm", "bulb", "amber", "bottle", "screenface", "neon", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only when the
    whole lounge succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, zc, its axis along local z before the turn."""
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale), False)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx along the lanes, ly across) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the lanes (pins at -lx, seats at +lx), ly across, z absolute world heights.
    box() takes bottom/top heights; ell() and text()/light() take a centre height."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ roof finding (par_rooftop_tennis' method)
def roof_at(clear, x, y):
    """(top z, actor label) under x, y, looking past HLOD stand-ins and hidden actors from the sky."""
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
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        if "HLOD" in label or "HLOD" in actor.get_class().get_name():
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)   # a hidden old building: look through it, never stand on it
            continue
        return t[5].z, label
    return None, ""


def hidden_actors():
    """Actors hidden in game or editor: the trace must look past them, never stand on them."""
    out = []
    for a in eas.get_all_level_actors():
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_prefix(label):
    for p in ROOF_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A podium or district building's bare roof or slab surface (never a dressed top)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def search_blocks():
    """Every downtown block plus every ring 2 and ring 3 block, as (block name, rect)."""
    out = []
    for c in sorted(CP.COLS):
        for r in sorted(CP.ROWS):
            out.append((f"{c}-{r}", (CP.COLS[c][0], CP.COLS[c][1], CP.ROWS[r][0], CP.ROWS[r][1])))
    for table in (OP.DISTRICTS_RING2, OP.DISTRICTS_RING3):
        for dist in sorted(table):
            dd = table[dist]
            for c in dd["cols"]:
                for r in dd["rows"]:
                    try:
                        out.append((f"{c}-{r}", OP.block(f"{c}-{r}")))
                    except Exception:  # noqa: BLE001
                        continue
    return out


def scan_block(clear, block, rect):
    """Flat roof points on one block, grouped into connected planes (same slab actor, same height)."""
    x0, x1, y0, y1 = rect
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            if keepout(x, y):
                continue
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_candidate(wn):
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
        if max(bw, bh) < 3000.0 or min(bw, bh) < 2600.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "block": block})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the footprint, or None."""
    if not DressedBox:
        return None
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a 2 m ring outside it: every sample must land on this
    building's roof surface at the one height, so parapet tops, plant bases and slab edges reject."""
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
        for j in range(nyy + 1):
            pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20 + (d - 40) * j / nyy))
    for (lx, ly) in pts:
        r = math.radians(yaw)
        wx = cx + math.cos(r) * lx - math.sin(r) * ly
        wy = cy + math.sin(r) * lx + math.cos(r) * ly
        z, who = roof_at(clear, wx, wy)
        if z is None or abs(z - cluster["z"]) > FLAT_TOL or who != cluster["label"]:
            return False, (wx, wy, z, who)
    return True, None


def try_spot(clear, cluster, cx, cy, w, d, yaw, what):
    """Validate one venue placement: support grid, clearance, dressed-roof keep-out."""
    ok, bad = support_ok(clear, cluster, cx, cy, w, d, yaw)
    if not ok:
        wx, wy, z, who = bad
        log(f"skip {what}: support fails at ({wx:.0f}, {wy:.0f}) z {z} on {who}")
        SKIPPED.append(f"{what} support")
        return False
    x0, x1, y0, y1 = footprint_aabb(cx, cy, w, d, yaw)
    if not clear.is_clear(x0, x1, y0, y1, cluster["z"], cluster["z"] + CHECK_H, MARGIN, what):
        SKIPPED.append(f"{what} clearance")
        return False
    dn = dressed_near(x0, x1, y0, y1, cluster["z"])
    if dn:
        log(f"skip {what}: dressed roof piece {dn} within 4 m")
        SKIPPED.append(f"{what} dressed")
        return False
    return True


# ------------------------------------------------------------------ small builders
def _rail_run(f, tag, p0, p1, deck, posts_done):
    """One straight balustrade run: posts (deduped at corners), shoe, glass pane and steel top rail
    per bay. Built in the deck frame (lx, ly), so runs are axis-aligned in local space."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 180.0)))
    pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
    for (x, y) in pts:
        key = (round(x), round(y))
        if key not in posts_done:
            f.box(f"{tag}_post", "darkmetal", x, y, deck, deck + 106.0, 6.0, 6.0)
            posts_done.add(key)
    for a, b in zip(pts[:-1], pts[1:]):
        if abs(b[0] - a[0]) > abs(b[1] - a[1]):      # run along lx
            x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
            if x1 - x0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", (x0 + x1) / 2.0, a[1], deck, deck + 13.0, x1 - x0, 8.0)
            f.box(f"{tag}_glass", "roofglass", (x0 + x1) / 2.0, a[1], deck + 13.0, deck + 106.0, x1 - x0, 1.4)
            f.box(f"{tag}_top", "steel", (x0 + x1) / 2.0, a[1], deck + 106.0, deck + 113.0, x1 - x0, 9.0)
        else:                                        # run along ly
            y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
            if y1 - y0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", a[0], (y0 + y1) / 2.0, deck, deck + 13.0, 8.0, y1 - y0)
            f.box(f"{tag}_glass", "roofglass", a[0], (y0 + y1) / 2.0, deck + 13.0, deck + 106.0, 1.4, y1 - y0)
            f.box(f"{tag}_top", "steel", a[0], (y0 + y1) / 2.0, deck + 106.0, deck + 113.0, 9.0, y1 - y0)


def glass_rail(f, tag, hw, hd, deck):
    """Glass balustrade inset 60 cm from the deck edge, on the paver tops. The south rail has a
    150 cm gate gap centred at lx +250 (over the open floor east of the bar, clear of the lanes and
    the seats) with a gate post and warm cap light each side; a small BOWL UP board stands just
    inside the gate facing into the deck."""
    ix, iy = hw - 60.0, hd - 60.0
    gx, gw = 1250.0, 75.0
    done = {(round(gx - gw), round(-iy)), (round(gx + gw), round(-iy))}
    _rail_run(f, tag, (-ix, iy), (ix, iy), deck, done)                    # north rail
    _rail_run(f, tag, (-ix, -iy), (-ix, iy), deck, done)                  # west rail (behind the pins)
    _rail_run(f, tag, (ix, -iy), (ix, iy), deck, done)                    # east rail (behind the seats)
    _rail_run(f, tag, (-ix, -iy), (gx - gw, -iy), deck, done)             # south rail, west of the gate
    _rail_run(f, tag, (gx + gw, -iy), (ix, -iy), deck, done)              # south rail, east of the gate
    for s in (-1.0, 1.0):
        f.box(f"{tag}_gatepost", "darkmetal", gx + s * gw, -iy, deck, deck + 118.0, 12.0, 12.0)
        f.box(f"{tag}_gatecap", "bulb", gx + s * gw, -iy, deck + 118.0, deck + 128.0, 14.0, 14.0)
    sx, sy = 1250.0, -hd + 200.0
    for dx in (-120.0, 120.0):
        f.box(f"{tag}_gatesign_leg", "darkmetal", sx + dx, sy - 9.0, deck, deck + 66.0, 10.0, 10.0)
    f.box(f"{tag}_gatesign", "black", sx, sy, deck + 18.0, deck + 66.0, 340.0, 8.0)
    f.text(f"{tag}_gatesign_t", "BOWL UP", sx, sy + 16.0, deck + 42.0, 17.0, (255, 236, 205), yaw=90.0)
    bump("rails")


def planter(f, tag, lx, ly, deck, rng):
    """A corner stone planter: pot, coping strips round the rim (butted at the corners), recessed
    soil, and one real shrub plant."""
    f.box(f"{tag}_pot", "planter", lx, ly, deck, deck + 52.0, 120.0, 120.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_cope_n", "pave", lx, ly + s * 57.0, deck + 52.0, deck + 58.0, 132.0, 12.0)
        f.box(f"{tag}_cope_e", "pave", lx + s * 57.0, ly, deck + 52.0, deck + 58.0, 12.0, 102.0)
    f.box(f"{tag}_soil", "soil", lx, ly, deck + 48.0, deck + 55.0, 96.0, 96.0)
    f.mesh(f"{tag}_shrub", "shrub", lx, ly, deck + 55.0, rng.uniform(0.0, 360.0), rng.uniform(0.65, 0.8))
    bump("corner planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height), in world coordinates."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb" if i % 3 else "amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def sofa(f, tag, lx, ly, base_z, width, fabric="navy"):
    """A lounge sofa facing the lanes (-ly on the north strip, -lx behind the approach): feet,
    charcoal base and arms, a tall backrest on the rear edge, split cream seat and back cushions
    with seams between them, pillows, and a folded throw over one arm. Stands on base_z."""
    sf = f.sub(lx, ly, 0.0)
    inner = width - 28.0
    for dx in (-32.0, 32.0):
        for dy in (-(width / 2.0 - 18.0), width / 2.0 - 18.0):
            sf.box(f"{tag}_foot", "darkmetal", dx, dy, base_z, base_z + 8.0, 7.0, 7.0)
    sf.box(f"{tag}_base", "stonedark", 0.0, 0.0, base_z + 8.0, base_z + 40.0, 88.0, width)
    for s in (-1.0, 1.0):
        sf.box(f"{tag}_arm", "stonedark", 0.0, s * (width / 2.0 - 7.0), base_z + 8.0, base_z + 64.0, 88.0, 14.0)
    sf.box(f"{tag}_back", "stonedark", 36.0, 0.0, base_z + 40.0, base_z + 94.0, 16.0, inner)
    n = 2 if width > 180.0 else 1
    cw = (inner - (n - 1) * 4.0) / n
    for i in range(n):
        cy = -inner / 2.0 + cw / 2.0 + i * (cw + 4.0)
        sf.box(f"{tag}_seat", "cream", -14.0, cy, base_z + 40.0, base_z + 58.0, 62.0, cw)
        sf.box(f"{tag}_backcush", "cream", 21.0, cy, base_z + 58.0, base_z + 90.0, 14.0, cw - 8.0)
        sf.box(f"{tag}_pillow", fabric if i % 2 == 0 else "teal", 6.0, cy, base_z + 58.0, base_z + 82.0, 12.0, 44.0)
    sf.box(f"{tag}_throw", "sage", 0.0, width / 2.0 - 7.0, base_z + 64.0, base_z + 68.0, 70.0, 16.0)
    bump("sofas")


def armchair(f, tag, lx, ly, base_z, yaw=0.0):
    """A 104 cm lounge armchair facing the lanes, matching the sofas."""
    sf = f.sub(lx, ly, yaw)
    width = 104.0
    for dx in (-32.0, 32.0):
        for dy in (-(width / 2.0 - 18.0), width / 2.0 - 18.0):
            sf.box(f"{tag}_foot", "darkmetal", dx, dy, base_z, base_z + 8.0, 7.0, 7.0)
    sf.box(f"{tag}_base", "stonedark", 0.0, 0.0, base_z + 8.0, base_z + 40.0, 88.0, width)
    for s in (-1.0, 1.0):
        sf.box(f"{tag}_arm", "stonedark", 0.0, s * (width / 2.0 - 7.0), base_z + 8.0, base_z + 64.0, 88.0, 14.0)
    sf.box(f"{tag}_back", "stonedark", 36.0, 0.0, base_z + 40.0, base_z + 94.0, 16.0, width - 28.0)
    sf.box(f"{tag}_seat", "cream", -14.0, 0.0, base_z + 40.0, base_z + 58.0, 62.0, width - 28.0)
    sf.box(f"{tag}_backcush", "cream", 21.0, 0.0, base_z + 58.0, base_z + 90.0, 14.0, width - 36.0)
    sf.box(f"{tag}_pillow", "teal", 6.0, 0.0, base_z + 58.0, base_z + 82.0, 12.0, 44.0)
    bump("armchairs")


def coffee_table(f, tag, lx, ly, base_z):
    """A coffee table between a sofa and the lanes: stone top on a dark apron and four legs, with a
    drinking glass, a bottle and a small brass dish standing on the top (bottoms butt the surface)."""
    f.box(f"{tag}_top", "white", lx, ly, base_z + 36.0, base_z + 42.0, 64.0, 170.0)
    f.box(f"{tag}_apron", "darkmetal", lx, ly, base_z + 28.0, base_z + 36.0, 50.0, 150.0)
    for dx in (-24.0, 24.0):
        for dy in (-70.0, 70.0):
            f.box(f"{tag}_leg", "black", lx + dx, ly + dy, base_z, base_z + 36.0, 6.0, 6.0)
    f.cyl(f"{tag}_glass", "glass", lx - 10.0, ly - 40.0, base_z + 42.0, base_z + 54.0, 6.0)
    f.cyl(f"{tag}_bottle", "bottle", lx + 12.0, ly + 35.0, base_z + 42.0, base_z + 68.0, 4.6)
    f.cyl(f"{tag}_bneck", "bottle", lx + 12.0, ly + 35.0, base_z + 68.0, base_z + 76.0, 1.6)
    f.cyl(f"{tag}_dish", "brass", lx + 5.0, ly - 5.0, base_z + 42.0, base_z + 47.0, 11.0)
    bump("coffee tables")


def lane_pin(f, lx, ly, z0):
    """One standing pin: a turned white body with two red neck stripes, on the pin deck."""
    f.cyl("pin_foot", "stonewhite", lx, ly, z0, z0 + 3.0, 6.2)
    f.cyl("pin_belly", "stonewhite", lx, ly, z0 + 3.0, z0 + 10.0, 7.2)
    f.ell("pin_hip", "stonewhite", lx, ly, z0 + 14.0, 7.2, 7.2, 6.0)
    f.cyl("pin_waist", "stonewhite", lx, ly, z0 + 14.0, z0 + 23.0, 4.4)
    f.cyl("pin_neck", "stonewhite", lx, ly, z0 + 23.0, z0 + 30.0, 4.0)
    f.ell("pin_head", "stonewhite", lx, ly, z0 + 32.5, 4.6, 4.6, 4.2)
    f.cyl("pin_stripe", "neon_pink", lx, ly, z0 + 24.6, z0 + 26.2, 4.15)
    f.cyl("pin_stripe2", "neon_pink", lx, ly, z0 + 27.6, z0 + 28.7, 4.05)


def bowling_ball(f, lx, ly, zc, mk):
    """One glossy bowling ball with three finger holes on top."""
    f.ell("ball", mk, lx, ly, zc, 11.0, 11.0, 11.0)
    for k in range(3):
        hx, hy = rel(0.0, 0.0, k * 120.0, 7.8, 0.0)
        f.ell("ball_hole", "black", lx + hx, ly + hy, zc + 7.8, 1.7, 1.7, 1.4)


# ------------------------------------------------------------------ the lanes
FLR = 4.5  # lane block floor top above the deck


def lanes_block(f, tag, deck, neon):
    """Two lanes running toward -lx: approach, pale lane surfaces with dark gutters, arrows and dots
    set 0.6 proud (no flicker), pin decks level with the lanes (butted, never overlapping) with full
    ten-pin triangles, masking units with glow strips and lane lights, a hooded ball return between the
    lanes with glossy balls, and a scoring console at the approach."""
    ycs = (-LANE_W / 2.0, LANE_W / 2.0)
    # lanes block: pins -1600..-1260, lane surface -1260..590, approach 590..1070
    x_lane0, x_pin1 = -1260.0, -1260.0
    x_app0 = x_lane0 + LANE_LEN
    f.box(f"{tag}appr_floor", "stonewhite", x_app0 + APPR / 2.0, 0.0,
          deck + FLR, deck + FLR + 2.5, APPR, LANES * LANE_W + 240.0)
    for bx in (x_app0 + 12.0, 590.0 + APPR - 12.0):
        f.box(f"{tag}appr_band", "brass", bx, 0.0, deck + FLR + 2.5, deck + FLR + 2.9, 6.0,
              LANES * LANE_W + 240.0)
    f.box(f"{tag}lane_foul", "brass", x_app0 - 6.0, 0.0, deck + FLR + 2.5, deck + FLR + 3.0, 6.0,
          LANES * LANE_W)
    f.box(f"{tag}lane_bed", "darkmetal", x_lane0 + LANE_LEN / 2.0, 0.0, deck + FLR, deck + FLR + 0.5,
          LANE_LEN, LANES * LANE_W)
    for i, yc in enumerate(ycs):
        f.box(f"{tag}lane_surf", "stonewhite", x_lane0 + LANE_LEN / 2.0, yc, deck + FLR + 0.5,
              deck + FLR + 2.5, LANE_LEN, LANE_SURF)
        for sy in (-1.0, 1.0):
            f.box(f"{tag}lane_gut", "black", x_lane0 + LANE_LEN / 2.0, yc + sy * 64.0,
                  deck + FLR, deck + FLR + 1.0, LANE_LEN, 22.0)
            f.box(f"{tag}lane_gut_edge", "steel", x_lane0 + LANE_LEN / 2.0, yc + sy * 54.5,
                  deck + FLR + 1.0, deck + FLR + 2.2, LANE_LEN, 3.0)
        for k in range(7):
            ay = (k - 3) * 13.0
            ax = x_lane0 + 470.0 + abs(k - 3) * 22.0
            f.box(f"{tag}lane_arrow", "black", ax, yc + ay, deck + FLR + 2.5, deck + FLR + 3.1,
                  46.0 - abs(k - 3) * 4.0, 5.0)
        for k in range(5):
            f.box(f"{tag}lane_dot", "black", x_lane0 + 210.0, yc + (k - 2) * 22.0,
                  deck + FLR + 2.5, deck + FLR + 3.1, 7.0, 7.0)
        for k in range(5):
            f.box(f"{tag}appr_dot", "black", x_app0 - 140.0, yc + (k - 2) * 20.0,
                  deck + FLR + 2.5, deck + FLR + 2.8, 7.0, 7.0)
        # pin deck level with the lane (butted at x_pin1, never overlapping), ten pins in a triangle
        f.box(f"{tag}pin_deck", "stonewhite", x_pin1 - PIN_D / 2.0, yc, deck + FLR, deck + FLR + 2.5,
              PIN_D, LANE_SURF)
        f.box(f"{tag}pin_back", "black", x_pin1 - PIN_D + 14.0, yc, deck + FLR + 2.5, deck + 150.0,
              24.0, LANE_SURF)
        rows = (4, 3, 2, 1)
        px = x_pin1 - PIN_D + 92.0
        for r, count in enumerate(rows):
            for j in range(count):
                py = yc + (j - (count - 1) / 2.0) * 30.5
                lane_pin(f, px + r * 26.0, py, deck + FLR + 2.5)
        # masking unit over the pins with a warm glow strip and a lane number light, on two posts
        f.box(f"{tag}mask_unit", "black", x_pin1 - PIN_D / 2.0, yc, deck + 150.0, deck + 260.0,
              PIN_D + 30.0, LANE_W - 20.0)
        for sy in (-1.0, 1.0):
            f.box(f"{tag}mask_post", "black", x_pin1 - 25.0, yc + sy * (LANE_W / 2.0 - 25.0),
                  deck + FLR + 2.5, deck + 150.0, 30.0, 12.0)
        f.box(f"{tag}mask_glow", "warm", x_pin1 + 16.0, yc, deck + 170.0, deck + 200.0, 1.5, LANE_W - 60.0)
        f.box(f"{tag}mask_name", "glow_warm", x_pin1 + 16.0, yc, deck + 205.0, deck + 235.0, 1.5, 120.0)
        f.box(f"{tag}mask_num", neon, x_pin1 + 16.0, yc, deck + 240.0, deck + 254.0, 1.5, 30.0)
    f.box(f"{tag}mask_beam", "screenface", x_pin1 - PIN_D / 2.0, 0.0, deck + 260.0, deck + 290.0,
          PIN_D + 30.0, LANES * LANE_W)
    f.box(f"{tag}mask_beam_glow", "warm", x_pin1 + 16.0, 0.0, deck + 262.0, deck + 266.0, 1.5,
          LANES * LANE_W - 40.0)
    # hooded ball return between the lanes, standing on the approach floor (top at FLR + 2.5)
    rx0, rx1 = x_app0 + 40.0, x_app0 + 380.0
    rb = deck + FLR + 2.5
    f.box(f"{tag}ret_body", "darkmetal", (rx0 + rx1) / 2.0, 0.0, rb, rb + 52.0,
          rx1 - rx0, 40.0)
    f.box(f"{tag}ret_top", "black", (rx0 + rx1) / 2.0, 0.0, rb + 52.0, rb + 60.0,
          rx1 - rx0, 44.0)
    f.box(f"{tag}ret_glow", "warm", (rx0 + rx1) / 2.0, 21.0, rb + 30.0, rb + 34.0,
          rx1 - rx0 - 30.0, 1.2)
    for lx in (rx0 + 30.0, rx1 - 30.0):
        f.box(f"{tag}ret_leg", "black", lx, 0.0, rb, rb + 30.0, 8.0, 8.0)
    for k, mk in enumerate(("black", "teal", "steel", "neon_pink")):
        bowling_ball(f, rx0 + 50.0 + k * 74.0, 0.0, rb + 71.0, mk)
    # scoring console on the approach beside the return, screen facing the bowlers
    cf = f.sub(700.0, 320.0, 0.0)
    cf.box(f"{tag}score_ped", "black", 0.0, 0.0, deck + FLR + 2.5, deck + 96.0 + FLR + 2.5, 26.0, 26.0)
    cf.box(f"{tag}score_base", "darkmetal", 0.0, 0.0, deck + FLR + 2.5, deck + FLR + 12.5, 34.0, 34.0)
    cf.box(f"{tag}score_frame", "black", 0.0, 0.0, deck + 96.0 + FLR + 2.5, deck + 128.0 + FLR + 2.5,
           30.0, 42.0)
    cf.box(f"{tag}score_screen", "neon_cyan", 16.0, 0.0, deck + 100.0 + FLR + 2.5,
           deck + 124.0 + FLR + 2.5, 1.5, 24.0)
    bump("lanes", LANES)


def back_wall(f, tag, deck, venue, neon):
    """The dark back wall behind the pins: a stone plinth, a tall panel with brass trim, the
    lounge's invented name in lit letters under a neon strip, and two flank sconces."""
    x = -1600.0 - 120.0
    f.box(f"{tag}wall_plinth", "stone", x, 0.0, deck, deck + 40.0, 60.0, LANES * LANE_W + 300.0)
    f.box(f"{tag}wall_panel", "screenface", x, 0.0, deck + 40.0, deck + 400.0, 24.0, LANES * LANE_W + 300.0)
    f.box(f"{tag}wall_trim", "brass", x, 0.0, deck + 400.0, deck + 410.0, 30.0, LANES * LANE_W + 320.0)
    f.box(f"{tag}wall_strip", neon, x + 12.5, 0.0, deck + 330.0, deck + 338.0, 2.0, LANES * LANE_W + 100.0)
    f.text(f"{tag}wall_name", venue, x + 14.0, 0.0, deck + 250.0, 30.0, (255, 248, 235), yaw=0.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}wall_sconce", "bulb", x + 14.5, s * (LANES * LANE_W / 2.0 + 100.0),
              deck + 200.0, deck + 230.0, 6.0, 6.0)
    bump("back walls")


def side_bar(f, tag, deck, venue, neon):
    """The long bar on the south strip facing the lanes (+ly): a stone pad, a counter with stools,
    a brass footrail and taps facing the lanes, glasses and bottles on the top, a back bar with lit
    bottle shelves against a warm glow panel, and a lit fascia name facing the lanes."""
    by = -620.0
    bar_len = 1500.0
    f.box(f"{tag}pad", "border", 200.0, by, deck, deck + 8.0, bar_len + 200.0, 420.0)
    # back bar: kick base on the pad, warm glow panel above it, shelves butted to its north face
    f.box(f"{tag}back_kick", "black", 200.0, by - 150.0, deck + 8.0, deck + 60.0, bar_len, 18.0)
    f.box(f"{tag}back_glow", "warm", 200.0, by - 150.0, deck + 60.0, deck + 260.0, 18.0, bar_len)
    f.box(f"{tag}back_trim", "brass", 200.0, by - 150.0, deck + 260.0, deck + 268.0, 24.0, bar_len + 20.0)
    for zi in (130.0, 195.0):
        f.box(f"{tag}shelf", "black", 200.0, by - 106.0, deck + zi, deck + zi + 6.0, bar_len - 20.0, 70.0)
        f.box(f"{tag}shelf_strip", "bulb", 200.0, by - 74.0, deck + zi - 5.0, deck + zi,
              bar_len - 60.0, 6.0)
        bx = 200.0 - bar_len / 2.0 + 90.0
        k = 0
        while bx <= 200.0 + bar_len / 2.0 - 90.0:
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl(f"{tag}bottle", mk, bx, by - 106.0, deck + zi + 6.0, deck + zi + 30.0, 4.6)
            f.cyl(f"{tag}bneck", mk, bx, by - 106.0, deck + zi + 30.0, deck + zi + 38.0, 1.6)
            bx += 110.0
            k += 1
    # counter facing the lanes (+ly), on the pad
    f.box(f"{tag}base", "darkmetal", 200.0, by + 60.0, deck + 8.0, deck + 112.0, bar_len - 80.0, 80.0)
    f.box(f"{tag}top", "white", 200.0, by + 60.0, deck + 112.0, deck + 122.0, bar_len - 40.0, 110.0)
    f.box(f"{tag}led", "bulb", 200.0, by + 102.0, deck + 100.0, deck + 106.0, bar_len - 120.0, 4.0)
    for px in (-(bar_len / 2.0 - 140.0), 0.0, bar_len / 2.0 - 140.0):
        f.cyl(f"{tag}rail_post", "brass", 200.0 + px, by + 135.0, deck + 8.0, deck + 94.0, 2.0)
    f.box(f"{tag}footrail", "brass", 200.0, by + 135.0, deck + 94.0, deck + 100.0, bar_len - 120.0, 4.0)
    n_stool = 4
    for i in range(n_stool):
        sx = 200.0 - (bar_len - 300.0) / 2.0 + i * (bar_len - 300.0) / (n_stool - 1)
        f.cyl(f"{tag}stool_seat", "teal", sx, by + 170.0, deck + 76.0, deck + 86.0, 24.0)
        f.cyl(f"{tag}stool_post", "steel", sx, by + 170.0, deck + 8.0, deck + 76.0, 3.5)
        f.cyl(f"{tag}stool_foot", "darkmetal", sx, by + 170.0, deck + 8.0, deck + 14.0, 16.0)
    for px in (-240.0, 0.0, 240.0):
        f.cyl(f"{tag}tap", "brass", 200.0 + px, by + 50.0, deck + 122.0, deck + 150.0, 2.4)
        f.box(f"{tag}tap_head", "black", 200.0 + px, by + 50.0, deck + 150.0, deck + 162.0, 10.0, 10.0)
    for px in (-180.0, 90.0, 270.0):
        f.cyl(f"{tag}top_glass", "glass", 200.0 + px, by + 40.0, deck + 122.0, deck + 134.0, 5.0)
    for px in (-320.0, 320.0):
        f.cyl(f"{tag}top_bottle", "bottle", 200.0 + px, by + 75.0, deck + 122.0, deck + 148.0, 4.6)
        f.cyl(f"{tag}top_bneck", "bottle", 200.0 + px, by + 75.0, deck + 148.0, deck + 156.0, 1.6)
    # lit fascia on the back bar top, name facing the lanes
    f.box(f"{tag}fascia", "black", 200.0, by - 150.0, deck + 268.0, deck + 328.0, bar_len - 160.0, 8.0)
    f.box(f"{tag}fascia_neon", neon, 200.0, by - 146.0, deck + 318.0, deck + 326.0, bar_len - 160.0, 4.0)
    f.text(f"{tag}bar_name", venue, 200.0, by - 144.0, deck + 294.0, 23.0, (255, 236, 205), yaw=90.0)
    f.light(f"{tag}bar_light", 200.0, by + 60.0, deck + 270.0, 50.0, 1100.0)
    bump("bars with backs")


# ------------------------------------------------------------------ one lounge
def build_lounge(b, tag, cx, cy, yaw, w, d, roof_z, idx, rng):
    """Queue one whole rooftop bowling lounge on its validated deck rect. Deck top is roof_z + 7."""
    f = Frame(b, cx, cy, yaw)
    hw, hd = w / 2.0, d / 2.0
    deck = roof_z + 7.0
    neon = NEONS[idx % len(NEONS)]
    venue = VENUES[idx] if idx < len(VENUES) else None
    if venue is None:
        rng2 = random.Random(SEED + idx)
        for _ in range(100):
            n = f"THE {rng2.choice(MORE_STEMS).upper()} {rng2.choice(MORE_TAILS).upper()}"
            if n not in VENUES:
                venue = n
                break
        if venue is None:
            venue = f"SKY LANES {idx + 1}"
    # deck: screed, jointed pavers, granite border 1 cm proud at the edge
    f.box(f"{tag}screed", "concrete", 0.0, 0.0, roof_z + 1.0, roof_z + 3.0, w, d)
    nx = max(1, int(round(w / 112.0)))
    ny = max(1, int(round(d / 112.0)))
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}paver", "pave", -hw + (i + 0.5) * w / nx, -hd + (j + 0.5) * d / ny,
                  deck - 5.0, deck, w / nx - 2.0, d / ny - 2.0)
    bw = 50.0
    f.box(f"{tag}bord_n", "border", 0.0, hd - bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}bord_s", "border", 0.0, -hd + bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}bord_e", "border", hw - bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    f.box(f"{tag}bord_w", "border", -hw + bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    glass_rail(f, tag, hw, hd, deck)

    lanes_block(f, tag, deck, neon)
    back_wall(f, tag, deck, venue, neon)

    # seats behind the approach: a rug, a sofa facing the pins (-lx), armchairs, a coffee table
    f.box(f"{tag}rug", "navy", 1400.0, 0.0, deck, deck + 2.0, 420.0, 560.0)
    sf = f.sub(1470.0, 0.0, 0.0)
    sofa(sf, f"{tag}seat", 0.0, 0.0, deck + 2.0, 230.0, fabric="navy")
    armchair(f, f"{tag}chair_n", 1470.0, 380.0, deck, yaw=0.0)
    armchair(f, f"{tag}chair_s", 1470.0, -380.0, deck, yaw=0.0)
    coffee_table(f, f"{tag}ctab", 1280.0, 0.0, deck + 2.0)

    # north strip lounge: a sofa and armchairs facing the lanes (+ly is the lanes side)
    nf = f.sub(200.0, 640.0, 90.0)
    sofa(nf, f"{tag}nlounge", 0.0, 0.0, deck, 230.0, fabric="teal")
    coffee_table(f, f"{tag}nctab", 200.0, 420.0, deck)
    armchair(f, f"{tag}nchair_w", -180.0, 640.0, deck, yaw=90.0)
    armchair(f, f"{tag}nchair_e", 580.0, 640.0, deck, yaw=90.0)

    side_bar(f, tag, deck, venue, neon)

    # corner planters: clear of the lanes, the bar pad and the seats
    planter(f, f"{tag}pl_w_n", -hw + 160.0, hd - 170.0, deck, rng)
    planter(f, f"{tag}pl_w_s", -hw + 160.0, -hd + 170.0, deck, rng)
    planter(f, f"{tag}pl_e_n", hw - 160.0, hd - 170.0, deck, rng)
    planter(f, f"{tag}pl_e_s", hw - 160.0, -hd + 170.0, deck, rng)

    # string lights: four poles round the seats and the north lounge with sagging wires between them
    pole_w, pole_e = -600.0, 1500.0
    for px in (pole_w, pole_e):
        for py in (-hd + 140.0, hd - 140.0):
            f.box(f"{tag}fpole_foot", "darkmetal", px, py, deck, deck + 8.0, 30.0, 30.0)
            f.box(f"{tag}fpole", "black", px, py, deck + 8.0, deck + 320.0, 8.0, 8.0)
            f.box(f"{tag}fpole_cap", "brass", px, py, deck + 320.0, deck + 328.0, 12.0, 12.0)
    for (lx0, ly0, lx1, ly1) in ((pole_w, -hd + 140.0, pole_w, hd - 140.0),
                                 (pole_e, -hd + 140.0, pole_e, hd - 140.0),
                                 (pole_w, -hd + 140.0, pole_e, -hd + 140.0),
                                 (pole_w, hd - 140.0, pole_e, hd - 140.0)):
        x0, y0 = f.world(lx0, ly0)
        x1, y1 = f.world(lx1, ly1)
        festoon(b, x0, y0, deck + 320.0, x1, y1, deck + 320.0)

    f.light(f"{tag}seat_light", 1400.0, 0.0, deck + 300.0, 50.0, 1100.0)
    bump("bowling lounges built")


# ------------------------------------------------------------------ run
def run():
    global DressedBox
    load_materials()

    # Destroy only our own prefix (after the asset check above, so a missing asset
    # stops the run before anything is destroyed).
    gone = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            gone += 1
    log(f"destroyed {gone} actors with prefix {P}")

    _IGN.extend(hidden_actors())
    clear = CC.Clearance(own_prefix=P, log=log)
    DressedBox = [(b, w) for (b, w) in clear.boxes
                  if b is not None and any(w.startswith(p) for p in DRESSED_PREFIXES)]
    log(f"dressed-roof keep-out boxes: {len(DressedBox)}")

    # Scan every downtown, ring 2 and ring 3 block for flat bare roof planes.
    planes = []
    for block, rect in search_blocks():
        try:
            planes.extend(scan_block(clear, block, rect))
        except Exception as e:  # noqa: BLE001
            log(f"scan of block {block} failed: {e}")
    planes.sort(key=lambda c: c["area"], reverse=True)
    log(f"roof planes: {len(planes)}")
    for c in planes[:12]:
        log(f"  plane block {c['block']} {c['label']} z {c['z']:.0f} "
            f"bbox {c['bbox'][1] - c['bbox'][0]:.0f}x{c['bbox'][3] - c['bbox'][2]:.0f}")

    # Validate centre-out: the largest fitting planes get lounges. One lounge per plane,
    # lounges MIN_SEP apart, yaw 0 then 90.
    built = []
    job = Batch()

    def fits(cluster, w, d):
        bw = cluster["bbox"][1] - cluster["bbox"][0]
        bh = cluster["bbox"][3] - cluster["bbox"][2]
        return (bw >= w + 2 * MARGIN and bh >= d + 2 * MARGIN) or \
               (bw >= d + 2 * MARGIN and bh >= w + 2 * MARGIN)

    def place_cx_cy(cluster, w, d, yaw):
        x0, x1, y0, y1 = cluster["bbox"]
        return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)

    for c in planes:
        if len(built) >= MAX_LOUNGES:
            break
        if any(math.hypot((c["bbox"][0] + c["bbox"][1]) / 2 - bx,
                          (c["bbox"][2] + c["bbox"][3]) / 2 - by) < MIN_SEP for (bx, by) in built):
            continue
        done = False
        for (w, d) in DECKS:
            if done or not fits(c, w, d):
                continue
            for yaw in (0.0, 90.0):
                cx, cy = place_cx_cy(c, w, d, yaw)
                what = f"bowling lounge on {c['label']} block {c['block']}"
                if not try_spot(clear, c, cx, cy, w, d, yaw, what):
                    continue
                local = Batch()
                snap = dict(COUNT)
                try:
                    build_lounge(local, f"d{len(built):02d}_", cx, cy, yaw, w, d, c["z"],
                                 len(built), random.Random(SEED + len(built)))
                except Exception as e:  # noqa: BLE001
                    COUNT.clear()
                    COUNT.update(snap)
                    log(f"lounge {what} failed mid-build, dropped whole: {e}\n{traceback.format_exc()}")
                    SKIPPED.append(f"{what} build failed")
                    continue
                job.merge(local)
                clear.claim(*footprint_aabb(cx, cy, w, d, yaw), c["z"], c["z"] + CHECK_H)
                built.append((cx, cy))
                log(f"lounge {len(built)}: {what} deck {w:.0f}x{d:.0f} yaw {yaw:.0f} "
                    f"at ({cx:.0f}, {cy:.0f}, {c['z']:.0f})")
                done = True
                break
    if not built:
        log("no rooftop bowling lounge fit any roof plane: nothing built")
    job.flush()

    log(f"lounges: {len(built)}; skipped: {len(SKIPPED)}")
    for s in SKIPPED[:20]:
        log(f"  skipped: {s}")
    for k in sorted(COUNT):
        log(f"  {k}: {COUNT[k]}")


if __name__ == "__main__":
    _log_path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    try:
        run()
    except Exception:
        LOG.append(traceback.format_exc())
        print(traceback.format_exc())
    finally:
        try:
            with open(_log_path, "w", encoding="utf-8") as _fh:
                _fh.write("\n".join(LOG) + "\n")
            print(f"log: {_log_path}")
        except Exception as _e:  # noqa: BLE001
            print(f"log write failed: {_e}")
