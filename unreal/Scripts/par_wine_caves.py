"""par_wine_caves: Wine caves in the hillsides (job 787).

SWARM.md job table, row 787, word for word:
"| 787 | `par_wine_caves` | Wine caves in the hillsides: arched stone cellars with tasting tables and a terrace outside | `pwcvx_` | `City/Paradise/WineCaves` |  | open |"

SWARM.md, "### Passes on 712-751 and paradise layer 7 (759-796, Dec 13)" (the section that governs
this job), word for word (the part that governs 777-796): "759-776 are photoreal passes on done scripts,
all written by Muse models, so SubQ Savant or Quinn take them, never a Muse worker. 777-796 are add-only
hangouts for every family, with the same rules as 739-758: own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
The rideable ones (778 lazy canal tubes, 779 bioluminescent bay, 784 rope courses, 790 harbor swim baths,
792 rooftop mini golf) must be usable by the user. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pwcvx_, folder City/Paradise/WineCaves; engine shapes and existing materials
only, no new assets): up to 2 wine-cave sites, one per qualifying outskirts block. Each site is three
parallel barrel-vaulted cellar bays behind one stone entrance facade, cut into a stepped hillside platform,
with a tasting terrace outside the mouths:
- facade: coursed stone piers in two courses round three true arched openings (a wide central arch and two
  narrower side arches, all crowning at the same height), radial voussoir arch stones with granite
  keystones proud of the face, dark jamb linings, limestone quoins wrapping the outer corners, a stone
  header course and coping carrying the lit invented name and two planted header boxes, dark lining
  panels inside the openings, wall lanterns flanking the central arch, stepped wing retaining walls
  running back into the hill from the facade corners;
- cellars: each bay has its own shallow barrel vault on a parabola with stone ribs proud of the lining,
  stone partition and side walls with skirting, bottle racks with four shelves of standing bottles along
  both walls, two pyramid stacks of lying barrels (steel hoops, pale end discs on cradle beams) against
  the back wall, and one long communal tasting table down the middle with benches, a navy runner, place
  settings, bottles, glasses and candles; granite tile floor;
- rock shell: one outer rock-face vault over all three bays with eave skirts, ridge boulders and shrubs
  tucked into the shell, and a rock annex behind the back wall, so the cave reads as cut into the hill;
- terrace outside: the mouths open onto a paved terrace at cave-floor level - two long tasting tables
  with benches and umbrellas, two round parasol tables with chairs, two barrel tables flanking the
  central arch, shrub planters along the side parapets, festoon lights on dark poles, and two small
  olive trees in planters at the front corners;
- below the terrace: a stone retaining edge with a capped parapet and a central stair (treads and cheek
  walls) down to a lower planted band with two vine rows on soil strips, a stepping-slab path up the
  stair line, and olive trees flanking the path.
Barrels are dark-stained stave drums in dark metal with steel hoops (the shape reads as barrels, with no
browns anywhere). Point lights cast no shadows; there are four per site (one per bay, one over the terrace).

Where (found at run time, nothing guessed in advance):
- Blocks of the outskirts districts in `outskirts_plan.district_blocks` order: hillside first (the actual
  hills), then west, southwest, northwest, north, south, wellness, gardens, oldtown, sports, techpark.
  `Clearance` skips every built block, so ground already built on by the hillside, vineyard and hangout
  jobs is never touched.
- For each block the downhill direction is measured, not assumed: ground averaged at 18 m east, west,
  north and south of the block centre picks the facing (local +lx runs downhill and out of the cave mouths,
  +ly runs along the contour). The footprint (56 m downhill x 54 m along the contour) stays inside the
  block's EDGE_KEEP interior (60 m x 60 m).
- A block qualifies only if traced ground is dry land at every sample (77 samples under the cave and
  terrace platform, 28 under the lower band, plus the direction samples), the ground varies at most
  9 m under the level cave-and-terrace platform (one floor, on stone foundations that run down past the
  lowest traced ground), and the lower band's cap top sits 120..650 cm under the cave floor (a retaining
  edge a short stone stair can climb). A quick `blocked_by` probe at the centre, then the full
  `Clearance.is_clear` on the whole footprint box, must both pass - that is what keeps a built villa, an
  earlier paradise or hangout piece untouched - and the centre and footprint corners must sit outside the
  River Walk keep-out (`rw_keepout.py`, a safety belt; these blocks are far west of it). Anything failing
  a test is skipped and logged, and the search moves to the next block. At most 2 sites are built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pwcvx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Floor heights come from traced ground only (`clear.ground`), never a guessed height.
  Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_wine_caves.py"
Log: par_wine_caves.txt next to this script.
Model: Muse Ember 1.1 Free
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402 -- import-safe (plan constants only)
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pwcvx_"
FOLDER = "City/Paradise/WineCaves"

WATER_Z = -3750.0
MAXB = 2
DISTRICT_ORDER = ("hillside", "west", "southwest", "northwest", "north", "south",
                  "wellness", "gardens", "oldtown", "sports", "techpark")

LX0, LX1 = -2800.0, 2800.0      # footprint downhill (+lx, out of the mouths) and uphill, cm
LYH = 2700.0                    # footprint half-width along the contour (+ly)
SAMPLE_LX_UP = (-2600.0, -2200.0, -1800.0, -1400.0, -1000.0, -600.0, -200.0, 300.0, 800.0, 1300.0, 1600.0)
SAMPLE_LX_LO = (1900.0, 2200.0, 2500.0, 2750.0)
SAMPLE_LY = (-2400.0, -1600.0, -800.0, 0.0, 800.0, 1600.0, 2400.0)
FOUND_BELOW = 100.0             # foundations start this far under the lowest sampled ground
UPPER_SPREAD_MAX = 900.0        # allowed ground variation under the level cave-and-terrace platform, cm
DROP_MIN, DROP_MAX = 120.0, 650.0   # cave floor over the lower band's cap top, cm (a stair-able retaining edge)

# Cave local frame (lx out of the mouths, ly along the contour, z relative to the cave floor):
CAVE_BACK = -2500.0             # inner face of the back wall
BACK_OUT = -2680.0              # outer face of the back wall
MOUTH = -400.0                  # inner face of the entrance facade
FACADE_FRONT = -230.0           # outer face of the entrance facade
FACADE_CX = (MOUTH + FACADE_FRONT) / 2.0
TERR_FRONT = 1700.0             # terrace front retaining edge
CAVE_LY = 2320.0                # inner faces of the outer side walls
WALL_OUT = 2540.0               # outer faces of the outer side walls
PART_LY = 775.0                 # partition wall centres (thickness 70: faces at 740 and 810)
FACADE_LY = 2620.0              # facade half width
# (centre ly, opening radius, springing height rel. floor); every arch crowns at z 530.
ARCHES = ((-1540.0, 260.0, 270.0), (0.0, 330.0, 200.0), (1540.0, 260.0, 270.0))
ARCH_CROWN = 530.0
VAULT_SPRING = 340.0            # interior barrel-vault springing height over the floor
VAULT_RISE = 170.0              # crown is SPRING + RISE = 510
BAYS = ((-1565.0, 755.0), (0.0, 740.0), (1565.0, 755.0))   # (centre ly, half interior width) per bay

NAMES = ["CAVA VITE", "BORGO VINO", "VELLA CANTINA"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A missing one
# stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonelight": "/Game/City/Storefronts/M_SF_StoneLight",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "darkstone": "/Game/City/RealBuildings/M_RB_DarkStone",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "rockface": "/Game/Bay/MI_Bay_Rock",
    "rockdark": "/Game/Bay/M_Bay_Coast",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "blackmetal": "/Game/City/Storefronts/M_SF_BlackMetal",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "navy": "/Game/City/Storefronts/M_SF_PlasterNavy",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "umbnavy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "leafb": "/Game/City/StreetLife/M_Lifex_LeafA",
    "vine": "/Game/City/StreetLife/M_Lifex_LeafB",
    "bark": "/Game/City/StreetLife/M_Lifex_Bark",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "candle": "/Game/City/StreetLife/M_Lifex_Candle",
}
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
    """Existing materials only; anything missing stops the run before any destroy."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required material missing ({key}): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material failed to load ({key}): {path}")
        M[key] = mat
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwcvx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue.
    NOTE: box/cyl/ell all take centre z plus full sizes; frames convert z0..z1 to centres."""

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwcvx_ actor to clean up next run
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwcvx_ actor to clean up next run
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


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward out of the mouths, ly left) on an object at (ox, oy) turned yaw,
    in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, out of the cave), ly left, oz the cave floor top (absolute z).
    Parts take z0..z1 as heights relative to oz (negative buries below the floor)."""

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
        """A cylinder centred at (lx, ly, zc rel. floor); pitch 90 lays it along local x, roll 90 along local y."""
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

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz, self.yaw + yaw)


