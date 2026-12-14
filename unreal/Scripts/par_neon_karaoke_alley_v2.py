"""par_neon_karaoke_alley_v2 (job 1082): Neon karaoke alley (requeued).

SWARM.md job table, row 1082, word for word:
"| 1082 | `par_neon_karaoke_alley_v2` | Neon karaoke alley (requeued): a narrow alley of karaoke bars
with vertical neon signs and outdoor stools | `pnka2x_` | `City/Paradise/NeonKaraokeAlley2` |  | open |"

Governing text:
- RULES.md: "Additions only. Never replace, move, hide or delete anything already built... The only
  actors you destroy are your own prefix's, at the start of your run." "Check every spot first. Import
  `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the start, and call
  `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip it and log what
  was in the way. After you place something big, `claim(...)` its box. Stand things on
  `clear.ground(x, y)`, never on a guessed height."
- SWARM.md Dec 13 utopia text: tons of places to hang out and talk, added on top of what is built,
  never tearing anything out. A karaoke alley is exactly that: counter stools side by side in a lane.
- RULES.md checklist: every material path loaded exists on main (checked in Content the same way the
  finished par_karaoke_lounges.py / par_neon_arcades.py / par_ramen_alleys.py check theirs), no two
  surfaces at the same height over the same ground, nothing overlaps, everything stands on the deck.
- Task rules for this row: spawn only actors whose label starts with pnka2x_, new assets only in
  City/Paradise/NeonKaraokeAlley2 (this script creates no assets at all: engine shapes and existing
  materials only, instanced one actor per part), keep out of the tower and the office, and makes no
  save or asset-removal calls.

What it builds (label prefix pnka2x_, folder City/Paradise/NeonKaraokeAlley2):
Up to four freestanding neon karaoke alleys, at most one per district, tried in this order: Music Row
(ring 3, "music"), the Night Market (ring 3, "market"), the Campus (ring 3, "campus"), then Old Town
(ring 2, "oldtown"). Each alley is a narrow 21 m x 7.2 m lane found at run time inside a block of
that district (at least 6 m inside the block line, overlapping no plan road rectangle, flat traced
ground, nothing in the River Walk keep-out), checked with Clearance.is_clear over its whole footprint
and full height and claimed after it is built; a blocked or steep spot is skipped and logged, and a
district with no fitting spot logs that and moves on.

Each alley, all freestanding (no existing facade is ever touched):
- dressed stone paving flags on a structural slab that closes the low side down to the lowest traced
  ground, with a dark drain grate strip down the lane centre;
- two facing rows of three karaoke bars each (six bars per alley), each bar an open-front pavilion
  bay: dark-metal back wall with steel below and a brass trim rail, pale stone counter top on a dark
  body with kick plate, brass foot rail, glowing menu panel and a drink on the top, a back counter
  with a glowing karaoke screen on the wall, a shelf of bottles above it, a mic stand in the aisle,
  glass-and-metal dividers to its neighbours, and a canopy roof on front posts with a cloth underside,
  a neon tube under the fascia and lidded vent stacks on the roof;
- one vertical neon sign per bar, mounted proud of the fascia on spacer brackets: a narrow dark blade
  with round neon tubes up both edges and across the top and bottom, and the bar's invented one-word
  name (ECHO, VELVET, HALO, PRISM, REFRAIN, SONG) spelled out in stacked lit letters facing the lane;
- three outdoor stools at every bar's counter (navy, cream, sage and red seats, steel rim, post, base
  disc and foot bar), a high table with two stools at the lane's east end, sagging string lights
  across the lane between the fascias, an entrance gate with the alley's invented name lit on its
  beam at the west head, stone planters with shrubs in the east pockets, and two warm shadowless
  point lights.
A clear walking strip down the lane centre (between the two stool rows) stays free of furniture.
Invented names only, no people, no real brands. No browns: bars are dark metal, steel, brass and
pale stone, seats navy/cream/sage/red.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pnka2x_, and nothing
  else. It hides nothing and never moves, rotates, rescales, re-materials or edits any other actor.
- Materials are existing assets only, loaded (first choice first) before anything is destroyed, so a
  missing material stops the run with the old pnka2x_ build intact. Repeated parts are instanced (one
  InstancedStaticMeshComponent actor per part, mesh and material); real point lights are two per
  alley and cast no shadows.
- Every piece stands on the checked deck (bases overlap the piece below by about 0.5-1 cm, never
  float) and no two visible surfaces share a height over the same ground.

Run in the live editor (PC session only):
    py "Scripts/par_neon_karaoke_alley_v2.py"
Log: par_neon_karaoke_alley_v2.txt next to this script. Safe to re-run: it destroys every pnka2x_
actor first.
Model: Muse Ember 1.1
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pnka2x_"
FOLDER = "City/Paradise/NeonKaraokeAlley2"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
NX = "/Game/Bay/East/Infill/"
PD = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES.md checklist item 8). Every path here is used by a finished script
# on main (par_karaoke_lounges.py, par_neon_arcades.py, par_ramen_alleys.py).
MATS = {
    "slab": [PL + "M_PLZ_StoneDark", SFM + "MI_SF_BlackStone"],
    "pave": [SFM + "MI_SF_Paving", LX + "M_Lifex_PaverField"],
    "stone_pale": [SFM + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_trim": [PL + "M_PLZ_White", SFM + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFM + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold", SFM + "MI_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SFM + "MI_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SFM + "MI_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "cloth_cream": [SFM + "MI_SF_AwningCream"],
    "seat_navy": [LX + "M_Lifex_UmbNavy"],
    "seat_cream": [SFM + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "seat_sage": [LX + "M_Lifex_UmbSage"],
    "seat_red": [SFM + "MI_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "neon_teal": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_violet": [NX + "M_Neix_NeonViolet"],
    "neon_ice": [NX + "M_Neix_NeonIce"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

ALLEY_NAMES = ["KARAOKE ALLEY", "ECHO LANE", "VELVET ROW", "NEON SONG ALLEY"]
# One invented one-word name per bar (south row, then north row). Short words stack as vertical
# neon letters on the narrow blades.
BAR_NAMES = [["ECHO", "VELVET", "HALO"], ["PRISM", "REFRAIN", "SONG"]]
NEON_KEYS = ["neon_pink", "neon_amber", "neon_teal", "neon_violet", "neon_ice"]
NEON_RGB = {
    "neon_pink": (255, 205, 232),
    "neon_amber": (255, 232, 190),
    "neon_teal": (190, 245, 240),
    "neon_violet": (228, 210, 255),
    "neon_ice": (205, 232, 255),
}
SEAT_KEYS = ["seat_navy", "seat_cream", "seat_sage", "seat_red"]
DISTRICT_ORDER = [("music", "Music Row"), ("market", "the Night Market"),
                  ("campus", "the Campus"), ("oldtown", "Old Town")]

ALLEY_L = 2100.0        # dressed lane length (local x)
ALLEY_W = 720.0         # dressed lane width (local y): two bar rows and the walking lane between
BLOCK_MARGIN = 600.0    # an alley stays this far inside its block line (off street and sidewalk)
FLAT_TOL = 60.0         # max ground spread under an alley footprint (cm)
ROAD_PAD = 100.0        # an alley must clear every plan carriageway rectangle by this much
ROOF_TOP = 460.0        # clearance/claim height above the deck (covers blades and vent stacks)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))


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
    for path in (CUBE, CYL, SPHERE):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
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
    if sm is None:
        raise RuntimeError(f"mesh did not load for {label}: {mesh}")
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
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM usage on the base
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


NO_SHADOW = ("neon", "glass", "bulb", "wire", "warmstrip", "pave")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder stretched from world point p0 to world point p1 (string-light wires)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 150)):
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
        return n


_text_mat = [None]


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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _text_mat[0] is None:
        for path in (TEXT_NEON, TEXT_PLAIN):
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                if _text_mat[0] is not None:
                    break
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the lane, ly across it, z up from oz (the deck flag top level).
    Parts take z0..z1 (bottom and top) unless named *c."""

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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ site checks
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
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


