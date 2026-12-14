"""par_skydeck_infinity_bars: skydeck infinity bars on the tallest downtown towers (job 1015).

SWARM.md job table, row 1015, word for word:
"| 1015 | `par_skydeck_infinity_bars` | Skydeck infinity bars: glass-edged rooftop pool bars on the
tallest towers with daybeds and city views | `psibx_` | `City/Paradise/SkydeckInfinityBars` |  | open |"

Governing text (SWARM.md), word for word:
- "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers": "Every job keeps the usual rules: additions
  only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands,
  and the bug and cleanup passes listed in the hand-in."
- Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
  out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... just add that stuff in everywhere."
- The paradise layer rules: "own prefix and folder, `city_clear.Clearance` before every piece, stand on
  `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real brands,
  no browns on furniture, never Ryan's tower, clear of every earlier job's pieces ... Every RULES.md pass
  holds. No final pass."

What it builds (label prefix psibx_, folder City/Paradise/SkydeckInfinityBars; existing project materials
and the project's SkyPools kit meshes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to four skydeck infinity bars on the roofs of the tallest towers downtown. Roofs are found the way
  par_rooftop_gardens.py and par_canopy_bars.py find them: a 6 m lattice of downward traces past World
  Partition HLOD stand-ins and hidden actors, keeping flat points on the real buildings' own "_rooftop"
  slab (hqk_/bldk_/entx_) and on generated downtown towers (towx_, accepted only where the trace hits that
  tower's own actor), at least 80 m over street datum G, clustered by (host actor, height). The clusters
  are tried tallest first, so the venues land on the tallest towers. Ryan's tower is outside the scanned
  grid and is a protected area to Clearance anyway.
- A roof plane another job has already dressed is skipped whole (hangouts, amenities, sky pools, bridges,
  cinemas, gardens, observation decks, swings, night lights). One bar per roof plane and per host building,
  bars at least 80 m apart, up to four.
- A bar spot (24x17 m down to 18x13.5 m, either orientation) is searched centre-out inside the traced flat
  area and must pass all of: city_clear.Clearance over its footprint with a 4 m margin (for real building
  slabs a literal is_clear(); for towx_ towers only the host tower's own whole-tower bounding box may
  block, the exception hang_rooftops.py, par_rooftop_gardens.py and par_canopy_bars.py make, because that
  box covers its own roof - every other actor still blocks at the full margin); no dressed-roof piece
  within 4 m; and a dense trace grid over the whole venue (plus a 2 m ring outside it on towx_ towers)
  landing on the host roof at the one height, so parapet tops, penthouses and slab edges reject the spot.
  The validated box is claimed. Everything not validated is skipped and logged.
- Each skydeck infinity bar, on a jointed paver deck with a dark border course and a glass balustrade
  round the edge (gate gap on the south rail, warm cap lights at the gate posts):
  * a 5 x 7.5-10 m raised infinity pool: tiled floor with open joints, stone walls with a glass-tile
    waterline band, an 80 cm coping ledge with chamfered coping stones, submerged entry steps and a bench
    ledge, a kit ladder, underwater light pucks, and at the view edge a frameless glass infinity panel in
    a steel shoe with a lit weir line, so the water reads as spilling into the city;
  * a pool bar at the back under a slim steel canopy: the SkyPools kit's counter body, fins and stone top,
    four counter stools, the kit back bar with three lit bottle shelves stocked in three glass tints, a
    lit front line, glasses and an ice bucket on the top, canopy posts and a warm glow edge, and the bar's
    invented name lit on a panel hanging under the canopy front;
  * two daybeds with segmented mattresses, pitched back cushions, pillows and folded throws, each with a
    side table and a lit candle, and a parasol;
  * two chaise loungers facing the view with a folded towel and a side table each, four stone planters with
    real shrubs, and three warm point lights (no shadows).
  No people, no real brands, no browns. All repeated parts are instanced (one ISM actor per part).
- Additions only. Destroys only its own psibx_ actors at the start (re-running is safe). Removes: nothing,
  hides nothing.

Run in the live editor (PC session only):
    py "Scripts/par_skydeck_infinity_bars.py"
Log: par_skydeck_infinity_bars.txt next to this script.
Model: SubQ Savant 1.4 Free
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "psibx_"
FOLDER = "City/Paradise/SkydeckInfinityBars"

# ------------------------------------------------------------------ roof finding (par_rooftop_gardens.py's method)
STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 8000.0        # a roof must be at least this far above street datum G (80 m): towers, not podiums
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 500.0          # clearance height over the roof (canopy top is deck + ~314)
MAX_BARS = 4
MAX_LIGHTS = 12         # three per bar
MIN_SEP = 8000.0         # bars at least 80 m apart
SEED = 101517

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# jobs that dress downtown roofs: a roof plane carrying any of their pieces is already dressed and is skipped whole
DRESSED_PREFIXES = (
    "hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "prgx_", "pdjx_", "prhtx_", "prtx_", "prkx_", "psgdx_",
    "pobsx_", "pobx_", "pssdx_", "pyogx_", "pkdx_", "nl332x_", "obsx_", "pinfx_",
    "hnex_", "ncwx_", "nl334x_", "pcbx_", "pzlx_", "pbdx_", "pcwx_", "pmgx_", "pnmx_", "paqx_", "pirx_",
    "pgkx_", "plhx_", "pawx_", "pbwx_", "pwtx_", "phsx_", "pcdx_", "pspfx_", "pwdx_", "pfsx_", "pdix_",
    "pglx_", "pnax_", "pspdx_", "pbvx_", "pbcx_", "plux_", "ptpx_", "pkyx_", "pscx_", "ptgx_", "padx_",
    "pbfx_", "potx_", "pbsx_", "phgx_", "pmbx_", "pplx_", "pclx_", "pssx_", "pdvx_", "pwbx_", "pbfpx_",
    "pfcx_", "pspx_", "pdgx_", "psgx_", "pchx_", "pbtx_", "porx_", "psqx_", "pfgx_", "prbx_", "ppcx_",
    "psgdx_", "plvx_", "pfhx_", "pcrx_", "pscfx_", "plwx_", "ptcx_", "pdrx_", "pkbx_", "prkx_", "pcgdx_",
    "phpx_", "pcpx_", "pjzx_", "ptkx_", "psfx_", "plrx_", "pcgx_", "plbx_", "prtx_", "pycx_", "pkrx_",
    "pbwlx_", "pcmx_", "pwnx_", "pssq_", "pstx_", "ppbx_", "pdcx_", "prhtx_", "pfnsx_", "psrfx_",
    "pwkx_", "pgrtx_", "pboax_", "paqbx_", "pfwx_", "phspx_", "pthx_", "pdjx_", "pmbwx_", "pwvx_",
    "pcix_", "pspix_", "pgmzx_", "poatx_", "pgsbx_", "picbx_",
)
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(2400.0, 1700.0), (2200.0, 1600.0), (2000.0, 1500.0), (1800.0, 1350.0)]   # venue (w along the view, d across)
NAMES = ["SKYLINE SIP", "CLOUD NINE", "AZURE HOUR", "THE UPPER DECK"]

# ------------------------------------------------------------------ materials and meshes (all under unreal/Content/)
SKY = "/Game/City/Paradise/SkyPools/"
MATS = {
    "deck": [SKY + "M_Pskx_DeckStone"],
    "deck_dark": [SKY + "M_Pskx_DeckDark"],
    "stone": [SKY + "M_Pskx_WhiteStone"],
    "dark": [SKY + "M_Pskx_DarkMetal"],
    "steel": [SKY + "M_Pskx_Steel"],
    "black": [SKY + "M_Pskx_Black"],
    "glass": [SKY + "M_Pskx_Glass"],
    "poolglass": [SKY + "M_Pskx_PoolGlass"],
    "water": [SKY + "M_Pskx_PoolWater"],
    "glow": [SKY + "M_Pskx_GlowWarm"],
    "glow_teal": [SKY + "M_Pskx_GlowTeal"],
    "fabric": [SKY + "M_Pskx_Fabric"],
    "planter": [SKY + "M_Pskx_PlanterStone"],
    "soil": [SKY + "M_Pskx_Soil"],
    "bottle_g": [SKY + "M_Pskx_BottleGreen"],
    "bottle_b": [SKY + "M_Pskx_BottleBlue"],
    "bottle_c": [SKY + "M_Pskx_BottleClear"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "wet": ["/Game/City/Plazas/M_PLZ_StoneDark"],
}
MESH = {
    "pane": SKY + "SM_Pskx_Pane",
    "edge_beam": SKY + "SM_Pskx_EdgeBeam",
    "led": SKY + "SM_Pskx_Led",
    "coping": SKY + "SM_Pskx_Coping",
    "ladder": SKY + "SM_Pskx_Ladder",
    "puck": SKY + "SM_Pskx_Puck",
    "bar_body": SKY + "SM_Pskx_BarBody",
    "bar_fins": SKY + "SM_Pskx_BarFins",
    "bar_top": SKY + "SM_Pskx_BarTop",
    "back_frame": SKY + "SM_Pskx_BackFrame",
    "back_shelf": SKY + "SM_Pskx_BackShelf",
    "back_strip": SKY + "SM_Pskx_BackStrip",
    "stool_metal": SKY + "SM_Pskx_StoolMetal",
    "stool_seat": SKY + "SM_Pskx_StoolSeat",
    "stool_back": SKY + "SM_Pskx_StoolBack",
    "bottle": SKY + "SM_Pskx_Bottle",
    "lounge_frame": SKY + "SM_Pskx_LoungeFrame",
    "lounge_fabric": SKY + "SM_Pskx_LoungeFabric",
    "umb_base": SKY + "SM_Pskx_UmbBase",
    "umb_pole": SKY + "SM_Pskx_UmbPole",
    "umb_canopy": SKY + "SM_Pskx_UmbCanopy",
    "planter_stone": SKY + "SM_Pskx_PlanterStone",
    "planter_cope": SKY + "SM_Pskx_PlanterCope",
    "planter_soil": SKY + "SM_Pskx_PlanterSoil",
    "stable_stem": SKY + "SM_Pskx_StableStem",
    "stable_top": SKY + "SM_Pskx_StableTop",
    "sign_panel": SKY + "SM_Pskx_SignPanel",
    "mullion": SKY + "SM_Pskx_Mullion",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"      # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"    # on main: unreal/Content/City/Storefronts/M_SF_Text.uasset

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
NO_SHADOW = ("glass", "glow", "water", "bottle", "led")

M = {}
L = []
COUNTS = {}
SKIPPED = [0]

# ------------------------------------------------------------------ venue dimensions (cm, local z from the roof top)
POOL_D = 500.0           # pool depth along the view axis
POOL_L_MAX = 1000.0      # pool length across (capped by the deck)
WALL = 14.0              # basin wall thickness
WATER_TOP, WATER_BOT = 100.0, 90.0
FLOOR_TOP = 16.0
COPE_TOP = 110.0
DECK_TOP = 12.0          # paver tops: the furniture datum


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def load_materials():
    """Existing materials and kit meshes only. Anything with no loadable path stops the run before any destroy
    (RULES.md checklist item 8)."""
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
    missing += [f"{k} {p}" for k, p in (("shrub", SHRUB), ("text", TEXT_MAT)) if not eal.does_asset_exist(p)]
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            missing.append(need)
    if missing:
        raise RuntimeError("required assets missing: " + ", ".join(missing))
    log(f"materials: {len(M)} existing assets loaded, none created; {len(MESH)} kit meshes, shrub and text "
        "material present")


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh {mesh} did not load for {label}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a psibx_ actor to clean up next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is None:
            continue
        try:
            base = _m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def _no_shadow(mk):
    return any(w in (mk or "") for w in NO_SHADOW)


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow=False):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  _no_shadow(mk))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn (pitch 90 lays it along x)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  _no_shadow(mk))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  _no_shadow(mk))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (MESH[key]); sx scales its run, sy/sz default to sx."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._put(label, MESH[key], mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz), _no_shadow(mk))

    def raw(self, label, mesh_path, mk, x, y, z, yaw=0.0, s=1.0):
        """One instance of a mesh given by path (the shrub), keeping its own material when mk is None."""
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s), _no_shadow(mk))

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
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces, its outward normal."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a psibx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNTS.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a psibx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


# ------------------------------------------------------------------ the venue layout
def venue_layout(w, d):
    """Derived dimensions for one skydeck bar on a w x d venue, or (None, why) when they cannot hold.
    +lx is the view (the infinity edge), ly across."""
    hw, hd = w / 2.0, d / 2.0
    pfx = hw - 8.5                    # pool inner front face: the infinity glass sits just in from the edge
    pbx = pfx - POOL_D               # pool inner back face
    ply = min(POOL_L_MAX, d - 600.0) / 2.0
    if ply < 300.0:
        return None, f"deck {w:.0f} x {d:.0f} leaves no pool length"
    back = pbx - WALL + hw           # deck behind the pool's back wall
    if back < 1050.0:
        return None, f"only {back:.0f} cm behind the pool for the bar"
    dbx = -hw + 850.0
    dby = hd - 170.0
    if dby + 108.0 > hd - 12.0:
        return None, "daybeds would cross the rail"
    lgrx = hw - 330.0
    lgry = ply + 150.0
    if lgrx + 92.0 > hw - 12.0 or lgry + 32.0 > hd - 12.0:
        return None, "loungers would cross the rail"
    bbx = -hw + 160.0                # back bar centre
    bcx = -hw + 380.0                # counter centre (its front faces +lx)
    stx = bcx + 90.0                 # stool centres
    if stx + 24.0 > bcx + 205.0:
        return None, "stools would touch the canopy posts"
    umbx, umby = dbx + 160.0, 180.0
    return {"yaw": 0.0, "pfx": pfx, "pbx": pbx, "ply": ply, "bbx": bbx, "bcx": bcx, "stx": stx,
            "dbx": dbx, "dby": dby, "lgrx": lgrx, "lgry": lgry, "umbx": umbx, "umby": umby}, ""


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


# ------------------------------------------------------------------ building one venue
def build_site(b, scx, scy, zr, w, d, lay, idx, name, rng):
    """Queue one whole skydeck infinity bar. Nothing is spawned until flush()."""
    syaw = lay["yaw"]
    hw, hd = w / 2.0, d / 2.0
    pfx, pbx, ply = lay["pfx"], lay["pbx"], lay["ply"]
    bbx, bcx, stx = lay["bbx"], lay["bcx"], lay["stx"]
    dbx, dby = lay["dbx"], lay["dby"]
    lgrx, lgry = lay["lgrx"], lay["lgry"]
    umbx, umby = lay["umbx"], lay["umby"]

    def bx(label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = rel(scx, scy, syaw, lx, ly)
        b.box(label, mk, x, y, zr + (z0 + z1) / 2.0, sx, sy, z1 - z0, syaw + yaw, pitch, roll)

    def cyl1(label, mk, lx, ly, z0, z1, r):
        x, y = rel(scx, scy, syaw, lx, ly)
        b.cyl(label, mk, x, y, zr + (z0 + z1) / 2.0, z1 - z0, r)

    def kit(label, key, mk, lx, ly, z, yaw=0.0, pitch=0.0, sx=1.0, sy=1.0, sz=1.0, s=None):
        """A kit mesh at a local spot. Run-scaled pieces pass sx only (sy/sz stay 1); s scales all three."""
        if s is not None:
            sx = sy = sz = s
        x, y = rel(scx, scy, syaw, lx, ly)
        b.mesh(label, key, mk, x, y, zr + z, syaw + yaw, pitch, 0.0, sx, sy, sz)

    # ---- deck: dark sub-slab, jointed pavers on the strips round the basin, dark border course
    bx("deck_sub", "deck_dark", 0.0, 0.0, 0.0, 6.0, w, d)

    def pave_rect(x0, x1, y0, y1):
        x0, x1 = max(x0, -hw + 24.0), min(x1, hw - 24.0)
        y0, y1 = max(y0, -hd + 24.0), min(y1, hd - 24.0)
        if x1 - x0 < 10.0 or y1 - y0 < 10.0:
            return
        nx = max(1, int(round((x1 - x0) / 110.0)))
        ny = max(1, int(round((y1 - y0) / 110.0)))
        pw, ph = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                bx("deck_pave", "deck", x0 + pw * (i + 0.5), y0 + ph * (j + 0.5), 6.0, 12.0, pw - 2.0, ph - 2.0)

    bw = pbx - WALL                       # basin outer back face
    pave_rect(-hw, bw, -hd, hd)           # behind the pool
    pave_rect(bw, hw, ply + WALL, hd)     # beside it, +ly
    pave_rect(bw, hw, -hd, -(ply + WALL))  # ... and -ly
    # border course 24 wide round the venue edge (top 13, 1 cm proud of the pavers); the east run is split
    # round the pool front, where the basin reaches the edge
    nseg = max(1, int(round((w - 48.0) / 210.0)))
    for k in range(nseg):
        a = -hw + 24.0 + (w - 48.0) * k / nseg
        bb = -hw + 24.0 + (w - 48.0) * (k + 1) / nseg - 0.6
        for sy in (-1.0, 1.0):
            bx("deck_bord", "deck_dark", (a + bb) / 2.0, sy * (hd - 12.0), 6.0, 13.0, bb - a, 24.0)

    def border_east(y0, y1):
        n = max(1, int(round((y1 - y0) / 210.0)))
        for k in range(n):
            a = y0 + (y1 - y0) * k / n
            bb = y0 + (y1 - y0) * (k + 1) / n - 0.6
            bx("deck_bord", "deck_dark", hw - 12.0, (a + bb) / 2.0, 6.0, 13.0, 24.0, bb - a)

    nseg = max(1, int(round((d - 48.0) / 210.0)))
    for k in range(nseg):
        a = -hd + 24.0 + (d - 48.0) * k / nseg
        bb = -hd + 24.0 + (d - 48.0) * (k + 1) / nseg - 0.6
        bx("deck_bord", "deck_dark", -hw + 12.0, (a + bb) / 2.0, 6.0, 13.0, 24.0, bb - a)
    border_east(-hd + 24.0, -(ply + WALL))
    border_east(ply + WALL, hd - 24.0)

    # ---- the raised infinity pool at the view edge
    pw = pfx - pbx                        # inner length along lx
    # basin floor: bedding then 1 m tiles with open joints
    bx("pool_bed", "wet", (pbx - WALL + pfx) / 2.0, 0.0, 6.0, FLOOR_TOP - 0.8, pw + WALL, 2 * ply + 2 * WALL)
    ntx, nty = max(4, int(round(pw / 100.0))), max(4, int(round(2 * ply / 100.0)))
    for i in range(ntx):
        for j in range(nty):
            bx("pool_tile", "stone", pbx + pw * (i + 0.5) / ntx, -ply + 2 * ply * (j + 0.5) / nty,
               FLOOR_TOP - 0.8, FLOOR_TOP, pw / ntx - 1.0, 2 * ply / nty - 1.0)
    # walls (stone) up to just over the water; the front is the glass edge
    bx("pool_wall_bk", "stone", pbx - WALL / 2.0, 0.0, FLOOR_TOP, COPE_TOP - 8.0, WALL, 2 * ply + 2 * WALL)
    for s in (1.0, -1.0):
        bx("pool_wall_sd", "stone", (pbx + pfx) / 2.0, s * (ply + WALL / 2.0), FLOOR_TOP, COPE_TOP - 8.0,
           pw, WALL)
    # glass-tile waterline band, 1 cm proud of each inner face
    bx("pool_wl_bk", "poolglass", pbx + 0.5, 0.0, WATER_TOP - 16.0, WATER_TOP + 1.0, 1.0, 2 * ply - 4.0)
    for s in (1.0, -1.0):
        bx("pool_wl_sd", "poolglass", (pbx + pfx) / 2.0, s * (ply - 0.5), WATER_TOP - 16.0, WATER_TOP + 1.0,
           pw - 4.0, 1.0)
    # water: between the banded faces and dying into the infinity glass
    bx("pool_water", "water", (pbx + 1.0 + pfx) / 2.0, 0.0, WATER_BOT, WATER_TOP, pfx - pbx - 1.0,
       2 * ply - 2.0)
    # infinity edge: frameless glass pane in a steel shoe with a lit weir line
    gex = pfx + 1.5                  # the glass axis, 7 cm inside the venue edge
    kit("pool_edge_shoe", "edge_beam", "steel", gex, 0.0, 27.0, yaw=90.0, sx=2 * ply / 100.0, sz=22.0 / 21.5)
    kit("pool_edge_glass", "pane", "poolglass", gex, 0.0, 69.5, yaw=90.0, sx=2 * ply / 100.0, sz=0.63)
    kit("pool_edge_lit", "led", "glow_teal", gex + 2.5, 0.0, 98.5, yaw=90.0, sx=2 * ply / 100.0 - 0.2)
    # coping ledge (80 wide) on the wall tops, and chamfered coping stones butted end to end
    bx("cope_ledge_bk", "stone", pbx - 7.0, 0.0, COPE_TOP - 8.0, COPE_TOP, 80.0, 2 * (ply + 47.0))
    for s in (1.0, -1.0):
        bx("cope_ledge_sd", "stone", (pbx + 33.0 + pfx - 40.0) / 2.0, s * (ply + 7.0), COPE_TOP - 8.0,
           COPE_TOP, pfx - 40.0 - (pbx + 33.0), 80.0)
    n = max(2, int((2 * (ply + 47.0)) / 100.0))
    for i in range(n):
        kit("cope_stone_bk", "coping", "stone", pbx - 7.0, -ply - 47.0 + (2 * (ply + 47.0)) * (i + 0.5) / n,
            COPE_TOP + 2.0, yaw=90.0, sx=(2 * (ply + 47.0)) / n / 100.0 - 0.01, sz=0.4)
    n = max(2, int((pfx - 40.0 - (pbx + 33.0)) / 100.0))
    for i in range(n):
        for s in (1.0, -1.0):
            kit("cope_stone_sd", "coping", "stone", pbx + 33.0 + (pfx - 40.0 - (pbx + 33.0)) * (i + 0.5) / n,
                s * (ply + 7.0), COPE_TOP + 2.0, sx=(pfx - 40.0 - (pbx + 33.0)) / n / 100.0 - 0.01, sz=0.4)
    # submerged entry steps at the back wall and a bench ledge along +ly
    step_y = ply - 160.0
    step_w = min(280.0, 2 * ply - 400.0)
    for k, top in enumerate((72.0, 43.0)):
        bx("pool_step", "stone", pbx + 27.0 + k * 36.0, step_y, FLOOR_TOP, top, 36.0, step_w)
    bx("pool_bench", "stone", (pbx + pfx) / 2.0, ply - 105.0, FLOOR_TOP, 55.0, pw - 200.0, 210.0)
    kit("pool_ladder", "ladder", "steel", pbx + 8.0, -ply + 200.0, 120.0)
    for ly in (-260.0, 0.0, 260.0):
        kit("pool_uw_bk", "puck", "glow_teal", pbx + 1.0, ly, 50.0, pitch=90.0, s=0.8)
    for lx in (pbx + 200.0, pbx + 400.0):
        kit("pool_uw_floor", "puck", "glow_teal", lx, 0.0, FLOOR_TOP, s=0.9)
    bump("pools")

    # ---- glass balustrade round the venue edge (gate gap on the south rail, pool gap on the east one)
    hwr, hdr = hw - 12.0, hd - 12.0
    gw = 85.0
    gate = -hw + 1100.0
    runs = [((hwr, -hdr), (hwr, -(ply + 60.0))), ((hwr, ply + 60.0), (hwr, hdr)),
            ((hwr, hdr), (-hwr, hdr)), ((-hwr, hdr), (-hwr, -hdr)),
            ((-hwr, -hdr), (gate - gw, -hdr)), ((gate + gw, -hdr), (hwr, -hdr))]
    posts_done = set()

    def rail_post(lx, ly):
        key = (round(lx), round(ly))
        if key not in posts_done:
            bx("rail_post", "steel", lx, ly, 13.0, 114.0, 8.0, 8.0)
            posts_done.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 180.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for pt in pts:
            rail_post(*pt)
        for a, bb in zip(pts[:-1], pts[1:]):
            horiz = abs(bb[0] - a[0]) > abs(bb[1] - a[1])
            mx, my = (a[0] + bb[0]) / 2.0, (a[1] + bb[1]) / 2.0
            seg = math.hypot(bb[0] - a[0], bb[1] - a[1]) - 8.0
            if seg < 10.0:
                continue
            if horiz:
                kit("rail_shoe", "edge_beam", "steel", mx, my, 20.0, sx=seg / 100.0, sz=14.0 / 21.5)
                kit("rail_glass", "pane", "glass", mx, my, 67.0, sx=seg / 100.0, sz=0.80)
                kit("rail_top", "edge_beam", "steel", mx, my, 110.5, sx=seg / 100.0, sz=7.0 / 21.5)
            else:
                kit("rail_shoe", "edge_beam", "steel", mx, my, 20.0, yaw=90.0, sx=seg / 100.0, sz=14.0 / 21.5)
                kit("rail_glass", "pane", "glass", mx, my, 67.0, yaw=90.0, sx=seg / 100.0, sz=0.80)
                kit("rail_top", "edge_beam", "steel", mx, my, 110.5, yaw=90.0, sx=seg / 100.0, sz=7.0 / 21.5)
    for gx in (gate - gw, gate + gw):                      # warm cap lights on the gate posts
        bx("rail_cap", "glow", gx, -hdr, 114.0, 122.0, 10.0, 10.0)
    bump("rail_runs", len(runs))

    # ---- bar at the back: back bar, counter, stools, canopy, sign
    kit("bb_frame", "back_frame", "dark", bbx, 0.0, DECK_TOP)
    kit("bb_shelf", "back_shelf", "steel", bbx, 0.0, DECK_TOP)
    kit("bb_strip", "back_strip", "glow", bbx, 0.0, DECK_TOP)
    for si, zs in enumerate((58.0, 108.0, 158.0)):
        for j in range(9):
            mk = ("bottle_g", "bottle_b", "bottle_c")[(j + si) % 3]
            kit("bb_bottle", "bottle", mk, bbx - 11.5, -220.0 + j * 55.0, DECK_TOP + zs + 4.0, s=0.9)
    kit("bar_body", "bar_body", "dark", bcx, 0.0, DECK_TOP)
    kit("bar_fins", "bar_fins", "steel", bcx, 0.0, DECK_TOP)
    kit("bar_top", "bar_top", "stone", bcx, 0.0, DECK_TOP)
    kit("bar_led", "led", "glow", bcx + 43.0, 0.0, DECK_TOP + 102.5, yaw=90.0, sx=6.6, sz=1.0)
    for k in range(4):
        sy = -165.0 + k * 110.0
        kit("stool_metal", "stool_metal", "steel", stx, sy, DECK_TOP, yaw=180.0)
        kit("stool_seat", "stool_seat", "fabric", stx, sy, DECK_TOP, yaw=180.0)
        kit("stool_back", "stool_back", "dark", stx, sy, DECK_TOP, yaw=180.0)
    bump("stools", 4)
    for k, sy in enumerate((-170.0, -60.0, 60.0, 170.0)):  # glasses on the counter
        cyl1("bar_glass", "glass", bcx + 10.0, sy, DECK_TOP + 111.0, DECK_TOP + 120.0, 3.2)
    cyl1("bar_bucket", "steel", bcx - 10.0, -120.0, DECK_TOP + 111.0, DECK_TOP + 141.0, 14.0)
    kit("bar_bucket_bottle", "bottle", "bottle_g", bcx - 10.0, -120.0, DECK_TOP + 114.0, s=0.9)
    # canopy over counter and stools, on four slim posts
    for px in (bbx - 10.0, bcx + 210.0):
        for sy in (-300.0, 300.0):
            kit("bar_post", "mullion", "dark", px, sy, DECK_TOP + 144.0, sz=2.88)
    bx("bar_canopy", "dark", -hw + 350.0, 0.0, 300.0, 314.0, 540.0, 660.0)
    bx("bar_canopy_glow", "glow", -hw + 621.5, 0.0, 304.0, 310.0, 3.0, 620.0)
    kit("bar_sign_panel", "sign_panel", "dark", -hw + 608.0, 0.0, 232.0, sy=1.0)
    for sy in (-200.0, 200.0):
        cyl1("bar_sign_rod", "steel", -hw + 608.0, sy, 292.0, 300.0, 1.0)
    x, y = rel(scx, scy, syaw, -hw + 614.0, 0.0)
    b.text(f"sign{idx}", name, x, y, zr + 260.0, syaw, 40.0, (255, 214, 160))
    bump("bar")

    # ---- daybeds with side tables, parasol, loungers
    def daybed(lx, ly, tag):
        bx(tag + "_plinth", "black", lx, ly, 12.0, 24.0, 100.0, 200.0)
        bx(tag + "_frame", "stone", lx, ly, 24.0, 34.0, 116.0, 216.0)
        for sy in (-52.0, 52.0):
            bx(tag + "_matt", "fabric", lx, ly + sy, 34.0, 48.0, 108.0, 102.0)
        bx(tag + "_seam", "dark", lx, ly, 34.0, 35.0, 110.0, 1.8)
        bx(tag + "_head", "dark", lx - 64.0, ly, 12.0, 100.0, 10.0, 216.0)
        bx(tag + "_back", "fabric", lx - 40.0, ly, 48.0, 84.0, 20.0, 196.0, pitch=-12.0)
        for sy in (-55.0, 55.0):
            bx(tag + "_pillow", "cream", lx - 18.0, ly + sy, 48.0, 72.0, 22.0, 42.0, pitch=-16.0)
        bx(tag + "_throw", "teal", lx + 34.0, ly, 48.0, 54.0, 38.0, 202.0)
        bump("daybed")

    for s in (1.0, -1.0):
        daybed(dbx, s * dby, "daybed_p" if s > 0 else "daybed_n")
        kit("stable_stem", "stable_stem", "dark", dbx + 100.0, s * (dby - 130.0), DECK_TOP)
        kit("stable_top", "stable_top", "stone", dbx + 100.0, s * (dby - 130.0), DECK_TOP)
        cyl1("stable_candle", "glow", dbx + 100.0, s * (dby - 130.0), DECK_TOP + 57.0, DECK_TOP + 64.0, 2.5)
    kit("umb_base", "umb_base", "black", umbx, umby, DECK_TOP)
    kit("umb_pole", "umb_pole", "steel", umbx, umby, DECK_TOP)
    kit("umb_canopy", "umb_canopy", "fabric", umbx, umby, DECK_TOP)
    bump("umbrellas")
    for s in (1.0, -1.0):
        kit("lounge_frame", "lounge_frame", "steel", lgrx, s * lgry, DECK_TOP)
        kit("lounge_fabric", "lounge_fabric", "fabric", lgrx, s * lgry, DECK_TOP)
        bx("lounge_towel", "cream", lgrx + 42.0, s * lgry, 51.0, 57.0, 46.0, 52.0)
        kit("stable_stem", "stable_stem", "dark", lgrx - 50.0, s * (lgry + 80.0), DECK_TOP)
        kit("stable_top", "stable_top", "stone", lgrx - 50.0, s * (lgry + 80.0), DECK_TOP)
        bump("loungers")

    # ---- stone planters with real shrubs at the deck corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx, ly = sx * (hw - 130.0), sy * (hd - 130.0)
            kit("planter_stone", "planter_stone", "planter", lx, ly, DECK_TOP)
            kit("planter_cope", "planter_cope", "stone", lx, ly, DECK_TOP)
            kit("planter_soil", "planter_soil", "soil", lx, ly, DECK_TOP)
            x, y = rel(scx, scy, syaw, lx, ly)
            b.raw("planter_shrub", SHRUB, None, x, y, zr + DECK_TOP + 54.0,
                  yaw=float((int(lx * 3) + int(ly * 7)) % 360), s=0.8)
            bump("planters")

    # ---- warm light, no shadows
    x, y = rel(scx, scy, syaw, bcx, 0.0)
    b.light(f"bar_light{idx}", x, y, zr + 260.0, 900.0, 2200.0)
    x, y = rel(scx, scy, syaw, pbx + 150.0, 0.0)
    b.light(f"pool_light{idx}", x, y, zr + 160.0, 500.0, 1800.0, (205, 230, 255))
    x, y = rel(scx, scy, syaw, dbx, 0.0)
    b.light(f"lounge_light{idx}", x, y, zr + 240.0, 400.0, 1600.0)
    bump("sites")


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start and
    only spawned at the end."""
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


