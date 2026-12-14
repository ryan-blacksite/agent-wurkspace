"""par_board_game_cafes (job 964): board game cafes.

SWARM.md job table, row 964, word for word:
"| 964 | `par_board_game_cafes` | Board game cafes: big-window cafes with long tables, shelves of games
and a coffee counter | `pbgcx_` | `City/Paradise/BoardGameCafes` |  | open |"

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
  enjoy the ambiance of that place while talking to others." So: add places to sit, play and talk; never
  tear out.
- The paradise hangout layer rule: add-only, own prefix and folder, `city_clear.Clearance` before every
  piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
  no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. Every
  RULES.md pass holds. No final pass.

What it builds (label prefix pbgcx_, folder City/Paradise/BoardGameCafes; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
Up to three board game cafes, one per block, in Old Town (ring 2) and the Arts District (both are
cafe-friendly, walkable districts). Each is a low, big-window cafe hall on a paved site:
- the hall: pale stone back wall and corner piers, full-height glass on the front and both long ends with
  slim black mullions and a transom, brass-framed double doors, a deep flat roof with a parapet, coping,
  roof plant and a warm lit name band over the front;
- inside: tall game shelves along the back and one end wall (dark uprights, brass caps, glowing shelf
  under-edges, rows of board-game boxes in varied non-brown colours, some stacked flat), two long
  communal tables with pale stone tops, brass nosing, dark legs and cafe chairs on both sides, a board
  game laid out on each with meeples, dice and cards, a coffee counter with a stone front, brass foot
  rail, pastry case, espresso machine, back-bar cups and menu board, three stools and two pendants, a
  square four-player game table by the window with four chairs, a host desk with a lit register, framed
  game art, a window display of stacked games and a warm "OPEN PLAY" sign;
- the terrace in front: a freestanding awning over cafe tables with chairs, stone planters, two lantern
  posts with a festoon span, a bench, bollards, an A-frame chalkboard and a lit pylon sign with the
  cafe's invented name.
Sites are found at run time with city_clear.Clearance; candidates are tried at each block's centre then at
fixed offsets (kept inside the block line), standing on traced ground only (never water), on a flat enough
spot, outside the River Walk keep-out, and only when the whole site box is clear. Everything is built into
a local Batch and merged only if the site succeeds; the site box is claimed after.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pbgcx_, and nothing else.
  It hides nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales,
  re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops the
  run with the old pbgcx_ build intact.
- No people, no real brands, invented names only, no browns on furniture. Repeated parts are instanced
  (one InstancedStaticMeshComponent actor per part); point lights are few and cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_board_game_cafes.py"
Log: par_board_game_cafes.txt next to this script.
Model: SubQ Savant 1.4 Free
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

P = "pbgcx_"
FOLDER = "City/Paradise/BoardGameCafes"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "paver_border": [LX + "M_Lifex_PaverBorder"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_upper": [SF + "MI_SF_GlassUpper"],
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
    "game_cream": [LX + "M_Lifex_UmbCream"],
    "game_red": [LX + "M_Lifex_FlowerRed"],
    "game_sage": [LX + "M_Lifex_UmbSage"],
    "game_navy": [LX + "M_Lifex_UmbNavy"],
    "game_gold": [SF + "MI_SF_BrassGold"],
    "game_grey": [PL + "M_PLZ_Concrete"],
    "game_teal": [LX + "M_Lifex_AwningTeal"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "lantern": [RB + "M_RB_Lantern"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
}

CAFE_NAMES = ["The Meeple House", "Roll & Roast", "Dice & Drip", "The Board Room",
              "Tabletop & Tonic", "Cardboard Corner", "Pawn & Pour", "The Lucky Meeple"]

GAME_KEYS = ("game_cream", "game_red", "game_sage", "game_navy", "game_gold", "game_grey", "game_teal")
BOARD_KEYS = ("game_navy", "game_sage", "game_red", "game_cream", "game_teal")
MEEPLE_KEYS = ("game_red", "game_gold", "game_cream", "game_sage", "game_navy")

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

SITE_HW, SITE_HD = 1350.0, 1100.0   # site half extents (x, y): 27 m x 22 m
BLOCK_INSET = 300.0                 # site stays this far inside the block line
SITE_TOP_H = 600.0                  # clearance height above the pad (hall roof, parapet, roof vent)
HALL_CX = -700.0                    # hall centre in the site frame (front faces +x)
HALL_W, HALL_D, HALL_H = 1900.0, 1100.0, 430.0
TERR_CX, TERR_W, TERR_D = 585.0, 1330.0, 2000.0
FZ = 4.5                           # interior floor top above the pad
MAX_CAFES = 3
MAX_LIGHTS = 30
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


NO_SHADOW = ("glow", "bulb", "lantern", "wire", "glass", "bloom", "flower", "neon", "candle", "shelf_glow")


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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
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
    """The cafe's ground: a stone plinth stepping into the slope and a paved site with a border band.
    Returns the pad top everything stands on (gz + 16)."""
    pz = gz + 16.0
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("plinth", "stone", 0.0, 0.0, mn - 120.0 - pz, -6.0, 2.0 * SITE_HW, 2.0 * SITE_HD)
    f.box("pave", "pavers", 0.0, 0.0, -6.5, 0.0, 2.0 * SITE_HW - 120.0, 2.0 * SITE_HD - 120.0)
    # border band, its top 0.5 cm below the paving (never coplanar)
    f.box("pave_border", "paver_border", 0.0, 0.0, -6.0, -0.5, 2.0 * SITE_HW - 40.0, 2.0 * SITE_HD - 40.0)
    bump("sites")
    return pz


# ------------------------------------------------------------------ small pieces
def meeple(f, lx, ly, z0, mk):
    """A little wooden-style player piece: cone body and a round head, 0.5 cm into the body."""
    f.cone("meeple_body", mk, lx, ly, z0, z0 + 8.0, 5.0)
    f.ell("meeple_head", mk, lx, ly, z0 + 10.0, 3.0, 3.0, 3.0)


def board_game(f, rng, lx, ly, z0):
    """An open board game on a table: board, a grid of tiles, meeples, dice, a card stack."""
    gf = f.sub(lx, ly, rng.choice((0.0, 15.0, -20.0)), z0)
    bw, bd = rng.uniform(48.0, 66.0), rng.uniform(40.0, 58.0)
    gf.box("bg_board", rng.choice(BOARD_KEYS), 0.0, 0.0, 0.0, 2.0, bw, bd)
    nx, ny = 6, 5
    for i in range(nx):
        for j in range(ny):
            if rng.random() < 0.45:
                continue
            gf.box("bg_tile", rng.choice(GAME_KEYS), -bw / 2.0 + (i + 0.5) * bw / nx,
                   -bd / 2.0 + (j + 0.5) * bd / ny, 2.0, 2.6, bw / nx - 1.5, bd / ny - 1.5)
    for _ in range(5):
        meeple(gf, rng.uniform(-bw / 3.0, bw / 3.0), rng.uniform(-bd / 3.0, bd / 3.0), 2.0,
               rng.choice(MEEPLE_KEYS))
    gf.box("bg_die", "game_cream", bw * 0.32, bd * 0.30, 2.0, 7.0, 5.0, 5.0)
    gf.box("bg_die", "game_cream", bw * 0.22, bd * 0.36, 2.0, 7.0, 5.0, 5.0, yaw=20.0)
    gf.box("bg_cards", "game_red", -bw * 0.30, bd * 0.34, 2.0, 3.8, 14.0, 9.0, yaw=-12.0)
    bump("board games")


def game_shelf(f, rng, lx, ly, z0, length, yaw=0.0):
    """A tall game shelf facing local +y of its turn: dark uprights, brass caps, a back panel, five
    glowing shelves, and rows of board-game boxes in varied non-brown colours (some stacked flat)."""
    sf = f.sub(lx, ly, yaw, z0)
    H, DEPTH = 238.0, 36.0
    nsec = max(2, int(length / 140.0))
    sec = length / nsec
    for s in range(nsec + 1):
        x = -length / 2.0 + s * sec
        sf.box("shelf_upright", "shelf", x, 0.0, -2.0, H, 5.0, DEPTH)
        sf.box("shelf_upright_cap", "brass", x, 0.0, H, H + 5.0, 7.0, DEPTH + 2.0)
    sf.box("shelf_plinth", "shelf", 0.0, 0.0, -2.0, 12.0, length, DEPTH + 4.0)
    sf.box("shelf_back", "shelf", 0.0, -DEPTH / 2.0 + 2.0, 12.0, H, length, 3.0)
    sf.box("shelf_cornice", "brass", 0.0, 0.0, H + 5.0, H + 10.0, length + 4.0, DEPTH + 6.0)
    levels = [14.0, 58.0, 102.0, 146.0, 190.0]
    for lv in levels:
        sf.box("shelf_board", "shelf", 0.0, 0.0, lv - 3.0, lv, length, DEPTH - 4.0)
        sf.box("shelf_strip", "shelf_glow", 0.0, 4.0, lv - 4.0, lv - 3.0, length - 20.0, 1.0)
    for s in range(nsec):
        x0 = -length / 2.0 + s * sec + 6.0
        for lv in levels:
            x = x0 + rng.uniform(0.0, 5.0)
            while x < x0 + sec - 16.0:
                if rng.random() < 0.16:   # a flat stack of big-box games
                    sy = rng.uniform(22.0, 30.0)
                    for k in range(rng.randint(2, 4)):
                        sf.box("game_stack", rng.choice(GAME_KEYS), x + 10.0, 1.0,
                               lv + k * 4.0, lv + (k + 1) * 4.0, 20.0, sy - k * 1.5)
                    x += 24.0
                    continue
                bw = rng.uniform(3.0, 7.0)
                bh = rng.uniform(16.0, 30.0)
                depth = rng.uniform(18.0, 28.0)
                lean = rng.choice((0.0, 0.0, 0.0, 0.0, 5.0))
                mk = rng.choice(GAME_KEYS)
                sf.box("game_box", mk, x + bw / 2.0, 1.0, lv, lv + bh, bw, depth, pitch=lean)
                if rng.random() < 0.30:   # a bright label strip on the spine
                    sf.box("game_label", "glow_warm", x + bw + 0.3, 0.0, lv + bh * 0.55,
                           lv + bh * 0.75, 0.6, depth * 0.55)
                x += bw + rng.uniform(0.2, 1.4)
                if rng.random() < 0.06:
                    x += rng.uniform(3.0, 9.0)
    bump("game shelves")


def cafe_chair(f, lx, ly, z0, yaw=0.0):
    """A cafe chair facing +x of its frame: charcoal frame, pale padded seat and back, brass rail."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "charcoal", 0.0, 0.0, 42.0, 48.0, 42.0, 40.0)
    cf.box("chair_pad", "concrete", 0.0, 0.0, 48.0, 52.0, 38.0, 36.0)
    cf.box("chair_back", "charcoal", -19.0, 0.0, 48.0, 92.0, 4.0, 38.0, pitch=-6.0)
    cf.box("chair_back_pad", "concrete", -16.5, 0.0, 56.0, 88.0, 3.0, 32.0, pitch=-6.0)
    cf.box("chair_rail", "brass", -21.0, 0.0, 88.0, 92.0, 2.0, 40.0)
    for dx, dy in ((-16.0, -16.0), (-16.0, 16.0), (16.0, -16.0), (16.0, 16.0)):
        cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)