def vault_z(off, half):
    """Interior barrel-vault underside centreline height at an offset from a bay centre (parabola)."""
    t = max(-1.0, min(1.0, off / half))
    return VAULT_SPRING + VAULT_RISE * (1.0 - t * t)


def outer_z(ly):
    """Outer rock-shell centreline height over the whole cave width (crown 620, edges 445)."""
    t = max(-1.0, min(1.0, ly / 2660.0))
    return 445.0 + 175.0 * (1.0 - t * t)


# ------------------------------------------------------------------ site search
def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def downhill_yaw(clear, cx, cy):
    """The cardinal heading (0 east, 90 north, 180 west, 270 south) with the lowest sampled ground at 18 m
    out, averaged over three points each side. Returns (yaw, centre_z) or (None, None)."""
    zc = clear.ground(cx, cy)
    if not dry(zc):
        return None, None
    best = None
    for yaw, (dx, dy) in ((0.0, (1.0, 0.0)), (90.0, (0.0, 1.0)), (180.0, (-1.0, 0.0)), (270.0, (0.0, -1.0))):
        px, py = -dy, dx                    # perpendicular, for the side samples
        zs = []
        for off in (-1000.0, 0.0, 1000.0):
            z = clear.ground(cx + dx * 1800.0 + px * off, cy + dy * 1800.0 + py * off)
            if not dry(z):
                zs = None
                break
            zs.append(z)
        if zs is None:
            continue
        avg = sum(zs) / len(zs)
        if best is None or avg < best[0]:
            best = (avg, yaw)
    if best is None:
        return None, None
    return best[1], zc


