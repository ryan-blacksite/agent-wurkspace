"""par_cuban_cafe_windows (job 1101): Miami cafe windows.

SWARM.md job table, row 1101, word for word:
"| 1101 | `par_cuban_cafe_windows` | Miami cafe windows: Cuban coffee walk-up windows with stools, domino tables and murals | `pccwx_` | `City/Paradise/CafeWindows` |  | open |"

Governing text (copied from RULES.md / SWARM.md, kept word for word where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or
  delete anything already built... The only actors you destroy are your own prefix's, at the start of your
  run." "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P,
  log=log)` at the start, and call `is_clear(...)` before you place each piece (or each group). If it isn't
  clear, skip it and log what was in the way. After you place something big, `claim(...)` its box. Stand
  things on `clear.ground(x, y)`, never on a guessed height." "Stay in your job's places." "Scripts only,
  one shared checkout... build from engine shapes and the existing materials."
- SWARM.md top (Dec 13, utopia): "We need to remember this needs to be utopia. Tons of places to hang out
  like clubs, bars, pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and
  enjoy the ambiance of that place while talking to others." So: walk-up windows to gather round, stools,
  domino tables to play at, murals to look at; never tear out.
- The paradise hangout layer rule: add-only, own prefix and folder, `city_clear.Clearance` before every
  piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
  no real brands, never Ryan's tower, clear of every earlier job's pieces. Every RULES.md pass holds. No
  final pass.

What it builds (label prefix pccwx_, folder City/Paradise/CafeWindows; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
Up to three Cuban coffee walk-up windows, one per block, in the Market and Old Town districts (street-food
friendly, walkable). Each is a small pastel kiosk on a paved terrace:
- the kiosk: pastel stucco hut with a white base band and brass trim, a wide walk-up window opening on the
  front with a stone counter ledge, an open shutter propped above it, a striped awning, a menu board, an
  espresso machine and a pastry case inside, a back shelf with cups, a flat roof with parapet, coping and
  a lit name band with the cafe's invented name;
- the window ledge: a row of fixed counter stools along the ledge outside for drinking standing coffee;
- the domino corner: two square domino tables with chairs on all four sides, domino tiles laid out, cups
  and a candle on each;
- the mural: a freestanding mural wall behind the tables with bright geometric bands, a sun disc and the
  cafe's name in lit letters;
- the terrace: planters, a bench, bollards, two lantern posts with a festoon span, an A-frame chalkboard
  and a lit pylon sign.
Sites are found at run time with city_clear.Clearance; candidates are tried at each block's centre then at
fixed offsets (kept inside the block line), standing on traced ground only (never water), on a flat enough
spot, outside the River Walk keep-out, and only when the whole site box is clear. Everything is built into
a local Batch and merged only if the site succeeds; the site box is claimed after.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pccwx_, and nothing else.
  It hides nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales,
  re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops the
  run with the old pccwx_ build intact.
- No people, no real brands, invented names only. Repeated parts are instanced
  (one InstancedStaticMeshComponent actor per part); point lights are few and cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cuban_cafe_windows.py"
Log: par_cuban_cafe_windows.txt next to this script.
Model: Muse Spark 1.3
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pccwx_"
FOLDER = "City/Paradise/CafeWindows"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). Every path was checked against unreal/Content on main.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "paver_border": [LX + "M_Lifex_PaverBorder"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "shelf": [SF + "MI_SF_IntDark", SF + "MI_SF_BlackStone"],
    "counter_front": [SF + "MI_SF_BlackStone"],
    "interior_floor": [SF + "MI_SF_InteriorFloor"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow"],
    "counter_glow": [LX + "M_Lifex_CounterGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "candle": [LX + "M_Lifex_Candle"],
    "wire": [LX + "M_Lifex_Wire"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "cafe_cream": [LX + "M_Lifex_UmbCream"],
    "cafe_teal": [LX + "M_Lifex_AwningTeal"],
    "cafe_navy": [LX + "M_Lifex_UmbNavy"],
    "cafe_gold": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "lantern": [RB + "M_RB_Lantern"],
    "mural_pink": [SF + "MI_SF_NeonPink"],
    "mural_cyan": [SF + "MI_SF_NeonCyan"],
    "mural_amber": [SF + "MI_SF_NeonAmber"],
}

CAFE_NAMES = ["La Ventanita", "Colada Corner", "Cafecito Libre", "Mambo Cup",
              "Azucar Walk-Up", "Bodega Breeze", "Paladar Light", "Tropicola"]

DOMINO_KEYS = ("cafe_cream", "cafe_navy", "cafe_teal", "cafe_gold")

LOG = []
COUNT = {}
SEQ = {"light": 0}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

SITE_HW, SITE_HD = 1150.0, 950.0   # site half extents (x, y): 23 m x 19 m
BLOCK_INSET = 300.0                 # site stays this far inside the block line
SITE_TOP_H = 560.0                  # clearance height above the pad (roof, sign, festoon)
HUT_CX = -450.0                     # hut centre in the site frame (front faces +x)
HUT_W, HUT_D, HUT_H = 800.0, 560.0, 340.0
MURAL_CX = -150.0                   # mural wall x in the site frame (faces +x)
FZ = 4.5                            # interior floor top above the pad
MAX_SITES = 3
MAX_LIGHTS = 24
WATER_TOL = 5.0
CANDIDATE_OFFSETS = [(0.0, 0.0), (1200.0, 0.0), (-1200.0, 0.0), (0.0, 900.0), (0.0, -900.0),
                     (1200.0, 900.0), (-1200.0, -900.0), (1200.0, -900.0), (-1200.0, 900.0),
                     (1800.0, 0.0), (-1800.0, 0.0), (0.0, 1800.0), (0.0, -1800.0)]

BLOCKS_INFO = {}   # block -> (x0, x1, y0, y1), set in run()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "wire", "glass", "bloom", "flower", "mural", "candle",
             "shelf_glow", "counter_glow", "cafe_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with
    them. flush() makes one ISM actor per queue. A site builds into its own Batch, merged only on success."""
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                                        (p0[2] + p1[2]) / 2.0, yaw, pitch, 0.0,
                                        r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if SEQ["light"] >= MAX_LIGHTS:
        log(f"light cap {MAX_LIGHTS} reached: {label} not placed")
        return
    SEQ["light"] += 1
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""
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

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ the plan helpers
def land(clear, x, y):
    """Top of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def in_block(block, x0, x1, y0, y1, keep=60.0):
    """True when the box is inside its own block, `keep` cm inside the block line (never in a street)."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def site_box(clear, block, cx, cy, what):
    """(gz, mn) for a checked site at (cx, cy): highest and lowest traced ground, or None (logged)."""
    pts = [(0.0, 0.0)]
    pts += [(sx * (SITE_HW - 40.0), sy * (SITE_HD - 40.0)) for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]
    pts += [(SITE_HW - 40.0, 0.0), (-SITE_HW + 40.0, 0.0), (0.0, SITE_HD - 40.0), (0.0, -SITE_HD + 40.0)]
    zs = []
    for lx, ly in pts:
        z = land(clear, cx + lx, cy + ly)
        if z is None:
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > OP.SLOPE_BUILD:
        log(f"skip {what} at ({cx:.0f}, {cy:.0f}): ground varies {span:.0f} cm over limit {OP.SLOPE_BUILD:.0f}")
        return None
    for lx, ly in ((0.0, 0.0), (-SITE_HW, SITE_HD), (SITE_HW, SITE_HD), (-SITE_HW, -SITE_HD), (SITE_HW, -SITE_HD)):
        if keepout(cx + lx, cy + ly):
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    x0, x1, y0, y1 = cx - SITE_HW, cx + SITE_HW, cy - SITE_HD, cy + SITE_HD
    if not in_block(block, x0, x1, y0, y1):
        log(f"skip {what}: outside block {block}")
        return None
    gz, mn = max(zs), min(zs)
    if not clear.is_clear(x0, x1, y0, y1, mn - 120.0, gz + 16.0 + SITE_TOP_H, margin=10.0, what=what):
        return None
    return gz, mn