def on_road(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_PAD) overlaps any plan carriageway rectangle."""
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


def candidate_rect(cx, cy, yaw):
    """World rect of one alley footprint at (cx, cy). Only yaw 0 / 90 are used, so the lane runs
    along world x or world y and the rect is exact."""
    if yaw == 0.0:
        return (cx - ALLEY_L / 2.0, cx + ALLEY_L / 2.0, cy - ALLEY_W / 2.0, cy + ALLEY_W / 2.0)
    return (cx - ALLEY_W / 2.0, cx + ALLEY_W / 2.0, cy - ALLEY_L / 2.0, cy + ALLEY_L / 2.0)


def check_site(clear, block_rect, cx, cy, yaw):
    """(info, reason). info is (deck_top, low_z, claim_box) when the footprint is inside its
    block, off every road, out of the keep-out, on flat dry traced ground, and is_clear over
    the whole footprint up to ROOF_TOP above the deck."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return None, "outside block margin"
    if on_road(x0, x1, y0, y1):
        return None, "on a road rectangle"
    hl, hw = ALLEY_L / 2.0, ALLEY_W / 2.0
    local_pts = [(0.0, 0.0), (-hl + 40.0, -hw + 40.0), (hl - 40.0, -hw + 40.0),
                 (hl - 40.0, hw - 40.0), (-hl + 40.0, hw - 40.0)]
    zs = []
    for (lx_, ly_) in local_pts:
        qx, qy = rel(cx, cy, yaw, lx_, ly_)
        if keepout(qx, qy):
            return None, "inside the River Walk keep-out"
        z = land(clear, qx, qy)
        if z is None:
            return None, "no land (water or nothing under it)"
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return None, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}"
    top = max(zs) + 2.0
    low = min(zs)
    z0, z1 = low - 20.0, top + ROOF_TOP
    if not clear.is_clear(x0, x1, y0, y1, z0, z1):
        why = clear.blocked_by(x0, x1, y0, y1, z0, z1) or "blocked"
        return None, f"blocked by {why}"
    return (top, low, (x0, x1, y0, y1, z0, z1)), ""