def evaluate(clear, block):
    """Full site test for one outskirts block. Returns a plan dict, or None (the skip reason is logged)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw, zc = downhill_yaw(clear, cx, cy)
    if yaw is None:
        log(f"skip {block}: no dry ground at the centre or on a downhill sample")
        return None
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (px, py) in [(cx, cy)] + corners:
        if RWK.rw_keepout(px, py):
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    # Quick probe before the 105 band traces: a built block usually blocks its own centre box.
    hx = (abs(math.cos(math.radians(yaw))) * (LX1 - LX0) + abs(math.sin(math.radians(yaw))) * 2 * LYH) / 2.0
    hy = (abs(math.sin(math.radians(yaw))) * (LX1 - LX0) + abs(math.cos(math.radians(yaw))) * 2 * LYH) / 2.0
    why = clear.blocked_by(cx - hx, cx + hx, cy - hy, cy + hy, zc - 300.0, zc + 1500.0)
    if why is not None:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): blocked by {why}")
        return None
    # Footprint samples: dry land everywhere, level enough under the one cave-and-terrace floor, and a
    # lower band a stair-able drop under that floor, so the platforms stand out of the slope, never buried.
    up_zs, lo_zs, misses = [], [], 0
    for lx in SAMPLE_LX_UP:
        for ly in SAMPLE_LY:
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                up_zs.append(z)
    for lx in SAMPLE_LX_LO:
        for ly in SAMPLE_LY:
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                lo_zs.append(z)
    n_up = len(SAMPLE_LX_UP) * len(SAMPLE_LY)
    if misses:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): {misses}/{n_up + len(SAMPLE_LX_LO) * len(SAMPLE_LY)} "
            f"samples water or no ground")
        return None
    floor = max(up_zs) + 40.0       # cave floor: 40 cm over the highest traced ground under it
    spread = max(up_zs) - min(up_zs)
    if spread > UPPER_SPREAD_MAX:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): ground varies {spread:.0f} cm under the cave and "
            f"terrace platform, too steep for one floor")
        return None
    lower_top = max(lo_zs) + 20.0   # lower band cap top: 20 cm over its highest traced ground
    drop = floor - lower_top
    if not DROP_MIN <= drop <= DROP_MAX:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): lower band sits {drop:.0f} cm under the cave floor, "
            f"need {DROP_MIN:.0f}..{DROP_MAX:.0f} for a walkable retaining stair")
        return None
    zlo = min(up_zs + lo_zs) - FOUND_BELOW
    return {"block": block, "x": cx, "y": cy, "yaw": yaw, "F": floor,
            "found_rel": zlo - floor, "lower_rel": lower_top - floor, "zlo": zlo}


# ------------------------------------------------------------------ small parts (z rel. floor)
def candle(f, lx, ly, zbase, h=14.0, r=4.0):
    """A candle in a brass holder: wax body and an emissive flame (no real light per candle)."""
    f.cyl("cnd_holder", "brass", lx, ly, zbase, zbase + 2.5, r * 1.5)
    f.cyl("cnd_wax", "candle", lx, ly, zbase + 2.5, zbase + 2.5 + h, r)
    f.ell("cnd_flame", "bulb", lx, ly, zbase + h + 6.5, 2.2, 2.2, 4.5)
    bump("candles")


def bottle(f, lx, ly, z0):
    """A wine bottle standing on z0: dark body and a short neck."""
    f.cyl("btl_body", "bottle", lx, ly, z0, z0 + 26.0, 6.0)
    f.cyl("btl_neck", "bottle", lx, ly, z0 + 26.0, z0 + 37.0, 2.2)
    bump("bottles")


def glass(f, lx, ly, z0):
    """A small wine glass standing on z0."""
    f.cyl("gls_cup", "glass", lx, ly, z0 + 3.0, z0 + 11.0, 3.2)
    f.cyl("gls_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)


def barrel_upright(f, tag, lx, ly, z0, as_table=False):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    three steel hoops at the joints, and a dark lid. As a table it carries a stone top disc instead."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(f"{tag}_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    f.cyl(f"{tag}_hoop_a", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 28.0)
    f.cyl(f"{tag}_hoop_b", "steel", lx, ly, z0 + 65.0, z0 + 71.0, 28.0)
    f.cyl(f"{tag}_hoop_c", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    if as_table:
        f.cyl(f"{tag}_tabletop", "stonelight", lx, ly, z0 + 85.0, z0 + 92.0, 48.0)
    else:
        f.cyl(f"{tag}_lid", "blackmetal", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
    bump("barrels")


def barrel_lying(f, tag, lx, ly, zc):
    """A barrel lying on its side, axis along local x (its end disc faces the mouth): dark drum,
    three steel hoops and a pale end disc."""
    f.rod(f"{tag}_body", "darkmetal", lx, ly, zc, 95.0, 30.0, pitch=90.0)
    for dx in (-32.0, 0.0, 32.0):
        f.rod(f"{tag}_hoop", "steel", lx + dx, ly, zc, 7.0, 32.0, pitch=90.0)
    f.rod(f"{tag}_end", "stonelight", lx + 48.0, ly, zc, 5.0, 24.0, pitch=90.0)
    bump("lying barrels")


def barrel_stack(f, tag, lx, ly):
    """A pyramid stack of lying barrels on cradle beams against the back wall: two below, one on top."""
    for dy in (-36.0, 36.0):
        f.box(f"{tag}_beam", "blackmetal", lx, ly + dy, 0.0, 10.0, 130.0, 14.0)
    for dy in (-36.0, 36.0):
        barrel_lying(f, tag, lx, ly + dy, 40.0)
    barrel_lying(f, tag, lx, ly, 88.0)


def bottle_rack(f, tag, face_ly, into):
    """Four shelves of standing bottles along a cellar wall. face_ly is the wall face, into the bay
    direction (+1/-1 in ly). Uprights carry the shelves; bottles stand on every shelf."""
    ly_c = face_ly + into * 17.0
    for lx in (-2320.0, -1720.0, -1120.0, -520.0):
        f.box(f"{tag}_upright", "blackmetal", lx, ly_c, 0.0, 246.0, 8.0, 34.0)
    for zb in (45.0, 105.0, 165.0, 225.0):
        f.box(f"{tag}_shelf", "darkmetal", -1450.0, ly_c, zb, zb + 6.0, 1880.0, 32.0)
        for k in range(16):
            bottle(f, -2300.0 + k * 113.0, ly_c, zb + 6.0)
    bump("bottle racks")


def tasting_table(f, tag, bc):
    """A long communal tasting table down a bay centre (along lx) with benches both sides, a navy
    runner, plate settings, bottles, glasses and candles."""
    f.box(f"{tag}_top", "stonelight", -1450.0, bc, 72.0, 80.0, 1500.0, 105.0)
    f.box(f"{tag}_runner", "navy", -1450.0, bc, 80.0, 82.0, 1400.0, 34.0)
    for dx in (-650.0, 650.0):
        for dy in (-38.0, 38.0):
            f.box(f"{tag}_leg", "blackmetal", -1450.0 + dx, bc + dy, 0.0, 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        by = bc + s * 100.0
        f.box(f"{tag}_bench", "cream", -1450.0, by, 44.0, 52.0, 1400.0, 40.0)
        f.box(f"{tag}_benchpad", "navy", -1450.0, by, 52.0, 58.0, 1320.0, 34.0)
        for dx in (-600.0, 600.0):
            f.box(f"{tag}_bleg", "blackmetal", -1450.0 + dx, by, 0.0, 44.0, 8.0, 34.0)
    for dx in (-600.0, -200.0, 200.0, 600.0):
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_plate", "limestone", -1450.0 + dx, bc + s * 30.0, 80.0, 82.5, 11.0)
            glass(f, -1450.0 + dx - 22.0, bc + s * 34.0, 80.0)
    for dx in (-450.0, 0.0, 450.0):
        bottle(f, -1450.0 + dx, bc, 82.0)
    for dx in (-225.0, 225.0):
        candle(f, -1450.0 + dx, bc, 82.0, h=13.0, r=3.6)
    bump("tasting tables")


def planter_shrub(f, tag, lx, ly, z0, along_x=False):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub.
    along_x turns the long axis (site sy) to run along site lx."""
    if along_x:
        g = f.sub(lx, ly, 90.0)
        planter_shrub(g, tag, 0.0, 0.0, z0)
        return
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