def pad(b, cx, cy, mn, gz):
    """The window's ground: a stone plinth stepping into the slope and a paved terrace with a border band.
    Returns the pad top everything stands on (gz + 16)."""
    f = Frame(b, cx, cy, gz + 16.0, 0.0)
    f.box("plinth", "stone", 0.0, 0.0, mn - 120.0 - (gz + 16.0), -6.0, 2.0 * SITE_HW, 2.0 * SITE_HD)
    f.box("pave", "pavers", 0.0, 0.0, -6.5, 0.0, 2.0 * SITE_HW - 120.0, 2.0 * SITE_HD - 120.0)
    # border band, its top 0.5 cm below the paving (never coplanar)
    f.box("pave_border", "paver_border", 0.0, 0.0, -6.0, -0.5, 2.0 * SITE_HW - 40.0, 2.0 * SITE_HD - 40.0)
    bump("sites")
    return gz + 16.0


# ------------------------------------------------------------------ small pieces
def counter_stool(f, lx, ly, z0, seat_mk="cafe_teal"):
    """A fixed walk-up counter stool: foot, stem, brass ring and a padded round seat."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.cyl("stool_foot", "black", 0.0, 0.0, 0.0, 2.0, 20.0)
    sf.cyl("stool_stem", "black", 0.0, 0.0, 0.0, 62.0, 2.6)
    sf.cyl("stool_ring", "brass", 0.0, 0.0, 20.0, 24.0, 15.0)
    sf.cyl("stool_seat", seat_mk, 0.0, 0.0, 62.0, 70.0, 19.0)
    sf.cyl("stool_trim", "brass", 0.0, 0.0, 60.0, 62.0, 19.5)
    bump("counter stools")


def domino_chair(f, lx, ly, z0, yaw=0.0):
    """A domino chair facing +x of its frame: dark frame, pale seat and slatted back."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("dch_seat", "pale", 0.0, 0.0, 44.0, 50.0, 44.0, 42.0)
    cf.box("dch_apron", "black", 0.0, -19.0, 36.0, 44.0, 40.0, 3.0)
    for dy in (-18.0, 18.0):
        for dx in (-18.0, 18.0):
            cf.box("dch_leg", "black", dx, dy, 0.0, 44.0, 3.0, 3.0)
    for k in range(3):
        cf.box("dch_slat", "pale", -20.0, 0.0, 56.0 + k * 12.0, 64.0 + k * 12.0, 3.0, 38.0)
    for dy in (-18.0, 18.0):
        cf.box("dch_post", "black", -20.0, dy, 44.0, 96.0, 3.0, 3.0)
    bump("domino chairs")