# ------------------------------------------------------------------ deck
def laid_flags(f):
    """Individual dressing flags over the structural slab, each overlapping the slab 0.5 cm, so no
    two tops share a height; the tight joints show the dark slab beneath like wet stone joints."""
    nx = max(1, int(round(ALLEY_L / 100.0)))
    ny = max(1, int(round(ALLEY_W / 100.0)))
    fx, fy = ALLEY_L / nx, ALLEY_W / ny
    for i in range(nx):
        for j in range(ny):
            lx = -ALLEY_L / 2.0 + fx * (i + 0.5)
            ly = -ALLEY_W / 2.0 + fy * (j + 0.5)
            f.box("flag", "pave", lx, ly, -3.5, 0.5, fx - 3.0, fy - 3.0)
    bump("paving flags", nx * ny)


# ------------------------------------------------------------------ small pieces (alley frame f)
def stool(f, x, y, seat_mk, toward):
    """One outdoor counter stool at (x, y): fabric seat on a steel rim, post, base disc buried in
    the flags, and a foot bar reaching toward the counter (toward = +1 for a +ly counter, else -1)."""
    f.cyl("stool_seat", seat_mk, x, y, 62.0, 68.0, 19.0)
    f.cyl("stool_rim", "steel", x, y, 59.5, 62.5, 20.0)
    f.cyl("stool_post", "black", x, y, 8.0, 62.0, 3.5)
    f.cyl("stool_base", "dark_metal", x, y, -1.0, 8.0, 16.0)
    f.box("stool_footbar", "steel", x, y + toward * 10.0, 20.0, 24.0, 30.0, 16.0)
    bump("stools")


