"""par_escape_room_halls (job 986): Escape room halls with themed fronts, a waiting lounge and a bar.

SWARM.md job table, row 986, word for word:
"| 986 | `par_escape_room_halls` | Escape room halls: themed fronts in a row, a waiting lounge and a bar |
`perhx_` | `City/Paradise/EscapeRoomHalls` |  | open |"

Governing text (copied from RULES.md / SWARM.md, kept word for word where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete
  anything already built... The only actors you destroy are your own prefix's, at the start of your run."
  "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)`
  at the start, and call `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip
  it and log what was in the way. After you place something big, `claim(...)` its box. Stand things on
  `clear.ground(x, y)`, never on a guessed height." "Stay in your job's places (the "Where" line in
  `SWARM.md`)." "Scripts only, one shared checkout... Don't add big files... build from engine shapes and
  the existing materials."
- SWARM.md top (Dec 13, utopia): "We need to remember this needs to be utopia. Tons of places to hang out like
  clubs, bars, pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and enjoy the
  ambiance of that place while talking to others." So: add places to sit and talk, never tear out.
- SWARM.md, the paradise hangout rules (the "Paradise layer" sections): additions only, your own prefix and
  folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
  finds nothing usable, invented names, no people, no real brands, no browns on furniture, never Ryan's
  tower, clear of every earlier job's pieces. Every RULES.md pass holds. No final pass.

What it builds (label prefix perhx_, folder City/Paradise/EscapeRoomHalls; engine shapes and existing
materials only, no new assets, nothing saved, nothing hidden, nothing removed except its own prefix):
up to two escape-room venues, each a lit entertainment hall on a paved pad:
  - the hall: charcoal plaster walls with a dark stone base, a brass string course and coping, a glazed
    lobby bay at one end of the front, a deep flat roof with a parapet, rooftop plant and a big lit name sign;
  - five themed fronts in a row, each a recessed porch with an invented room name and genre line, a framed
    door, a glowing transom, a corbelled arch with a keystone and a themed crest, two lit display vitrines
    with themed props, an under-sign neon strip, a pair of wall sconces, a floor mat and a rope stanchion:
    The Hollow Library (haunted archive: sage, brass, warm light), Tomb of Ra (sandstone and gold),
    The Seance Parlour (plum velvet and pink neon), Blackbeard's Brig (navy, brass and lanterns) and
    Starfall Lab (steel and cyan);
  - the waiting lounge: a rug with facing sofas round a coffee table of games and candles, armchairs, a
    communal games table with chairs, a reception counter with a back shelf, monitor and brass bell, a
    locker bank with a bench, a hall-of-fame board, a briefing-room door, a clock, framed posters, plants
    and a warm cove ceiling;
  - the bar: a long dark-stone counter with a fluted front, brass foot rail and marble top, six velvet
    stools, a mirrored back-bar with three glass shelves of bottles and glassware, three taps, a coffee
    machine, brass pendant globes, a menu board and two high tables;
  - outside: the forecourt with paver inlay bands and a keyhole roundel, a lit pylon sign, a giant brass key
    sculpture on a plinth, a rope queue, benches, stone planters with shrubs and flowers, bollards, a bin,
    a sandwich board and festoon lights on posts.
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Point
lights are few and cast no shadows; bulbs, neon and glow strips are emissive materials. No people, no real
brands, invented names only, no browns on furniture.

Where (found at run time, nothing guessed in advance): the blocks of the paradise districts, tried in a
seeded order (oldtown, music, market, fashion, arts, strip, cinema, campus, resort, wellness, gardens,
techpark, lakeside, sports, hillside), one venue per district at most. A block is tried at its centre and
at offsets that keep the whole 51 x 37 m apron inside the block line (never a street or sidewalk). A
candidate passes only when traced ground (`clear.ground`, land but never the bay water surface) exists at
every sample point, varies by at most 250 cm, and the whole apron box is clear under
`city_clear.Clearance` (which is also what keeps every district building and every earlier paradise piece
untouched). The venue stands on a stone pad from 40 cm under the lowest sampled ground to the highest
sampled ground + 16 cm, and the apron is claimed after it is built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with perhx_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it
  hides nothing. Materials are all loaded and checked before anything is destroyed.
- Every site is checked with city_clear.Clearance.is_clear before anything is placed for it and claimed
  afterwards. A venue whose builder raises is logged with its traceback and its partial pieces are
  dropped (built into its own Batch, merged only on success).
- Units are centimetres, z is up. Pad heights come from traced ground only (`clear.ground`), never a
  guessed height.

Run in the live editor (PC session only):
    py "Scripts/par_escape_room_halls.py"
Log: par_escape_room_halls.txt next to this script. Safe to re-run: it destroys every perhx_ actor first.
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

P = "perhx_"
FOLDER = "City/Paradise/EscapeRoomHalls"

PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
PD = "/Game/Bay/ParkDetail/"
ROOF = "/Game/City/Rooftops/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "paver_band": [LX + "M_Lifex_PaverBand"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [LX + "M_Lifex_Soil"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_upper": [SF + "MI_SF_GlassUpper"],
    "int_dark": [SF + "MI_SF_IntDark"],
    "int_floor": [SF + "MI_SF_InteriorFloor"],
    "marble": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "warm_strip": [SF + "MI_SF_WarmStrip"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "candle": [LX + "M_Lifex_Candle"],
    "velvet_navy": [SF + "MI_SF_PlasterNavy", SF + "MI_SF_ClothA"],
    "velvet_plum": [SF + "MI_SF_ClothB"],
    "velvet_green": [LX + "M_Lifex_UmbSage", SF + "MI_SF_ClothC"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "sign_black": [SG + "M_SGN_Black"],
    "bottle": [SF + "MI_SF_Bottle"],
    "art_a": [SF + "MI_SF_ArtA"],
    "art_b": [SF + "MI_SF_ArtB"],
    "art_c": [SF + "MI_SF_ArtC"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "roof_black": [ROOF + "M_Roof_Black"],
    "roof_grey": [ROOF + "M_Roof_Grey"],
    "roof_metal": [ROOF + "M_Roof_Metal"],
}

# Invented names only (never a real street, business or brand).
VENUE_NAMES = ["PARADOX KEY", "THE LAST DOOR", "CIPHER HOUSE", "VANISHING POINT", "ROOM THIRTEEN"]
THEMES = [
    {"key": "library", "name": "THE HOLLOW LIBRARY", "tag": "A HAUNTED ARCHIVE",
     "trim": "brass", "panel": "velvet_green", "glow": "glow_warm", "neon": "neon_amber"},
    {"key": "tomb", "name": "TOMB OF RA", "tag": "OUT OF THE DYNASTY",
     "trim": "brass", "panel": "stone", "glow": "glow_warm", "neon": "neon_amber"},
    {"key": "seance", "name": "THE SEANCE PARLOUR", "tag": "SIX GUESTS. ONE SPIRIT.",
     "trim": "steel", "panel": "velvet_plum", "glow": "glow_warm", "neon": "neon_pink"},
    {"key": "brig", "name": "BLACKBEARD'S BRIG", "tag": "PLUNDER OR PERISH",
     "trim": "brass", "panel": "velvet_navy", "glow": "glow_warm", "neon": "neon_amber"},
    {"key": "starfall", "name": "STARFALL LAB", "tag": "THE SIGNAL IS ALIVE",
     "trim": "steel", "panel": "int_dark", "glow": "glow_cool", "neon": "neon_cyan"},
]
GENRE_ROWS = ["SIX PLAYERS", "60 MINUTES", "AGE 12+", "NEW ROOM"]

DISTRICT_ORDER = ["oldtown", "music", "market", "fashion", "arts", "strip", "cinema", "campus",
                  "resort", "wellness", "gardens", "techpark", "lakeside", "sports", "hillside"]
MAX_VENUES = 2
SITE_W, SITE_D = 5100.0, 3700.0    # clearance footprint = pad + 250 cm lawn ring each side
PAD_W, PAD_D = 4600.0, 3200.0      # paved pad
FLAT_TOL = 250.0                  # max ground spread under a venue (cm)
BUILD_TOP = 1100.0                # tallest piece above the pad top (roof sign)

LOG = []
COUNT = {}
SKIPPED = []
M = {}
RUN_TAG = [""]      # "_<district>_<block>" while a venue builds: keeps every text and light label unique
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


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
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base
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


NO_SHADOW = ("glow", "bulb", "neon", "glass", "wire", "candle", "warm_strip", "drum", "art")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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
        """A z-up cylinder stretched from world point p0 to world point p1 (ropes, festoon wires)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label + RUN_TAG[0], text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label + RUN_TAG[0], x, y, z, intensity, radius, rgb))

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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def land(clear, x, y):
    """Ground top at x, y, or None on no hit or on the bay water surface (a venue never floats on water)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 8.0:
        return None
    return z


def _perimeter(cx, cy, hw, hd, step=700.0):
    """Points every step along a rectangle's perimeter, corners included."""
    pts = []
    nx = max(1, int(math.ceil(2.0 * hw / step)))
    ny = max(1, int(math.ceil(2.0 * hd / step)))
    for i in range(nx + 1):
        x = cx - hw + 2.0 * hw * i / nx
        pts.append((x, cy - hd))
        pts.append((x, cy + hd))
    for j in range(1, ny):
        y = cy - hd + 2.0 * hd * j / ny
        pts.append((cx - hw, y))
        pts.append((cx + hw, y))
    return pts