def domino_tiles(f, rng, lx, ly, z0, yaw=0.0):
    """Dominoes mid-game on a table top at z0: a scattered line of cream tiles with dark pips."""
    tf = f.sub(lx, ly, yaw, z0)
    x = -38.0
    while x < 30.0:
        tl = rng.uniform(14.0, 20.0)
        ta = rng.uniform(-25.0, 25.0)
        gf = tf.sub(x + tl / 2.0, rng.uniform(-14.0, 14.0), ta, 0.0)
        gf.box("dom_tile", "cafe_cream", 0.0, 0.0, 0.0, 1.6, tl, 7.0)
        gf.box("dom_spine", "black", 0.0, 0.0, 0.4, 1.6, 0.8, 7.0)
        for s in (-1.0, 1.0):
            for k in range(rng.randint(1, 3)):
                gf.box("dom_pip", "black", s * tl / 4.0, -2.0 + k * 2.2, 1.6, 2.4, 0.9, 0.9)
        x += tl + rng.uniform(1.5, 5.0)
    bump("domino layouts")


def domino_table(f, rng, lx, ly, z0, yaw=0.0):
    """A square domino table with chairs on all four sides, tiles laid out, cups and a candle."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("dtab_top", "pale", 0.0, 0.0, 70.0, 78.0, 110.0, 110.0)
    tf.box("dtab_edge", "brass", 0.0, 0.0, 66.0, 70.0, 118.0, 118.0)
    tf.box("dtab_apron", "black", 0.0, 0.0, 54.0, 66.0, 88.0, 88.0)
    tf.cyl("dtab_stem", "black", 0.0, 0.0, 2.0, 56.0, 5.0)
    tf.cyl("dtab_foot", "black", 0.0, 0.0, 0.0, 2.0, 32.0)
    domino_tiles(tf, rng, 0.0, 0.0, 78.0, rng.choice((0.0, 90.0)))
    tf.cyl("dtab_cup", "cafe_cream", 32.0, 30.0, 78.0, 87.0, 3.6)
    tf.cyl("dtab_cup", "cafe_gold", -30.0, -28.0, 78.0, 87.0, 3.6)
    tf.cyl("dtab_candle", "candle", -30.0, 30.0, 78.0, 86.0, 2.2)
    for k in range(4):
        a = k * 90.0
        dx, dy = rel(0.0, 0.0, a, 102.0, 0.0)
        domino_chair(tf, dx, dy, 0.0, a + 180.0)   # each chair faces the table
    bump("domino tables")


def mural_wall(f, rng, name, lx, ly, z0, yaw=0.0, tag=""):
    """A freestanding mural wall facing local +x: stone piers, bright geometric bands, a sun disc
    and the cafe's name in lit letters."""
    mf = f.sub(lx, ly, yaw, z0)
    W, H = 640.0, 280.0
    mf.box("mural_wall", "pale", 0.0, 0.0, -2.0, H, 24.0, W)
    mf.box("mural_base", "stone", 4.0, 0.0, -2.0, 40.0, 34.0, W + 20.0)
    mf.box("mural_cap", "brass", 0.0, 0.0, H, H + 6.0, 30.0, W + 8.0)
    for sx in (-1.0, 1.0):
        mf.box("mural_pier", "stone", 0.0, sx * (W / 2.0 + 8.0), -2.0, H + 30.0, 44.0, 44.0)
        mf.box("mural_pier_cap", "brass", 0.0, sx * (W / 2.0 + 8.0), H + 30.0, H + 36.0, 48.0, 48.0)
    # bright geometric bands across the face, each proud of the one below by 0.5 cm, never coplanar
    bands = [("mural_pink", 46.0, 110.0), ("mural_amber", 110.0, 150.0), ("cafe_teal", 150.0, 190.0),
             ("mural_cyan", 190.0, 216.0), ("cafe_cream", 216.0, 244.0)]
    for i, (mk, z0b, z1b) in enumerate(bands):
        mf.box("mural_band", mk, 12.0 + i * 0.5, 0.0, z0b, z1b, 1.2, W - 70.0)
    # sun disc mounted on the bands: pitch 90 lays the cylinder along local x; the core sits
    # proud of the disc face, never coplanar with it
    mf.rod("mural_sun", "mural_amber", 13.5, -170.0, 150.0, 4.0, 44.0, pitch=90.0)
    mf.rod("mural_sun_core", "cafe_gold", 16.5, -170.0, 150.0, 4.0, 30.0, pitch=90.0)
    for k in range(7):   # sun rays fanning out over the bands, clear of the lettering
        a = -55.0 + k * (110.0 / 6.0)
        rr = math.radians(a)
        mf.boxc("mural_ray", "cafe_gold", 14.0, -170.0 + math.sin(rr) * 70.0,
                150.0 + (1.0 - math.cos(rr)) * 60.0, 3.0, 20.0, 3.0, yaw=a)
    mf.text(f"mural_name_{tag}", name, 15.0, 60.0, 130.0, 22.0, (255, 240, 220))
    mf.box("mural_trim", "brass", 12.5, 60.0, 96.0, 100.0, 1.5, 330.0)
    bump("mural walls")