def roof_class(label):
    """'real' for a real building's rooftop slab, 'towx' for a generated tower's own mesh, else None."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface."""
    if cluster["kind"] == "real":
        return roof_class(who) == "real" and who.split("_rooftop")[0] == cluster["label"].split("_rooftop")[0]
    return who.startswith("towx_" + cluster["tag"])


def host_key(cluster):
    """One bar per host building: the real building's slab prefix before '_rooftop', or the tower's block tag."""
    if cluster["kind"] == "real":
        return cluster["label"].split("_rooftop")[0]
    return "towx_" + cluster["tag"]


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample), tallest first."""
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            kind = roof_class(who)
            if kind is None:
                continue
            probe = {"kind": kind, "label": who, "tag": block_tag(who) if kind == "towx" else ""}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, kind, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "kind": kind,
                                           "tag": probe["tag"], "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        c["area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        out.append(c)
    out.sort(key=lambda c: (-c["z"], -c["area"], c["label"]))   # tallest towers first
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >= {ROOF_MIN / 100:.0f} m up)")
    for c in out[:30]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def dressed_on_roof(cluster):
    """A piece another job dressed this roof plane with (its box within the traced roof bbox, grown 12 m, at
    roof level), or None. Such a roof is already dressed, so the whole plane is skipped."""
    bb = cluster["bbox"]
    x0, x1, y0, y1 = bb[0] - 1200.0, bb[1] + 1200.0, bb[2] - 1200.0, bb[3] + 1200.0
    z0, z1 = cluster["z"] - 100.0, cluster["z"] + 900.0
    for (box, label) in DressedBox:
        if box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3] and box[4] < z1 and z0 < box[5]:
            return label
    return None


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the bar footprint (at deck height), or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d, yaw):
    """The 4 m clearance check over the bar box. For a real building's slab this is a literal
    Clearance.is_clear(). For a generated tower, only the host tower's own pieces may block (its whole-tower
    bounding box covers its own roof; hang_rooftops.py, par_rooftop_gardens.py and par_canopy_bars.py make the
    same exception) - every other actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = footprint_aabb(cx, cy, w, d, yaw)
    if cluster["kind"] == "real":
        return clear.is_clear(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN, what=""), ""
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - see hang_rooftops precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb.startswith(a) for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d, yaw):
    """Dense trace grid over the venue: every sample must land on the host roof at the one height. For towx_
    towers a ring 2 m outside it is sampled too, so same-mesh clutter (penthouse, parapet, crane base) just
    outside the rail also rejects the spot (the 4 m margin cannot see inside one mesh)."""
    pts = []
    xs = []
    x = -w / 2 + 75
    while x <= w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = -d / 2 + 75
    while y <= d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 + 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    if cluster["kind"] == "towx":
        ap = 200.0
        for i in range(9):
            t = i / 8.0
            pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
            pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
            pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
            pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=14):
    """Search centre-out inside the traced flat area for one validated bar spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = bb[0] + fw / 2, bb[1] - fw / 2
    cy0, cy1 = bb[2] + fd / 2, bb[3] - fd / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    tried = 0
    for _dist, gx, gy in cands:
        if tried >= tries:
            break
        tried += 1
        ok, _why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d, yaw)
        if not ok:
            continue
        x0, x1, y0, y1 = footprint_aabb(gx, gy, w, d, yaw)
        if dressed_near(x0, x1, y0, y1, cluster["z"]) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d, yaw)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    try:
        unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    except Exception as e:  # noqa: BLE001
        log(f"console command not run: {e}")
    load_materials()   # before destroying anything: a missing asset stops the run with the city untouched
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.clear()
    DressedBox.extend((box, who) for (box, who) in clear.boxes
                      if box is not None and who.startswith(DRESSED_PREFIXES))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")
    clusters = scan(clear)

    # keep only tall, big enough, undressed roof planes; scan() already lists them tallest first
    free = []
    dressed_skip = 0
    for c in clusters:
        bb = c["bbox"]
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < SIZES[-1][0] or min(bw, bh) < SIZES[-1][1]:
            continue
        on = dressed_on_roof(c)
        if on is not None:
            dressed_skip += 1
            log(f"  roof {c['label']} at z {c['z']:.0f} already dressed ({on}): skipped whole")
            continue
        free.append(c)
    log(f"roof planes kept for skydeck bars: {len(free)} ({dressed_skip} already dressed, skipped whole)")

    b = Batch()
    bars = 0
    used_hosts = set()
    centres = []
    for cluster in free:
        if bars >= MAX_BARS:
            break
        hk = host_key(cluster)
        if hk in used_hosts:
            continue
        bb = cluster["bbox"]
        bmx, bmy = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
        if any(math.hypot(bmx - px, bmy - py) < MIN_SEP for (px, py) in centres):
            continue
        found = None
        for (w, d) in SIZES:
            for yaw in (0.0, 90.0):
                lay, why = venue_layout(w, d)
                if lay is None:
                    log(f"  layout {w:.0f} x {d:.0f} cm rejected on {cluster['label']}: {why}")
                    break
                lay["yaw"] = yaw
                spot = try_spot(clear, cluster, w, d, yaw)
                if spot:
                    found = (w, d, lay, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated skydeck-bar spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            SKIPPED[0] += 1
            continue
        w, d, lay, gx, gy = found
        x0, x1, y0, y1 = footprint_aabb(gx, gy, w, d, lay["yaw"])
        # claim the venue box before building, so a later bar cannot overlap it
        clear.claim(x0, x1, y0, y1, cluster["z"] + 1, cluster["z"] + CHECK_H)
        vb = Batch()
        rng = random.Random(SEED + bars * 9917)
        saved_counts = dict(COUNTS)
        try:
            build_site(vb, gx, gy, cluster["z"], w, d, lay, bars + 1, NAMES[bars % len(NAMES)], rng)
        except Exception as e:  # noqa: BLE001
            log(f"skydeck bar on {cluster['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            COUNTS.clear()
            COUNTS.update(saved_counts)
            SKIPPED[0] += 1
            continue
        b.merge(vb)
        bars += 1
        used_hosts.add(hk)
        centres.append((gx, gy))
        log(f"skydeck bar {bars}: '{NAMES[(bars - 1) % len(NAMES)]}' ({w / 100:.0f} x {d / 100:.0f} m, yaw "
            f"{lay['yaw']:.0f}) on {cluster['label']} roof at ({gx:.0f},{gy:.0f},{cluster['z']:.0f}), "
            f"{(cluster['z'] - CP.G) / 100:.0f} m over the street")
    bump("bars_built", bars)

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNTS.items())) or "nothing"))
    if bars < MAX_BARS:
        log(f"WARNING: only {bars} skydeck bars validated (target {MAX_BARS} tall downtown roofs)")
    log(f"skydeck bars built: {bars} (target {MAX_BARS} tall downtown roofs)")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