# ------------------------------------------------------------------ small street pieces
def planter_box(f, lx, ly, z0, rng, width=180.0):
    """A stone planter: body, lip overlapping it 0.5 cm, soil below the lip top, clipped leaves and blooms."""
    pf = f.sub(lx, ly, 0.0, z0)
    pf.box("fb_body", "planter", 0.0, 0.0, -2.0, 44.0, 44.0, width)
    pf.box("fb_lip", "marble", 0.0, 0.0, 43.5, 50.0, 50.0, width + 8.0)   # 0.5 into the body
    pf.box("fb_soil", "soil", 0.0, 0.0, 46.0, 49.5, 34.0, width - 14.0)   # 0.5 below the lip top
    n = max(2, int(width / 32.0))
    for i in range(n):
        u = -width / 2.0 + 16.0 + (width - 32.0) * i / (n - 1)
        zz = 54.0 + rng.uniform(0.0, 8.0)
        pf.ell("fb_leaf", "shrub", rng.uniform(-6.0, 6.0), u, zz, 16.0, 16.0, 12.0)
        if i % 2 == 0:
            pf.ell("fb_flower", "flower_white" if (i // 2) % 2 else "flower_red", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    f.cyl("bol_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 8.0, 12.0)
    f.cyl("bol_post", "dark_metal", lx, ly, z0 + 8.0, z0 + 88.0, 6.5)
    f.cyl("bol_collar", "brass", lx, ly, z0 + 82.0, z0 + 90.0, 8.0)
    f.ell("bol_cap", "brass", lx, ly, z0 + 90.0, 6.5, 6.5, 4.0)
    bump("bollards")


def bench(f, lx, ly, z0, yaw=0.0):
    """A street bench facing local +x of its turn: dark metal slats on two end frames."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0,
               3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def waste_bin(f, lx, ly, z0):
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 90.0, 20.0)
    f.cyl("bin_band", "brass", lx, ly, z0 + 70.0, z0 + 76.0, 21.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 90.0, z0 + 96.0, 21.5)
    bump("bins")


def festoon(f, x0, y0, x1, y1, z0, z1, sag=50.0, step=220.0):
    """A sagging wire with warm bulbs between two points (frame-local x, y and z above f.oz)."""
    p0 = f.world(x0, y0)
    p1 = f.world(x1, y1)
    za, zb = f.oz + z0, f.oz + z1
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    za + (zb - za) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 1.45, 2.5, 1.6)
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 6.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def lantern_post(f, lx, ly, z0, h=300.0):
    """A black lantern post with a glazed lantern and a brass finial."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 36.0, 15.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 36.0, z0 + 52.0, 10.5)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 50.0, z0 + h - 44.0, 5.5)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 46.0, z0 + h - 38.0, 7.5)
    f.box("lamp_lantern", "glow_warm", lx, ly, z0 + h - 40.0, z0 + h + 12.0, 24.0, 24.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 40.0, z0 + h - 36.0, 30.0, 30.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 12.5, ly + sy * 12.5, z0 + h - 38.0, z0 + h + 14.0,
                  3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h + 12.0, z0 + h + 16.0, 29.0, 29.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 42.0, 24.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h + 38.0, z0 + h + 48.0, 4.0)
    bump("lantern posts")


def stanchion(f, lx, ly, z0):
    """A brass rope post."""
    f.cyl("stan_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 15.0)
    f.cyl("stan_post", "brass", lx, ly, z0 + 4.0, z0 + 92.0, 3.2)
    f.ell("stan_ball", "brass", lx, ly, z0 + 94.0, 4.5, 4.5, 4.5)
    bump("stanchions")


def rope_span(f, p0, p1, z0, sag=14.0):
    """A velvet rope between two posts (frame-local x, y), sagging a little."""
    a = f.world(p0[0], p0[1])
    c = f.world(p1[0], p1[1])
    n = 8
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t,
                    f.oz + z0 - sag * 4.0 * t * (1.0 - t)))
    for p, q in zip(pts, pts[1:]):
        f.b.seg("rope", "velvet_navy", p, q, 1.8)
    bump("rope spans")


# ------------------------------------------------------------------ furniture
def sofa(f, lx, ly, z0, yaw=0.0, fabric="velvet_navy", cushion="cream"):
    """A sofa facing local +x of its turn."""
    sf = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-38.0, -105.0), (-38.0, 105.0), (34.0, -105.0), (34.0, 105.0)):
        sf.box("sofa_leg", "black", dx, dy, -2.0, 10.0, 5.0, 5.0)
    sf.box("sofa_base", fabric, 0.0, 0.0, 10.0, 34.0, 92.0, 250.0)
    sf.box("sofa_seat", cushion, 4.0, 0.0, 34.0, 46.0, 84.0, 238.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", fabric, 2.0, sy * 121.0, 10.0, 62.0, 88.0, 16.0)
        sf.box("sofa_arm_top", cushion, 2.0, sy * 121.0, 62.0, 68.0, 90.0, 18.0)
    sf.box("sofa_back", fabric, -45.0, 0.0, 34.0, 92.0, 12.0, 250.0)
    for sy in (-60.0, 60.0):
        sf.box("sofa_back_cush", cushion, -34.0, sy, 46.0, 86.0, 14.0, 108.0, pitch=-6.0)
    for sy in (-85.0, 85.0):
        sf.box("sofa_pillow", "velvet_plum" if sy < 0 else "velvet_green", -24.0, sy, 46.0, 68.0,
               8.0, 34.0, pitch=-10.0)
    bump("sofas")


def armchair(f, lx, ly, z0, yaw=0.0, fabric="velvet_plum", cushion="cream"):
    af = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-30.0, -30.0), (-30.0, 30.0), (28.0, -30.0), (28.0, 30.0)):
        af.box("arm_leg", "black", dx, dy, -2.0, 12.0, 4.0, 4.0)
    af.box("arm_seat", fabric, 0.0, 0.0, 12.0, 38.0, 74.0, 76.0)
    af.box("arm_cushion", cushion, 3.0, 0.0, 38.0, 48.0, 64.0, 64.0)
    af.box("arm_back", fabric, -36.0, 0.0, 38.0, 100.0, 12.0, 76.0, pitch=-8.0)
    af.box("arm_back_pad", cushion, -28.0, 0.0, 48.0, 92.0, 8.0, 60.0, pitch=-8.0)
    for sy in (-1.0, 1.0):
        af.box("arm_side", fabric, 0.0, sy * 40.0, 12.0, 58.0, 74.0, 10.0)
        af.box("arm_side_top", cushion, 0.0, sy * 40.0, 58.0, 64.0, 76.0, 12.0)
    bump("armchairs")