def walkup_hut(b, hx, hy, pz, name, rng, tag):
    """The walk-up kiosk: pastel stucco hut, white base, wide window opening with a stone ledge,
    propped shutter, striped awning, menu board, espresso machine, pastry case, back shelf with cups,
    roof with parapet and a lit name band."""
    f = Frame(b, hx, hy, pz, 0.0)
    W, D, H = HUT_W, HUT_D, HUT_H
    body_mk = rng.choice(("cafe_cream", "cafe_teal", "pale", "mural_amber"))
    # floor and base
    f.box("hut_floor", "stone", 0.0, 0.0, -6.0, 0.5, D + 40.0, W + 40.0)
    f.box("hut_floor_in", "interior_floor", 0.0, 0.0, 0.5, FZ, D, W)
    f.box("hut_base", "pale", 0.0, 0.0, FZ, 46.0, D + 44.0, W + 44.0)
    f.box("hut_base_trim", "brass", 0.0, 0.0, 46.0, 50.0, D + 48.0, W + 48.0)
    # back and side walls (pastel), corner piers
    f.box("hut_back", body_mk, -D / 2.0 + 30.0, 0.0, FZ, H, 60.0, W)
    for sy in (-1.0, 1.0):
        f.box("hut_side", body_mk, 0.0, sy * (W / 2.0 - 30.0), FZ, H, D, 60.0)
        f.box("hut_pier", "pale", D / 2.0 - 45.0, sy * (W / 2.0 - 30.0), FZ, H, 90.0, 64.0)
        f.box("hut_pier_cap", "brass", D / 2.0 - 45.0, sy * (W / 2.0 - 30.0), H - 4.0, H, 94.0, 68.0)
    # front wall stubs beside the window opening (opening spans the middle 560 cm)
    for sy in (-1.0, 1.0):
        f.box("hut_front_stub", body_mk, D / 2.0 - 30.0, sy * (W / 2.0 - 70.0), FZ, H, 60.0, 140.0)
    # window header, sill and the stone counter ledge jutting out for the stools
    f.box("hut_header", body_mk, D / 2.0 - 30.0, 0.0, 250.0, H, 60.0, W - 280.0)
    f.box("hut_header_trim", "brass", D / 2.0 - 30.0, 0.0, 246.0, 250.0, 62.0, W - 280.0)
    f.box("hut_sill", "brass", D / 2.0 - 30.0, 0.0, 106.0, 110.0, 62.0, W - 280.0)
    f.box("hut_ledge", "pale", D / 2.0 + 28.0, 0.0, 100.0, 106.0, 120.0, W - 260.0)
    f.box("hut_ledge_nose", "brass", D / 2.0 + 88.0, 0.0, 96.0, 100.0, 4.0, W - 260.0)
    for sy in (-1.0, 1.0):   # ledge brackets
        f.box("hut_bracket", "black", D / 2.0 + 20.0, sy * (W / 2.0 - 180.0), 50.0, 100.0, 8.0, 8.0)
    # propped shutter above the opening: panel hinged at the header, poles down to the ledge
    f.box("hut_shutter", body_mk, D / 2.0 + 62.0, 0.0, 250.0, 262.0, 130.0, W - 280.0, pitch=-18.0)
    f.box("hut_shutter_edge", "brass", D / 2.0 + 62.0, 0.0, 246.0, 250.0, 132.0, W - 276.0, pitch=-18.0)
    for sy in (-1.0, 1.0):
        x, y = f.world(D / 2.0 + 60.0, sy * (W / 2.0 - 190.0))
        f.b.seg("hut_prop", "dark_metal", (x - 30.0, y, f.oz + 252.0), (x + 30.0, y, f.oz + 108.0), 1.6)
    # striped awning over the ledge: alternating cream and teal panels on dark arms
    for i in range(9):
        yy = -W / 2.0 + 150.0 + i * ((W - 300.0) / 8.0)
        f.box("hut_awning", "awning_cream" if i % 2 == 0 else "awning_teal",
              D / 2.0 + 110.0, yy, 268.0, 272.0, 190.0, (W - 300.0) / 8.0 + 1.0)
    f.box("hut_awning_val", "awning_teal", D / 2.0 + 203.0, 0.0, 240.0, 267.0, 2.5, W - 280.0)
    for sy in (-1.0, 1.0):
        f.box("hut_awning_arm", "black", D / 2.0 + 60.0, sy * (W / 2.0 - 150.0), 256.0, 266.0, 150.0, 6.0)
    # menu board hung in the opening, lit
    f.box("hut_menu", "black", D / 2.0 - 32.0, -W / 2.0 + 300.0, 140.0, 236.0, 2.0, 190.0)
    f.box("hut_menu_edge", "brass", D / 2.0 - 32.0, -W / 2.0 + 300.0, 136.0, 140.0, 2.5, 194.0)
    f.text(f"hut_menu_text_{tag}", "COLADA  CORTADITO  CAFE", D / 2.0 - 30.0, -W / 2.0 + 300.0,
           205.0, 9.0, (255, 226, 186))
    f.text(f"hut_menu_text2_{tag}", "CON LECHE  PASTELITOS", D / 2.0 - 30.0, -W / 2.0 + 300.0,
           170.0, 9.0, (255, 226, 186))
    # counter inside: espresso machine, pastry case, cup shelf with glow
    f.box("hut_counter", "counter_front", D / 2.0 - 120.0, 0.0, FZ, 104.0, 56.0, W - 160.0)
    f.box("hut_counter_top", "pale", D / 2.0 - 120.0, 0.0, 104.0, 110.0, 70.0, W - 140.0)
    f.box("hut_machine", "steel", D / 2.0 - 120.0, -W / 2.0 + 260.0, 110.0, 172.0, 42.0, 92.0)
    f.box("hut_machine_top", "black", D / 2.0 - 120.0, -W / 2.0 + 260.0, 172.0, 178.0, 46.0, 96.0)
    for by in (-25.0, 25.0):
        f.cyl("hut_group", "brass", D / 2.0 - 97.0, -W / 2.0 + 260.0 + by, 128.0, 136.0, 5.0, ry=5.0)
    f.box("hut_case_base", "pale", D / 2.0 - 120.0, W / 2.0 - 280.0, 110.0, 118.0, 54.0, 124.0)
    f.box("hut_case_glass", "glass", D / 2.0 - 120.0, W / 2.0 - 280.0, 118.0, 158.0, 50.0, 120.0)
    f.box("hut_case_top", "brass", D / 2.0 - 120.0, W / 2.0 - 280.0, 158.0, 162.0, 54.0, 124.0)
    for i in range(4):
        f.cyl("hut_pastry", "cafe_cream", D / 2.0 - 120.0, W / 2.0 - 320.0 + i * 26.0, 118.0, 125.0, 5.0)
    f.box("hut_shelf", "shelf", -D / 2.0 + 75.0, 0.0, 170.0, 174.0, 20.0, W - 120.0)
    f.box("hut_shelf_light", "shelf_glow", -D / 2.0 + 75.0, 0.0, 168.0, 170.0, 10.0, W - 140.0)
    for i in range(8):
        by = -W / 2.0 + 100.0 + i * ((W - 200.0) / 7.0)
        if rng.random() < 0.6:
            f.cyl("hut_cup", rng.choice(DOMINO_KEYS), -D / 2.0 + 75.0, by, 174.0, 183.0, 3.6)
        else:
            f.cyl("hut_glass", "glass", -D / 2.0 + 75.0, by, 174.0, 188.0, 3.0)
    # roof: slab, parapet with coping, fascia with the lit name band
    f.box("hut_roof", "concrete", 0.0, 0.0, H, H + 30.0, D + 60.0, W + 60.0)
    f.box("hut_roof_edge", "black", 0.0, 0.0, H - 20.0, H, D + 64.0, W + 64.0)
    for sy in (-1.0, 1.0):
        f.box("hut_parapet", body_mk, 0.0, sy * (W / 2.0 + 20.0), H + 30.0, H + 58.0, D + 60.0, 16.0)
        f.box("hut_coping", "pale", 0.0, sy * (W / 2.0 + 20.0), H + 58.0, H + 62.0, D + 64.0, 22.0)
    for sx in (-1.0, 1.0):
        f.box("hut_parapet", body_mk, sx * (D / 2.0 + 22.0), 0.0, H + 30.0, H + 58.0, 16.0, W + 24.0)
        f.box("hut_coping", "pale", sx * (D / 2.0 + 22.0), 0.0, H + 58.0, H + 62.0, 22.0, W + 28.0)
    f.box("hut_fascia", "black", D / 2.0 + 20.0, 0.0, H - 66.0, H - 20.0, 6.0, W - 120.0)
    f.box("hut_band", "glow_warm", D / 2.0 + 24.0, 0.0, H - 58.0, H - 24.0, 1.0, W - 220.0)
    f.text(f"hut_name_{tag}", name, D / 2.0 + 26.0, 0.0, H - 41.0, 16.0, (60, 30, 14))
    # lights: one warm over the counter inside, one over the ledge
    f.light(f"hut_light_in_{tag}", D / 2.0 - 120.0, 0.0, 300.0, 150.0, 650.0, (255, 200, 140))
    f.light(f"hut_light_out_{tag}", D / 2.0 + 120.0, 0.0, 290.0, 170.0, 800.0, (255, 195, 130))
    bump("walk-up huts")


