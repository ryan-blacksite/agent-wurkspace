"""par_hillside_villas_pools: hillside villas with infinity pools on the channel slopes (job 908).

SWARM.md job table, row 908, word for word:
"| 908 | `par_hillside_villas_pools` | Hillside villas with infinity pools on the channel slopes: white
villas each with a pool deck and garden | `phvpx_` | `City/Paradise/HillsideVillas` |  | open |"

SWARM.md, "### Passes on 835-876 and paradise layer 10 (881-917, Dec 13)" (the section that governs
this job), word for word: "898-917 are add-only hangouts for every family, with the same rules as
739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Every
RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix phvpx_, folder City/Paradise/HillsideVillas; engine shapes, existing
materials and the project's own palm/shrub/round-planter meshes only, no new assets): up to eight
white hillside villas on the slopes of the north-east ship channel, each with a pool deck and garden:
- a stone plinth cut into the slope (perimeter retaining walls from under the lowest traced ground,
  a granite string course on the downhill face, slab strips round the open basin so the water is
  never buried in a solid deck);
- a two-storey white villa stepped into the hill: ground floor with a full glass front (black
  mullions, a glazed entry door with canopy facing the terrace), white side and back walls with
  framed punched windows (warm-lit or dark glass, perimeter-bar frames), an upper floor set back
  up the hill so the lower roof is a terrace with a pergola, glass rails, planters and a bench;
  white roof slabs with butted dark fascias, a skylight on the top roof;
- an infinity pool in the terrace deck: pale basin floor and walls running down to the basin floor,
  dark wet waterline bands, submerged entry steps and bench, limestone coping on the back and sides,
  and on the downhill (+lx) edge no coping - frameless glass with a steel shoe and clamp bar, the
  water held just below it so the edge drops away over the slope toward the channel;
- a garden deck: long stone planter beds with shrubs along both side edges, palm planters at the
  front corners, round shrub planters and a stone fire corner (bowl, embers, loungers facing it),
  a dining table with chairs, three sun loungers facing the water with umbrellas between them,
  bollard lights, lanterns, paneled glass rails on the front and side edges, a lit invented-name
  sign on a stone wall, and two shadowless warm point lights per villa.

Where (found at run time, nothing guessed in advance): both slopes of the channel city_ocean.py cut
(heading HC 40 degrees, half width HW 12 plus falloff HF 10), at angular distances 16/20/24/28
degrees either side of HC and radii 43000..61000 cm from the city centre, each villa facing the
channel centre at its own radius (glass fronts, pool and deck face the water; the deck meets the
uphill slope flush at the back). Those offsets sit between job 324 channel_mansions' 14/18/22 degrees and the radii
run past theirs, so the villas interleave with the mansions; city_clear is the real guard in any
case. Every candidate must pass, in order: River Walk keep-out (rw_keepout.py) at centre and all
four footprint corners, at least 85 m from a villa already built this run, dry traced ground at
every one of 48 footprint samples, ground variation over the footprint at most 1100 cm, the ground
falling toward the channel (back-row to front-row average drop at least 150 cm, front samples at
least 180 cm below the level deck), at least two of three samples 12 m past the front edge falling
away (water, no ground, or lower ground - an open view over the channel, not a hill in the face),
and the whole footprint box passing city_clear.Clearance.is_clear. The whole reach lies inside
city_clear's bay-water plan rectangles, so the Clearance is made with allow_water=True (the
channel_mansions.py precedent: the channel slopes are dry land inside that rectangle). The
dry-ground sampling above is the real water guard. Anything failing a test is skipped and logged.
Deck heights come from traced ground only (`clear.ground`): the deck top sits 20 cm over the
highest sampled ground, so its back edge is walkable from the uphill slope.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with phvpx_, and nothing
  else. It never moves, rotates, rescales, re-materials, hides or deletes anything it did not make.
  Its "Removes" is nothing; it hides nothing. Materials and meshes are all loaded and checked
  before anything is destroyed.
- Every footprint is checked with `Clearance.is_clear` before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No two surfaces share a height over the same ground (deck strips
  butt edge to edge; coping sits on the pool walls; glass sits on its shoe). No people, no real
  brands, invented names only, no browns (bark-free here: planter soil only, inside planters).
  Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_hillside_villas_pools.py"
Log: par_hillside_villas_pools.txt next to this script. Safe to re-run: same sites, same pieces.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "phvpx_"
FOLDER = "City/Paradise/HillsideVillas"

# ------------------------------------------------------------------ where: the channel slopes
WATER_Z = -3750.0
HC = 40.0                      # ship-channel heading, degrees (city_ocean.py)
D_OFFS = (16.0, 20.0, 24.0, 28.0)          # angular distance off the channel centre, each side
RADII = (43000.0, 46000.0, 49000.0, 52000.0, 55000.0, 58000.0, 61000.0)
SIDES = (-1.0, 1.0)
MAXV = 8
MIN_SPACING = 8500.0           # cm between built villa centres

# ------------------------------------------------------------------ the villa plan (local cm)
LX0, LX1 = -1300.0, 1400.0     # footprint: lx- is uphill (entry), lx+ faces the channel water
LYH = 1100.0                   # footprint half-width along the contour
SAMPLE_LX = (-1300.0, -900.0, -500.0, -100.0, 300.0, 700.0, 1100.0, 1400.0)
SAMPLE_LY = (-1100.0, -660.0, -220.0, 220.0, 660.0, 1100.0)
RANGE_MAX = 1100.0             # ground variation the plinth can step into, cm
FALL_MIN = 150.0               # back-row to front-row average drop, cm (ground falls to the water)
FRONT_BELOW = 180.0            # front samples at least this far under the level deck, cm
FOUND_BELOW = 120.0            # plinth walls start this far under the lowest sampled ground
DECK_STEP = 20.0               # deck top sits this far over the highest sampled ground
CHECK_TOP = 1000.0             # cm over the deck checked/claimed (roof pergola, palms all fit)
WALL_T = 120.0                 # plinth perimeter wall thickness

STOREY = 320.0                 # floor to floor
SLAB = 40.0                    # roof slab thickness

POOL_LX0, POOL_LX1 = 230.0, 970.0     # basin walls' outer faces
POOL_LY = 670.0                       # basin walls' outer half-width
WATER_TOP_OFF = -12.0                 # water top, local to the deck top

NAMES = ["VILLA SOLANA", "CASA MIRALUZ", "VILLA PALMAR", "CASA DEL FARO",
         "VILLA SERENA", "CASA LOMA ALTA", "VILLA AGUA CLARA", "CASA ESTRELLA"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on
# this branch (RULES checklist item 8). A key with no loadable path stops the run before anything
# is destroyed.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "basin": ["/Game/City/Plazas/M_PLZ_White"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "ember": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"                      # pivot at its base, ~470 cm at scale 1
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                    # pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot z 0, rim top z 50, r 61 at scale 1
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
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text present")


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
    a.set_actor_label(P + label)      # first: a failure below still leaves a phvpx_ actor to clean up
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
            break
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm", "ember")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue,
    merging the per-villa tag (v00_...) so eight villas still make a few dozen actors, not hundreds."""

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
        merged = {}
        for (label, mesh, mk), ts in self.q.items():
            if len(label) > 3 and label[0] == "v" and label[1:3].isdigit() and label[3] == "_":
                label = label[4:]
            merged.setdefault((label, mesh, mk), []).extend(ts)
        n = 0
        for (label, mesh, mk), ts in sorted(merged.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(merged)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, toward the channel), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def mesh(self, label, mesh, mk, lx, ly, zc, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, zc) in this frame; the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def channel_centre(r):
    a = math.radians(HC)
    return r * math.cos(a), r * math.sin(a)