def small_olive(f, tag, lx, ly, z0, s=1.0):
    """A small olive tree: bark trunk, two leaning limbs, silvery-green canopy clusters."""
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0, z0 + 170.0 * s, 9.0 * s)
    f.rod(f"{tag}_limb", "bark", lx + 28.0 * s, ly + 18.0 * s, z0 + 185.0 * s, 80.0 * s, 5.0 * s,
          yaw=30.0, pitch=42.0)
    f.rod(f"{tag}_limb", "bark", lx - 26.0 * s, ly - 20.0 * s, z0 + 182.0 * s, 76.0 * s, 5.0 * s,
          yaw=-140.0, pitch=45.0)
    f.ell(f"{tag}_can_a", "leafb", lx, ly, z0 + 245.0 * s, 105.0 * s, 95.0 * s, 62.0 * s)
    f.ell(f"{tag}_can_b", "leaf", lx + 52.0 * s, ly - 30.0 * s, z0 + 218.0 * s, 62.0 * s, 55.0 * s, 42.0 * s)
    f.ell(f"{tag}_can_c", "leaf", lx - 48.0 * s, ly + 34.0 * s, z0 + 224.0 * s, 58.0 * s, 52.0 * s, 40.0 * s)
    bump("olive trees")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A terrace umbrella standing beside a table: pole, flattened canopy and a steel finial."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 240.0, 3.5)
    f.cyl(f"{tag}_base", "blackmetal", lx, ly, ztop, ztop + 7.0, 22.0)
    f.ell(f"{tag}_canopy", mk, lx, ly, ztop + 241.0, 185.0, 185.0, 24.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 263.0, ztop + 275.0, 4.0)
    bump("umbrellas")


def terrace_long_table(f, tag, lx, ly, mk):
    """A long tasting table on the terrace pointing out to the view (along lx), benches both sides,
    settings, bottles, candles, and an umbrella at its uphill end."""
    f.box(f"{tag}_top", "stonelight", lx, ly, 72.0, 80.0, 340.0, 95.0)
    f.box(f"{tag}_runner", "navy", lx, ly, 80.0, 82.0, 300.0, 30.0)
    for dx in (-140.0, 140.0):
        for dy in (-34.0, 34.0):
            f.box(f"{tag}_leg", "blackmetal", lx + dx, ly + dy, 0.0, 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        by = ly + s * 88.0
        f.box(f"{tag}_bench", "cream", lx, by, 44.0, 52.0, 320.0, 40.0)
        f.box(f"{tag}_benchpad", "navy", lx, by, 52.0, 58.0, 290.0, 34.0)
        for dx in (-130.0, 130.0):
            f.box(f"{tag}_bleg", "blackmetal", lx + dx, by, 0.0, 44.0, 34.0, 8.0)
    for dx in (-110.0, 0.0, 110.0):
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_plate", "limestone", lx + dx, ly + s * 28.0, 80.0, 82.5, 11.0)
            glass(f, lx + dx - 20.0, ly + s * 32.0, 80.0)
    bottle(f, lx - 60.0, ly, 82.0)
    bottle(f, lx + 60.0, ly, 82.0)
    candle(f, lx, ly, 82.0, h=13.0, r=3.6)
    umbrella(f, f"{tag}_umb", lx - 250.0, ly, 0.0, mk)
    bump("terrace long tables")


def terrace_round_table(f, tag, lx, ly, mk):
    """A round stone parasol table on the terrace with four chairs facing it."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, 70.0, 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, 0.0, 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 6.0, 30.0)
    for (px, py) in ((36.0, 0.0), (-36.0, 0.0), (0.0, 36.0), (0.0, -36.0)):
        f.cyl(f"{tag}_plate", "limestone", lx + px, ly + py, 76.0, 78.5, 11.0)
    bottle(f, lx + 14.0, ly + 14.0, 76.0)
    glass(f, lx - 18.0, ly - 10.0, 76.0)
    candle(f, lx - 12.0, ly + 20.0, 76.0, h=11.0, r=3.4)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, 42.0, 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, 42.0, 96.0, 6.0, 46.0)
        g.box(f"{tag}_backpad", "navy", 121.0, 0.0, 56.0, 88.0, 4.0, 38.0)
        for sx in (86.0, 120.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, 0.0, 42.0, 4.0, 4.0)
    umbrella(f, f"{tag}_umb", lx, ly, 0.0, mk)
    bump("terrace round tables")


def festoon(f, tag, corners, ztop=0.0):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 320.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 320.0, ztop + 328.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 320.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def vine_row(f, tag, lx, z0, rng):
    """One trellis row along the contour (site ly) on a soil strip at site lx, standing on z0.
    A gap is left at the central stair path (|ly| < 380) so the path stays walkable."""
    g = f.sub(lx, 0.0, 90.0)            # sub-frame +x runs along the site's ly (the contour)
    length = 4800.0
    for k in range(17):
        px = -length / 2.0 + k * 300.0
        if abs(px) < 380.0:
            continue
        g.box(f"{tag}_post", "blackmetal", px, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # gate posts carry the wire ends at the path gap
        g.box(f"{tag}_post", "blackmetal", s * 395.0, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # two wire lines, broken at the path gap
        seg_c = s * (380.0 + (length / 2.0 - 380.0) / 2.0)
        seg_l = length / 2.0 - 380.0
        g.rod(f"{tag}_wire", "blackmetal", seg_c, 0.0, z0 + 150.0, seg_l, 1.6, pitch=90.0)
        g.rod(f"{tag}_wire", "blackmetal", seg_c, 0.0, z0 + 185.0, seg_l, 1.6, pitch=90.0)
    for k in range(17):                 # vine trunks, offset from the posts
        px = -length / 2.0 + 120.0 + k * 300.0
        if px > length / 2.0 or abs(px) < 380.0:
            continue
        g.cyl(f"{tag}_trunk", "bark", px, 0.0, z0, z0 + 70.0, 4.0)
    m = int(length / 90.0)
    for k in range(m):
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 380.0:
            continue
        mk = ("vine", "leaf", "leafb")[rng.randrange(3)]
        g.ell(f"{tag}_leaf", mk, px + rng.uniform(-18.0, 18.0), rng.uniform(-30.0, 30.0),
              z0 + rng.uniform(90.0, 185.0), rng.uniform(36.0, 58.0), rng.uniform(30.0, 50.0),
              rng.uniform(34.0, 52.0))
    bump("vine rows")


def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central gap from the terrace surface down into the lower band."""
    drop = z_hi - z_lo
    if drop < 40.0:
        return
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 30.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "granite", lx, 0.0, z_lo, top, run, 440.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * 232.0, z_lo, top + 30.0, run, 24.0)