def long_table(f, rng, lx, ly, z0, length=900.0):
    """A communal game table: pale stone top with brass nosing, dark apron/legs, two open games,
    cups and a carafe, and cafe chairs down both long sides (facing the table)."""
    tf = f.sub(lx, ly, 0.0, z0)
    W = 150.0
    tf.box("lt_top", "pale", 0.0, 0.0, 70.0, 78.0, W, length)
    tf.box("lt_edge", "brass", 0.0, 0.0, 66.0, 70.0, W + 10.0, length + 10.0)
    tf.box("lt_apron", "black", 0.0, 0.0, 52.0, 66.0, W - 20.0, length - 40.0)
    for sy in (-length / 2.0 + 50.0, 0.0, length / 2.0 - 50.0):
        for sx in (-1.0, 1.0):
            tf.box("lt_leg", "black", sx * (W / 2.0 - 18.0), sy, 0.0, 70.0, 10.0, 10.0)
    tf.box("lt_stretcher", "black", 0.0, 0.0, 18.0, 24.0, 12.0, length - 100.0)
    board_game(tf, rng, 0.0, -length * 0.28, 78.0)
    board_game(tf, rng, 0.0, length * 0.27, 78.0)
    tf.cyl("lt_cup", "game_cream", 34.0, length * 0.44, 78.0, 86.0, 4.0)
    tf.cyl("lt_carafe", "glass", -34.0, length * 0.44, 78.0, 104.0, 5.0)
    tf.cyl("lt_candle", "candle", 0.0, 0.0, 78.0, 86.0, 3.0)
    n = max(2, int(length / 230.0))
    for i in range(n):
        yy = -length / 2.0 + (i + 0.5) * length / n
        for sx in (-1.0, 1.0):
            cafe_chair(tf, sx * (W / 2.0 + 48.0), yy, 0.0, 0.0 if sx < 0 else 180.0)
    bump("long tables")


