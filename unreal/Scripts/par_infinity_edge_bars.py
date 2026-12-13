"""par_infinity_edge_bars: cliff-edge infinity bars (job 818).

SWARM.md job table, row 818, word for word:
"| 818 | `par_infinity_edge_bars` | Cliff-edge infinity bars: a bar counter on a glass-edged pool that looks
straight out over the bay, loungers around it | `pebrx_` | `City/Paradise/InfinityEdgeBars` |  | open |"

SWARM.md, "### Passes on 550-592 and paradise layer 3 (593-649, Dec 13)" and "### More utopia" (the parts that
govern this job): more of Ryan's utopia rule in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds nothing or
only water, skip the spot and log it. Invented names, no people, no real brands, no browns on furniture.
Never build on Ryan's tower or inside another job's footprint; skip and log instead. Every RULES.md pass
holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!) ..."

What it builds (label prefix pebrx_, folder City/Paradise/InfinityEdgeBars; engine shapes, existing
materials and existing real palm/shrub/planter meshes only, no new assets): up to 4 cliff-edge infinity
bars on the far-coast hills facing the bay, each on a level stone podium cut into the slope:
- a 22 m x 22 m stone deck (ashlar-faced plinth, granite cap course and individual pavers with joints,
  built as strips round the open basin shaft so the water is never buried in a solid slab), a back
  parapet with a gated entrance gap and lit piers, frameless glass rails on the front and side edges;
- a 10 m x 16 m basin with a pale tiled floor, submerged entry steps, a submerged bench ledge, dark wet
  waterline bands, limestone coping on the back and sides, underwater lights (wall lenses and floor
  uplights under the surface, plus a cool point light over the water), a steel ladder, and at the front
  (+lx, downhill) edge no coping at all: the water runs to a frameless glass edge panel with a steel shoe
  and top clamp and a weir channel in the rim, so the pool edge drops away over the slope to the bay;
- THE bar: a long counter slab carried over the water on steel posts near the glass edge, three submerged
  swim-up stools facing the bay (+lx, over the infinity edge), a wading ledge for the bartender behind
  the counter, a brass foot rail, an ice bucket and glasses, a pergola over the bar (posts standing in the
  basin), and a back bar on the rear deck with three shelves of necked bottles and glow strips;
- four sun loungers facing the view (two on the back deck, one on each side deck) with side tables and an
  umbrella, round planters with a real palm at the front corners and real shrubs at the back and side
  decks, a planted bed behind the loungers, festoon strings across the pool and over the back deck,
  bollard lights, a lit invented-name sign on the back-bar panel, and warm shadowless night lights.

How it differs from the earlier hill jobs: par_cliff_pools (592) puts its pool bar at the BACK edge with
swimmers facing away from the view, and par_cliff_bars (383) has no pool at all. Here the counter stands
over the water at the glass edge and every swim-up stool faces the bay over the infinity edge.

Where (found at run time, nothing guessed in advance): the far-coast hill ring round the bay, radial
spokes every 10 deg from -32 deg (offset 5 deg from the cliff-pools 10 deg grid so venues interleave
instead of stacking) at radii 45500/53500/61500 cm (between the cliff-pool bands), facing the bay and
the city (the origin), headings within 26 deg of the ship-channel heading excluded (the shipping lane).
Every candidate must pass, in order: River Walk keep-out (rw_keepout.py) at centre and all four
footprint corners, outside the port search box (district_plan.PORT_SEARCH grown by 3 km), at least
150 m from a bar already built this run, dry traced ground at every one of 30 footprint samples, ground
falling toward the bay (back-to-front average drop 150..1050 cm, at most 750 cm across any row, at most
1050 cm anywhere under the deck), the front samples at least 200 cm below the level deck, the deck at
least 450 cm over the bay water, and a real cliff drop: ground 12 m past the front rail at least 300 cm
below the deck (or water/no ground) on at least two of three sample lines. The footprint is then checked
with city_clear.Clearance.is_clear and claimed; anything failing a test is skipped and logged.
The whole reach lies inside (or beside) city_clear's bay-water plan rectangles, so the Clearance is made
with allow_water=True (the par_cliff_bars / par_hot_springs / par_cliff_pools precedent: the shore hills
are dry land inside that rectangle). The dry-ground sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pebrx_, and nothing else.
  It never moves, rotates, rescales, re-materials, hides or deletes anything it did not make. Its
  "Removes" is nothing; it hides nothing. Materials and meshes are all loaded and checked before
  anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
  Deck heights come from traced ground only (`clear.ground`), never a guessed height; the deck top sits
  20 cm over the highest sampled ground, so its back edge is walkable from the uphill slope.
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns (bark and
  planter soil only, inside planters). Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_infinity_edge_bars.py"
Log: par_infinity_edge_bars.txt next to this script. Safe to re-run: same sites, same pieces.
Model: Muse Spark 1.3 (Meta family)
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pebrx_"
FOLDER = "City/Paradise/InfinityEdgeBars"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
BAY_HEADINGS = tuple(float(h) for h in range(-32, 177, 10))
BAY_RADII = (45500.0, 53500.0, 61500.0)
CHANNEL_EXCL = 26.0          # deg around HC excluded (12 deg cut + 10 deg falloff + margin)
PORT_BOX = (DP.PORT_SEARCH[0] - 3000.0, DP.PORT_SEARCH[1] + 3000.0,
            DP.PORT_SEARCH[2] - 3000.0, DP.PORT_SEARCH[3] + 3000.0)
MAXB = 4
MIN_SPACING = 15000.0        # cm between built bar centres

LX0, LX1 = -1300.0, 900.0    # deck footprint along the view direction (+lx faces the bay)
LYH = 1100.0                 # deck half-width along the shore (ly)
SAMPLE_LX = (-1200.0, -800.0, -400.0, 0.0, 400.0, 800.0)
SAMPLE_LY = (-1000.0, -500.0, 0.0, 500.0, 1000.0)
FOUND_BELOW = 120.0          # plinth starts this far under the lowest sampled ground
DECK_STEP = 20.0             # deck top sits this far over the highest sampled ground
FALL_MIN, FALL_MAX = 150.0, 1050.0
ROW_SPREAD_MAX = 750.0
RANGE_MAX = 1050.0
FRONT_BELOW = 200.0          # front samples at least this far under the deck
MIN_OVER_WATER = 450.0       # the deck this far over the bay water surface, at least
CHECK_TOP = 800.0            # claim/check this far over the deck (pergola posts top out under 340)

# Deck strips are built round this hole (the basin walls' outer faces, drawn 1 cm inside them so the
# plinth laps into the walls and no two faces are coplanar).
HOLE_LX0, HOLE_LX1 = -501.0, 501.0
HOLE_LY = 801.0
FLOOR_TOP = -145.0          # basin floor top, local z (deck top is local 0 in every Frame below)
WATER_BOT, WATER_TOP = -32.0, -24.0

NAMES = ["KYMAT EDGE", "NOTIA BAR", "ALMYRA POOL", "VOTANA EDGE"]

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pebrx_ actor to clean up next run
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
    """A local offset (lx forward toward the bay, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the bay), ly left, local z from the deck top (oz)."""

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


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the bay and the city (the origin)."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane and the channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    for (bx, by) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of an edge bar already built this run")
            return None
    zc = clear.ground(x, y)
    if not dry(zc):
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    all_z = list(samples.values())
    deck = max(all_z) + DECK_STEP
    back_z = [samples[(lx, ly)] for lx in SAMPLE_LX[:2] for ly in SAMPLE_LY]
    front_z = [samples[(lx, ly)] for lx in SAMPLE_LX[-2:] for ly in SAMPLE_LY]
    fall = (sum(back_z) / len(back_z)) - (sum(front_z) / len(front_z))
    if not FALL_MIN <= fall <= FALL_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): back-to-front ground fall {fall:.0f} cm is not a bay-facing slope")
        return None
    spread = max(all_z) - min(all_z)
    if spread > RANGE_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm under the deck, too uneven for one level podium")
        return None
    row_spread = 0.0
    for lx in SAMPLE_LX:
        row = [samples[(lx, ly)] for ly in SAMPLE_LY]
        row_spread = max(row_spread, max(row) - min(row))
    if row_spread > ROW_SPREAD_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {row_spread:.0f} cm across a row, the deck would twist into the hill")
        return None
    front_avg = sum(front_z) / len(front_z)
    if front_avg > deck - FRONT_BELOW:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front ground only {deck - front_avg:.0f} cm under the deck, no cliff edge")
        return None
    if deck - WATER_Z < MIN_OVER_WATER:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): deck only {deck - WATER_Z:.0f} cm over the water, not a cliff bar")
        return None
    drops = 0
    for ly in (-700.0, 0.0, 700.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= deck - 300.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": deck,
            "zlo": min(all_z) - FOUND_BELOW, "fall": fall, "spread": spread, "drops": drops}


# ------------------------------------------------------------------ small parts (local z from the deck top)
def deck_strips(ov):
    """The four deck strips (lx0, lx1, ly0, ly1) round the basin hole; ov grows the outer edge for a
    proud cap course and shrinks the hole by the same amount."""
    x0, x1, y0, y1 = LX0 - ov, LX1 + ov, -LYH - ov, LYH + ov
    h0, h1, hy = HOLE_LX0 + ov, HOLE_LX1 - ov, HOLE_LY - ov
    return [(x0, h0, y0, y1), (h1, x1, y0, y1), (h0, h1, hy, y1), (h0, h1, y0, -hy)]


def ashlar_face(f, tag, axis, fixed, direction, a0, a1, z0, z1):
    """Ashlar stone facing on a plinth face: coursed blocks (62 cm courses, ~168 cm long, joints
    showing the plinth behind) lapped 2 cm into the face and proud 3 cm of it, so the podium reads
    as built stonework up close instead of one stretched box face. axis 'x' is the front face
    (plane lx=fixed, running along ly); axis 'y' is a side face (plane ly=fixed, running along lx).
    direction is the outward sign. Returns the block count."""
    n = 0
    row = 0
    z = z0
    while z < z1 - 20.0:
        top = min(z + 62.0, z1)
        bh = min(58.0, top - z - 4.0)
        if bh >= 20.0:
            off = (row % 3) * 56.0
            a = a0 - off
            while a < a1:
                b = min(a + 168.0, a1)
                if b - a >= 36.0:
                    ac = (a + b) / 2.0
                    if axis == "x":
                        f.box(f"{tag}_ashlar", "stonelight", fixed + direction * 0.5, ac, z + 2.0, z + 2.0 + bh,
                              5.0, b - a - 3.0)
                    else:
                        f.box(f"{tag}_ashlar", "stonelight", ac, fixed + direction * 0.5, z + 2.0, z + 2.0 + bh,
                              b - a - 3.0, 5.0)
                    n += 1
                a += 168.0
        z = top
        row += 1
    return n


def build_shell(f, tag, plan):
    """Plinth, granite cap course and pavers round the open basin; back parapet and glass rails."""
    zlo_local = plan["zlo"] - plan["deck"]
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        f.box(f"{tag}_plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, zlo_local, -30.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(4.0):
        f.box(f"{tag}_cap", "granite", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, -30.0, -5.0, sx1 - sx0, sy1 - sy0)
    n_ash = ashlar_face(f, tag + "_ashf", "x", LX1, 1.0, -LYH, LYH, zlo_local, -30.0)
    for s in (1.0, -1.0):
        n_ash += ashlar_face(f, tag + "_ashs", "y", s * LYH, s, LX0, LX1, zlo_local, -30.0)
    bump("ashlar blocks", n_ash)
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        nx = max(1, int(round((sx1 - sx0) / 112.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "stonelight", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, -2.5,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 5.0)
    # Back parapet with a 400 cm gate gap, stone wall, limestone cap, lit piers flanking the gate.
    for s in (1.0, -1.0):
        ly0, ly1 = (200.0, LYH) if s > 0 else (-LYH, -200.0)
        f.box(f"{tag}_par_back", "stone", LX0 + 12.0, (ly0 + ly1) / 2.0, 0.0, 55.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, (ly0 + ly1) / 2.0, 55.0, 63.0, 32.0, ly1 - ly0)
        f.box(f"{tag}_pier", "stone", LX0 + 24.0, s * 230.0, 0.0, 190.0, 48.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 24.0, s * 230.0, 190.0, 200.0, 52.0, 64.0)
    # Glass rails: front edge full width, both sides back to the parapet (corners butt edge to edge).
    glass_rail_y(f, tag + "_rail_front", LX1 - 14.0, -LYH + 16.0, LYH - 16.0)
    for s in (1.0, -1.0):
        glass_rail_x(f, f"{tag}_rail_side", LX0 + 24.0, LX1 - 18.0, s * (LYH - 14.0))


def glass_rail_x(f, tag, lx0, lx1, ly, step=200.0):
    """Frameless glass balustrade along local x at ly: steel shoe, glass panel, dark posts, top clamp."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, 0.0, 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, 0.0, 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "glass", (lx0 + lx1) / 2.0, ly, 12.0, 105.0, abs(lx1 - lx0), 4.0)
    f.box(f"{tag}_clamp", "blackmetal", (lx0 + lx1) / 2.0, ly, 105.0, 112.0, abs(lx1 - lx0), 12.0)