def divider(f, lx, s):
    """A divider panel between two bars on side s: dark metal below, glass above, brass top rail.
    Runs from the front counter line (ly s*155) back to the back wall's inner face (s*325)."""
    f.box("divider_low", "dark_metal", lx, s * 240.0, -1.0, 140.0, 8.0, 170.0)
    f.box("glass_divider", "glass", lx, s * 240.0, 140.0, 260.0, 4.0, 170.0)
    f.box("divider_rail", "brass", lx, s * 240.0, 260.0, 268.0, 12.0, 174.0)
    bump("dividers")


def vertical_sign(f, cx, s, name, neon_mk, tag):
    """The bar's vertical neon blade, proud of the fascia on two spacer brackets: a narrow dark
    panel (88 wide, z 150..430) with round neon tubes up both edges and across top and bottom,
    and the bar name spelled in stacked lit letters facing the lane."""
    rgb = NEON_RGB[neon_mk]
    f.box("sign_blade", "black", cx, s * 152.0, 150.0, 430.0, 88.0, 6.0)          # ly 149..155 (s=+1)
    for z0, z1 in ((295.0, 303.0),):                                               # spacer into blade + fascia
        f.box("sign_spacer", "dark_metal", cx, s * 158.0, z0, z1, 10.0, 14.0)
    for ex in (-44.0, 44.0):                                                       # vertical neon edge tubes
        f.cyl("neon_sign_edge", neon_mk, cx + ex, s * 152.0, 148.0, 432.0, 1.6)
    f.rod("neon_sign_top", neon_mk, cx, s * 152.0, 430.0, 92.0, 1.6, pitch=90.0)
    f.rod("neon_sign_low", neon_mk, cx, s * 152.0, 150.0, 92.0, 1.6, pitch=90.0)
    # stacked letters facing the lane: s=+1 faces -ly (yaw -90), s=-1 faces +ly (yaw 90)
    yaw = -90.0 if s > 0 else 90.0
    n = len(name)
    step = 34.0
    z_top = 150.0 + (430.0 - 150.0) / 2.0 + step * (n - 1) / 2.0
    for i, ch in enumerate(name):
        f.text(f"sign_{tag}", ch, cx, s * 146.0, z_top - i * step, 26.0, rgb, yaw=yaw)
    bump("vertical neon signs")