# ------------------------------------------------------------------ shell: platforms, walls, vaults, facade
def build_platforms(f, plan):
    """Upper cave-and-terrace platform and the lower planted band: stone foundations from under the
    lowest traced ground, concrete slabs, granite caps, and paver/tile surfaces at the finished levels.
    Returns the lower band's surface height (relative to the cave floor)."""
    found = plan["found_rel"]
    lower = plan["lower_rel"]
    # Upper platform: cave (lx BACK_OUT..FACADE_FRONT) and terrace (FACADE_FRONT..TERR_FRONT) share one floor.
    ucx = (BACK_OUT + TERR_FRONT) / 2.0
    udep = TERR_FRONT - BACK_OUT
    f.box("found_up", "stone", ucx, 0.0, found, -35.0, udep, 2 * LYH)
    f.box("slab_up", "concrete", ucx, 0.0, -35.0, -5.0, udep, 2 * LYH)
    f.box("cap_up", "granite", ucx, 0.0, -5.0, 0.0, udep, 2 * LYH)
    # Cave floor: granite tiles with 3 cm joints (top at floor level 0).
    nx, ny = 6, 14
    for i in range(nx):
        for j in range(ny):
            f.boxc("cave_tile", "granite", BACK_OUT + (i + 0.5) * (MOUTH - BACK_OUT) / nx,
                   -CAVE_LY + (j + 0.5) * 2 * CAVE_LY / ny, -2.5,
                   (MOUTH - BACK_OUT) / nx - 3.0, 2 * CAVE_LY / ny - 3.0, 5.0)
    # Terrace: large stone pavers with 3 cm joints (top at floor level 0).
    nx, ny = 6, 16
    for i in range(nx):
        for j in range(ny):
            f.boxc("terr_paver", "stonelight", FACADE_FRONT + (i + 0.5) * (TERR_FRONT - FACADE_FRONT) / nx,
                   -FACADE_LY + (j + 0.5) * 2 * FACADE_LY / ny, -2.5,
                   (TERR_FRONT - FACADE_FRONT) / nx - 3.0, 2 * FACADE_LY / ny - 3.0, 5.0)
    # Lower band platform (TERR_FRONT..LX1), cap top at the lower level.
    lcx = (TERR_FRONT + LX1) / 2.0
    ldep = LX1 - TERR_FRONT
    f.box("found_lo", "stone", lcx, 0.0, found, lower - 35.0, ldep, 2 * LYH)
    f.box("slab_lo", "concrete", lcx, 0.0, lower - 35.0, lower - 5.0, ldep, 2 * LYH)
    f.box("cap_lo", "granite", lcx, 0.0, lower - 5.0, lower, ldep, 2 * LYH)
    bump("platforms")
    return lower