def coffee_table(f, lx, ly, z0, rng, w=150.0, d=90.0):
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ct_top", "marble", 0.0, 0.0, 40.0, 46.0, w, d)
    tf.box("ct_edge", "brass", 0.0, 0.0, 37.0, 40.0, w + 4.0, d + 4.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("ct_leg", "dark_metal", sx * (w / 2.0 - 10.0), sy * (d / 2.0 - 10.0), -2.0, 40.5,
                   3.0, 3.0)
    tf.box("ct_book1", rng.choice(("art_a", "art_b", "velvet_green")), -w / 2.0 + 26.0, 0.0,
           46.0, 49.0, 34.0, 24.0, yaw=7.0)
    tf.box("ct_book2", rng.choice(("art_c", "cream", "velvet_plum")), -w / 2.0 + 24.0, 2.0,
           49.0, 51.5, 30.0, 21.0, yaw=-5.0)
    tf.cyl("ct_candle", "candle", w / 2.0 - 30.0, 18.0, 46.0, 58.0, 3.5)
    tf.cyl("ct_candle_dish", "brass", w / 2.0 - 30.0, 18.0, 46.0, 48.0, 6.5)
    tf.ell("ct_flame", "bulb_amber", w / 2.0 - 30.0, 18.0, 60.0, 1.4, 1.4, 2.6)
    tf.box("ct_board", "charcoal", 24.0, -18.0, 46.0, 48.0, 44.0, 34.0, yaw=-11.0)
    for i in range(4):
        tf.cyl("ct_piece", "brass" if i % 2 else "cream", 14.0 + 7.0 * i, -26.0 + 5.0 * i, 48.0,
               50.5, 2.2)
    bump("coffee tables")


def side_table(f, lx, ly, z0, rng):
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("st_foot", "black", 0.0, 0.0, -2.0, 2.0, 22.0)
    tf.cyl("st_stem", "black", 0.0, 0.0, 2.0, 52.0, 3.0)
    tf.cyl("st_top", "marble", 0.0, 0.0, 52.0, 57.0, 28.0)
    tf.cyl("st_rim", "brass", 0.0, 0.0, 50.5, 53.0, 29.0)
    tf.cyl("st_cup", "cream", 12.0, -8.0, 57.0, 64.0, 3.4)
    tf.box("st_book", rng.choice(("art_a", "art_b", "velvet_green")), -8.0, 6.0, 57.0, 60.0,
           20.0, 14.0, yaw=12.0)
    bump("side tables")


def floor_lamp(f, lx, ly, z0):
    f.cyl("fl_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 15.0)
    f.cyl("fl_stem", "brass", lx, ly, z0 + 3.0, z0 + 150.0, 2.0)
    f.cyl("fl_shade", "warm_strip", lx, ly, z0 + 148.0, z0 + 176.0, 19.0)
    f.cyl("fl_cap", "black", lx, ly, z0 + 176.0, z0 + 180.0, 19.5)
    f.ell("fl_bulb", "bulb_warm", lx, ly, z0 + 160.0, 4.0, 4.0, 6.0)
    bump("floor lamps")


def stool(f, lx, ly, z0, seat="velvet_plum"):
    f.cyl("stl_foot", "brass", lx, ly, z0 - 2.0, z0 + 2.0, 15.0)
    f.cyl("stl_stem", "dark_metal", lx, ly, z0 + 2.0, z0 + 58.0, 2.6)
    f.cyl("stl_seat", seat, lx, ly, z0 + 58.0, z0 + 66.0, 17.0)
    f.cyl("stl_seat_rim", "brass", lx, ly, z0 + 56.0, z0 + 58.5, 17.5)
    bump("stools")


def bistro_chair(f, lx, ly, z0, yaw=0.0, pad="velvet_plum"):
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("ch_seat", pad, 0.0, 0.0, 43.0, 47.0, 40.0, 38.0)
    cf.box("ch_seat_rim", "brass", 0.0, 0.0, 41.0, 43.5, 42.0, 40.0)
    cf.box("ch_back", pad, -18.0, 0.0, 47.0, 86.0, 3.5, 36.0)
    cf.box("ch_back_rail", "brass", -20.5, 0.0, 82.0, 86.0, 2.0, 36.0)
    for dx, dy in ((-16.0, -15.0), (-16.0, 15.0), (16.0, -15.0), (16.0, 15.0)):
        cf.box("ch_leg", "dark_metal", dx, dy, 0.0, 43.5, 2.4, 2.4)
    bump("chairs")


def high_table(f, lx, ly, z0, yaw=0.0):
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("ht_edge", "brass", 0.0, 0.0, 98.0, 100.0, 35.0)
    tf.cyl("ht_top", "marble", 0.0, 0.0, 100.0, 105.0, 34.0)
    tf.cyl("ht_stem", "dark_metal", 0.0, 0.0, 2.0, 98.0, 3.4)
    tf.cyl("ht_foot", "black", 0.0, 0.0, -2.0, 2.0, 24.0)
    tf.cyl("ht_candle", "candle", 0.0, 0.0, 105.0, 113.0, 3.0)
    tf.ell("ht_flame", "bulb_amber", 0.0, 0.0, 115.0, 1.4, 1.4, 2.4)
    bump("high tables")


def rug(f, lx, ly, z0, w, d, mk="velvet_navy", trim="brass"):
    """A rug with a border showing round its edge: the border top is 0.1 cm below the field top."""
    f.box("rug_border", trim, lx, ly, z0 - 1.0, z0 + 0.9, w + 8.0, d + 8.0)
    f.box("rug_field", mk, lx, ly, z0, z0 + 1.0, w, d)


def framed_poster(f, lx, ly, zc, w, h, yaw, mk="art_a"):
    pf = f.sub(lx, ly, yaw)
    pf.box("poster_frame", "black", 0.0, 0.0, zc - h / 2.0 - 3.0, zc + h / 2.0 + 3.0, 4.0, w + 6.0)
    pf.box("poster_mat", "cream", 2.2, 0.0, zc - h / 2.0, zc + h / 2.0, 1.0, w)
    pf.box("poster_art", mk, 3.4, 0.0, zc - h / 2.0 + 4.0, zc + h / 2.0 - 4.0, 1.0, w - 8.0)
    pf.box("poster_glow", "glow_warm", 4.3, 0.0, zc + h / 2.0 - 3.0, zc + h / 2.0 - 1.0, 0.8, w - 8.0)
    bump("posters")


def wall_sconce(f, lx, ly, zc, face_yaw=0.0):
    sf = f.sub(lx, ly, face_yaw)
    sf.box("sc_bracket", "brass", -4.0, 0.0, zc - 2.0, zc + 2.0, 8.0, 4.0)
    sf.cyl("sc_stem", "brass", 0.0, 0.0, zc - 10.0, zc + 2.0, 1.6)
    sf.cyl("sc_shade", "glow_warm", 0.0, 0.0, zc - 20.0, zc - 8.0, 7.0)
    sf.cyl("sc_cap", "brass", 0.0, 0.0, zc - 22.0, zc - 19.0, 7.5)
    sf.ell("sc_bulb", "bulb_warm", 0.0, 0.0, zc - 14.0, 2.2, 2.2, 3.4)
    bump("sconces")


def shelf_bottles(f, lx, ly, z0, length, rng):
    """Bottles and glasses on a shelf run (the shelf itself is built by the caller)."""
    n = max(2, int(length / 34.0))
    for i in range(n):
        u = -length / 2.0 + 18.0 + (length - 36.0) * i / (n - 1)
        h = rng.uniform(20.0, 30.0)
        if rng.random() < 0.62:
            f.cyl("btl_body", "bottle", lx, ly + u, z0, z0 + h, rng.uniform(2.4, 3.4))
            f.cyl("btl_neck", "bottle", lx, ly + u, z0 + h, z0 + h + rng.uniform(5.0, 9.0), 1.2)
            f.cyl("btl_cap", "brass" if rng.random() < 0.4 else "black", lx, ly + u,
                  z0 + h + 7.0, z0 + h + 9.0, 1.5)
        else:
            f.cyl("gls_body", "glass", lx, ly + u, z0, z0 + rng.uniform(10.0, 15.0), 2.6)
            f.cyl("gls_stem", "glass", lx, ly + u, z0 + 4.0, z0 + 8.0, 1.0)
    bump("bottles")


def pendant_globe(f, lx, ly, z_ceil, z_top):
    f.cyl("pd_cord", "black", lx, ly, z_top, z_ceil + 2.0, 0.8)
    f.cyl("pd_cap", "brass", lx, ly, z_ceil - 6.0, z_ceil, 5.0)
    f.ell("pd_shade", "brass", lx, ly, z_top + 8.0, 9.0, 9.0, 10.0)
    f.ell("pd_glass", "glass", lx, ly, z_top + 8.0, 7.5, 7.5, 8.5)
    f.ell("pd_bulb", "bulb_warm", lx, ly, z_top + 5.0, 3.2, 3.2, 4.0)
    bump("pendants")


def ceiling_spot(f, lx, ly, z_ceil, mk="glow_warm"):
    f.cyl("spot_body", "black", lx, ly, z_ceil - 8.0, z_ceil, 4.0)
    f.cyl("spot_lens", mk, lx, ly, z_ceil - 10.0, z_ceil - 8.0, 3.4)
    bump("ceiling spots")


# ------------------------------------------------------------------ the venue shell
BX0, BX1 = -1900.0, 500.0          # interior x range (front facade at BX1)
BY0, BY1 = -1500.0, 1500.0         # interior y range
WALL = 40.0
H_WALL = 560.0                    # wall top
CEIL = 500.0                      # interior ceiling underside
ROOF = 40.0                       # roof slab
PARAPET = 640.0
BAY = 500.0                       # front bay width (6 bays: five themed + the lobby)
BAYS = 6


def bay_centre(i):
    return BY0 + (i + 0.5) * BAY


def shell(f):
    """Floor, walls, ceiling, roof, parapet and coping of one venue."""
    cx = (BX0 + BX1) / 2.0
    wid = BX1 - BX0
    dep = BY1 - BY0
    # floor: slab from below the pad to +4, finish to +6 (a 6 cm step up from the forecourt)
    f.box("floor_slab", "concrete", cx, 0.0, -2.0, 4.0, wid, dep)
    f.box("floor_finish", "int_floor", cx, 0.0, 4.0, 6.0, wid - 20.0, dep - 20.0)
    f.box("floor_inlay", "brass", cx, 0.0, 5.5, 6.5, wid - 120.0, 6.0)
    f.box("floor_inlay_x", "brass", cx, 0.0, 5.4, 6.4, 6.0, dep - 120.0)   # 0.1 lower: no coplanar tops
    # back wall and end walls
    f.box("wall_back", "charcoal", BX0 + WALL / 2.0, 0.0, 0.0, H_WALL, WALL, dep)
    f.box("wall_end", "charcoal", cx, BY0 + WALL / 2.0, 0.0, H_WALL, wid, WALL)
    f.box("wall_end", "charcoal", cx, BY1 - WALL / 2.0, 0.0, H_WALL, wid, WALL)
    f.box("wall_base", "stone_dark", BX0 + WALL + 3.0, 0.0, 0.0, 44.0, 6.0, dep - 4.0)
    # ceiling over the hall, with a warm cove round its edge
    f.box("ceil_slab", "int_dark", cx, 0.0, CEIL, CEIL + 20.0, wid - 80.0, dep - 80.0)
    f.box("lobby_ceil", "int_dark", 480.0, bay_centre(BAYS - 1), CEIL, CEIL + 20.0, 40.0, 460.0)
    for sy in (-1.0, 1.0):
        f.box("ceil_cove", "warm_strip", cx, sy * (dep / 2.0 - 60.0), CEIL - 14.0, CEIL - 4.0,
              wid - 160.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box("ceil_cove", "warm_strip", cx + sx * (wid / 2.0 - 60.0), 0.0, CEIL - 14.0, CEIL - 4.0,
              8.0, dep - 160.0)
    # roof, parapet and coping
    f.box("roof_slab", "roof_grey", cx, 0.0, H_WALL, H_WALL + ROOF, wid + 80.0, dep + 80.0)
    f.box("roof_membrane", "roof_black", cx, 0.0, H_WALL + ROOF - 0.5, H_WALL + ROOF + 1.5, wid + 40.0,
          dep + 40.0)
    for sy in (-1.0, 1.0):
        f.box("parapet", "charcoal", cx, sy * (dep / 2.0 + 25.0), H_WALL + ROOF, PARAPET, wid + 90.0, 30.0)
        f.box("coping", "brass", cx, sy * (dep / 2.0 + 25.0), PARAPET, PARAPET + 6.0, wid + 96.0, 36.0)
    for sx in (-1.0, 1.0):
        f.box("parapet", "charcoal", cx + sx * (wid / 2.0 + 25.0), 0.0, H_WALL + ROOF, PARAPET, 30.0,
              dep + 90.0)
        f.box("coping", "brass", cx + sx * (wid / 2.0 + 25.0), 0.0, PARAPET, PARAPET + 6.0, 36.0,
              dep + 96.0)
    # a brass string course on the inside faces of the walls
    for sy in (-1.0, 1.0):
        f.box("string_course", "brass", cx, sy * (dep / 2.0 - WALL - 1.5), 330.0, 338.0, wid - 8.0, 3.0)
    f.box("string_course", "brass", BX0 + WALL + 1.5, 0.0, 330.0, 338.0, 3.0, dep - 8.0)
    bump("halls")


def rooftop(f, venue_name):
    """Rooftop plant and the big lit name sign over the front."""
    base = H_WALL + ROOF + 1.0      # 0.5 into the roof membrane: nothing floats
    f.box("hvac_body", "roof_metal", -1100.0, -700.0, base, base + 118.0, 380.0, 260.0)
    f.box("hvac_louvre", "dark_metal", -1100.0, -700.0, base + 82.0, base + 102.0, 340.0, 266.0)
    f.cyl("hvac_fan", "dark_metal", -1100.0, -700.0, base + 118.0, base + 130.0, 64.0)
    f.cyl("hvac_fan_hub", "black", -1100.0, -700.0, base + 130.0, base + 135.0, 14.0)
    for i, (vx, vy) in enumerate(((-450.0, 900.0), (-420.0, 1050.0), (-470.0, 1200.0))):
        f.cyl("vent_pipe", "steel", vx, vy, base, base + 88.0 + i * 12.0, 8.0)
        f.cone("vent_cap", "steel", vx, vy, base + 88.0 + i * 12.0, base + 104.0 + i * 12.0, 14.0)
    f.box("roof_hatch", "dark_metal", -100.0, -1150.0, base, base + 24.0, 110.0, 110.0)
    # name sign on the roof front, facing +x
    for sy in (-300.0, 300.0):
        f.box("rsign_post", "dark_metal", 160.0, sy, base, base + 240.0, 14.0, 14.0)
        f.box("rsign_post_cap", "brass", 160.0, sy, base + 240.0, base + 248.0, 18.0, 18.0)
    f.box("rsign_board", "sign_black", 168.0, 0.0, base + 150.0, base + 248.0, 12.0, 720.0)
    f.box("rsign_edge", "glow_warm", 174.0, 0.0, base + 156.0, base + 242.0, 1.0, 700.0)
    f.text("rsign_text", venue_name, 176.0, 0.0, base + 200.0, 40.0, (255, 226, 186))
    bump("rooftop signs")


# ------------------------------------------------------------------ the themed fronts
def vitrine(f, ly, theme, rng, z0):
    """A lit display cabinet in the back wall of a themed porch: glass front, lit back, themed props."""
    vf = f.sub(-180.0, ly, 0.0, z0)
    W, H = 80.0, 170.0     # the wall opening is 84 wide: a 2 cm reveal each side
    vf.box("vit_back", "int_dark", -34.0, 0.0, 0.0, H, 4.0, W)
    vf.box("vit_side", "black", -17.0, -W / 2.0, 0.0, H, 38.0, 3.0)
    vf.box("vit_side", "black", -17.0, W / 2.0, 0.0, H, 38.0, 3.0)
    vf.box("vit_floor", "marble", -17.0, 0.0, 0.0, 4.0, 38.0, W)
    vf.box("vit_top", "black", -17.0, 0.0, H - 4.0, H, 38.0, W)
    vf.box("vit_glow", "glow_warm", -31.0, 0.0, 6.0, H - 6.0, 1.0, W - 8.0)
    vf.box("vit_shelf", "brass", -18.0, 0.0, H * 0.5, H * 0.5 + 3.0, 34.0, W - 8.0)
    # 1 cm proud of the wall face, never coplanar
    vf.box("vit_glass", "glass", 1.0, 0.0, 4.0, H - 4.0, 1.5, W - 6.0)
    if theme == "library":
        for i in range(3):
            vf.box("vp_book", rng.choice(("art_a", "art_b", "velvet_green", "cream")),
                   -14.0, -20.0 + i * 16.0, 4.0 + i * 9.0, 13.0 + i * 9.0, 16.0, 12.0,
                   yaw=rng.uniform(-14.0, 14.0))
        vf.cyl("vp_candle", "candle", -14.0, 26.0, H * 0.5 + 3.0, H * 0.5 + 15.0, 3.2)
        vf.ell("vp_flame", "bulb_amber", -14.0, 26.0, H * 0.5 + 17.0, 1.5, 1.5, 2.6)
        vf.ell("vp_raven", "black", -12.0, 4.0, H - 16.0, 8.0, 4.0, 7.0)
    elif theme == "tomb":
        vf.cyl("vp_urn", "brass", -14.0, -18.0, 4.0, 34.0, 9.0)
        vf.cone("vp_urn_lid", "brass", -14.0, -18.0, 34.0, 44.0, 10.0)
        vf.cyl("vp_urn2", "stone_white", -14.0, 20.0, 4.0, 28.0, 7.0)
        vf.ell("vp_scarab", "brass", -14.0, 0.0, H * 0.5 + 8.0, 6.0, 5.0, 4.0)
        vf.box("vp_tablet", "stone_dark", -16.0, 0.0, H * 0.5 + 3.0, H - 8.0, 2.0, 40.0)
        for i in range(3):
            vf.box("vp_glyph", "glow_warm", -14.8, 0.0, H * 0.5 + 18.0 + i * 12.0,
                   H * 0.5 + 22.0 + i * 12.0, 0.8, 30.0)
    elif theme == "seance":
        vf.cyl("vp_stand_foot", "brass", -14.0, -16.0, 4.0, 6.0, 12.0)
        vf.cyl("vp_stand", "brass", -14.0, -16.0, 6.0, 20.0, 4.0)
        vf.ell("vp_ball", "glass_upper", -14.0, -16.0, 30.0, 12.0, 12.0, 12.0)
        vf.ell("vp_ball_glow", "glow_warm", -14.0, -16.0, 30.0, 7.0, 7.0, 7.0)
        for j, sy in enumerate((2.0, 16.0, 30.0)):
            hh = 18.0 + j * 8.0
            vf.cyl("vp_tall_candle", "candle", -14.0, sy, 4.0, 4.0 + hh, 2.2)
            vf.ell("vp_small_flame", "bulb_amber", -14.0, sy, 6.0 + hh, 1.2, 1.2, 2.0)
        vf.box("vp_ouija", "charcoal", -14.0, 22.0, H * 0.5 + 3.0, H * 0.5 + 5.0, 10.0, 34.0, yaw=8.0)
    elif theme == "brig":
        vf.ell("vp_rum", "bottle", -14.0, -18.0, 16.0, 6.0, 6.0, 13.0)
        vf.cyl("vp_rum_neck", "bottle", -14.0, -18.0, 28.0, 38.0, 2.0)
        for k in range(3):
            vf.cyl("vp_coin", "brass", -14.0, 12.0, 4.0 + k * 2.0, 6.0 + k * 2.0, 9.0 - k)
        # a small brass anchor on the shelf
        vf.box("vp_anchor", "brass", -14.0, 0.0, H * 0.5 + 3.0, H * 0.5 + 33.0, 2.0, 3.0)
        vf.box("vp_anchor_stock", "brass", -14.0, 0.0, H * 0.5 + 29.0, H * 0.5 + 32.0, 2.0, 20.0)
        for sy in (-1.0, 1.0):
            vf.box("vp_anchor_fluke", "brass", -14.0, sy * 6.0, H * 0.5 + 4.0, H * 0.5 + 10.0,
                   2.0, 14.0, roll=sy * 35.0)
        vf.cyl("vp_anchor_ring", "brass", -14.0, 0.0, H * 0.5 + 33.0, H * 0.5 + 37.0, 3.0)
    else:  # starfall
        vf.cyl("vp_orb_stand", "steel", -14.0, -18.0, 4.0, 20.0, 6.0)
        vf.ell("vp_orb", "glow_cool", -14.0, -18.0, 30.0, 10.0, 10.0, 10.0)
        vf.box("vp_console", "int_dark", -16.0, 16.0, 4.0, 40.0, 14.0, 34.0, pitch=-18.0)
        for i in range(3):
            vf.box("vp_key", "neon_cyan" if i % 2 else "glow_cool", -10.0, 6.0 + i * 8.0,
                   26.0 + i * 3.0, 28.0 + i * 3.0, 1.0, 4.0)
        vf.cyl("vp_antenna", "steel", -14.0, 20.0, 4.0, H - 10.0, 1.2)
        vf.ell("vp_antenna_tip", "bulb_warm", -14.0, 20.0, H - 8.0, 2.0, 2.0, 2.0)
    bump("vitrines")


def theme_motif(f, theme, z0):
    """A small themed crest over the door, mounted on the porch's back wall in the tympanum."""
    mf = f.sub(-176.0, 0.0)
    if theme == "library":
        for i in range(3):
            mf.box("motif_book", ("art_a", "art_b", "velvet_green")[i], 0.0, 0.0, z0 + i * 8.0,
                   z0 + 8.0 + i * 8.0, 16.0, 30.0 - i * 4.0, yaw=(-6.0, 4.0, 0.0)[i])
        mf.cyl("motif_candle", "candle", 0.0, 22.0, z0, z0 + 16.0, 3.0)
        mf.ell("motif_flame", "bulb_amber", 0.0, 22.0, z0 + 18.0, 1.6, 1.6, 2.8)
    elif theme == "tomb":
        mf.box("motif_obelisk", "stone", 0.0, 0.0, z0, z0 + 40.0, 10.0, 10.0)
        mf.cone("motif_obelisk_top", "brass", 0.0, 0.0, z0 + 40.0, z0 + 52.0, 7.0)
        for sy in (-18.0, 18.0):
            mf.box("motif_column", "brass", 0.0, sy, z0, z0 + 28.0, 6.0, 6.0)
            mf.box("motif_cap", "brass", 0.0, sy, z0 + 28.0, z0 + 32.0, 9.0, 9.0)
    elif theme == "seance":
        mf.cyl("motif_stand", "brass", 0.0, 0.0, z0, z0 + 12.0, 8.0)
        mf.ell("motif_glow", "glow_warm", 0.0, 0.0, z0 + 22.0, 7.0, 7.0, 7.0)
        mf.ell("motif_ball", "glass_upper", 0.0, 0.0, z0 + 22.0, 12.0, 12.0, 12.0)
        for sy in (-20.0, 20.0):
            mf.cyl("motif_candle", "candle", 0.0, sy, z0, z0 + 14.0, 2.0)
            mf.ell("motif_flame", "bulb_amber", 0.0, sy, z0 + 16.0, 1.2, 1.2, 2.2)
    elif theme == "brig":
        mf.box("motif_anchor", "brass", 0.0, 0.0, z0 + 6.0, z0 + 38.0, 4.0, 3.0)
        mf.box("motif_stock", "brass", 0.0, 0.0, z0 + 31.0, z0 + 34.0, 4.0, 26.0)
        mf.cyl("motif_ring", "brass", 0.0, 0.0, z0 + 38.0, z0 + 42.0, 4.0)
        for sy in (-1.0, 1.0):
            mf.box("motif_fluke", "brass", 0.0, sy * 8.0, z0 + 4.0, z0 + 12.0, 4.0, 20.0,
                   roll=sy * 35.0)
    else:  # starfall
        mf.rod("motif_ring", "steel", 0.0, 0.0, z0 + 20.0, 4.0, 16.0, pitch=90.0)
        mf.rod("motif_ring2", "neon_cyan", 0.0, 0.0, z0 + 20.0, 2.0, 14.0, pitch=90.0)
        mf.ell("motif_core", "glow_cool", 0.0, 0.0, z0 + 20.0, 9.0, 9.0, 9.0)
        for k in range(3):
            a = math.radians(30.0 + k * 120.0)
            py, pz = 26.0 * math.cos(a), z0 + 20.0 + 26.0 * math.sin(a)
            mf.box("motif_fin", "steel", 0.0, py, pz - 4.0, pz + 4.0, 3.0, 8.0)
    bump("theme motifs")


def themed_front(f, i, th, rng):
    """One themed front in a 500 cm bay: porch, door, transom, corbelled arch, crest, vitrines, sign band,
    neon, sconces, mat and a rope post. Faces local +x (the front facade line)."""
    bf = f.sub(BX1, bay_centre(i), 0.0, 0.0)
    HALF, DOOR, VY = 210.0, 50.0, 138.0
    VW_WALL = 84.0      # wall opening; the 80 cm cabinet leaves a 2 cm reveal each side
    # back wall (door wall), 16 thick, with holes for the door and the two vitrines
    wx0, wx1 = -196.0, -180.0
    wc = (wx0 + wx1) / 2.0
    for sy in (-1.0, 1.0):
        bf.box("porch_back", "charcoal",
               wc, sy * (VY + VW_WALL / 2.0 + (HALF - VY - VW_WALL / 2.0) / 2.0),
               0.0, 420.0, 16.0, HALF - VY - VW_WALL / 2.0)
        bf.box("porch_back", "charcoal",
               wc, sy * (VY - VW_WALL / 2.0 - (VY - VW_WALL / 2.0 - DOOR) / 2.0),
               0.0, 420.0, 16.0, VY - VW_WALL / 2.0 - DOOR)
        bf.box("porch_back", "charcoal", wc, sy * VY, 0.0, 48.0, 16.0, VW_WALL)
        bf.box("porch_back", "charcoal", wc, sy * VY, 218.0, 420.0, 16.0, VW_WALL)
    bf.box("porch_back", "charcoal", wc, 0.0, 276.0, 420.0, 16.0, 2.0 * DOOR)
    # porch side walls and ceiling
    for sy in (-1.0, 1.0):
        bf.box("porch_side", "charcoal", -90.0, sy * (HALF + 10.0), 0.0, 420.0, 180.0, 20.0)
        bf.box("porch_side_trim", "stone_dark", -9.0, sy * (HALF + 4.0), 0.0, 420.0, 22.0, 8.0)
    bf.box("porch_ceil", "int_dark", -90.0, 0.0, 416.0, 420.0, 180.0, 2.0 * HALF)
    bf.box("porch_ceil_glow", "warm_strip", -90.0, 0.0, 412.0, 416.0, 160.0, 2.0 * (HALF - 20.0))
    # door: frame, leaf, panels, handle, kick plate
    bf.box("door_frame", th["trim"], -172.0, -53.0, 0.0, 280.0, 10.0, 6.0)
    bf.box("door_frame", th["trim"], -172.0, 53.0, 0.0, 280.0, 10.0, 6.0)
    bf.box("door_frame_top", th["trim"], -172.0, 0.0, 274.0, 280.0, 10.0, 112.0)
    bf.box("door_leaf", th["panel"], -176.0, 0.0, 2.0, 274.0, 8.0, 100.0)
    bf.box("door_panel_a", "int_dark", -171.5, 0.0, 30.0, 116.0, 1.0, 66.0)
    bf.box("door_panel_b", "int_dark", -171.5, 0.0, 132.0, 232.0, 1.0, 66.0)
    bf.box("door_kick", "brass", -171.0, 0.0, 2.0, 22.0, 1.5, 96.0)
    bf.cyl("door_handle_plate", "brass", -169.5, 34.0, 102.0, 138.0, 3.2)
    bf.cyl("door_handle", "brass", -167.5, 34.0, 112.0, 128.0, 2.2)
    # transom above the door, 0.5 cm off the wall face (never coplanar)
    bf.box("transom_glass", th["glow"], -178.5, 0.0, 282.0, 320.0, 2.0, 96.0)
    bf.box("transom_bar", "black", -177.5, 0.0, 300.0, 303.0, 2.5, 100.0)
    bf.box("transom_frame", th["trim"], -177.0, 0.0, 320.0, 326.0, 5.0, 108.0)
    # corbelled arch over the porch opening, then a keystone
    for z0, z1, w in ((326.0, 340.0, 200.0), (340.0, 354.0, 172.0), (354.0, 368.0, 144.0),
                     (368.0, 382.0, 116.0), (382.0, 396.0, 88.0)):
        bf.box("arch_course", "stone_white", -4.0, 0.0, z0, z1, 16.0, w)
        bf.box("arch_course_edge", th["trim"], 5.5, 0.0, z0, z1 - 3.0, 3.0, w + 4.0)
    bf.box("keystone", th["trim"], -2.0, 0.0, 396.0, 416.0, 16.0, 22.0)
    # crest in the tympanum
    theme_motif(bf, th["key"], 330.0)
    # two vitrines flanking the door
    for sy in (-1.0, 1.0):
        vitrine(bf, sy * VY, th["key"], rng, 48.0)
    # sconces flanking the door on the back wall
    for sy in (-1.0, 1.0):
        wall_sconce(bf, -176.0, sy * 80.0, 300.0, face_yaw=0.0)
    # spandrel over the arch up to the sign band
    bf.box("spandrel", "charcoal", 0.0, 0.0, 420.0, 446.0, 16.0, 2.0 * (HALF + 20.0))
    # sign band, its back on the spandrel face (never floating)
    bf.box("sign_board", "sign_black", 14.0, 0.0, 446.0, 510.0, 12.0, 444.0)
    bf.box("sign_edge_t", th["trim"], 20.0, 0.0, 508.0, 514.0, 3.0, 448.0)
    bf.box("sign_edge_b", th["trim"], 20.0, 0.0, 442.0, 448.0, 3.0, 448.0)
    bf.box("sign_face", th["glow"], 20.5, 0.0, 452.0, 504.0, 1.0, 424.0)
    bf.text(f"sign_name_{i}", th["name"], 22.5, 0.0, 484.0, 17.0, (52, 34, 12))
    bf.text(f"sign_tag_{i}", th["tag"], 22.5, 0.0, 462.0, 8.0, (64, 42, 16))
    # neon wash on the spandrel face (attached, not floating) and a glow strip under it
    bf.box("neon_under", th["neon"], 8.5, 0.0, 430.0, 436.0, 1.0, 400.0)
    bf.box("arch_glow", th["glow"], 8.5, 0.0, 424.0, 430.0, 1.0, 300.0)
    # mat and a rope post outside
    bf.box("door_mat", "charcoal", 60.0, 0.0, 0.0, 2.0, 110.0, 150.0)
    stanchion(bf, 50.0, -190.0, 0.0)
    bump("themed fronts")


def lobby_front(f, venue_name):
    """The glazed lobby bay at the +y end of the row: mullions, double doors, canopy and signs."""
    lf = f.sub(BX1, bay_centre(BAYS - 1), 0.0, 0.0)
    W = BAY - 100.0     # keeps the glass clear of the end wall's inner face
    lf.box("lob_sill", "black", -4.5, 0.0, 0.0, 26.0, 9.0, W)
    lf.box("lob_glass", "glass", -4.0, 0.0, 26.0, 420.0, 3.0, W)
    lf.box("lob_glow", "warm_strip", -14.0, 0.0, 26.0, 32.0, 1.0, W - 30.0)   # a low light cove on the sill
    n = 5
    for k in range(n + 1):
        my = -W / 2.0 + W * k / n
        lf.box("lob_mullion", "black", -3.0, my, 26.0, 420.0, 8.0, 9.0)
    lf.box("lob_head", "black", -3.0, 0.0, 420.0, 446.0, 10.0, W + 8.0)
    for sy in (-1.0, 1.0):
        lf.box("lob_door", "glass_upper", 2.0, sy * 55.0, 2.0, 300.0, 4.0, 104.0)
        lf.box("lob_door_stile", "brass", 4.5, sy * 105.0, 2.0, 300.0, 2.0, 6.0)
        lf.cyl("lob_pull", "brass", 6.0, sy * 12.0, 110.0, 210.0, 2.4)
    lf.box("lob_door_top", "brass", 4.0, 0.0, 296.0, 304.0, 4.0, 216.0)
    # canopy over the doors, on two columns, with a lit soffit and the entrance sign
    for sy in (-1.0, 1.0):
        lf.cyl("canopy_col", "dark_metal", 300.0, sy * 200.0, 0.0, 436.0, 6.0)
        lf.cyl("canopy_col_base", "black", 300.0, sy * 200.0, -2.0, 12.0, 13.0)
        lf.cyl("canopy_col_collar", "brass", 300.0, sy * 200.0, 424.0, 436.0, 8.0)
    lf.box("canopy_top", "dark_metal", 168.0, 0.0, 436.0, 452.0, 344.0, 420.0)
    lf.box("canopy_soffit", "warm_strip", 140.0, 0.0, 430.0, 436.0, 300.0, 380.0)
    lf.box("canopy_fascia", "sign_black", 330.0, 0.0, 404.0, 438.0, 14.0, 420.0)
    lf.box("canopy_edge", "brass", 338.0, 0.0, 402.0, 406.0, 3.0, 424.0)
    lf.text("lob_canopy_text", "LOUNGE  &  BAR", 338.0, 0.0, 420.0, 15.0, (255, 220, 170))
    lf.box("lob_mat", "charcoal", 90.0, 0.0, 0.0, 2.0, 160.0, 240.0)
    # sign band over the lobby bay, its back on the head
    lf.box("lob_sign_board", "sign_black", 14.0, 0.0, 446.0, 510.0, 12.0, 444.0)
    lf.box("lob_sign_edge", "brass", 20.0, 0.0, 442.0, 448.0, 3.0, 448.0)
    lf.box("lob_sign_face", "glow_warm", 20.5, 0.0, 452.0, 504.0, 1.0, 424.0)
    lf.text("lob_name", venue_name, 22.5, 0.0, 478.0, 20.0, (52, 34, 12))
    stanchion(lf, 140.0, -180.0, 0.0)
    stanchion(lf, 140.0, 180.0, 0.0)
    rope_span(lf, (140.0, -180.0), (140.0, 180.0), 88.0)
    f.light("lob_light", 200.0, bay_centre(BAYS - 1), 418.0, 260.0, 900.0, (255, 200, 140))
    bump("lobby fronts")


# ------------------------------------------------------------------ interior
def reception(f, rng):
    """The check-in counter by the lobby doors, facing +y, with its back shelf and dressing."""
    rf = f.sub(-100.0, 940.0, 90.0, 6.0)     # local +x of rf points +y (toward the entrance)
    rf.box("rec_body", "stone_dark", 0.0, 0.0, -4.0, 104.0, 72.0, 380.0)
    rf.box("rec_front_panel", "black", 36.5, 0.0, 14.0, 92.0, 2.0, 330.0)
    rf.box("rec_front_trim", "brass", 37.5, 0.0, 86.0, 92.0, 2.5, 340.0)
    rf.box("rec_top", "marble", 2.0, 0.0, 104.0, 112.0, 86.0, 400.0)
    rf.box("rec_top_edge", "brass", 46.0, 0.0, 102.0, 105.0, 2.0, 404.0)
    rf.box("rec_kick", "brass", 38.0, 0.0, -4.0, 10.0, 2.0, 340.0)
    rf.box("rec_monitor", "black", 10.0, -40.0, 112.0, 140.0, 4.0, 34.0, pitch=-12.0)
    rf.box("rec_screen", "glow_cool", 12.5, -40.0, 114.0, 136.0, 1.0, 28.0)
    rf.cyl("rec_bell", "brass", 20.0, 50.0, 112.0, 118.0, 6.0)
    rf.ell("rec_bell_top", "brass", 20.0, 50.0, 120.0, 3.0, 3.0, 2.0)
    rf.box("rec_ledger", "cream", 6.0, 12.0, 112.0, 116.0, 30.0, 22.0, yaw=9.0)
    rf.cyl("rec_key_bowl", "brass", 16.0, 88.0, 112.0, 117.0, 12.0)
    for _ in range(5):
        rf.box("rec_key", "brass", 16.0 + rng.uniform(-5.0, 5.0), 88.0 + rng.uniform(-5.0, 5.0),
               117.0, 118.0, 6.0, 1.6, yaw=rng.uniform(0.0, 180.0))
    rf.box("rec_back", "int_dark", -58.0, 0.0, -2.0, 240.0, 10.0, 360.0)
    for lv in (90.0, 150.0, 210.0):
        rf.box("rec_shelf", "marble", -52.0, 0.0, lv - 3.0, lv, 18.0, 340.0)
        rf.box("rec_shelf_glow", "warm_strip", -48.0, 0.0, lv + 14.0, lv + 16.0, 1.0, 320.0)
        for k in range(9):
            if rng.random() < 0.6:
                rf.box("rec_box", rng.choice(("art_a", "art_b", "velvet_green", "cream")),
                       -52.0, -140.0 + k * 36.0, lv, lv + rng.uniform(10.0, 22.0), 10.0, 22.0)
    rf.box("rec_header", "sign_black", -58.0, 0.0, 240.0, 274.0, 10.0, 300.0)
    rf.text("rec_title", "CHECK IN", -51.5, 0.0, 258.0, 13.0, (255, 220, 170))
    bump("reception desks")


def locker_bank(f):
    """Twelve lockers with a bench along the +y wall."""
    lf = f.sub(-1150.0, BY1 - WALL - 22.0, 180.0, 6.0)   # faces -y into the room
    lf.box("lk_body", "int_dark", 0.0, 0.0, 0.0, 210.0, 40.0, 640.0)
    lf.box("lk_top", "brass", 0.0, 0.0, 210.0, 216.0, 44.0, 648.0)
    for row in range(3):
        for col in range(4):
            y = -240.0 + col * 160.0
            z = 18.0 + row * 64.0
            lf.box("lk_door", "dark_metal", 21.0, y, z, z + 56.0, 2.0, 142.0)
            lf.box("lk_door_trim", "brass", 22.5, y, z + 48.0, z + 52.0, 1.0, 132.0)
            lf.box("lk_handle", "brass", 23.0, y + 54.0, z + 24.0, z + 34.0, 1.5, 5.0)
            lf.box("lk_number", "glow_warm", 22.8, y - 54.0, z + 24.0, z + 30.0, 0.8, 14.0)
    lf.box("lk_bench", "marble", 90.0, 0.0, 42.0, 48.0, 90.0, 600.0)
    for sy in (-240.0, 240.0):
        lf.box("lk_bench_leg", "dark_metal", 90.0, sy, 0.0, 42.0, 8.0, 8.0)
    lf.box("lk_sign", "sign_black", 22.0, 0.0, 216.0, 252.0, 4.0, 300.0)
    lf.text("lk_title", "LOCKERS", 25.0, 0.0, 234.0, 12.0, (255, 220, 170))
    bump("locker banks")


def leaderboard(f):
    """A big hall-of-fame board on the back wall."""
    bf = f.sub(BX0 + WALL + 2.0, 700.0, 0.0, 6.0)     # frame back 2 cm into the wall
    bf.box("lb_frame", "black", 0.0, 0.0, 120.0, 330.0, 6.0, 420.0)
    bf.box("lb_face", "int_dark", 3.5, 0.0, 126.0, 324.0, 1.0, 408.0)
    bf.box("lb_head", "brass", 4.5, 0.0, 300.0, 320.0, 1.0, 400.0)
    bf.text("lb_title", "HALL OF FAME", 6.0, 0.0, 310.0, 12.0, (60, 40, 14))
    rows = ["THE NIGHTJARS", "SIX OF SPADES", "ROOM 13 REGULARS", "THE LAST MINUTE", "COPPER CLOCK"]
    for i, nm in enumerate(rows):
        z = 274.0 - i * 30.0
        bf.box("lb_row", "charcoal", 4.0, 0.0, z - 11.0, z + 11.0, 1.0, 392.0)
        bf.text(f"lb_row_{i}", f"{i + 1}.  {nm}", 5.0, -60.0, z, 8.0, (255, 214, 170))
        bf.box("lb_time", "glow_warm", 5.0, 150.0, z - 4.0, z + 4.0, 0.6, 60.0)
        bf.box("lb_stars", "neon_amber" if i == 0 else "brass", 5.0, 120.0, z - 2.0, z + 2.0, 0.6, 10.0)
    bump("leaderboards")


def briefing_door(f):
    """A door to the briefing room on the back wall, with a lit sign over it."""
    df = f.sub(BX0 + WALL, -1150.0, 0.0, 6.0)     # origin on the wall face
    df.box("br_door", "velvet_navy", -1.0, 0.0, 0.0, 240.0, 6.0, 130.0)
    df.box("br_frame", "brass", 2.0, -68.0, 0.0, 250.0, 4.0, 8.0)
    df.box("br_frame", "brass", 2.0, 68.0, 0.0, 250.0, 4.0, 8.0)
    df.box("br_frame_top", "brass", 2.0, 0.0, 244.0, 252.0, 4.0, 144.0)
    df.cyl("br_handle", "brass", 5.0, 46.0, 104.0, 120.0, 2.4)
    df.box("br_sign", "sign_black", 3.0, 0.0, 262.0, 300.0, 6.0, 180.0)
    df.box("br_sign_glow", "glow_warm", 6.5, 0.0, 266.0, 296.0, 0.8, 168.0)
    df.text("br_sign_text", "BRIEFING", 7.5, 0.0, 281.0, 9.0, (60, 40, 14))
    bump("briefing doors")


def clock(f):
    x = BX0 + WALL
    f.rod("clk_rim", "black", x + 2.0, 300.0, 406.0, 4.0, 34.0, pitch=90.0)      # -2..+2: into the wall
    f.rod("clk_face", "stone_white", x + 4.0, 300.0, 406.0, 2.0, 30.0, pitch=90.0)
    f.box("clk_hand_h", "black", x + 5.5, 300.0, 382.0, 406.0, 1.0, 2.2)
    f.box("clk_hand_m", "black", x + 5.5, 310.0, 405.0, 407.0, 1.0, 20.0)
    f.rod("clk_hub", "brass", x + 6.0, 300.0, 406.0, 2.0, 2.5, pitch=90.0)
    bump("clocks")


def games_table(f, rng):
    """A big communal table with four chairs, stacked games and a lamp."""
    tf = f.sub(-1000.0, 1120.0, 0.0, 6.0)
    tf.box("gt_top", "marble", 0.0, 0.0, 70.0, 76.0, 220.0, 120.0)
    tf.box("gt_edge", "brass", 0.0, 0.0, 67.0, 70.0, 224.0, 124.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("gt_leg", "dark_metal", sx * 92.0, sy * 44.0, -2.0, 70.5, 5.0, 5.0)
    for i in range(5):
        tf.box("gt_game", rng.choice(("art_a", "art_b", "art_c", "velvet_green", "cream")),
               -40.0 + i * 5.0, -20.0 + i * 9.0, 76.0 + i * 5.0, 81.0 + i * 5.0, 44.0, 34.0,
               yaw=rng.uniform(-10.0, 10.0))
    tf.cyl("gt_lamp_base", "brass", 70.0, 34.0, 76.0, 80.0, 8.0)
    tf.cyl("gt_lamp_stem", "brass", 70.0, 34.0, 80.0, 112.0, 1.6)
    tf.cyl("gt_lamp_shade", "warm_strip", 70.0, 34.0, 112.0, 128.0, 12.0)
    tf.ell("gt_lamp_bulb", "bulb_warm", 70.0, 34.0, 118.0, 3.0, 3.0, 4.2)
    for k in range(4):
        a = k * 90.0 + 45.0
        px, py = rel(0.0, 0.0, a, 92.0, 0.0)
        bistro_chair(tf, px, py, 0.0, yaw=a + 180.0, pad="velvet_green")
    bump("games tables")


def bar(f, rng):
    """The bar: long counter, fluted front, brass rail, marble top, six stools, back-bar, pendants."""
    bf = f.sub(-1550.0, -520.0, 0.0, 6.0)
    LEN = 760.0
    bf.box("bar_body", "stone_dark", 0.0, 0.0, -4.0, 104.0, 80.0, LEN)
    for k in range(17):
        bf.box("bar_flute", "black", 40.5, -LEN / 2.0 + 22.0 + k * 44.0, 10.0, 94.0, 2.0, 18.0)
    bf.box("bar_kick", "brass", 41.0, 0.0, -4.0, 10.0, 1.5, LEN - 20.0)
    bf.box("bar_top", "marble", 4.0, 0.0, 104.0, 112.0, 100.0, LEN + 24.0)
    bf.box("bar_top_edge", "brass", 54.0, 0.0, 102.0, 105.0, 2.0, LEN + 28.0)
    bf.box("bar_rail", "brass", 44.0, 0.0, 20.0, 26.0, 4.0, LEN - 40.0)
    for sy in (-1.0, 1.0):
        bf.cyl("bar_rail_post", "brass", 43.5, sy * (LEN / 2.0 - 30.0), 0.0, 24.0, 2.0)
    bf.box("bar_under_glow", "warm_strip", 43.0, 0.0, 90.0, 94.0, 1.0, LEN - 60.0)
    bf.box("bar_tray", "steel", 10.0, 120.0, 112.0, 114.0, 46.0, 90.0)
    for k in range(6):
        stool(bf, 96.0, -LEN / 2.0 + 70.0 + k * 124.0, 0.0, seat="velvet_plum")
    # back-bar: tall dark unit, mirror, three glass shelves, bottles, taps, coffee machine
    bf.box("bb_unit", "int_dark", -250.0, 0.0, -2.0, 350.0, 30.0, LEN - 40.0)
    bf.box("bb_mirror", "glass", -234.0, 0.0, 120.0, 330.0, 1.0, LEN - 120.0)
    bf.box("bb_top", "brass", -250.0, 0.0, 350.0, 356.0, 34.0, LEN - 30.0)
    for lv in (150.0, 216.0, 282.0):
        bf.box("bb_shelf", "glass", -222.0, 0.0, lv - 3.0, lv, 23.0, LEN - 120.0)
        bf.box("bb_shelf_glow", "warm_strip", -220.0, 0.0, lv - 5.0, lv - 3.0, 1.0, LEN - 130.0)
        shelf_bottles(bf, -222.0, 0.0, lv, LEN - 160.0, rng)
    bf.box("bb_lower", "stone_dark", -250.0, 0.0, -2.0, 110.0, 26.0, LEN - 60.0)
    bf.box("bb_lower_top", "marble", -250.0, 0.0, 110.0, 116.0, 30.0, LEN - 50.0)
    for k in range(3):
        ty = -120.0 + k * 120.0
        bf.cyl("tap_post", "brass", -246.0, ty, 116.0, 170.0, 2.0)
        bf.box("tap_handle", "brass", -246.0, ty, 168.0, 174.0, 4.0, 18.0)
        bf.cone("tap_spout", "brass", -242.0, ty, 150.0, 160.0, 2.4)
    bf.box("coffee_body", "black", -246.0, 250.0, 116.0, 200.0, 26.0, 60.0)
    bf.box("coffee_face", "steel", -233.0, 250.0, 150.0, 190.0, 1.0, 48.0)
    bf.cyl("coffee_spout", "steel", -238.0, 250.0, 132.0, 140.0, 2.2)
    bf.box("coffee_drip", "steel", -238.0, 250.0, 118.0, 122.0, 12.0, 40.0)
    for k in range(8):
        bf.cyl("hang_glass", "glass", 20.0, -180.0 + k * 50.0, 150.0, 166.0, 3.4)
    bf.box("hang_rack", "brass", 20.0, 0.0, 166.0, 170.0, 2.0, 420.0)
    for sy in (-180.0, 180.0):
        bf.cyl("hang_rod", "black", 20.0, sy, 170.0, CEIL + 2.0, 0.6)
    for k in range(4):
        pendant_globe(bf, 0.0, -270.0 + k * 180.0, CEIL, 360.0)
    # hanging menu board between the counter and the back-bar, on two rods into the ceiling
    for sy in (-180.0, 180.0):
        bf.cyl("menu_rod", "black", -150.0, sy, 420.0, CEIL + 2.0, 0.8)
    bf.box("menu_board", "sign_black", -150.0, 0.0, 380.0, 420.0, 2.0, 430.0)
    bf.box("menu_glow", "glow_warm", -148.5, 0.0, 385.0, 415.0, 0.5, 416.0)
    bf.text("menu_text", "COCKTAILS  MOCKTAILS  COFFEE", -147.0, 0.0, 400.0, 10.0, (54, 36, 14))
    high_table(f, -1000.0, -1020.0, 6.0)
    high_table(f, -1000.0, -180.0, 6.0)
    for k in range(3):
        stool(f, -900.0, -1080.0 + k * 60.0, 6.0, seat="velvet_navy")
        stool(f, -900.0, -240.0 + k * 60.0, 6.0, seat="velvet_navy")
    # banquette against the -y wall, its back to the wall, chairs facing it
    bq = f.sub(-900.0, BY0 + WALL + 32.0, 90.0, 6.0)   # local +x faces +y, into the room
    bq.box("bq_base", "velvet_navy", 0.0, 0.0, -2.0, 40.0, 260.0, 60.0)
    bq.box("bq_seat", "cream", 0.0, 0.0, 40.0, 52.0, 250.0, 54.0)
    bq.box("bq_back", "velvet_navy", -26.0, 0.0, 52.0, 130.0, 12.0, 260.0, pitch=6.0)
    for k in range(2):
        bq.box("bq_pillow", ("velvet_plum", "velvet_green")[k], -8.0, -70.0 + k * 140.0, 52.0, 78.0,
               8.0, 44.0, pitch=10.0)
    for k in range(3):
        bistro_chair(bq, 90.0, -80.0 + k * 80.0, 0.0, yaw=180.0, pad="velvet_plum")
    bump("bars")


def briefing_table(f, rng):
    """A round table with six chairs and a map on top: where a team reads its brief."""
    tf = f.sub(-1450.0, 1080.0, 0.0, 6.0)
    tf.cyl("bt_edge", "brass", 0.0, 0.0, 70.0, 72.0, 92.0)
    tf.cyl("bt_top", "marble", 0.0, 0.0, 72.0, 78.0, 90.0)
    tf.cyl("bt_stem", "dark_metal", 0.0, 0.0, 2.0, 70.0, 5.0)
    tf.cyl("bt_foot", "black", 0.0, 0.0, -2.0, 2.0, 34.0)
    tf.box("bt_map", "cream", 10.0, 0.0, 78.0, 79.0, 50.0, 34.0, yaw=8.0)
    tf.box("bt_clue", "art_b", 14.0, -4.0, 79.0, 79.6, 22.0, 14.0, yaw=-6.0)
    tf.cyl("bt_candle", "candle", -44.0, 24.0, 78.0, 88.0, 3.0)
    tf.ell("bt_flame", "bulb_amber", -44.0, 24.0, 90.0, 1.4, 1.4, 2.4)
    for k in range(6):
        a = k * 60.0
        px, py = rel(0.0, 0.0, a, 120.0, 0.0)
        bistro_chair(tf, px, py, 0.0, yaw=a + 180.0, pad="velvet_navy")
    bump("briefing tables")


def waiting_lounge(f, rng):
    """Sofas, chairs, tables, plants and a rug: the place teams wait and talk."""
    rug(f, -420.0, 540.0, 6.0, 760.0, 560.0, mk="velvet_navy")   # field top 7.0
    sofa(f, -620.0, 540.0, 7.0, yaw=0.0, fabric="velvet_navy", cushion="cream")
    sofa(f, -220.0, 540.0, 7.0, yaw=180.0, fabric="velvet_green", cushion="cream")
    coffee_table(f, -420.0, 540.0, 7.0, rng)
    armchair(f, -420.0, 880.0, 6.0, yaw=-90.0, fabric="velvet_plum")
    armchair(f, -420.0, 200.0, 6.0, yaw=90.0, fabric="velvet_plum")
    side_table(f, -620.0, 830.0, 6.0, rng)
    side_table(f, -220.0, 250.0, 6.0, rng)
    floor_lamp(f, -700.0, 230.0, 6.0)
    floor_lamp(f, -140.0, 850.0, 6.0)
    mf = f.sub(120.0, 300.0, 0.0, 6.0)
    mf.box("mag_rack", "brass", 0.0, 0.0, 30.0, 34.0, 26.0, 120.0)
    for k in range(4):
        mf.box("mag", rng.choice(("art_a", "art_b", "art_c", "cream")), 0.0, -42.0 + k * 28.0,
               34.0, 52.0 + k * 4.0, 2.0, 24.0, pitch=-14.0)
    mf.box("mag_leg_a", "dark_metal", -2.0, -50.0, -2.0, 30.0, 3.0, 3.0)
    mf.box("mag_leg_b", "dark_metal", -2.0, 50.0, -2.0, 30.0, 3.0, 3.0)
    bump("lounge clusters")


def interior(f, rng):
    """Everything inside the hall: bar, lounge, reception, lockers, leaderboard, briefing room, posters."""
    bar(f, rng)
    waiting_lounge(f, rng)
    briefing_table(f, rng)
    reception(f, rng)
    locker_bank(f)
    leaderboard(f)
    briefing_door(f)
    clock(f)
    games_table(f, rng)
    for k in range(3):
        framed_poster(f, -400.0 + k * 210.0, BY1 - WALL - 2.0, 220.0, 120.0, 170.0, yaw=-90.0,
                      mk=("art_a", "art_b", "art_c")[k])
    for px, py in ((-1700.0, 1300.0), (200.0, -1330.0), (-1650.0, -1400.0), (180.0, 760.0)):
        planter_box(f, px, py, 6.0, rng, width=120.0)
    for k in range(6):
        ceiling_spot(f, -700.0 + (k % 3) * 300.0, 300.0 + (k // 3) * 300.0, CEIL)
    f.light("lounge_light_a", -420.0, 540.0, 440.0, 320.0, 900.0, (255, 198, 140))
    f.light("lounge_light_b", -900.0, 1100.0, 440.0, 260.0, 800.0, (255, 198, 140))
    f.light("bar_light_a", -1550.0, -700.0, 380.0, 300.0, 850.0, (255, 188, 120))
    f.light("bar_light_b", -1550.0, -200.0, 380.0, 300.0, 850.0, (255, 188, 120))
    f.light("reception_light", -100.0, 940.0, 380.0, 240.0, 700.0, (255, 205, 150))
    bump("interiors")


# ------------------------------------------------------------------ outside
def forecourt(f, venue_name, rng):
    """The paved forecourt: inlay bands, keyhole roundel, pylon, giant key, queue, benches, planting,
    bollards, bin, sandwich board and festoon lights."""
    # inlay bands and the keyhole roundel, each layer a different height (no coplanar tops)
    for lx in (700.0, 1200.0, 1700.0):
        f.box("fc_band", "paver_band", lx, 0.0, 0.0, 0.5, 12.0, PAD_D - 300.0)
    cx, cy = 1250.0, 1250.0
    for k in range(24):
        a = k * 15.0
        px, py = rel(cx, cy, a, 230.0, 0.0)
        f.box("fc_ring", "paver_band", px, py, 0.2, 0.7, 44.0, 14.0, yaw=a + 90.0)
    f.box("fc_keyhole", "paver_band", cx, cy + 40.0, 0.4, 0.9, 120.0, 120.0, yaw=45.0)
    f.box("fc_roundel", "paver_band", cx, cy, 0.6, 1.1, 70.0, 220.0)
    # pylon sign
    pf = f.sub(1780.0, -1150.0, 0.0, 0.0)
    for sy in (-150.0, 150.0):
        pf.box("py_pier", "stone_dark", 0.0, sy, 0.0, 250.0, 46.0, 46.0)
        pf.box("py_pier_cap", "brass", 0.0, sy, 250.0, 258.0, 52.0, 52.0)
    pf.box("py_board", "sign_black", 0.0, 0.0, 250.0, 510.0, 30.0, 430.0)
    pf.box("py_face", "glow_warm", 15.5, 0.0, 270.0, 490.0, 1.0, 400.0)
    for z0, z1, sy, ly in ((490.0, 494.0, 434.0, 0.0), (266.0, 270.0, 434.0, 0.0),
                           (266.0, 494.0, 4.0, -216.0), (266.0, 494.0, 4.0, 216.0)):
        pf.box("py_edge", "brass", 16.0, ly, z0, z1, 1.2, sy)
    pf.text("py_name", venue_name, 18.0, 0.0, 440.0, 26.0, (54, 36, 14))
    pf.text("py_line", "ESCAPE ROOMS  -  LOUNGE  -  BAR", 18.0, 0.0, 340.0, 10.0, (64, 42, 16))
    for k in range(2):
        pf.text(f"py_genre_{k}", GENRE_ROWS[k], 18.0, 0.0, 300.0 - k * 22.0, 8.0, (70, 46, 18))
    for k in range(9):
        pf.ell("py_bulb", "bulb_warm", 17.0, -190.0 + k * 48.0, 512.0, 3.0, 3.0, 3.0)
    # giant brass key on a plinth: disc bow, shaft, collar, teeth
    kf = f.sub(1550.0, 700.0, 0.0, 0.0)
    kf.box("key_plinth", "stone_dark", 0.0, 0.0, 0.0, 60.0, 220.0, 220.0)
    kf.box("key_plinth_top", "brass", 0.0, 0.0, 60.0, 66.0, 230.0, 230.0)
    kf.cyl("key_shaft", "brass", 0.0, 0.0, 66.0, 300.0, 12.0)
    kf.cyl("key_collar", "brass", 0.0, 0.0, 140.0, 156.0, 20.0)
    kf.rod("key_bow", "brass", 0.0, 0.0, 340.0, 20.0, 55.0, pitch=90.0)
    kf.rod("key_bow_glow", "neon_amber", 12.0, 0.0, 340.0, 3.0, 38.0, pitch=90.0)
    kf.rod("key_bow_hole", "charcoal", 12.5, 0.0, 340.0, 3.0, 22.0, pitch=90.0)
    for k in range(3):
        kf.box("key_tooth", "brass", 0.0, 16.0 + k * 18.0, 80.0 + k * 30.0, 130.0 + k * 30.0, 20.0, 18.0)
    # queue in front of the lobby
    for k in range(4):
        stanchion(f, 900.0, 980.0 + k * 150.0, 0.0)
    for k in range(3):
        rope_span(f, (900.0, 980.0 + k * 150.0), (900.0, 1130.0 + k * 150.0), 88.0)
    bench(f, 1450.0, -450.0, 0.0, yaw=180.0)
    bench(f, 1450.0, -750.0, 0.0, yaw=180.0)
    waste_bin(f, 800.0, -1300.0, 0.0)
    sb = f.sub(1080.0, 600.0, -20.0, 0.0)
    sb.box("sb_leg_a", "dark_metal", -6.0, 0.0, 0.0, 110.0, 4.0, 70.0, pitch=12.0)
    sb.box("sb_leg_b", "dark_metal", 6.0, 0.0, 0.0, 110.0, 4.0, 70.0, pitch=-12.0)
    sb.box("sb_board", "sign_black", 0.0, 0.0, 26.0, 100.0, 3.0, 66.0)
    sb.box("sb_glow", "glow_warm", 1.7, 0.0, 30.0, 96.0, 0.6, 58.0)
    sb.text("sb_text", "5 ROOMS TONIGHT", 2.2, 0.0, 66.0, 7.0, (58, 38, 14))
    for py in (-1250.0, -750.0, -250.0, 250.0, 750.0):
        planter_box(f, PAD_W / 2.0 - 350.0, py, 0.0, rng, width=170.0)
    # festoon lights between four posts
    tops = []
    for px, py in ((820.0, -1420.0), (820.0, 1420.0), (2150.0, -1420.0), (2150.0, 1420.0)):
        f.cyl("fst_post", "dark_metal", px, py, 0.0, 330.0, 6.0)
        f.cyl("fst_post_base", "black", px, py, -2.0, 12.0, 13.0)
        f.cyl("fst_post_collar", "brass", px, py, 318.0, 330.0, 8.0)
        tops.append((px, py))
    festoon(f, tops[0][0], tops[0][1], tops[1][0], tops[1][1], 330.0, 330.0, sag=60.0)
    festoon(f, tops[2][0], tops[2][1], tops[3][0], tops[3][1], 330.0, 330.0, sag=60.0)
    festoon(f, tops[0][0], tops[0][1], tops[2][0], tops[2][1], 330.0, 330.0, sag=45.0)
    festoon(f, tops[1][0], tops[1][1], tops[3][0], tops[3][1], 330.0, 330.0, sag=45.0)
    for k in range(7):
        bollard(f, PAD_W / 2.0 - 60.0, -1500.0 + k * 500.0, 0.0)
    lantern_post(f, 620.0, 1580.0, 0.0, h=300.0)
    lantern_post(f, 620.0, 900.0, 0.0, h=300.0)
    f.light("court_light", 1300.0, 1000.0, 260.0, 220.0, 900.0, (255, 200, 145))
    f.light("pylon_light", 1780.0, -1150.0, 330.0, 180.0, 650.0, (255, 206, 150))
    bump("forecourts")


def build_venue(b, cx, cy, pz, yaw, venue_name, rng, tag):
    """The whole venue on its pad frame (centre cx, cy, pad top pz, turned yaw)."""
    RUN_TAG[0] = "_" + str(tag).replace("/", "_")
    f = Frame(b, cx, cy, pz, yaw)
    shell(f)
    rooftop(f, venue_name)
    # pilasters at every bay boundary, once (they are shared by two bays)
    for k in range(BAYS + 1):
        py = BY0 + k * BAY
        f.box("pilaster", "stone_dark", 12.0, py, 0.0, H_WALL, 24.0, 36.0)
        f.box("pilaster_base", "brass", 14.0, py, 0.0, 26.0, 28.0, 40.0)
        f.box("pilaster_cap", "brass", 14.0, py, 330.0, 344.0, 28.0, 40.0)
        f.box("pilaster_cap", "brass", 14.0, py, H_WALL - 18.0, H_WALL, 30.0, 42.0)
    for i in range(BAYS - 1):
        themed_front(f, i, THEMES[i % len(THEMES)], rng)
    lobby_front(f, venue_name)
    # the continuous header over the whole row: no open slot above the sign bands
    f.box("facade_header", "charcoal", 0.0, 0.0, 510.0, H_WALL, 16.0, BY1 - BY0)
    f.box("facade_header_trim", "brass", 8.5, 0.0, 514.0, 520.0, 1.0, BY1 - BY0 - 40.0)
    interior(f, rng)
    forecourt(f, venue_name, rng)
    bump("venues")
    log(f"venue '{venue_name}' built at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} pad z {pz:.0f} ({tag})")


# ------------------------------------------------------------------ site hunting
def pad(b, cx, cy, gz, low, hw, hd):
    """The venue's ground: grass apron, paved pad with a kerb ring and brass inlay bands. Returns the pad top."""
    gx, gd = hw + 250.0, hd + 250.0
    b.box("grass_soil", "soil", cx, cy, low - 40.0, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, low - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pavers", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, cy + hd - 15.0, low - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, cy - hd + 15.0, low - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", cx + hw - 15.0, cy, low - 40.0, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", cx - hw + 15.0, cy, low - 40.0, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


def try_site(b, clear, block, venue_name, rng, tag):
    """Try candidate centres in the block for one venue. Returns (cx, cy, yaw) or None (logged)."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for ox, oy, yaw in ((0.0, 0.0, 0.0), (0.0, 0.0, 90.0), (0.0, 0.0, 180.0), (0.0, 0.0, 270.0),
                       (-1500.0, 0.0, 0.0), (1500.0, 0.0, 0.0), (0.0, -1200.0, 90.0),
                       (0.0, 1200.0, 90.0), (-1200.0, -1200.0, 0.0), (1200.0, 1200.0, 0.0)):
        cx, cy = bx + ox, by + oy
        xa, xb, ya, yb = rect_bounds(cx, cy, SITE_W, SITE_D, yaw)
        if xa < x0 + 500.0 or xb > x1 - 500.0 or ya < y0 + 500.0 or yb > y1 - 500.0:
            continue
        zs = []
        bad = None
        for qx, qy in [(cx, cy)] + _perimeter(cx, cy, hw - 300.0, hd - 300.0, step=800.0):
            z = land(clear, qx, qy)
            if z is None:
                bad = "no land"
                break
            zs.append(z)
        if bad is None and max(zs) - min(zs) > FLAT_TOL:
            bad = f"ground varies {max(zs) - min(zs):.0f} cm over {FLAT_TOL:.0f}"
        if bad is not None:
            log(f"skip {block} ({tag}): {bad}")
            continue
        gz, low = max(zs), min(zs)
        if not clear.is_clear(xa, xb, ya, yb, low - 60.0, gz + BUILD_TOP, margin=10.0,
                              what=f"escape rooms {block} ({venue_name})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, low, PAD_W / 2.0, PAD_D / 2.0)
            build_venue(local, cx, cy, pz, yaw, venue_name, rng, tag)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"venue FAILED on {block} ({tag}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(xa, xb, ya, yb, low - 60.0, gz + BUILD_TOP)
        b.merge(local)
        return (cx, cy, yaw)
    return None


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = list(VENUE_NAMES)
    random.Random(OP.seed(P + "names")).shuffle(names)
    built = []      # (district, block, name, cx, cy)
    used = set()    # blocks already taken by this run
    for district in DISTRICT_ORDER:
        if len(built) >= MAX_VENUES:
            break
        try:
            blocks = DP.theme_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed = False
        for block in sorted(blocks, key=OP.seed):
            if block in used or len(built) >= MAX_VENUES:
                continue
            rng = random.Random(OP.seed(P + block))
            name = names[len(built) % len(names)]
            at = try_site(batch, clear, block, name, rng, f"{district}/{block}")
            if at is None:
                continue
            used.add(block)
            built.append((district, block, name, at[0], at[1]))
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for an escape-room venue")
    batch.flush()
    log(f"venues built: {len(built)}/{MAX_VENUES} " +
        (", ".join(f"'{nm}' in {d} on {bl}" for d, bl, nm, _, _ in built) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("no paradise district block had clear room for an escape-room venue right now; nothing built.")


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