def planter_box(f, rng, lx, ly, z0, yaw=0.0, width=170.0):
    """A stone planter: body, lip overlapping it 0.5 cm, soil below the lip top, clipped leaves and blooms."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("fb_body", "planter", 0.0, 0.0, -2.0, 40.0, 40.0, width)
    pf.box("fb_lip", "pale", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)   # 0.5 into the body
    pf.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)  # 0.5 below the lip top
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        pf.ell("fb_leaf", "leaf", rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            pf.ell("fb_flower", "flower_red" if (i // 2) % 2 else "flower_white", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("planters")


def bench(f, lx, ly, yaw):
    """A street bench facing local -x of its turn: dark metal slats and frames."""
    bf = f.sub(lx, ly, yaw)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0,
               3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lantern_post(f, lx, ly, h=300.0):
    """A black lantern post with a brass collar and glazed lantern. Returns the lantern top
    (local x, y, z above f.oz) for a festoon span."""
    f.cyl("lamp_base", "black", lx, ly, -2.0, 40.0, 16.0)
    f.cyl("lamp_base2", "black", lx, ly, 40.0, 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, 58.0, h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, h - 52.0, h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, h - 42.0, h + 14.0, 26.0, 26.0)
    f.box("lamp_frame", "black", lx, ly, h - 46.0, h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, h - 44.0, h + 16.0, 3.0, 3.0)
    f.box("lamp_cap", "black", lx, ly, h + 14.0, h + 18.0, 31.0, 31.0)
    f.cone("lamp_cone", "black", lx, ly, h + 16.0, h + 46.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, h + 42.0, h + 52.0, 4.0)
    bump("lantern posts")
    return lx, ly, h + 10.0


def festoon_span(f, p0, p1, sag=45.0, step=230.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    p0w = f.world(p0[0], p0[1])
    p1w = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    ln = math.hypot(p1w[0] - p0w[0], p1w[1] - p0w[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p1w[1] + (p0w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)   # a real 1 cm cable next to the bulbs
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 1.45, 2.5, 1.6)   # runs into the wire
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0,
                4.0, 4.0, 5.5)
    bump("festoon spans")


def a_frame_sign(f, lx, ly, z0, yaw=0.0):
    """A chalkboard A-frame with a lit header panel."""
    af = f.sub(lx, ly, yaw, z0)
    af.box("af_board_l", "black", -8.0, 0.0, 0.0, 92.0, 3.0, 70.0, pitch=12.0)
    af.box("af_board_r", "black", 8.0, 0.0, 0.0, 92.0, 3.0, 70.0, pitch=-12.0)
    af.box("af_chalk", "charcoal", -10.5, 0.0, 20.0, 72.0, 0.6, 56.0, pitch=12.0)
    af.box("af_header", "black", 0.0, 0.0, 92.0, 124.0, 5.0, 72.0)
    af.box("af_header_edge", "brass", 0.0, 0.0, 120.0, 124.0, 5.5, 76.0)
    af.text("af_text", "CAFECITO", 2.8, 0.0, 107.0, 7.0, (255, 220, 160))
    bump("a-frame signs")


def terrace(b, tx, ty, pz, name, rng, tag):
    """The terrace in front of and beside the hut: stools at the ledge, domino tables, mural wall,
    planters, lantern posts with a festoon span, a bench, bollards, an A-frame and a lit pylon sign."""
    f = Frame(b, tx, ty, pz, 0.0)
    # stone starts exactly at the hut floor's front edge: butted, never coplanar, never over it
    f.box("ter_stone", "pale", 300.0, 0.0, -2.0, 0.5, 900.0, 1750.0)
    f.box("ter_inlay", "paver_border", 300.0, 0.0, 0.5, 0.8, 800.0, 30.0)
    # stools along the window ledge (the ledge front is at hut local x D/2+88, hut at HUT_CX)
    ledge_x = HUT_CX + HUT_D / 2.0 + 88.0
    for i, sy in enumerate(range(-240, 241, 120)):
        counter_stool(f, ledge_x + 55.0, sy, 0.5, ("cafe_teal", "cafe_cream", "cafe_navy")[i % 3])
    # domino corner to the right of the hut
    domino_table(f, rng, 350.0, 480.0, 0.5, yaw=8.0)
    domino_table(f, rng, 350.0, -80.0, 0.5, yaw=-6.0)
    # mural wall behind the tables, facing the terrace
    mural_wall(f, rng, name, MURAL_CX, 200.0, 0.5, yaw=0.0, tag=tag)
    for px, py in ((-950.0, 750.0), (-950.0, -750.0), (950.0, 750.0), (950.0, -750.0)):
        planter_box(f, rng, px, py, 0.5, width=170.0)
    tops = []
    for lx in (-850.0, 850.0):
        tops.append(lantern_post(f, lx, -850.0, h=300.0))
    festoon_span(f, tops[0], tops[1], sag=60.0)
    bench(f, 950.0, 200.0, 180.0)
    a_frame_sign(f, -850.0, 700.0, 0.5, yaw=-20.0)
    for by in (-700.0, -350.0, 0.0, 350.0, 700.0):
        f.cyl("boll_base", "dark_metal", 1050.0, by, 0.5, 6.0, 11.0)
        f.cyl("boll_pole", "black", 1050.0, by, 5.0, 76.0, 5.0)
        f.cyl("boll_band", "brass", 1050.0, by, 70.0, 76.0, 6.2)
        f.cyl("boll_glass", "bulb_warm", 1050.0, by, 76.0, 92.0, 4.6)
        f.cyl("boll_cap", "black", 1050.0, by, 91.0, 98.0, 6.6)
    # pylon sign at the terrace edge, facing the walk (front +x)
    pf = f.sub(950.0, -550.0, 0.0, 0.5)
    for py in (-150.0, 150.0):
        pf.box("pylon_post", "black", 0.0, py, 0.0, 285.0, 10.0, 10.0)
        pf.cyl("pylon_post_base", "brass", 0.0, py, 0.0, 8.0, 9.0)
    pf.box("pylon_board", "black", 0.0, 0.0, 285.0, 425.0, 14.0, 560.0)
    pf.box("pylon_frame_t", "brass", 0.0, 0.0, 425.0, 432.0, 18.0, 572.0)
    pf.box("pylon_frame_b", "brass", 0.0, 0.0, 278.0, 285.0, 18.0, 572.0)
    for py in (-283.0, 283.0):
        pf.box("pylon_frame_v", "brass", 0.0, py, 285.0, 425.0, 18.0, 6.0)
    for sx in (-1.0, 1.0):
        pf.box("pylon_face", "glow_warm", sx * 9.0, 0.0, 300.0, 410.0, 3.0, 520.0)
        pf.text(f"pylon_name_{tag}", name, sx * 14.0, 0.0, 355.0, 30.0, (24, 20, 16),
                yaw=0.0 if sx > 0 else 180.0)
    f.light(f"ter_light_{tag}", 350.0, 200.0, 300.0, 180.0, 1000.0, (255, 195, 130))
    bump("terraces")


def build_site(b, cx, cy, pz, name, rng, tag):
    """The whole Cuban coffee window on its pad (site centre cx, cy, pad top pz)."""
    walkup_hut(b, cx + HUT_CX, cy, pz, name, rng, tag)
    terrace(b, cx, cy, pz, name, rng, tag)


# ------------------------------------------------------------------ finding sites
def try_site(batch, clear, cx, cy, block, label, names, built_count):
    """Try one candidate centre. Returns (cx, cy) when a window was built there, else None."""
    what = f"cuban cafe window {block} ({label})"
    r = site_box(clear, block, cx, cy, what)
    if r is None:
        return None
    gz, mn = r
    name = names[built_count % len(names)]
    rng = random.Random(OP.seed(P + block))
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, mn, gz)
        build_site(local, cx, cy, pz, name, rng, f"s{built_count}")
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"window FAILED on {block} ({label}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - SITE_HW, cx + SITE_HW, cy - SITE_HD, cy + SITE_HD, mn - 120.0,
                gz + 16.0 + SITE_TOP_H)
    batch.merge(local)
    log(f"built '{name}' on {block} ({label}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return cx, cy


def district_blocks(theme, key, label):
    try:
        blocks = DP.theme_blocks(theme)
        log(f"{label}: {len(blocks)} blocks from district_plan.theme_blocks({theme!r})")
        return blocks
    except Exception as e:  # noqa: BLE001
        log(f"skip district_plan for {label} ({e}); falling back to outskirts_plan {key!r}")
        return OP.district_blocks(key)


def seek_one(batch, clear, label, blocks, used_blocks, tried, built, names):
    """Find one cafe-window site in this district. Returns True when one was built."""
    for block in sorted(blocks, key=OP.seed):
        if block in used_blocks:
            continue
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for ox, oy in CANDIDATE_OFFSETS:
            cx, cy = bcx + ox, bcy + oy
            if (cx - SITE_HW < x0 + BLOCK_INSET or cx + SITE_HW > x1 - BLOCK_INSET
                    or cy - SITE_HD < y0 + BLOCK_INSET or cy + SITE_HD > y1 - BLOCK_INSET):
                continue
            key = (block, cx, cy)
            if key in tried:
                continue
            tried.add(key)
            at = try_site(batch, clear, cx, cy, block, label, names, len(built))
            if at is not None:
                used_blocks.add(block)
                built.append((label, block, at[0], at[1]))
                return True
    log(f"{label}: no block had room for a cuban cafe window this run")
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = list(CAFE_NAMES)
    random.Random(OP.seed(P + "names")).shuffle(names)
    districts = [("market", "market", "Market District"), ("oldtown", "oldtown", "Old Town")]
    blocks_by_label = {}
    for theme, key, label in districts:
        try:
            blocks_by_label[label] = district_blocks(theme, key, label)
        except Exception as e:  # noqa: BLE001
            log(f"skip {label}: no blocks ({e})")
            blocks_by_label[label] = []
    for label, bls in blocks_by_label.items():
        for bl in bls:
            BLOCKS_INFO[bl] = OP.block(bl)
    built = []                  # (district label, block, cx, cy)
    used_blocks = set()
    tried = set()
    for _theme, _key, label in districts:
        if len(built) >= MAX_SITES:
            break
        if blocks_by_label[label]:
            seek_one(batch, clear, label, blocks_by_label[label], used_blocks, tried, built, names)
    while len(built) < MAX_SITES:
        progress = False
        for _theme, _key, label in districts:
            if len(built) >= MAX_SITES:
                break
            if blocks_by_label[label] and seek_one(batch, clear, label, blocks_by_label[label],
                                                   used_blocks, tried, built, names):
                progress = True
        if not progress:
            break
    batch.flush()
    per = {}
    for label, _b, _x, _y in built:
        per[label] = per.get(label, 0) + 1
    log(f"windows built: {len(built)}/{MAX_SITES} " +
        ("; ".join(f"{label} {per.get(label, 0)}" for _t, _k, label in districts) or "none") +
        ("; " + ", ".join(f"{b} ({d}) at ({x:.0f}, {y:.0f})" for d, b, x, y in built) if built else ""))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items()) or "nothing")))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("no clear site in the Market District or Old Town this run; nothing was built")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