def build_walls(f, plan):
    """Back wall and rock annex, side and partition walls to the vault springing, with skirting and
    exterior course ledges on the outer walls."""
    found = plan["found_rel"]
    bcx = (CAVE_BACK + BACK_OUT) / 2.0
    f.box("back_wall", "stone", bcx, 0.0, found, 640.0, CAVE_BACK - BACK_OUT, 2 * WALL_OUT)
    f.box("back_annex", "rockface", (BACK_OUT + LX0) / 2.0, 0.0, found, 560.0, BACK_OUT - LX0, 4800.0)
    f.box("back_annex_cap", "rockdark", (BACK_OUT + LX0) / 2.0, 0.0, 560.0, 630.0, BACK_OUT - LX0 - 8.0, 4400.0)
    wall_cx = (BACK_OUT + MOUTH) / 2.0
    wall_dep = MOUTH - BACK_OUT
    for s in (1.0, -1.0):
        f.box(f"side_wall{'p' if s > 0 else 'm'}", "stone", wall_cx, s * (CAVE_LY + WALL_OUT) / 2.0,
              found, VAULT_SPRING + 20.0, wall_dep, WALL_OUT - CAVE_LY)
        for z0 in (140.0, 270.0):
            f.box(f"side_ledge{'p' if s > 0 else 'm'}", "stonedark", wall_cx, s * (WALL_OUT + 9.0),
                  z0, z0 + 18.0, wall_dep, 18.0)
        f.box(f"side_skirt{'p' if s > 0 else 'm'}", "stonedark", wall_cx, s * (CAVE_LY - 8.0),
              0.0, 18.0, wall_dep, 16.0)
    for s in (1.0, -1.0):
        f.box(f"part_wall{'p' if s > 0 else 'm'}", "stone", wall_cx, s * PART_LY,
              0.0, VAULT_SPRING + 15.0, wall_dep, 70.0)
        for face in (PART_LY - 35.0, PART_LY + 35.0):
            f.box(f"part_skirt{'p' if s > 0 else 'm'}", "stonedark", wall_cx, s * face - s * 8.0,
                  0.0, 18.0, wall_dep, 16.0)
    bump("cellar walls")