def square_game_table(f, rng, lx, ly, z0):
    """A square four-player game table by the window with four chairs facing it."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("sqt_top", "pale", 0.0, 0.0, 70.0, 78.0, 120.0, 120.0)
    tf.box("sqt_edge", "brass", 0.0, 0.0, 66.0, 70.0, 128.0, 128.0)
    tf.cyl("sqt_stem", "black", 0.0, 0.0, 2.0, 66.0, 6.0)
    tf.cyl("sqt_foot", "black", 0.0, 0.0, 0.0, 2.0, 34.0)
    board_game(tf, rng, 0.0, 0.0, 78.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        cafe_chair(tf, *rel(0.0, 0.0, a, 108.0, 0.0), 0.0, a + 180.0)
    bump("square game tables")


def coffee_bar(f, rng, lx, ly, z0, yaw=0.0, tag="", top=414.0):
    """The coffee counter facing local +x: stone front, brass trim and foot rail, pale top,
    espresso machine and pastry case, back bar with cups and a menu board, three stools, two pendants."""
    cf = f.sub(lx, ly, yaw, z0)
    W = 520.0
    cf.box("cb_body", "counter_front", 0.0, 0.0, -2.0, 104.0, 60.0, W)
    cf.box("cb_panel", "black", 31.0, 0.0, 14.0, 92.0, 2.0, W - 40.0)
    cf.box("cb_trim", "brass", 31.0, 0.0, 88.0, 92.0, 2.5, W - 40.0)
    cf.box("cb_top", "pale", 0.0, 0.0, 104.0, 110.0, 78.0, W + 20.0)
    cf.box("cb_rail", "brass", 44.0, 0.0, 20.0, 26.0, 4.0, W - 20.0)
    for by in (-W / 2.0 + 40.0, W / 2.0 - 40.0):
        cf.box("cb_rail_br", "brass", 37.0, by, 20.0, 26.0, 14.0, 4.0)
    # back bar
    cf.box("cb_back", "shelf", -150.0, 0.0, -2.0, 250.0, 24.0, W)
    for lv in (90.0, 160.0):
        cf.box("cb_shelf", "shelf", -134.0, 0.0, lv - 3.0, lv, 18.0, W - 60.0)
        cf.box("cb_shelf_light", "counter_glow", -134.0, 0.0, lv - 5.0, lv - 3.0, 8.0, W - 80.0)
        for i in range(10):
            by = -W / 2.0 + 50.0 + i * ((W - 100.0) / 9.0)
            if rng.random() < 0.55:
                cf.cyl("cb_cup", rng.choice(("game_cream", "game_red", "game_grey")), -134.0, by,
                       lv, lv + 9.0, 3.6)
            else:
                cf.cyl("cb_glass", "glass", -134.0, by, lv, lv + 14.0, 3.0)
    cf.box("cb_menu", "black", -137.0, 0.0, 190.0, 244.0, 2.0, 300.0)
    cf.box("cb_menu_edge", "brass", -137.0, 0.0, 186.0, 190.0, 2.5, 304.0)
    cf.text(f"cb_menu_text_{tag}", "COFFEE  TEA  CAKE", -135.5, 0.0, 217.0, 9.0, (255, 226, 186))
    # espresso machine and pastry case on the counter
    cf.box("cb_machine", "steel", -8.0, -120.0, 110.0, 172.0, 42.0, 92.0)
    cf.box("cb_machine_top", "black", -8.0, -120.0, 172.0, 178.0, 46.0, 96.0)
    for by in (-145.0, -95.0):
        cf.cyl("cb_group", "brass", 14.0, by, 128.0, 136.0, 5.0, ry=5.0)
        cf.cyl("cb_drip", "black", 16.0, by, 120.0, 128.0, 6.0, ry=6.0)
    cf.cyl("cb_wand", "steel", 15.0, -70.0, 110.0, 150.0, 1.2)
    cf.box("cb_case_base", "pale", 0.0, 160.0, 110.0, 118.0, 54.0, 124.0)
    cf.box("cb_case_glass", "glass", 0.0, 160.0, 118.0, 158.0, 50.0, 120.0)
    cf.box("cb_case_top", "brass", 0.0, 160.0, 158.0, 162.0, 54.0, 124.0)
    for i in range(4):
        cf.cyl("cb_pastry", "game_cream", 0.0, 120.0 + i * 26.0, 118.0, 125.0, 5.0)
    # stools in front
    for i in range(3):
        sy = -160.0 + i * 160.0
        cf.cyl("cb_stool", "charcoal", 100.0, sy, 58.0, 64.0, 17.0)
        cf.cyl("cb_stool_stem", "black", 100.0, sy, -2.0, 58.0, 2.6)
        cf.cyl("cb_stool_foot", "brass", 100.0, sy, 12.0, 15.0, 14.0)
    # two pendants over the counter
    for sy in (-130.0, 130.0):
        cf.cyl("cb_cord", "black", 0.0, sy, 282.0, top + 4.0, 1.2)   # 4 cm into the ceiling
        cf.cyl("cb_shade", "brass", 0.0, sy, 256.0, 282.0, 22.0)
        cf.ell("cb_bulb", "bulb_warm", 0.0, sy, 252.0, 4.0, 4.0, 6.0)
    bump("coffee counters")


def host_desk(f, lx, ly, z0):
    """A small host/checkout desk with a lit register screen and a stack of games."""
    hf = f.sub(lx, ly, 180.0, z0)
    hf.box("hd_body", "stone", 0.0, 0.0, -2.0, 100.0, 50.0, 160.0)
    hf.box("hd_top", "pale", 0.0, 0.0, 100.0, 106.0, 60.0, 170.0)
    hf.box("hd_screen_back", "black", 0.0, 0.0, 106.0, 136.0, 3.0, 40.0, pitch=-18.0)
    hf.box("hd_screen", "glow_warm", 1.8, 0.0, 108.0, 134.0, 0.6, 34.0, pitch=-18.0)
    for k in range(3):
        hf.box("hd_game_stack", rng_choice_game(k), 0.0, -50.0, 106.0 + k * 4.0, 110.0 + k * 4.0, 26.0, 30.0)
    bump("host desks")


def rng_choice_game(k):
    return GAME_KEYS[k % len(GAME_KEYS)]


def pendant(f, lx, ly, z_top, drop=120.0):
    """A brass pendant on a cord from the ceiling: cord 4 cm into the ceiling, shade, warm bulb."""
    f.cyl("pen_cord", "black", lx, ly, z_top - drop, z_top + 4.0, 1.0)
    f.cyl("pen_shade", "brass", lx, ly, z_top - drop - 24.0, z_top - drop, 20.0)
    f.ell("pen_bulb", "bulb_warm", lx, ly, z_top - drop - 28.0, 4.0, 4.0, 6.0)


def framed_picture(f, lx, ly, zc, w, h, face_yaw, art_mk):
    """A framed game poster on a wall; face_yaw turns its front (+x) into the room."""
    pf = f.sub(lx, ly, face_yaw)
    pf.box("art_frame", "black", 0.0, 0.0, zc - h / 2.0, zc + h / 2.0, 4.0, w + 8.0)
    pf.box("art_mat", "pale", 2.0, 0.0, zc - h / 2.0 + 6.0, zc + h / 2.0 - 6.0, 1.0, w - 4.0)
    pf.box("art_pic", art_mk, 3.0, 0.0, zc - h / 2.0 + 10.0, zc + h / 2.0 - 10.0, 1.0, w - 12.0)
    pf.box("art_edge", "brass", 3.5, 0.0, zc - h / 2.0, zc - h / 2.0 + 2.0, 1.0, w + 8.0)
    bump("framed art")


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
    """A street bench facing local -x of its turn (its back slats stand at local +x): dark metal."""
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
    """A black lantern post: stepped base, pole, brass collar, glazed lantern in a metal frame, cap
    and finial. Returns the lantern top (local x, y, z above f.oz) for a festoon span."""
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
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p0w[1] + (p1w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)   # a real 1 cm cable next to the bulbs
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 1.45, 2.5, 1.6)   # runs into the wire
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0,
                4.0, 4.0, 5.5)
    bump("festoon spans")


def cafe_table(ff, rng, chairs=3):
    """A round terrace table with chairs facing it, a game board, a plate and a bottle on top."""
    ff.cyl("ct_top", "pale", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    board_game(ff, rng, 0.0, 0.0, 73.5)
    ff.cyl("ct_candle", "candle", 22.0, 18.0, 73.0, 77.0, 2.2)
    ff.cyl("ct_plate", "pale", -18.0, 20.0, 73.0, 75.0, 11.0)
    ff.cyl("ct_bottle", "glass", 22.0, -20.0, 73.0, 97.0, 4.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 66.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        cafe_chair(cf, 0.0, 0.0, 0.0)
    bump("cafe tables")


def awning_pergola(f, rng, cx, cy, wx, wy):
    """A freestanding awning over the terrace: four dark posts into a flat cloth roof, a valance
    and warm bulbs under the front edge. Freestanding, so no facade is ever touched."""
    mk = rng.choice(("awning_cream", "awning_teal"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = cx + sx * (wx / 2.0 - 40.0), cy + sy * (wy / 2.0 - 40.0)
            f.cyl("perg_post", "dark_metal", px, py, -2.0, 262.0, 5.0)   # top 2 cm into the roof
            f.cyl("perg_foot", "black", px, py, -3.0, 5.0, 10.0)
            f.cyl("perg_collar", "brass", px, py, 250.0, 260.0, 8.0)
    f.box("perg_roof", mk, cx, cy, 261.0, 264.0, wx + 60.0, wy + 60.0)
    f.box("perg_ridge", "dark_metal", cx, cy, 264.0, 270.0, wx + 40.0, 8.0)
    xe = cx + wx / 2.0 + 20.0
    f.box("perg_valance", mk, xe, cy, 232.0, 262.0, 2.5, wy + 40.0)
    n = max(4, int(wy / 55.0))
    for i in range(n):
        yy = cy - wy / 2.0 + 20.0 + (wy - 40.0) * i / (n - 1)
        f.ell("perg_scallop", mk, xe, yy, 220.0, 1.5, 24.0, 12.0)
        f.cyl("perg_holder", "black", xe, yy, 210.0, 226.0, 0.8)   # foot 2 cm into the bulb
        f.ell("perg_bulb", "bulb_warm" if i % 2 else "bulb_amber", xe, yy, 208.0, 3.2, 3.2, 4.0)
    bump("awning pergolas")


def a_frame_sign(f, lx, ly, z0, yaw=0.0):
    """A chalkboard A-frame with a lit header panel."""
    af = f.sub(lx, ly, yaw, z0)
    af.box("af_board_l", "black", -8.0, 0.0, 0.0, 92.0, 3.0, 70.0, pitch=12.0)
    af.box("af_board_r", "black", 8.0, 0.0, 0.0, 92.0, 3.0, 70.0, pitch=-12.0)
    af.box("af_chalk", "charcoal", -10.5, 0.0, 20.0, 72.0, 0.6, 56.0, pitch=12.0)
    af.box("af_header", "black", 0.0, 0.0, 92.0, 124.0, 5.0, 72.0)
    af.box("af_header_edge", "brass", 0.0, 0.0, 120.0, 124.0, 5.5, 76.0)
    af.text("af_text", "GAME NIGHT", 2.8, 0.0, 107.0, 7.0, (255, 220, 160))
    bump("a-frame signs")


# ------------------------------------------------------------------ the hall
def hall(b, hx, hy, pz, name, rng, tag):
    """The big-window cafe hall: stone back wall and piers, glass front and both long ends with
    slim mullions, brass-framed doors, a roof with parapet and plant, and the full interior."""
    f = Frame(b, hx, hy, pz, 0.0)
    W, D, H = HALL_W, HALL_D, HALL_H
    # floor and roof
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, D + 140.0, W + 140.0)
    f.box("hall_floor_in", "interior_floor", 0.0, 0.0, 0.5, FZ, D, W)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, D + 180.0, W + 180.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, D + 184.0, W + 184.0)
    f.box("hall_roof_deck", "dark_metal", 0.0, 0.0, H + 36.0, H + 40.0, D + 120.0, W + 120.0)
    # parapet + coping round the roof (the side runs butt the front/back ones at the corners)
    for sy in (-1.0, 1.0):
        f.box("roof_parapet", "stone", 0.0, sy * (W / 2.0 + 80.0), H + 36.0, H + 70.0, D + 180.0, 20.0)
        f.box("roof_coping", "pale", 0.0, sy * (W / 2.0 + 80.0), H + 70.0, H + 74.0, D + 190.0, 26.0)
    for sx in (-1.0, 1.0):
        f.box("roof_parapet", "stone", sx * (D / 2.0 + 80.0), 0.0, H + 36.0, H + 70.0, 20.0, W + 140.0)
        f.box("roof_coping", "pale", sx * (D / 2.0 + 80.0), 0.0, H + 70.0, H + 74.0, 26.0, W + 134.0)
    # roof plant
    f.box("roof_hvac", "steel", -150.0, 300.0, H + 40.0, H + 120.0, 220.0, 160.0)
    for k in range(5):
        f.box("roof_louvre", "dark_metal", -150.0, 300.0, H + 50.0 + k * 13.0, H + 57.0 + k * 13.0,
              224.0, 168.0)
    f.box("roof_hatch", "dark_metal", 250.0, -350.0, H + 40.0, H + 70.0, 100.0, 100.0)
    f.cyl("roof_vent", "steel", 250.0, -350.0, H + 70.0, H + 130.0, 16.0)
    f.cyl("roof_vent_cap", "dark_metal", 250.0, -350.0, H + 130.0, H + 138.0, 22.0)
    # back wall (stone) with a dark base band
    f.box("hall_back", "pale", -D / 2.0 + 30.0, 0.0, FZ, H - 26.0, 60.0, W - 180.0)
    f.box("hall_back_base", "stone", -D / 2.0 + 61.5, 0.0, FZ, 100.0, 3.0, W - 180.0)
    f.box("hall_back_band", "brass", -D / 2.0 + 63.75, 0.0, 96.0, 100.0, 0.5, W - 180.0)
    # corner piers
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("hall_pier", "stone", sx * (D / 2.0 - 45.0), sy * (W / 2.0 - 45.0), FZ, H - 26.0,
                  90.0, 90.0)
            f.box("hall_pier_cap", "brass", sx * (D / 2.0 - 45.0), sy * (W / 2.0 - 45.0), H - 30.0,
                  H - 26.0, 94.0, 94.0)
    # long end windows (glass, stone base, black head, mullions)
    for sy in (-1.0, 1.0):
        yy = sy * (W / 2.0 - 4.0)
        f.box("hall_end_base", "stone", 0.0, yy, FZ, 90.0, D - 180.0, 16.0)
        f.box("hall_end_glass", "glass", 0.0, yy, 90.0, H - 60.0, D - 180.0, 3.0)
        f.box("hall_end_head", "black", 0.0, yy, H - 60.0, H - 26.0, D - 180.0, 8.0)
        f.box("hall_end_sill", "brass", 0.0, yy, 86.0, 90.0, D - 180.0, 4.0)
        n = 5
        for i in range(n + 1):
            mx = -D / 2.0 + 90.0 + i * ((D - 180.0) / n)
            f.box("hall_end_mull", "black", mx, yy, 90.0, H - 60.0, 8.0, 8.0)
    # front glass, transom, mullions (between the corner piers)
    xx = D / 2.0 - 4.0
    f.box("hall_sill", "black", xx, 0.0, FZ, 22.0, 8.0, W - 200.0)
    f.box("hall_glass", "glass", xx, 0.0, 22.0, H - 50.0, 3.0, W - 200.0)
    f.box("hall_head", "black", xx, 0.0, H - 50.0, H - 26.0, 8.0, W - 200.0)
    f.box("hall_transom", "black", xx, 0.0, 300.0, 306.0, 8.0, W - 200.0)
    n = 9
    for i in range(n + 1):
        my = -W / 2.0 + 100.0 + i * ((W - 200.0) / n)
        f.box("hall_mull", "black", xx, my, 22.0, H - 50.0, 10.0, 10.0)
    # brass-framed double doors, set proud of the glass line
    f.box("hall_door_l", "glass_upper", D / 2.0 - 1.0, -90.0, FZ, 290.0, 3.0, 84.0)
    f.box("hall_door_r", "glass_upper", D / 2.0 - 1.0, 90.0, FZ, 290.0, 3.0, 84.0)
    f.box("hall_door_frame", "brass", D / 2.0 - 1.0, 0.0, FZ, 296.0, 4.0, 6.0)
    f.box("hall_door_head", "brass", D / 2.0 - 1.0, 0.0, 290.0, 296.0, 4.0, 180.0)
    for dy in (-140.0, 140.0):
        f.box("hall_pull", "brass", D / 2.0 + 2.0, dy, 120.0, 220.0, 4.0, 4.0)
    # front fascia: lit name band
    f.box("hall_fascia", "black", D / 2.0 + 80.0, 0.0, H - 80.0, H - 29.0, 6.0, W + 40.0)
    f.box("hall_band", "glow_warm", D / 2.0 + 83.5, 0.0, H - 72.0, H - 32.0, 1.0, W - 60.0)
    f.text(f"hall_name_{tag}", name, D / 2.0 + 86.0, 0.0, H - 52.0, 18.0, (60, 38, 14))
    # interior ceiling (the roof slab's underside), cove and pendants
    f.box("ceil_cove", "glow_warm", -470.0, 0.0, H - 30.0, H - 26.0, 2.0, W - 180.0)
    for sy in (-1.0, 1.0):
        f.box("ceil_cove", "glow_warm", 35.0, sy * (W / 2.0 - 60.0), H - 30.0, H - 26.0, D - 90.0, 2.0)
    for px, py in ((-220.0, -100.0), (-220.0, 340.0), (100.0, -100.0), (100.0, 340.0), (340.0, 700.0)):
        pendant(f, px, py, H - 26.0, drop=110.0)

    # ---- interior: shelves, tables, counter, host desk, art, window display
    game_shelf(f, rng, -470.0, 0.0, FZ, W - 320.0, yaw=-90.0)          # back wall, front +x
    game_shelf(f, rng, 200.0, W / 2.0 - 50.0, FZ, 500.0, yaw=180.0)     # left wall, front -y
    long_table(f, rng, -220.0, 120.0, FZ, length=820.0)
    long_table(f, rng, 100.0, 120.0, FZ, length=820.0)
    square_game_table(f, rng, 340.0, 700.0, FZ)
    coffee_bar(f, rng, -100.0, -700.0, FZ, yaw=90.0, tag=tag, top=H - 26.0)
    host_desk(f, 400.0, -350.0, FZ)
    for i, py in enumerate((-560.0, -140.0, 280.0)):
        framed_picture(f, -D / 2.0 + 63.0, py, 325.0, 250.0, 140.0, 0.0,
                       ("neon_pink", "neon_cyan", "neon_amber")[i])
    # window display: low plinth with stacked games and a lit OPEN PLAY sign on the glass outside
    f.box("disp_plinth", "stone", 440.0, -650.0, FZ, FZ + 30.0, 90.0, 240.0)
    for k in range(4):
        f.box("disp_game", GAME_KEYS[k], 440.0, -740.0 + k * 55.0, FZ + 30.0 + k * 3.0,
              FZ + 34.0 + k * 3.0, 46.0, 40.0)
    f.box("open_board", "black", D / 2.0 - 1.5, -800.0, 310.0, 380.0, 2.0, 300.0)
    f.text(f"open_text_{tag}", "OPEN PLAY", D / 2.0 + 0.5, -800.0, 345.0, 12.0, (255, 120, 200))
    # lights: few, warm, no shadows
    f.light(f"hall_light_main_{tag}", 0.0, 200.0, 380.0, 220.0, 900.0, (255, 195, 130))
    f.light(f"hall_light_shelf_{tag}", -350.0, 0.0, 360.0, 140.0, 700.0, (255, 200, 140))
    f.light(f"hall_light_counter_{tag}", -100.0, -700.0, 380.0, 160.0, 650.0, (255, 200, 140))
    bump("halls")


def terrace(b, tx, ty, pz, name, rng, tag):
    """The terrace in front of the hall: awning, cafe tables, planters, lantern posts with a festoon
    span, a bench, bollards, an A-frame and the lit pylon sign."""
    f = Frame(b, tx, ty, pz, 0.0)
    # stone starts exactly at the hall floor's front edge: butted, never coplanar
    f.box("ter_stone", "stone_light", 0.0, 0.0, -2.0, 0.5, TERR_W, TERR_D)
    f.box("ter_inlay", "paver_inlay", 0.0, 0.0, 0.5, 0.8, TERR_W - 100.0, 30.0)
    awning_pergola(f, rng, -100.0, 0.0, 900.0, 1500.0)
    for lx, ly in ((-330.0, -430.0), (-330.0, 300.0), (120.0, -430.0), (120.0, 300.0)):
        tf = f.sub(lx, ly, rng.choice((0.0, 90.0, 180.0, 270.0)), 0.5)
        cafe_table(tf, rng, chairs=3)
    for px, py in ((-600.0, 900.0), (450.0, 900.0), (-600.0, -900.0), (450.0, -900.0)):
        planter_box(f, rng, px, py, 0.5, width=170.0)
    tops = []
    for lx in (-560.0, 380.0):
        tops.append(lantern_post(f, lx, -1000.0, h=300.0))
    festoon_span(f, tops[0], tops[1], sag=60.0)
    bench(f, 560.0, 700.0, 180.0)
    a_frame_sign(f, -560.0, 560.0, 0.5, yaw=-20.0)
    for by in (-700.0, -350.0, 0.0, 350.0, 700.0):
        f.cyl("boll_base", "dark_metal", 640.0, by, 0.5, 6.0, 11.0)
        f.cyl("boll_pole", "black", 640.0, by, 5.0, 76.0, 5.0)
        f.cyl("boll_band", "brass", 640.0, by, 70.0, 76.0, 6.2)
        f.cyl("boll_glass", "bulb_warm", 640.0, by, 76.0, 92.0, 4.6)
        f.cyl("boll_cap", "black", 640.0, by, 91.0, 98.0, 6.6)
    # pylon sign at the terrace edge, facing the walk (front +x)
    pf = f.sub(600.0, -700.0, 0.0, 0.5)
    for py in (-150.0, 150.0):
        pf.box("pylon_post", "black", 0.0, py, 0.0, 285.0, 10.0, 10.0)
        pf.cyl("pylon_post_base", "brass", 0.0, py, 0.0, 8.0, 9.0)
    pf.box("pylon_board", "black", 0.0, 0.0, 285.0, 425.0, 14.0, 560.0)
    pf.box("pylon_frame_t", "brass", 0.0, 0.0, 425.0, 432.0, 18.0, 572.0)
    pf.box("pylon_frame_b", "brass", 0.0, 0.0, 278.0, 285.0, 18.0, 572.0)
    for py in (-283.0, 283.0):
        pf.box("pylon_frame_v", "brass", 0.0, py, 285.0, 425.0, 18.0, 6.0)
    for sx in (-1.0, 1.0):
        pf.box("pylon_face", "glow_warm", sx * 8.5, 0.0, 300.0, 410.0, 3.0, 520.0)
        pf.text(f"pylon_name_{tag}", name, sx * 14.0, 0.0, 355.0, 30.0, (24, 20, 16),
                yaw=0.0 if sx > 0 else 180.0)
    f.light(f"ter_light_{tag}", -100.0, 100.0, 300.0, 180.0, 1000.0, (255, 195, 130))
    bump("terraces")


def build_cafe(b, cx, cy, pz, name, rng, tag):
    """The whole board game cafe on its pad (site centre cx, cy, pad top pz)."""
    hall(b, cx + HALL_CX, cy, pz, name, rng, tag)
    terrace(b, cx + TERR_CX, cy, pz, name, rng, tag)


# ------------------------------------------------------------------ finding sites
def try_site(batch, clear, cx, cy, block, label, names, built_count):
    """Try one candidate centre. Returns (cx, cy) when a cafe was built there, else None."""
    what = f"board game cafe {block} ({label})"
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
        build_cafe(local, cx, cy, pz, name, rng, f"s{built_count}")
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"cafe FAILED on {block} ({label}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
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
    """Find one cafe site in this district. Returns True when one was built."""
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
    log(f"{label}: no block had room for a board game cafe this run")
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
    districts = [("oldtown", "oldtown", "Old Town"), ("arts", "west", "Arts District")]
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
        if len(built) >= MAX_CAFES:
            break
        if blocks_by_label[label]:
            seek_one(batch, clear, label, blocks_by_label[label], used_blocks, tried, built, names)
    while len(built) < MAX_CAFES:
        progress = False
        for _theme, _key, label in districts:
            if len(built) >= MAX_CAFES:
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
    log(f"cafes built: {len(built)}/{MAX_CAFES} " +
        ("; ".join(f"{label} {per.get(label, 0)}" for _t, _k, label in districts) or "none") +
        ("; " + ", ".join(f"{b} ({d}) at ({x:.0f}, {y:.0f})" for d, b, x, y in built) if built else ""))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("no clear site in Old Town or the Arts District this run; nothing was built")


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