def glass_rail_y(f, tag, lx, ly0, ly1, step=200.0):
    """Frameless glass balustrade along local y at lx."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, 0.0, 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, 0.0, 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, 12.0, 105.0, 4.0, abs(ly1 - ly0))
    f.box(f"{tag}_clamp", "blackmetal", lx, (ly0 + ly1) / 2.0, 105.0, 112.0, 12.0, abs(ly1 - ly0))


def build_basin(f, tag):
    """The open basin: tiled floor and walls, water slab, wet bands, coping on three sides, the glass
    infinity edge at the front, entry steps, bench ledge, ladder, underwater lights."""
    # Floor (spans under the walls to their outer faces, butted at the corners) and walls.
    f.box(f"{tag}_basin_floor", "basin", 0.0, 0.0, FLOOR_TOP - 25.0, FLOOR_TOP, 1014.0, 1614.0)
    f.box(f"{tag}_basin_wall_bk", "basin", -507.0, 0.0, FLOOR_TOP - 25.0, -2.0, 14.0, 1614.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_sd", "basin", 7.0, s * 807.0, FLOOR_TOP - 25.0, -2.0, 1000.0, 14.0)
    # Water: a slab at the surface over the light floor, so the floor, steps and underwater lights read
    # through it. Spans wall face to glass inner face.
    f.box(f"{tag}_pool_water", "water", 0.0, 0.0, WATER_BOT, WATER_TOP, 1000.0, 1600.0)
    # Dark wet bands just proud of the inside faces, crossing the waterline.
    f.box(f"{tag}_wet_bk", "wetstone", -500.0, 0.0, -28.0, -12.0, 2.0, 1600.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_sd", "wetstone", 0.0, s * 800.0, -28.0, -12.0, 1000.0, 2.0)
    # Infinity edge (+lx front): frameless glass panel in place of the front wall, steel shoe at the
    # waterline and a top clamp, then weir slots in the rim deck behind it. No coping on this side.
    f.box(f"{tag}_inf_glass", "glass", 504.0, 0.0, FLOOR_TOP - 25.0, -8.0, 8.0, 1600.0)
    f.box(f"{tag}_inf_shoe", "steel", 504.0, 0.0, -34.0, -22.0, 16.0, 1600.0)
    f.box(f"{tag}_inf_clamp", "steel", 504.0, 0.0, -12.0, -8.0, 16.0, 1600.0)
    for i in range(4):
        f.box(f"{tag}_weir_slot", "darkstone", 560.0, -600.0 + i * 400.0, -2.0, 1.0, 28.0, 300.0)
    # Coping on the back and sides, butted at the corners (side runs start at the back coping's
    # front face and end at the basin hole edge; no coping on the glass front side), 6 cm proud.
    f.box(f"{tag}_coping_bk", "limestone", -525.0, 0.0, -2.0, 6.0, 80.0, 1720.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_coping_sd", "limestone", 8.0, s * 805.0, -2.0, 6.0, 986.0, 80.0)
    # Submerged entry steps at the back wall, treads stepping down into the water off the back deck.
    for k, top in enumerate((-18.0, -52.0, -86.0, -120.0)):
        f.box(f"{tag}_pool_step", "basin", -483.0 + k * 36.0, -500.0, FLOOR_TOP, top, 36.0, 400.0)
    # Submerged bench ledge along the -ly side wall, clear of the ladder on the +ly wall.
    f.box(f"{tag}_pool_ledge", "basin", 0.0, -690.0, FLOOR_TOP, -50.0, 500.0, 200.0)
    # Underwater lights: steel-rimmed lenses on the back wall beside the steps (ly -300..300) and on
    # the +ly side wall, floor uplights.
    for ly in (-150.0, 150.0, 450.0):
        f.box(f"{tag}_uw_rim", "steel", -500.0, ly, -72.0, -60.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", -499.0, ly, -69.0, -63.0, 8.0, 28.0)
    for lx in (-200.0, 100.0):
        f.box(f"{tag}_uw_rim", "steel", lx, 800.0, -72.0, -60.0, 36.0, 6.0)
        f.box(f"{tag}_uw_lens", "coollight", lx, 799.0, -69.0, -63.0, 28.0, 8.0)
    for lx in (-200.0, 200.0):
        for ly in (-400.0, 400.0):
            f.cyl(f"{tag}_uw_floor", "coollight", lx, ly, FLOOR_TOP, FLOOR_TOP + 2.0, 10.0)
    bump("underwater lights", 3 + 2 + 4)
    # Steel ladder on the +ly side wall near the front: rails out of the water, rungs, grab rails over
    # the coping down to footed posts on the side deck.
    for lx in (260.0, 340.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx, 772.0, FLOOR_TOP - 1.0, 78.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", lx, 813.0, 78.0, 86.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", lx, 856.0, 0.0, 78.0, 2.6)
        f.cyl(f"{tag}_ladder_foot", "steel", lx, 856.0, 0.0, 3.0, 8.0)
    for z in (-110.0, -75.0, -40.0):
        f.rod(f"{tag}_ladder_rung", "steel", 300.0, 772.0, z, 80.0, 2.0, pitch=90.0)
    bump("basins")


def pergola(f, tag, cx, cy, d, post_tops):
    """Posts (lx, ly, z0, z1) in corner order, perimeter beams and open slats.
    The beams sit at the post tops (280)."""
    for (lx, ly, z0, z1) in post_tops:
        f.box(f"{tag}_post", "blackmetal", lx, ly, z0, z1, 14.0, 14.0)
    # Front (+lx) and back beams along ly; side beams butt between their inner faces.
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


def build_edge_bar(f, tag):
    """THE bar: a long counter over the water near the glass edge, swim-up stools facing the bay,
    a wading ledge for the bartender, pergola with its posts in the basin, back bar on the rear deck."""
    cy = 0.0
    # Pergola over the bar: all four posts stand in the basin on the floor (FLOOR_TOP).
    # Pergola over the bar: back posts stand in the basin on the floor, front posts stand on the
    # bartender ledge (z0 -60, its top), so no post runs through another piece.
    pergola(f, tag + "_barpg", 255.0, cy, 740.0, [
        (60.0, -370.0, FLOOR_TOP, 280.0), (60.0, 370.0, FLOOR_TOP, 280.0),
        (450.0, -370.0, -60.0, 280.0), (450.0, 370.0, -60.0, 280.0)])
    # Counter cabinet over the water on steel posts from the basin floor; high top for the guests.
    f.box(f"{tag}_bar_cab", "blackmetal", 250.0, cy, 24.0, 98.0, 100.0, 1200.0)
    f.box(f"{tag}_bar_cabpanel", "stonelight", 295.0, cy, 36.0, 86.0, 14.0, 1140.0)
    f.box(f"{tag}_bar_top", "stonelight", 250.0, cy, 98.0, 106.0, 220.0, 1300.0)
    f.box(f"{tag}_bar_edgestrip", "bulb", 363.0, cy, 98.0, 104.0, 6.0, 1200.0)
    for ly in (-550.0, -275.0, 0.0, 275.0, 550.0):
        f.cyl(f"{tag}_bar_post", "steel", 250.0, ly, FLOOR_TOP, 24.0, 6.0)
    # Bartender wading ledge behind the counter (between the counter and the glass edge).
    f.box(f"{tag}_tend_ledge", "basin", 420.0, cy, FLOOR_TOP, -60.0, 140.0, 1100.0)
    # Foot rail in the water on the swimmer side, tied back to the counter posts with short arms
    # that stop clear of the basin floor.
    f.rod(f"{tag}_footrail", "brass", 120.0, cy, -70.0, 1100.0, 3.0, roll=90.0)
    for ly in (-500.0, 500.0):
        f.rod(f"{tag}_footrail_arm", "brass", 160.0, ly, -70.0, 90.0, 2.2, pitch=90.0)
    # Submerged swim-up stools facing the bay (+lx): base disc on the floor, post, foot disc, seat.
    for ly in (-300.0, 0.0, 300.0):
        f.cyl(f"{tag}_swim_base", "steel", 40.0, ly, FLOOR_TOP, FLOOR_TOP + 7.0, 18.0)
        f.cyl(f"{tag}_swim_post", "steel", 40.0, ly, FLOOR_TOP + 7.0, -38.0, 4.0)
        f.cyl(f"{tag}_swim_foot", "steel", 40.0, ly, -92.0, -88.0, 22.0)
        f.cyl(f"{tag}_swim_seat", "navy", 40.0, ly, -38.0, -30.0, 26.0)
    bump("swim-up stools", 3)
    # Drinks on the counter: bottles at the back of the high top, ice bucket and glasses.
    for ly in (-450.0, -300.0, 300.0, 450.0):
        f.cyl(f"{tag}_ctop_bottle", "bottle", 175.0, ly, 106.0, 133.0, 5.0)
        f.cyl(f"{tag}_ctop_neck", "bottle", 175.0, ly, 133.0, 141.0, 2.0)
    f.cyl(f"{tag}_ice_bucket", "steel", 250.0, -520.0, 106.0, 126.0, 16.0)
    f.cyl(f"{tag}_ice_rim", "steel", 250.0, -520.0, 122.0, 128.0, 17.5)
    for ly in (490.0, 540.0):
        f.cyl(f"{tag}_drink", "warm", 250.0, ly, 106.0, 116.0, 4.0)
    # Back bar on the rear deck against the parapet: dark panel on pilasters, three shelves with
    # necked bottles, glow strips under the shelves. The lit name sits on the panel facing the pool.
    f.box(f"{tag}_bb_panel", "darkstone", -1250.0, cy, 0.0, 275.0, 8.0, 900.0)
    for ly in (-440.0, 440.0):
        f.box(f"{tag}_bb_pilaster", "blackmetal", -1248.0, ly, 0.0, 275.0, 12.0, 12.0)
    for z in (60.0, 110.0, 160.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1226.0, cy, z, z + 5.0, 40.0, 800.0)
        f.box(f"{tag}_bb_strip", "bulb", -1209.0, cy, z - 6.0, z, 4.0, 740.0)
        for j in range(12):
            ly = -407.5 + j * 74.0
            f.cyl(f"{tag}_bb_bottle", "bottle", -1226.0, ly, z + 5.0, z + 32.0, 5.0)
            f.cyl(f"{tag}_bb_neck", "bottle", -1226.0, ly, z + 32.0, z + 40.0, 2.0)
    f.box(f"{tag}_bb_topglow", "glow", -1246.0, cy, 262.0, 268.0, 4.0, 800.0)
    bump("edge bars")


def lounger(f, tag, lx, ly, ztop, yaw=0.0, mk="cream"):
    """A sun lounger facing local +x turned yaw: black frame and legs, fabric cushion, hinged raised
    back at -x (pitch negative lowers the +x end, so the -x end stands high), folded towel on the seat."""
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
    """A long low stone planter behind the loungers: four walls (hollow, so the soil shows), soil
    below the rim, real shrubs along it."""
    w_lx = 120.0
    f.box(f"{tag}_wall_f", "planter", lx, ly + length_ly / 2.0 - 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    f.box(f"{tag}_wall_b", "planter", lx, ly - length_ly / 2.0 - 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_s", "planter", lx + s * (w_lx / 2.0 - 6.0), ly, ztop, ztop + 50.0, 12.0, length_ly - 24.0)
    f.box(f"{tag}_soil", "soil", lx, ly, ztop + 36.0, ztop + 44.0, w_lx - 24.0, length_ly - 24.0)
    for i, off in enumerate((-300.0, -150.0, 0.0, 150.0, 300.0)):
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


def build_bar_site(b, tag, plan, name):
    """Queue one whole cliff-edge infinity bar for a passed candidate. Nothing is spawned until flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["deck"], plan["yaw"])
    build_shell(f, tag, plan)
    build_basin(f, tag)
    build_edge_bar(f, tag)
    # Loungers facing the view over the pool: two on the back deck, one on each side deck turned to
    # face the water; side tables and an umbrella with the back pair.
    lounger(f, f"{tag}_lgr0", -950.0, -350.0, 0.0, mk="cream")
    lounger(f, f"{tag}_lgr1", -950.0, 350.0, 0.0, mk="navy")
    lounger(f, f"{tag}_lgr2", -100.0, -950.0, 0.0, yaw=90.0, mk="cream")
    lounger(f, f"{tag}_lgr3", -100.0, 950.0, 0.0, yaw=-90.0, mk="cream")
    umbrella(f, tag + "_umb", -950.0, 0.0, 0.0, "cream")
    side_table(f, tag + "_st1", -950.0, 175.0, 0.0)
    f.box(f"{tag}_towels", "cream", -950.0, 175.0, 46.0, 56.0, 36.0, 28.0)
    # Planting: bed behind the back loungers, round shrub planters at the back corners and mid side
    # decks, palm planters at the front corners inside the rails.
    planter_bed(f, tag + "_bed", -1180.0, 0.0, 0.0, 800.0)
    shrub_planter(f, tag + "_pbk_l", -1150.0, -950.0, 0.0, big=True)
    shrub_planter(f, tag + "_pbk_r", -1150.0, 950.0, 0.0, big=True)
    shrub_planter(f, tag + "_psd_l", -800.0, -950.0, 0.0)
    shrub_planter(f, tag + "_psd_r", -800.0, 950.0, 0.0)
    palm_planter(f, tag + "_pf_l", 750.0, -900.0, 0.0)
    palm_planter(f, tag + "_pf_r", 750.0, 900.0, 0.0)
    # Bollards at the gate and the front corners; festoon across the pool and over the back deck.
    bollard(f, tag + "_bol_g1", -1080.0, -180.0, 0.0)
    bollard(f, tag + "_bol_g2", -1080.0, 180.0, 0.0)
    bollard(f, tag + "_bol_f1", 860.0, -1045.0, 0.0)
    bollard(f, tag + "_bol_f2", 860.0, 1045.0, 0.0)
    festoon_pole(f, tag + "_fp1", 620.0, -990.0, 0.0)
    festoon_pole(f, tag + "_fp2", 620.0, 990.0, 0.0)
    festoon(f, tag + "_fest_pool", (620.0, -990.0, 330.0), (620.0, 990.0, 330.0))
    festoon_pole(f, tag + "_fp3", -700.0, 1030.0, 0.0, h=320.0)
    festoon(f, tag + "_fest_deck", (-1180.0, -370.0, 272.0), (-700.0, 1030.0, 320.0))
    # Lit invented name on the back-bar panel, facing the deck and pool (+lx), clear of the top shelf.
    f.text(tag + "_sign", name, -1244.0, 0.0, 238.0, 36.0, (255, 214, 160))
    # Night lights: cool over the water (the underwater lenses' glow), warm at the bar and loungers.
    f.light(f"{tag}_water_light", 250.0, 0.0, 120.0, 600.0, 1800.0, (205, 230, 255))
    f.light(f"{tag}_bar_light", 250.0, 0.0, 250.0, 900.0, 2400.0)
    f.light(f"{tag}_deck_light", -950.0, 0.0, 280.0, 450.0, 2000.0)
    bump("edge bars built")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangles, so allow_water=True (the
    # par_cliff_bars / par_hot_springs / par_cliff_pools precedent). Sites still need dry traced
    # ground at every sample and a real cliff drop; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    cands = bay_candidates()
    log(f"candidates: {len(cands)} bay-facing sites (headings every 10 deg x {len(BAY_RADII)} radii, channel headings excluded)")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"e{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = plan["zlo"], plan["deck"] + CHECK_TOP
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} edge bar ({cand[3]})"):
            continue
        build_bar_site(b, tag, plan, name)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("built bars")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; deck {plan['deck']:.0f}, {plan['deck'] - WATER_Z:.0f} cm over the water, "
            f"ground fall {plan['fall']:.0f} cm, range {plan['spread']:.0f} cm, {plan['drops']}/3 cliff lines)")

    b.flush()
    log(f"done: {built} cliff-edge infinity bars, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_INFINITY_EDGE_BARS DONE")