def bar(f, cx, s, name, neon_mk, seat_mk, tag):
    """One karaoke bar bay (600 wide) on side s (s=-1 south row, +1 north row), front facing the
    lane: back wall, back counter with screen and shelf, front counter with stools outside it, a
    mic stand in the aisle, and its vertical neon sign on the fascia line."""
    # back wall: steel below, dark metal above, brass trim rail proud of the seam (inner face s*325)
    f.box("back_wall_low", "steel", cx, s * 330.0, -1.0, 110.0, 600.0, 10.0)
    f.box("back_wall_up", "dark_metal", cx, s * 330.0, 110.0, 310.0, 600.0, 10.0)
    f.box("back_trim", "brass", cx, s * 321.0, 106.0, 112.0, 560.0, 8.0)
    # back counter (bartender's aisle between it and the front counter) and its steel top
    f.box("back_counter", "dark_metal", cx, s * 290.0, -1.0, 92.0, 540.0, 60.0)
    f.box("back_top", "steel", cx, s * 288.0, 91.5, 97.5, 556.0, 72.0)
    # karaoke screen on the back wall: dark bezel with a glowing face toward the lane, offset east
    f.box("screen_bezel", "black", cx - 90.0, s * 322.0, 140.0, 255.0, 320.0, 6.0)
    f.box("warmstrip_screen", "warmstrip", cx - 90.0, s * 318.0, 150.0, 245.0, 300.0, 2.0)
    f.box("warmstrip_screen_top", "warmstrip", cx - 90.0, s * 323.0, 258.0, 262.0, 180.0, 4.0)
    # bottle shelf above the screen, on brackets into the back wall
    f.box("bottle_shelf", "steel", cx, s * 312.0, 268.0, 274.0, 480.0, 24.0)
    for bx in (-180.0, 180.0):
        f.box("shelf_bracket", "dark_metal", cx + bx, s * 315.0, 260.0, 268.5, 6.0, 20.0)
    for off, h in ((-200.0, 16.0), (-130.0, 21.0), (-40.0, 15.0), (60.0, 19.0), (140.0, 14.0), (210.0, 18.0)):
        f.cyl("bottle_row", "bottle", cx + off, s * 312.0, 273.5, 273.5 + h, 3.2)
    # mic stand in the aisle, west of the screen: disc base, pole, head
    f.cyl("mic_base", "black", cx - 215.0, s * 240.0, -1.0, 3.0, 13.0)
    f.cyl("mic_pole", "black", cx - 215.0, s * 240.0, 3.0, 155.0, 1.8)
    f.ell("mic_head", "black", cx - 215.0, s * 240.0, 162.0, 6.0, 6.0, 7.0)
    # front counter: body, kick plate proud of its lane face, pale stone top, brass foot rail
    f.box("counter_body", "dark_metal", cx, s * 190.0, -1.0, 100.0, 560.0, 60.0)
    f.box("counter_top", "stone_pale", cx, s * 188.0, 99.5, 107.5, 580.0, 76.0)
    f.box("counter_kick", "black", cx, s * 157.0, 0.0, 16.0, 540.0, 10.0)
    f.box("counter_edge", "brass", cx, s * 148.0, 100.0, 104.0, 560.0, 6.0)
    f.rod("foot_rail", "brass", cx, s * 143.0, 28.0, 470.0, 2.5, pitch=90.0)
    for bx in (-180.0, 180.0):
        f.box("rail_bracket", "dark_metal", cx + bx, s * 151.0, 24.0, 32.0, 5.0, 18.0)
    # glowing menu panel on the counter's lane face, below the brass edge, with pale menu lines
    f.box("menu_panel", "black", cx, s * 158.0, 40.0, 86.0, 210.0, 6.0)
    for lz in (52.0, 62.0, 72.0):
        f.box("menu_line", "stone_trim", cx - 10.0, s * 154.0, lz, lz + 2.5, 150.0, 4.0)
    # a drink on the counter top in front of each stool
    for off in (-170.0, 0.0, 170.0):
        f.cyl("counter_drink", "bottle", cx + off, s * 175.0, 107.0, 117.0, 3.2)
    # three outdoor stools on the lane side of the counter, facing it
    for off in (-170.0, 0.0, 170.0):
        stool(f, cx + off, s * 118.0, seat_mk, s)
    vertical_sign(f, cx, s, name, neon_mk, tag)
    bump("karaoke bars")


def bar_row(f, s, names, neon_rot, tag):
    """One row of three bars on side s: dividers, the bars, front posts, fascia with its neon
    tube, canopy roof with cloth underside, and a vent stack over each bar."""
    for dx in (-920.0, -310.0, 310.0, 920.0):
        divider(f, dx, s)
    for i, cx in enumerate((-620.0, 0.0, 620.0)):
        neon_mk = NEON_KEYS[(neon_rot + i) % len(NEON_KEYS)]
        seat_mk = SEAT_KEYS[(tag + i + (0 if s < 0 else 2)) % len(SEAT_KEYS)]
        bar(f, cx, s, names[i], neon_mk, seat_mk, tag * 10 + i + (0 if s < 0 else 5))
    # front posts at the row ends and between bars (clear of every counter and stool)
    for px in (-930.0, -310.0, 310.0, 930.0):
        f.cyl("front_post", "dark_metal", px, s * 170.0, -1.0, 285.0, 5.0)
        f.cyl("front_post_base", "black", px, s * 170.0, -1.0, 8.0, 12.0)
        f.cyl("front_post_collar", "brass", px, s * 170.0, 228.0, 240.0, 7.5)
    # fascia beam along the canopy front, neon tube on clips under its lane face
    f.box("fascia", "dark_metal", 0.0, s * 170.0, 285.0, 315.0, 1960.0, 18.0)
    neon_mk = NEON_KEYS[neon_rot % len(NEON_KEYS)]
    f.rod("neon_fascia", neon_mk, 0.0, s * 158.0, 300.0, 1880.0, 1.3, pitch=90.0)
    for cxm in range(-800, 801, 400):
        f.box("neon_clip", "black", float(cxm), s * 160.0, 296.0, 304.0, 3.0, 6.0)
    # canopy: cloth underside butted to the fascia, dark slab with a proud front edge, vent stacks
    f.box("roof_cloth", "cloth_cream", 0.0, s * 258.0, 310.0, 315.5, 1900.0, 164.0)
    f.box("roof_slab", "dark_metal", 0.0, s * 250.0, 315.0, 335.0, 1980.0, 190.0)
    f.box("roof_edge", "brass", 0.0, s * 152.5, 315.0, 335.0, 1980.0, 5.0)
    for cx in (-620.0, 0.0, 620.0):
        f.cyl("vent_stack", "steel", cx, s * 280.0, 335.0, 378.0, 8.0)
        f.cyl("vent_collar", "dark_metal", cx, s * 280.0, 336.0, 344.0, 11.0)
        f.cyl("vent_cap", "dark_metal", cx, s * 280.0, 378.0, 384.0, 14.0)
        f.cyl("vent_finial", "brass", cx, s * 280.0, 384.0, 389.0, 3.0)
    bump("bar rows")