def build_vaults(f, plan):
    """One interior barrel vault per bay (straight chords on the parabola, stone ribs proud of the
    lining) under one outer rock shell with eave skirts, ridge boulders and shell shrubs."""
    len_cx = (CAVE_BACK + MOUTH) / 2.0
    len_dep = MOUTH - CAVE_BACK
    for bi, (bc, hb) in enumerate(BAYS):
        for i in range(8):
            y0, y1 = -hb + 2 * hb * i / 8.0, -hb + 2 * hb * (i + 1) / 8.0
            z0, z1 = vault_z(y0, hb), vault_z(y1, hb)
            ln = math.hypot(y1 - y0, z1 - z0) + 8.0
            roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
            f.boxc(f"vault_b{bi}_{i}", "stonedark", len_cx, bc + (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                   len_dep, ln, 20.0, roll=roll)
        for rib_lx in (-2050.0, -1450.0, -850.0):
            for i in range(8):
                y0, y1 = -hb + 2 * hb * i / 8.0, -hb + 2 * hb * (i + 1) / 8.0
                z0, z1 = vault_z(y0, hb), vault_z(y1, hb)
                ln = math.hypot(y1 - y0, z1 - z0) + 4.0
                roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
                f.boxc(f"rib_b{bi}", "darkstone", rib_lx, bc + (y0 + y1) / 2.0, (z0 + z1) / 2.0 - 13.0,
                       30.0, ln, 24.0, roll=roll)
    # Outer rock shell over the whole cave, lifted clear of the inner vaults.
    for i in range(12):
        y0, y1 = -2660.0 + 5320.0 * i / 12.0, -2660.0 + 5320.0 * (i + 1) / 12.0
        z0, z1 = outer_z(y0), outer_z(y1)
        ln = math.hypot(y1 - y0, z1 - z0) + 10.0
        roll = math.degrees(math.atan2(z1 - z0, y1 - y0))
        mk = "rockface" if i % 2 == 0 else "rockdark"
        f.boxc(f"shell_rock{i}", mk, (BACK_OUT + MOUTH + 20.0) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
               MOUTH + 20.0 - BACK_OUT, ln, 38.0, roll=roll)
    for s in (1.0, -1.0):
        f.box(f"eave_skirt{'p' if s > 0 else 'm'}", "rockdark", (BACK_OUT + MOUTH + 20.0) / 2.0,
              s * 2600.0, 355.0, 505.0, MOUTH + 20.0 - BACK_OUT, 160.0)
    for (lx, rx, ry, rz, yw) in ((-2300.0, 170.0, 130.0, 68.0, 20.0), (-1700.0, 140.0, 115.0, 60.0, 75.0),
                                 (-1100.0, 180.0, 135.0, 72.0, 130.0), (-550.0, 150.0, 120.0, 62.0, 190.0)):
        f.ell("ridge_boulder", "rockface", lx, 0.0, 639.0 + rz * 0.3, rx, ry, rz, yaw=yw)
    for lx in (-2050.0, -1450.0, -850.0):
        for s in (1.0, -1.0):
            top = outer_z(s * 1750.0) + 19.0
            f.ell("shell_shrub", "leafb", lx, s * 1750.0, top + 8.0, 85.0, 95.0, 42.0)
    bump("vaults")


def build_facade(f, plan, name):
    """The stone entrance facade: coursed piers round three arches, voussoir rings, header and coping
    with the lit name, quoins, jamb linings, thresholds, lanterns, and stepped wing walls."""
    found = plan["found_rel"]
    # Piers between and beside the openings, in two courses (the lower course stands 3 cm proud).
    edges = [(-FACADE_LY, ARCHES[0][0] - ARCHES[0][1]), (ARCHES[0][0] + ARCHES[0][1], -ARCHES[1][1]),
             (ARCHES[1][1], ARCHES[2][0] - ARCHES[2][1]), (ARCHES[2][0] + ARCHES[2][1], FACADE_LY)]
    for pi, (y0, y1) in enumerate(edges):
        mc = (y0 + y1) / 2.0
        wd = y1 - y0
        f.box(f"pier{pi}_lo", "stone", FACADE_CX, mc, found, 265.0, 176.0, wd)
        f.box(f"pier{pi}_hi", "stonelight", FACADE_CX, mc, 265.0, ARCH_CROWN, 170.0, wd)
    # Limestone quoins wrapping the outer corners, in four stacked blocks.
    for s in (1.0, -1.0):
        for qi in range(4):
            z0 = qi * 132.5
            f.box(f"quoin{'p' if s > 0 else 'm'}_{qi}", "limestone", FACADE_CX, s * (FACADE_LY - 20.0),
                  z0, z0 + 132.5, 196.0, 56.0)
    # Header over the arches in two courses, then a proud coping.
    f.box("header_lo", "stone", FACADE_CX, 0.0, ARCH_CROWN, 680.0, 170.0, 2 * FACADE_LY)
    f.box("header_hi", "stonelight", FACADE_CX, 0.0, 680.0, 745.0, 174.0, 2 * FACADE_LY)
    f.box("coping", "limestone", FACADE_CX, 0.0, 745.0, 768.0, 198.0, 2 * (FACADE_LY + 30.0))
    f.text("sign", name, FACADE_FRONT + 10.0, 0.0, 640.0, 44.0, (255, 230, 190))
    # Planted boxes on the coping over the side arches.
    for s in (1.0, -1.0):
        planter_shrub(f, "hdrpl", FACADE_CX, s * 1540.0, 768.0)
    # Voussoir arch rings: nine radial stones per arch, granite keystone at the crown, 13 cm proud.
    for ai, (ac, radius, spring) in enumerate(ARCHES):
        r_mid = radius + 45.0
        width = 134.0 if ai == 1 else 107.0
        n = 9
        for i in range(n):
            th = math.pi * i / (n - 1.0)
            ly = ac + r_mid * math.cos(th)
            zc = spring + r_mid * math.sin(th)
            roll = math.degrees(math.atan2(math.cos(th), -math.sin(th)))
            depth = 170.0 if i == n // 2 else 150.0
            mk = "granite" if i == n // 2 else "limestone"
            # Alternating stones stand 3 cm proud/back so neighbouring front faces are never coplanar.
            f.boxc(f"arch{ai}_stone{i}", mk, FACADE_CX + (3.0 if i % 2 else -3.0), ly, zc,
                   196.0, width, depth, roll=roll)
        # Dark jamb lining inside each opening, and a threshold stone through it.
        for s in (1.0, -1.0):
            f.box(f"arch{ai}_line{'p' if s > 0 else 'm'}", "darkstone", FACADE_CX,
                  ac + s * (radius - 6.0), 0.0, spring, 170.0, 12.0)
        f.box(f"arch{ai}_thresh", "granite", FACADE_CX, ac, -8.0, 2.0, MOUTH - FACADE_FRONT + 40.0, 2 * radius)
        bump("arches")
    # Wall lanterns flanking the central arch on the inner piers.
    for s in (1.0, -1.0):
        ly = s * 560.0
        f.box(f"lantern{'p' if s > 0 else 'm'}_frame", "blackmetal", FACADE_FRONT + 15.0, ly,
              170.0, 238.0, 30.0, 26.0)
        f.box(f"lantern{'p' if s > 0 else 'm'}_glow", "bulb", FACADE_FRONT + 34.0, ly,
              186.0, 222.0, 8.0, 16.0)
        f.box(f"lantern{'p' if s > 0 else 'm'}_cap", "blackmetal", FACADE_FRONT + 15.0, ly,
              238.0, 248.0, 36.0, 32.0)
    # Stepped wing retaining walls running back from the facade corners into the hill. The front
    # segment starts at the facade's back face (lx MOUTH), so no face is coplanar with the facade front.
    for s in (1.0, -1.0):
        wy = s * 2590.0
        f.box(f"wing{'p' if s > 0 else 'm'}_front", "stone", (MOUTH - 800.0) / 2.0, wy,
              found, 430.0, MOUTH + 800.0, 180.0)
        f.box(f"wing{'p' if s > 0 else 'm'}_frontcap", "limestone", (MOUTH - 800.0) / 2.0, wy,
              430.0, 452.0, MOUTH + 800.0 + 16.0, 196.0)
        f.box(f"wing{'p' if s > 0 else 'm'}_back", "stone", (-800.0 - 1400.0) / 2.0, wy,
              found, 340.0, 600.0, 180.0)
        f.box(f"wing{'p' if s > 0 else 'm'}_backcap", "limestone", (-800.0 - 1400.0) / 2.0, wy,
              340.0, 362.0, 616.0, 196.0)
    bump("facade")


def build_terrace(f, plan, site_idx, rng):
    """The tasting terrace outside the mouths, the capped front parapet and stair, and the lower
    planted band with vine rows, path slabs and olive trees."""
    lower = lower_edges(f, plan)
    # Side parapets along the terrace edges, front parapet in two runs leaving the stair gap.
    for s in (1.0, -1.0):
        f.box(f"par_side{'p' if s > 0 else 'm'}", "stone", (FACADE_FRONT + TERR_FRONT) / 2.0,
              s * (FACADE_LY - 12.0), 0.0, 55.0, TERR_FRONT - FACADE_FRONT, 24.0)
        f.box(f"parcap_side{'p' if s > 0 else 'm'}", "limestone", (FACADE_FRONT + TERR_FRONT) / 2.0,
              s * (FACADE_LY - 12.0), 55.0, 68.0, TERR_FRONT - FACADE_FRONT, 36.0)
        for lx in (200.0, 900.0, 1500.0):
            planter_shrub(f, "terrpl", lx, s * (FACADE_LY - 190.0), 0.0, along_x=True)
    for s in (1.0, -1.0):
        lo = 260.0 if s > 0 else -FACADE_LY
        hi = FACADE_LY if s > 0 else -260.0
        mc = (lo + hi) / 2.0
        f.box(f"par_front{'p' if s > 0 else 'm'}", "stone", TERR_FRONT - 12.0, mc,
              0.0, 55.0, 24.0, hi - lo)
        f.box(f"parcap_front{'p' if s > 0 else 'm'}", "limestone", TERR_FRONT - 12.0, mc,
              55.0, 68.0, 36.0, hi - lo)
    stairs(f, "stair", TERR_FRONT, 0.0, lower)
    # Furniture: two long tables pointing at the view, two round parasol tables, barrel tables by the mouths.
    terrace_long_table(f, "tlong_a", 850.0, -1250.0, "cream" if site_idx % 2 == 0 else "umbnavy")
    terrace_long_table(f, "tlong_b", 850.0, 1250.0, "umbnavy" if site_idx % 2 == 0 else "cream")
    terrace_round_table(f, "tround_a", 1280.0, -350.0, "cream" if site_idx % 2 == 0 else "umbnavy")
    terrace_round_table(f, "tround_b", 1280.0, 350.0, "umbnavy" if site_idx % 2 == 0 else "cream")
    for s in (1.0, -1.0):
        barrel_upright(f, "mtable", 120.0, s * 760.0, 0.0, as_table=True)
        bottle(f, 120.0 + 16.0, s * 760.0 - 14.0, 92.0)
        glass(f, 120.0 - 20.0, s * 760.0 + 16.0, 92.0)
        candle(f, 120.0 - 6.0, s * 760.0 + 24.0, 92.0, h=11.0, r=3.4)
    festoon(f, "fest", [(-100.0, -2400.0), (-100.0, 2400.0), (1550.0, 2400.0), (1550.0, -2400.0)])
    # Olive trees in round planters at the front corners.
    for s in (1.0, -1.0):
        lx, ly = 1400.0, s * 2150.0
        f.cyl("olivepot", "planter", lx, ly, 0.0, 60.0, 92.0)
        f.cyl("olivepot_soil", "soil", lx, ly, 55.0, 61.0, 84.0)
        small_olive(f, "terr_olive", lx, ly, 56.0, s=1.05)
    # Lower band: soil strips and vine rows (broken at the path), stepping path slabs, olive trees.
    for row_lx in (2050.0, 2450.0):
        for s in (1.0, -1.0):
            seg_c = s * (380.0 + (5000.0 / 2.0 - 380.0) / 2.0)
            f.box("lo_soil", "soil", row_lx, seg_c, lower, lower + 8.0, 300.0, 5000.0 / 2.0 - 380.0)
        vine_row(f, "lo_vine", row_lx, lower + 8.0, rng)
    for k in range(6):
        f.boxc("path_slab", "granite", TERR_FRONT + 90.0 + k * 180.0, 0.0, lower + 3.0, 150.0, 380.0, 6.0)
    for s in (1.0, -1.0):
        small_olive(f, "path_olive", 2350.0, s * 720.0, lower, s=1.15)
    f.light("terr_light", 800.0, 0.0, 300.0, 1400.0, 3400.0)


def lower_edges(f, plan):
    """Limestone edging strips along both sides of the lower band, on its cap top. Returns the lower
    band's surface height relative to the cave floor (the platforms queued the band itself)."""
    lower = plan["lower_rel"]
    for s in (1.0, -1.0):
        f.box(f"lo_edge{'p' if s > 0 else 'm'}", "limestone", (TERR_FRONT + LX1) / 2.0, s * 2560.0,
              lower, lower + 14.0, LX1 - TERR_FRONT, 40.0)
    return lower


def build_bays(f):
    """Furnish the three cellar bays: bottle racks on both walls of each bay, barrel stacks at the
    back, and a long tasting table down each bay centre."""
    # Racks: per bay, both bounding walls (wall face ly, direction into the bay).
    bay_walls = (
        ((-CAVE_LY, 1.0), (-PART_LY - 35.0, 1.0)),     # left bay: outer wall face, partition face -810
        ((-PART_LY + 35.0, 1.0), (PART_LY - 35.0, -1.0)),  # centre bay: faces -740 and +740
        ((PART_LY + 35.0, -1.0), (CAVE_LY, -1.0)),     # right bay: partition face 810, outer wall 2320
    )
    for bi, (bc, _hb) in enumerate(BAYS):
        for wi, (face, into) in enumerate(bay_walls[bi]):
            bottle_rack(f, f"rack_b{bi}w{wi}", face, into)
        for dy in (-450.0, 450.0):
            barrel_stack(f, f"stack_b{bi}", -2220.0, bc + dy)
        tasting_table(f, f"taste_b{bi}", bc)
        f.light(f"bay{bi}_light", -1450.0, bc, 300.0, 900.0, 2600.0)
    bump("cellar bays fitted")


def build_site(b, plan, name, site_idx):
    """Queue one whole wine cave (platforms, walls, vaults, facade, fitted bays, terrace and lower band)."""
    f = Frame(b, plan["x"], plan["y"], plan["F"], plan["yaw"])
    rng = random.Random(787000 + site_idx * 1000)
    build_platforms(f, plan)
    build_walls(f, plan)
    build_vaults(f, plan)
    build_facade(f, plan, name)
    build_bays(f)
    build_terrace(f, plan, site_idx, rng)
    bump("sites")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    blocks = []
    for d in DISTRICT_ORDER:
        blocks.extend(OP.district_blocks(d))
    log(f"candidates: {len(blocks)} outskirts blocks in districts {', '.join(DISTRICT_ORDER)}")

    b = Batch()
    built = 0
    tried = 0
    for block in blocks:
        if built >= MAXB:
            break
        tried += 1
        plan = evaluate(clear, block)
        if plan is None:
            continue
        name = NAMES[built % len(NAMES)]
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = plan["F"] + 1100.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{name} wine cave ({block})"):
            continue
        build_site(b, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        log(f"built {name} on block {block} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"(floor {plan['F']:.0f}, lower band {plan['lower_rel']:.0f} under it, foundations from {plan['zlo']:.0f})")
        built += 1
    log(f"search: {tried} blocks tried, {built} wine cave(s) built")

    b.flush()
    log(f"done: {built} wine caves, {COUNT}")
    if not built:
        log("WARNING: no outskirts slope passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_WINE_CAVES DONE")