def candidates():
    """(x, y, yaw, side, doff, r) for every slope site, radii out first so villas spread along the
    channel. yaw faces the channel centre at the same radius (the water)."""
    out = []
    for r in RADII:
        cx, cy = channel_centre(r)
        for s in SIDES:
            for d in D_OFFS:
                a = math.radians(HC + s * d)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(cy - y, cx - x))
                out.append((x, y, yaw, s, d, r))
    return out


def turned_box(ox, oy, yaw, lx0, lx1, ly0, ly1):
    """The world-axis box round a local rectangle turned by yaw: the real footprint."""
    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            wx, wy = rel(ox, oy, yaw, lx, ly)
            xs.append(wx)
            ys.append(wy)
    return min(xs), max(xs), min(ys), max(ys)


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, side, doff, r = cand
    label = f"r {r:.0f} doff {side * doff:+.0f}"
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip site {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
    for (bx, by, bname) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip site {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of {bname}")
            return None
    rows = {}
    zs_all = []
    for lx in SAMPLE_LX:
        rows[lx] = []
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if z is None or z <= WATER_Z + 60.0:
                log(f"skip site {label} at ({x:.0f}, {y:.0f}): sample ({lx:.0f}, {ly:.0f}) is water "
                    f"or no ground ({z})")
                return None
            rows[lx].append(z)
            zs_all.append(z)
    zmin, zmax = min(zs_all), max(zs_all)
    if zmax - zmin > RANGE_MAX:
        log(f"skip site {label} at ({x:.0f}, {y:.0f}): ground varies {zmax - zmin:.0f} cm over the "
            f"footprint (more than {RANGE_MAX:.0f})")
        return None
    back_avg = sum(rows[LX0]) / len(rows[LX0])
    front_avg = sum(rows[LX1]) / len(rows[LX1])
    if back_avg - front_avg < FALL_MIN:
        log(f"skip site {label} at ({x:.0f}, {y:.0f}): ground does not fall toward the channel "
            f"(back {back_avg:.0f} to front {front_avg:.0f})")
        return None
    deck = zmax + DECK_STEP
    if deck - front_avg < FRONT_BELOW:
        log(f"skip site {label} at ({x:.0f}, {y:.0f}): front ground only {deck - front_avg:.0f} cm "
            f"under the level deck")
        return None
    # the view over the channel: ground 12 m past the front edge should fall away, not wall in
    open_view = 0
    for ly in (-700.0, 0.0, 700.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 60.0 or z < front_avg - 100.0:
            open_view += 1
    if open_view < 2:
        log(f"skip site {label} at ({x:.0f}, {y:.0f}): no open view over the channel past the front "
            f"edge ({open_view}/3 samples fall away)")
        return None
    base = zmin - FOUND_BELOW
    x0, x1, y0, y1 = turned_box(x, y, yaw, LX0, LX1, -LYH, LYH)
    if not clear.is_clear(x0, x1, y0, y1, base, deck + CHECK_TOP, 50.0, what=f"{label} villa"):
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": deck, "base": base,
            "zmin": zmin, "zmax": zmax, "front_avg": front_avg,
            "box": (x0, x1, y0, y1, base, deck + CHECK_TOP)}


# ------------------------------------------------------------------ small builders
def glass_rail_front(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A paneled glass balustrade along local y at (lx): posts, shoe, one glass panel per bay with
    a shadow gap each side, and a steel top rail."""
    n = max(1, int(round((ly1 - ly0) / step)))
    bay = (ly1 - ly0) / n
    for i in range(n + 1):
        ly = ly0 + bay * i
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx, ly + bay / 2.0, ztop + 14.0, ztop + 102.0, 4.0, bay - 10.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_toprail", "steel", lx, (ly0 + ly1) / 2.0, ztop + 102.0, ztop + 110.0, 10.0, abs(ly1 - ly0))


def glass_rail_side(f, tag, ly, lx0, lx1, ztop, step=200.0):
    """A paneled glass balustrade along local x at (ly) (the side edges)."""
    n = max(1, int(round((lx1 - lx0) / step)))
    bay = (lx1 - lx0) / n
    for i in range(n + 1):
        lx = lx0 + bay * i
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx + bay / 2.0, ly, ztop + 14.0, ztop + 102.0, bay - 10.0, 4.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_toprail", "steel", (lx0 + lx1) / 2.0, ly, ztop + 102.0, ztop + 110.0, abs(lx1 - lx0), 10.0)


def bollards(f, tag, lx, ly0, ly1, ztop, step=600.0):
    """Short dark bollards with warm caps along local y at (lx)."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_bollard", "darkmetal", lx, ly, ztop, ztop + 70.0, 16.0, 16.0)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 70.0, ztop + 78.0, 17.0, 17.0)


def lantern(f, tag, lx, ly, ztop):
    """A slim path lantern: foot disc, dark post, collar, glass lamp box, warm core, dark cap."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 9.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 6.0, ztop + 148.0, 4.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 138.0, ztop + 148.0, 6.5)
    f.box(f"{tag}_box", "glass", lx, ly, ztop + 148.0, ztop + 190.0, 20.0, 20.0)
    f.box(f"{tag}_core", "bulb", lx, ly, ztop + 152.0, ztop + 186.0, 11.0, 11.0)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 190.0, ztop + 198.0, 14.0)
    bump("lanterns")


def planter_long(f, tag, lx0, lx1, ly, ztop):
    """A long stone garden bed along local x at (ly): stone box, granite coping on the long edges,
    soil, shrubs. The coping butts the soil; end copes cap the stone at both ends."""
    cx, ln = (lx0 + lx1) / 2.0, lx1 - lx0
    f.box(f"{tag}_stone", "stone", cx, ly, ztop, ztop + 52.0, ln, 90.0)
    f.box(f"{tag}_cope", "granite", cx, ly - 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope", "granite", cx, ly + 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope", "granite", lx0 - 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_cope", "granite", lx1 + 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_soil", "soil", cx, ly, ztop + 48.0, ztop + 54.0, ln - 8.0, 74.0)
    x = lx0 + 110.0
    while x <= lx1 - 160.0:
        f.shrub(f"{tag}_shrub", x, ly, ztop + 52.0, 0.8)
        x += 260.0
    bump("garden beds")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the round planter scaled to r 95 (rim top z 78), soil just under the rim."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.95, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, ztop, big=False):
    """A round planter with shrubs (the real shrub mesh, not a ball)."""
    rs = (95.0 if big else 75.0) / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    r_soil = (87.0 if big else 68.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + (72.0 if big else 57.0), ztop + (76.0 if big else 61.0), r_soil)
    z_soil = ztop + (74.0 if big else 59.0)
    f.shrub(f"{tag}_shrub", lx, ly, z_soil, 0.9 if big else 0.7)
    if big:
        f.shrub(f"{tag}_shrub2", lx + 42.0, ly - 30.0, z_soil, 0.6)
    bump("planters")


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger facing local +lx: cushion on a black frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_hinge", "blackmetal", -46.0, 0.0, ztop + 40.0, ztop + 52.0, 12.0, 62.0)


def umbrella(f, tag, lx, ly, ztop):
    """A round market umbrella: pole, two-tier canopy and finial, with a warm glow under it."""
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop, ztop + 225.0, 4.0)
    f.cyl(f"{tag}_canopy", "cream", lx, ly, ztop + 225.0, ztop + 240.0, 130.0)
    f.cyl(f"{tag}_canopy2", "cream", lx, ly, ztop + 240.0, ztop + 250.0, 95.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 250.0, ztop + 262.0, 4.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, ztop + 220.0, ztop + 225.0, 30.0)


def bench(f, tag, lx, ly, ztop, yaw=0.0):
    """A low stone bench along local y: pale top on black metal legs, facing local +lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_top", "stonelight", 0.0, 0.0, ztop + 38.0, ztop + 48.0, 44.0, 200.0)
    for sy in (-78.0, 78.0):
        g.box(f"{tag}_leg", "blackmetal", 0.0, sy, ztop, ztop + 38.0, 34.0, 14.0)


def side_window(f, tag, s, face, lx, z0, z1, lit):
    """A punched window on a side wall at ly = s*face: warm-lit or dark backing pane, glass proud
    of it, and a frame built from perimeter bars (never a solid box over the pane)."""
    back_mk = "warm" if lit else "darkstone"
    f.box(f"{tag}_back", back_mk, lx, s * (face + 1.0), z0 + 10.0, z1 - 10.0, 130.0, 2.0)
    f.box(f"{tag}_glass", "glass", lx, s * (face + 3.5), z0 + 10.0, z1 - 10.0, 130.0, 3.0)
    f.box(f"{tag}_ftop", "blackmetal", lx, s * (face + 2.5), z1 - 5.0, z1 + 5.0, 150.0, 5.0)
    f.box(f"{tag}_fbot", "blackmetal", lx, s * (face + 2.5), z0 - 5.0, z0 + 5.0, 150.0, 5.0)
    f.box(f"{tag}_fside", "blackmetal", lx - 70.0, s * (face + 2.5), z0, z1, 10.0, 5.0)
    f.box(f"{tag}_fside", "blackmetal", lx + 70.0, s * (face + 2.5), z0, z1, 10.0, 5.0)


def back_window(f, tag, face_lx, ly, z0, z1, lit):
    """A punched window on the back wall at lx = face_lx (facing uphill, -lx)."""
    back_mk = "warm" if lit else "darkstone"
    f.box(f"{tag}_back", back_mk, face_lx - 1.0, ly, z0 + 10.0, z1 - 10.0, 2.0, 130.0)
    f.box(f"{tag}_glass", "glass", face_lx - 3.5, ly, z0 + 10.0, z1 - 10.0, 3.0, 130.0)
    f.box(f"{tag}_ftop", "blackmetal", face_lx - 2.5, ly, z1 - 5.0, z1 + 5.0, 5.0, 150.0)
    f.box(f"{tag}_fbot", "blackmetal", face_lx - 2.5, ly, z0 - 5.0, z0 + 5.0, 5.0, 150.0)
    f.box(f"{tag}_fside", "blackmetal", face_lx - 2.5, ly - 70.0, z0, z1, 5.0, 10.0)
    f.box(f"{tag}_fside", "blackmetal", face_lx - 2.5, ly + 70.0, z0, z1, 5.0, 10.0)


# ------------------------------------------------------------------ the villa
def build_plinth_pool(f, tag, deck, base):
    """Stone plinth (perimeter walls, granite string course, slab strips round the basin) and the
    open-basin infinity pool. Deck top is `deck`; the basin walls run down to the basin floor."""
    D = deck
    B = base
    # perimeter retaining walls, slab underside up: front wall full width, sides butt its inner
    # face, back wall full width (their tops butt the 30 cm slab strips above them)
    f.box(f"{tag}_plinth_front", "stone", LX1 - WALL_T / 2.0, 0.0, B, D - 30.0, WALL_T, 2 * LYH)
    f.box(f"{tag}_plinth_back", "stone", LX0 + WALL_T / 2.0, 0.0, B, D - 30.0, WALL_T, 2 * LYH)
    for s in (1.0, -1.0):
        f.box(f"{tag}_plinth_side", "stone", (LX0 + WALL_T + LX1 - WALL_T) / 2.0, s * (LYH - WALL_T / 2.0),
              B, D - 30.0, LX1 - WALL_T - (LX0 + WALL_T), WALL_T)
    # granite string course proud of the downhill (front) face, so it never flickers
    f.box(f"{tag}_stringcourse", "granite", LX1 + 6.0, 0.0, D - 95.0, D - 65.0, 12.0, 2 * LYH)
    # slab strips round the basin hole (tops all at D, butted edge to edge, never over the water):
    # house-and-back zone, front strip, and the two side strips beside the basin.
    f.box(f"{tag}_slab_back", "stonelight", (LX0 + POOL_LX0) / 2.0, 0.0, D - 30.0, D,
          POOL_LX0 - LX0, 2 * LYH)
    f.box(f"{tag}_slab_front", "stonelight", (POOL_LX1 + LX1) / 2.0, 0.0, D - 30.0, D,
          LX1 - POOL_LX1, 2 * LYH)
    for s in (1.0, -1.0):
        f.box(f"{tag}_slab_side", "stonelight", (POOL_LX0 + POOL_LX1) / 2.0, s * (POOL_LY + LYH) / 2.0,
              D - 30.0, D, POOL_LX1 - POOL_LX0, LYH - POOL_LY)
    # basin: floor, four walls down to the floor (the downhill wall is the plinth's front face
    # inside the deck), wet waterline bands proud of the inner faces, entry steps and a bench.
    wall_b = min(B, D - 170.0)
    f.box(f"{tag}_poolfloor", "basin", (270.0 + 930.0) / 2.0, 0.0, D - 162.0, D - 150.0, 660.0, 1260.0)
    f.box(f"{tag}_poolwall_back", "basin", 250.0, 0.0, wall_b, D + 2.0, 40.0, 1340.0)
    f.box(f"{tag}_poolwall_front", "basin", 950.0, 0.0, wall_b, D + 2.0, 40.0, 1340.0)
    for s in (1.0, -1.0):
        # side walls butt the back/front walls' inner faces (270/930), so no corner volume overlaps
        # and no outer faces are coplanar over an overlap strip
        f.box(f"{tag}_poolwall_side", "basin", 600.0, s * 650.0, wall_b, D + 2.0, 660.0, 40.0)
    # water, inset 2 cm from every inner wall face, top 12 cm under the deck and below the coping
    wt = D + WATER_TOP_OFF
    f.box(f"{tag}_poolwater", "water", 600.0, 0.0, wt - 18.0, wt, 656.0, 1256.0)
    # wet bands on the inner faces at the waterline (2 cm proud, so no coplanar faces)
    f.box(f"{tag}_wet_back", "wetstone", 271.0, 0.0, D - 62.0, D + 2.0, 2.0, 1260.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_side", "wetstone", 600.0, s * 629.0, D - 62.0, D + 2.0, 660.0, 2.0)
    f.box(f"{tag}_wet_front", "wetstone", 929.0, 0.0, D - 62.0, D + 2.0, 2.0, 1260.0)
    # submerged entry steps at the back-left of the basin (top step emerges just over the water)
    f.box(f"{tag}_poolstep_lo", "basin", 330.0, -420.0, D - 150.0, D - 88.0, 120.0, 340.0)
    f.box(f"{tag}_poolstep_hi", "basin", 300.0, -420.0, D - 88.0, D - 6.0, 60.0, 340.0)
    # submerged bench ledge along the back wall (under the water, geometry honest)
    f.box(f"{tag}_poolbench", "basin", 315.0, 300.0, D - 150.0, D - 62.0, 90.0, 420.0)
    # limestone coping on the back and sides, sitting on the deck (top D+20); the pool walls'
    # tops (D+2) embed 2 cm into it, so no coping edge floats over the slab. The downhill edge
    # gets none: glass on a steel shoe instead.
    f.box(f"{tag}_cope_back", "limestone", 230.0, 0.0, D, D + 20.0, 90.0, 1460.0)
    for s in (1.0, -1.0):
        # side coping starts where the back coping ends (275) so the two never overlap in plan
        f.box(f"{tag}_cope_side", "limestone", (275.0 + 980.0) / 2.0, s * 685.0, D, D + 20.0,
              980.0 - 275.0, 90.0)
    # infinity edge: steel shoe on the front wall top, frameless glass, steel clamp bar on top
    f.box(f"{tag}_poolshoe", "steel", 950.0, 0.0, D + 2.0, D + 14.0, 50.0, 1280.0)
    f.box(f"{tag}_pooledge", "roofglass", 952.0, 0.0, D + 14.0, D + 108.0, 4.0, 1280.0)
    f.box(f"{tag}_poolclamp", "steel", 952.0, 0.0, D + 108.0, D + 116.0, 10.0, 1280.0)
    bump("plinth and pool")


def _fascias(f, tag, lx0, lx1, lyh, z0, z1):
    """Dark metal fascias butted to a roof slab's four edges (no overlap, no coplanar faces)."""
    f.box(f"{tag}_fascia_f", "darkmetal", lx1 + 7.0, 0.0, z0, z1, 14.0, 2 * lyh)
    f.box(f"{tag}_fascia_b", "darkmetal", lx0 - 7.0, 0.0, z0, z1, 14.0, 2 * lyh)
    for s in (1.0, -1.0):
        f.box(f"{tag}_fascia_s", "darkmetal", (lx0 + lx1) / 2.0, s * (lyh + 7.0), z0, z1, lx1 - lx0, 14.0)


def _glass_front(f, tag, front_lx, half_w, z0, z1, skip_door):
    """A full glass front: black mullions every 200 cm, one glass panel, a warm interior glow
    panel 45 cm behind it. skip_door leaves the centre bay open for the entry door."""
    n = max(2, int(round((2 * half_w) / 200.0)))
    for i in range(n + 1):
        ly = -half_w + 2 * half_w * i / n
        if skip_door and abs(ly) < 150.0:
            continue
        f.box(f"{tag}_mull", "blackmetal", front_lx, ly, z0, z1, 12.0, 12.0)
    f.box(f"{tag}_glass", "glass", front_lx, 0.0, z0 + 8.0, z1 - 8.0, 6.0, 2 * half_w - 80.0)
    f.box(f"{tag}_roomglow", "warm", front_lx - 45.0, 0.0, z0 + 30.0, z1 - 30.0, 8.0, 2 * half_w - 160.0)


def build_house(f, tag, D):
    """Two storeys stepped into the hill. Ground floor fronts the terrace at lx -300; the upper
    floor is set back to lx -650, so the lower roof slab is a walkable terrace in front of it."""
    # ---- ground floor (on the deck, z D..D+320); back walls stop between the side walls, so the
    # corners butt instead of overlapping with coplanar outer faces
    f.box(f"{tag}_wall_back0", "white", -1280.0, 0.0, D, D + STOREY, 40.0, 1720.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_side0", "white", -800.0, s * 880.0, D, D + STOREY, 1000.0, 40.0)
    _glass_front(f, f"{tag}g0", -300.0, 900.0, D, D + STOREY, skip_door=True)
    # entry door in the centre bay: black jambs, glass leaf, steel pull, canopy on steel posts
    f.box(f"{tag}_door_jambL", "blackmetal", -300.0, -135.0, D, D + 300.0, 12.0, 12.0)
    f.box(f"{tag}_door_jambR", "blackmetal", -300.0, 135.0, D, D + 300.0, 12.0, 12.0)
    f.box(f"{tag}_door_head", "blackmetal", -300.0, 0.0, D + 288.0, D + 300.0, 12.0, 282.0)
    f.box(f"{tag}_door_leaf", "glass", -295.0, 0.0, D + 2.0, D + 288.0, 6.0, 250.0)
    f.box(f"{tag}_door_pull", "steel", -288.0, 90.0, D + 100.0, D + 220.0, 8.0, 8.0)
    f.box(f"{tag}_canopy", "white", -210.0, 0.0, D + 300.0, D + 322.0, 240.0, 480.0)
    f.box(f"{tag}_canopy_fascia", "darkmetal", -83.0, 0.0, D + 300.0, D + 322.0, 14.0, 480.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_canopy_post", "steel", -120.0, s * 205.0, D, D + 300.0, 10.0, 10.0)
    f.box(f"{tag}_door_glow", "warm", -200.0, 0.0, D + 292.0, D + 300.0, 8.0, 380.0)
    # punched windows, ground floor: sides at lx -1100/-800/-500, back at ly -600..600
    for qi, lx in enumerate((-1100.0, -800.0, -500.0)):
        for s in (1.0, -1.0):
            side_window(f, f"{tag}w0", s, 900.0, lx, D + 110.0, D + 240.0, (qi + (0 if s > 0 else 1)) % 2 == 0)
    for qi, ly in enumerate((-600.0, -300.0, 0.0, 300.0, 600.0)):
        back_window(f, f"{tag}wb0", -1300.0, ly, D + 110.0, D + 240.0, qi % 2 == 0)
    # ---- lower roof slab (also the upper floor): overhangs, dark fascias butted to its edges
    z_s0 = D + STOREY
    f.box(f"{tag}_slab0", "white", -780.0, 0.0, z_s0, z_s0 + SLAB, 1200.0, 1960.0)
    _fascias(f, f"{tag}s0", -1380.0, -180.0, 980.0, z_s0, z_s0 + SLAB)
    r0 = z_s0 + SLAB                      # lower roof terrace level
    # ---- upper floor (z r0..r0+320), front set back to lx -650, narrower
    f.box(f"{tag}_wall_back1", "white", -1240.0, 0.0, r0, r0 + STOREY, 40.0, 1520.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_side1", "white", -955.0, s * 780.0, r0, r0 + STOREY, 610.0, 40.0)
    _glass_front(f, f"{tag}g1", -650.0, 800.0, r0, r0 + STOREY, skip_door=False)
    for qi, lx in enumerate((-1080.0, -880.0)):
        for s in (1.0, -1.0):
            side_window(f, f"{tag}w1", s, 800.0, lx, r0 + 110.0, r0 + 240.0, (qi + (1 if s > 0 else 0)) % 2 == 0)
    for qi, ly in enumerate((-500.0, 0.0, 500.0)):
        back_window(f, f"{tag}wb1", -1260.0, ly, r0 + 110.0, r0 + 240.0, qi % 2 == 0)
    # ---- top roof slab and fascias
    z_s1 = r0 + STOREY
    f.box(f"{tag}_slab1", "white", -955.0, 0.0, z_s1, z_s1 + SLAB, 770.0, 1760.0)
    _fascias(f, f"{tag}s1", -1340.0, -570.0, 880.0, z_s1, z_s1 + SLAB)
    top = z_s1 + SLAB
    # skylight on the top roof: white curb, glass top butted on it, steel frame bars round the top
    f.box(f"{tag}_sky_curb", "white", -850.0, 0.0, top, top + 40.0, 200.0, 400.0)
    f.box(f"{tag}_sky_glass", "roofglass", -850.0, 0.0, top + 40.0, top + 48.0, 200.0, 400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_sky_bar", "steel", -850.0, s * 196.0, top + 40.0, top + 50.0, 204.0, 8.0)
        f.box(f"{tag}_sky_bar", "steel", -850.0 + s * 96.0, 0.0, top + 40.0, top + 50.0, 8.0, 400.0)
    for s in (1.0, -1.0):
        shrub_planter(f, f"{tag}roofplant{s}", -1250.0, s * 650.0, top, big=True)
    bump("villa house")
    return r0, top


def build_roof_terrace(f, tag, r0):
    """The lower roof terrace (slab0 top): glass rails, a pergola with a bench under it, planters
    at the front corners. The pergola posts stand on the slab, in front of the upper glass."""
    glass_rail_front(f, f"{tag}rrail", -215.0, -920.0, 920.0, r0)
    for s in (1.0, -1.0):
        glass_rail_side(f, f"{tag}rrail", s * 930.0, -650.0, -215.0, r0)
        # 115 cm clear of the front rail line (lx -215): at lx -280 the pot rim clipped the glass
        shrub_planter(f, f"{tag}rplant{s}", -330.0, s * 800.0, r0, big=True)
    # pergola: four posts (lx -520/-320, ly +-550), beams along lx, rafters along ly cantilevered
    # past the beams, bulb strip tucked under the rafters (butted to their underside)
    for px in (-520.0, -320.0):
        for py in (-550.0, 550.0):
            f.box(f"{tag}perg_post", "blackmetal", px, py, r0, r0 + 260.0, 14.0, 14.0)
    for py in (-550.0, 550.0):
        f.box(f"{tag}perg_beam", "blackmetal", -420.0, py, r0 + 260.0, r0 + 276.0, 320.0, 12.0)
    lx = -560.0
    while lx <= -280.0:
        f.box(f"{tag}perg_rafter", "darkmetal", lx, 0.0, r0 + 276.0, r0 + 288.0, 10.0, 1220.0)
        lx += 70.0
    f.box(f"{tag}perg_light", "bulb", -420.0, 0.0, r0 + 268.0, r0 + 276.0, 14.0, 900.0)
    bench(f, f"{tag}rbench", -400.0, -300.0, r0)
    bump("roof terraces")


def dining_set(f, tag, cx, cy, ztop):
    """Dining table with four chairs around it, on the terrace deck."""
    f.box(f"{tag}_table_top", "stonelight", cx, cy, ztop + 72.0, ztop + 80.0, 180.0, 110.0)
    for dx in (-70.0, 70.0):
        for dy in (-40.0, 40.0):
            f.box(f"{tag}_table_leg", "blackmetal", cx + dx, cy + dy, ztop, ztop + 72.0, 8.0, 8.0)
    # chair backs sit on local -lx, so each chair's yaw turns its back away from the table:
    # south chair faces +ly, north faces -ly, west faces +lx, east faces -lx
    for (dx, dy, yaw) in ((0.0, -115.0, 90.0), (0.0, 115.0, -90.0), (-140.0, 0.0, 0.0), (140.0, 0.0, 180.0)):
        g = f.sub(cx + dx, cy + dy, yaw)
        g.box(f"{tag}_chair_seat", "cream", 0.0, 0.0, ztop + 42.0, ztop + 50.0, 50.0, 50.0)
        for lx_leg in (-16.0, 16.0):
            for ly_leg in (-16.0, 16.0):
                g.box(f"{tag}_chair_leg", "blackmetal", lx_leg, ly_leg, ztop, ztop + 42.0, 6.0, 6.0)
        g.box(f"{tag}_chair_back", "cream", -26.0, 0.0, ztop + 50.0, ztop + 92.0, 6.0, 50.0)
    bump("dining sets")


def build_villa(b, plan, tag, name):
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    D = plan["deck"]
    B = plan["base"]
    build_plinth_pool(f, tag, D, B)
    r0, _top = build_house(f, tag, D)
    build_roof_terrace(f, tag, r0)

    # ---- terrace deck dressing (deck top D)
    # three loungers facing the water on the front strip, twin sleepers over the glass edge, umbrellas
    # between them (pole spots clear of every lounger by 200 cm)
    for ly in (-450.0, 0.0, 450.0):
        lounger(f, f"{tag}lounge{int(ly)}", 1180.0, ly, D)
        bump("loungers")
    for s in (1.0, -1.0):
        umbrella(f, f"{tag}umb{s}", 1180.0, s * 225.0, D)
    # garden beds along both side edges (start past the sign wall on the north side's lx range:
    # beds run lx -100..1200, the sign wall stands at lx -190..-170, clear of both)
    for s in (1.0, -1.0):
        planter_long(f, f"{tag}bed{s}", -100.0, 1200.0, s * 965.0, D)
    # palm planters at the front corners, clear of the beds (beds start at ly 920, pots end at 875)
    for s in (1.0, -1.0):
        palm_planter(f, f"{tag}palm{s}", 1220.0, s * 780.0, D)
    # dining set on the north terrace (centre clear of the sign wall, the pool coping and the
    # north garden bed: west chair back stops 20 cm short of the sign wall face), fire corner
    # on the south terrace with loungers north and south of the bowl facing it (an east/west
    # pair would put legs through the pool coping and the house glass)
    dining_set(f, f"{tag}dine", 20.0, 775.0, D)
    # stone bowl with the glowing ember disc sitting proud of its top face (a solid rim disc
    # over it would cap and hide the embers, so the bowl's own top ring shows round the disc)
    f.cyl(f"{tag}fire_bowl", "stone", 0.0, -620.0, D, D + 45.0, 70.0)
    f.cyl(f"{tag}fire_embers", "ember", 0.0, -620.0, D + 40.0, D + 50.0, 58.0)
    lounger(f, f"{tag}fire1", 0.0, -435.0, D, yaw=-90.0)   # north of the bowl, faces -ly (south)
    lounger(f, f"{tag}fire2", 0.0, -805.0, D, yaw=90.0)    # south of the bowl, faces +ly (north)
    # glass rails: front edge inset 50 from the deck face, sides inset 55 from the side faces;
    # front rail ends 10 cm short of the side rails so no two posts share a spot (the corner gap)
    glass_rail_front(f, f"{tag}trail", 1350.0, -1035.0, 1035.0, D)
    for s in (1.0, -1.0):
        glass_rail_side(f, f"{tag}trail", s * 1045.0, -250.0, 1350.0, D)
    bollards(f, f"{tag}tbol", 1280.0, -900.0, 900.0, D)
    for (lx, ly) in ((1300.0, -980.0), (1300.0, 980.0), (-250.0, -980.0), (-250.0, 980.0)):
        lantern(f, f"{tag}lant{int(lx)}_{int(ly)}", lx, ly, D)
    # lit name sign on a stone wall at the back of the north terrace, facing the water (+lx):
    # lettering 5 cm in front of the wall face, sized to fit the 500 cm wall
    f.box(f"{tag}signwall", "stone", -180.0, 850.0, D, D + 240.0, 20.0, 500.0)
    f.text(f"{tag}sign", name, -165.0, 850.0, D + 125.0, 42.0, (255, 210, 160))
    # warm night light over the pool deck and the dining/fire side (no shadows)
    f.light(f"{tag}lt_pool", 450.0, 0.0, D + 320.0, 1700.0, 2800.0)
    f.light(f"{tag}lt_side", -50.0, -620.0, D + 220.0, 1100.0, 2200.0)
    bump("villas")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    # The whole channel reach sits inside city_clear's bay water rectangles, so allow_water=True
    # (the channel_mansions.py precedent). Villa sites still need dry ground at every sample.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    b = Batch()
    built = 0
    centres = []
    cands = candidates()
    log(f"candidates: {len(cands)} channel-slope spots (offsets {D_OFFS} deg, radii "
        f"{RADII[0]:.0f}..{RADII[-1]:.0f} cm)")
    for cand in cands:
        if built >= MAXV:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"v{built:02d}_"
        name = NAMES[built % len(NAMES)]
        build_villa(b, plan, tag, name)
        clear.claim(*plan["box"])
        centres.append((plan["x"], plan["y"], name))
        built += 1
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({plan['label']}; ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, deck {plan['deck']:.0f}, "
            f"front ground {plan['front_avg']:.0f})")
    b.flush()
    log(f"done: {built} villa(s), {COUNT}")
    if built < 4:
        log(f"WARNING: only {built} villas cleared (aiming for up to {MAXV} on the channel slopes)")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_HILLSIDE_VILLAS_POOLS DONE")