def string_run(f, lx, sag=35.0):
    """One sagging bulb run across the lane between the two fascia fronts (z 290 at the ends)."""
    pts = []
    n = 8
    for i in range(n + 1):
        t = i / n
        pts.append((lx, -161.0 + 322.0 * t, 290.0 - sag * math.sin(math.pi * t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)
    for p in pts[1:-1]:
        f.cyl("bulb_cord", "wire", p[0], p[1], p[2] - 12.0, p[2] + 0.5, 0.6)
        f.ell("bulb_globe", "bulb_warm", p[0], p[1], p[2] - 16.0, 3.2, 3.2, 4.2)
    bump("string lights", n - 1)


def entrance_gate(f, alley_name, tag):
    """The gate at the lane's west head: two posts, a beam with a neon tube under it, and the
    alley's invented name lit on the beam's outer face."""
    for gy in (-310.0, 310.0):
        f.cyl("gate_post", "dark_metal", -980.0, gy, -1.0, 340.0, 6.0)
        f.cyl("gate_base", "black", -980.0, gy, -1.0, 9.0, 13.0)
        f.cyl("gate_cap", "brass", -980.0, gy, 338.0, 346.0, 8.0)
    f.box("gate_beam", "dark_metal", -980.0, 0.0, 300.0, 340.0, 12.0, 640.0)
    f.rod("neon_gate", "neon_pink", -980.0, 0.0, 292.0, 600.0, 1.3, roll=90.0)
    for gy in (-240.0, 0.0, 240.0):
        f.box("gate_clip", "black", -980.0, gy, 292.0, 301.0, 3.0, 3.0)
    rgb = (255, 220, 235)
    f.text(f"gate_sign_{tag}", alley_name, -988.0, 0.0, 320.0, 24.0, rgb, yaw=180.0)
    bump("entrance gates")


def planter_pocket(f, x, s):
    """A stone planter in an east pocket: body, lip, soil below the lip top, leafy mounds."""
    f.box("planter_body", "planter", x, s * 285.0, -1.0, 38.0, 60.0, 70.0)
    f.box("planter_lip", "stone_trim", x, s * 285.0, 37.5, 44.0, 68.0, 78.0)
    f.box("planter_soil", "soil", x, s * 285.0, 40.0, 43.5, 52.0, 62.0)
    for off in (-18.0, 18.0):
        f.ell("planter_leaf", "shrub", x + off, s * 285.0, 52.0, 17.0, 17.0, 13.0)
    bump("planters")


def high_table(f):
    """A high round table at the lane's east end with a stool on each side, facing it."""
    f.cyl("table_top", "stone_pale", 850.0, 0.0, 100.0, 106.0, 36.0)
    f.cyl("table_rim", "brass", 850.0, 0.0, 97.0, 100.5, 37.0)
    f.cyl("table_post", "black", 850.0, 0.0, 8.0, 100.0, 4.0)
    f.cyl("table_base", "dark_metal", 850.0, 0.0, -1.0, 8.0, 22.0)
    f.cyl("table_drink_a", "bottle", 838.0, -12.0, 105.5, 115.0, 3.0)
    f.cyl("table_drink_b", "bottle", 862.0, 12.0, 105.5, 115.0, 3.0)
    stool(f, 850.0, -72.0, "seat_navy", 1)
    stool(f, 850.0, 72.0, "seat_red", -1)
    bump("high tables")


# ------------------------------------------------------------------ one alley
def build_alley(b, cx, cy, yaw, top, low, alley_name, tag):
    """Queue one whole alley into batch b (the caller checked and claimed the footprint)."""
    f = Frame(b, cx, cy, top, yaw)
    f.box("deck_slab", "slab", 0.0, 0.0, (low - top) - 20.0, -3.0, ALLEY_L, ALLEY_W)
    laid_flags(f)
    # drain grate segments down the lane centre, seated over the flags
    for dx in range(-950, 951, 100):
        f.box("drain", "dark_metal", float(dx), 0.0, -0.5, 0.8, 92.0, 14.0)
    bar_row(f, -1, BAR_NAMES[0], tag - 1, tag)
    bar_row(f, 1, BAR_NAMES[1], tag + 1, tag)
    entrance_gate(f, alley_name, tag)
    for lx in (-750.0, -250.0, 250.0, 750.0):
        string_run(f, lx)
    planter_pocket(f, 970.0, -1)
    planter_pocket(f, 970.0, 1)
    high_table(f)
    f.light(f"alley_light_{tag}_a", -450.0, 0.0, 260.0, 140.0, 850.0, (255, 190, 150))
    f.light(f"alley_light_{tag}_b", 450.0, 0.0, 260.0, 140.0, 850.0, (255, 200, 170))
    bump("alleys")


def try_block(b, clear, block, district_label, alley_name, tag):
    """Try the block's candidate alley spots (seeded shuffle of a 9 m grid, both lane directions).
    On the first fit, build into a local batch, claim the footprint and merge. Returns the alley
    centre, or None (with the skip reasons logged)."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for along in (-2700.0, -1800.0, -900.0, 0.0, 900.0, 1800.0, 2700.0):
            for across in (-2700.0, -1800.0, -900.0, 0.0, 900.0, 1800.0, 2700.0):
                if yaw == 0.0:
                    cands.append((bcx + along, bcy + across, yaw))
                else:
                    cands.append((bcx + across, bcy + along, yaw))
    random.Random(OP.seed(block) + 1082).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        info, reason = check_site(clear, rect, cx, cy, yaw)
        if info is None:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        top, low, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        try:
            build_alley(local, cx, cy, yaw, top, low, alley_name, tag)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"alley FAILED on {block} ({district_label}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built '{alley_name}' on {block} ({district_label}) at ({cx:.0f}, {cy:.0f}), "
            f"deck {top:.0f}, yaw {yaw:.0f}; bars: {', '.join(BAR_NAMES[0] + BAR_NAMES[1])}")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district_label}): no alley fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)
    for district, district_label in DISTRICT_ORDER:
        if len(built) >= len(ALLEY_NAMES):
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        alley_name = ALLEY_NAMES[len(built)]
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            at = try_block(batch, clear, block, district_label, alley_name, len(built) + 1)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district_label}: no block had room for a karaoke alley")
    batch.flush()
    log(f"alleys built: {len(built)}/{len(ALLEY_NAMES)} " +
        (", ".join(f"'{ALLEY_NAMES[i]}' on {bl} ({d})" for i, (d, bl, _, _) in enumerate(built)) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("No district had a clear 21 m x 7.2 m spot for a karaoke alley right now; nothing built.")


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
