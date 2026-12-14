"""par_flamenco_tablaos (job 1114): Flamenco halls in Old Town (office swarm, paradise layer).

SWARM.md job table, row 1114, word for word:
"| 1114 | `par_flamenco_tablaos` | Flamenco halls: tiled Spanish halls with a dance stage, tapas counters and patio seating | `pft2x_` | `City/Paradise/FlamencoHalls` |  | open |"

Governing rules (no dedicated section text names this job, so the city-wide rules govern it):
- City build-out (Dec 11, jobs 24-33): additions only, every spot checked clear with
  `Scripts/city_clear.py`, scripts only, one shared checkout, no big files, never save.
- Outside cleanup (Dec 12, jobs 42-53): whites, greys, glass, brushed and dark metal, no
  browns, real proportions, invented names; reuse the existing part builders.
- Paradise layers (418-423 hangout rules and every later layer): own prefix and folder,
  `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
  where that finds nothing usable, invented names, no people, no real brands, no browns on
  furniture, never Ryan's tower, clear of every earlier job's pieces. No final pass.
- Dec 13, Ryan: the city is a utopia, "tons of places to hang out like clubs, bars, pubs,
  lounges". Every city job adds places where people gather and talk; never tear out,
  move or swap a built piece.

What it builds (label prefix pft2x_, folder City/Paradise/FlamencoHalls; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own
prefix): up to two tiled Spanish flamenco halls in Old Town (the eight ring-2-south blocks
A-D x S7-S8, district_plan.THEMES["oldtown"], built by r2_oldtown.py). Each hall is found
at run time with city_clear.Clearance, stands on clear.ground() samples (its stone slab top
sits 2 cm above the highest sample, dressing flags 0.5 cm above that, a stone skirt slab
closing the low side), stays inside its own block, is claimed after its check, and is
skipped whole (logged) when the spot is blocked, steep, wet or has no ground. The primary
hall footprint is 24.0 m wide x 26.0 m deep (hall plus patio); if fewer than two fit, a
compact 21.0 m x 22.0 m hall is tried on the remaining blocks. At most one hall per block.
Each hall has:
- a tiled Spanish hall: whitewashed back and side walls with a glazed-tile wainscot (red,
  teal, cream and navy tile pieces), a mosaic tile panel framed in brass behind the stage,
  low stone side walls with glass above, stone columns with brass collars, a wide open
  front with glass sidelights under an arched entrance porch (segmented arch trim with a
  brass inner band and a keystone), a lit invented-name fascia sign, roof beams, a parapet
  roof with a red tile fascia row, and a checkerboard tile floor (cream and deep teal
  tiles with a red border ring) over a stone skirt slab;
- a flamenco dance stage (tablao) across the back: raised board platform with grooves, a
  brass nosing strip and centre steps, red curtain panels with a navy valance and warm
  trim lights at both ends, two guitarist chairs with acoustic guitars on stands, a
  singer's microphone stand at the centre front, a cajon drum, small amps at the back
  corners and speaker cabinets flanking the stage front;
- tapas counters: a long tapas counter along the left wall with a tiled front, a stone top
  carrying a row of tapas bowls, plates, bottles and glasses, brass foot rail and stools,
  backed by a shelf unit with a warm glow panel, lit bottle shelves and hanging lanterns;
  and a shorter drinks counter along the right wall with stools and a back shelf;
- audience seating: four round cafe tables with chairs, candles, bottles and glasses in
  the hall, and three hanging Spanish lanterns over the floor;
- a patio in front of the open front: a pergola with festoon lights, three cafe tables
  with chairs (the middle one under a red umbrella), potted orange trees and planters
  along the street edge, and lit bollards at the front corners.
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and
material). Real point lights are few (four per hall), cast no shadows and are capped; bulbs,
glow strips and bottle shelves are emissive materials. No people, no real brands, invented
names only. The glazed "tiles" are individual pieces in existing red/teal/cream/navy
materials, so the hall reads tiled without any new asset.

Run in the live editor (PC session only, after job 113 r2_oldtown):
    py "Scripts/par_flamenco_tablaos.py"
Log: par_flamenco_tablaos.txt next to this script. Safe to re-run: it loads every material
first (a missing asset stops the run before anything is destroyed), then destroys only
pft2x_ actors and rebuilds the same halls on the same blocks.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pft2x_"
FOLDER = "City/Paradise/FlamencoHalls"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path checked under unreal/Content here
# by earlier finished scripts (par_salsa_halls, par_tapas_terraces, par_courtyard_jazz).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "litwarm": ["/Game/City/RealBuildings/M_RB_LitWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "wood_light": [LX + "M_Lifex_WoodLight"],
    "wood_mid": [SF + "MI_SF_Timber"],
    "wood_dark": [LX + "M_Lifex_WoodDark"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_red": [SF + "MI_SF_AwningRed"],
    "tile_red": [SF + "MI_SF_AwningRed"],
    "tile_teal": [LX + "M_Lifex_AwningTeal"],
    "tile_navy": [LX + "M_Lifex_UmbNavy"],
    "tile_cream": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bottle": [SF + "MI_SF_Bottle"],
    "table_top": [LX + "M_Lifex_TableTop"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

HALL_NAMES = ["TABLAO SOLERA", "EL DUENDE", "CASA ALBA"]
PRIMARY = (2400.0, 1900.0, 700.0)    # (width ly, hall depth lx, patio depth lx)
COMPACT = (2100.0, 1600.0, 600.0)
MAX_HALLS = 2
MAX_LIGHTS = 12
WATER_TOL = 5.0
WALL_H = 600.0
HEADER_Z0 = 500.0

# Candidate centres in block-local terms, the same whole-block split other Old Town jobs make.
OFFSETS = [(0.0, 0.0), (-1500.0, -1500.0), (1500.0, 1500.0), (-1500.0, 1500.0), (1500.0, -1500.0),
           (0.0, -1700.0), (0.0, 1700.0), (-1700.0, 0.0), (1700.0, 0.0)]
TILE_CYCLE = ("tile_red", "tile_cream", "tile_teal", "tile_navy")

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

BLOCKS_INFO = {}       # block -> (x0, x1, y0, y1), set in run()
SEQ = {"text": 0, "light": 0}
_capped = [False]
_text_mat = [None]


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
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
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
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pft2x_ actor to clean up next run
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "wire", "glass", "litwarm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A hall builds into its own Batch, merged only if it succeeds."""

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
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (arch trim, festoon wires)."""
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
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")   # first: a failure below still leaves a pft2x_ actor
    SEQ["text"] += 1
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
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
        self.b.ell(label, mk, lx, ly, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more, raised z above this frame's oz."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=250.0):
    """True when the box is inside its own Old Town block, `keep` cm inside the block line."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=200.0):
    """Deck top z for a w x d footprint at (cx, cy) turned yaw: 2 cm above the highest of nine ground
    samples, or None (logged) when a sample has no ground, sits on water, or varies too much."""
    zs = []
    pts = [(0.0, 0.0), (-w / 2.0 + 80.0, -d / 2.0 + 80.0), (w / 2.0 - 80.0, -d / 2.0 + 80.0),
           (w / 2.0 - 80.0, d / 2.0 - 80.0), (-w / 2.0 + 80.0, d / 2.0 - 80.0),
           (0.0, -d / 2.0 + 80.0), (0.0, d / 2.0 - 80.0), (-w / 2.0 + 80.0, 0.0), (w / 2.0 - 80.0, 0.0)]
    for lx, ly in pts:
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            return None
        if abs(z - CP.WATER_Z) <= WATER_TOL or z < CP.WATER_Z + 60.0:
            log(f"skip {what}: ground is water")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    return max(zs) + 2.0, min(zs)


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=25.0):
    """(deck_top, ground_low) for a checked, claimed footprint w x d x h at (cx, cy), or None (logged)."""
    s = sample_deck(clear, cx, cy, w, d, yaw, what)
    if s is None:
        return None
    top, low = s
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1):
        log(f"skip {what}: outside block {block}")
        return None
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    return top, low


def laid_flags(f, lx0, lx1, ly0, ly1, mk="pavers", flag=100.0, joint=2.0):
    """Individual dressing flags over a structural slab, in frame f (oz at the flag top)."""
    w, d = lx1 - lx0, ly1 - ly0
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = lx0 + fx * (i + 0.5)
            ly = ly0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -3.5, 0.5, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def checker_floor(f, lx0, lx1, ly0, ly1, tile=50.0, joint=2.0):
    """Glazed checkerboard tile floor: cream and deep teal tiles with a red border ring, oz at tile top."""
    w, d = lx1 - lx0, ly1 - ly0
    nx = max(1, int(round(w / tile)))
    ny = max(1, int(round(d / tile)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = lx0 + fx * (i + 0.5)
            ly = ly0 + fy * (j + 0.5)
            if i == 0 or j == 0 or i == nx - 1 or j == ny - 1:
                mk = "tile_red"
            elif (i + j) % 2 == 0:
                mk = "tile_cream"
            else:
                mk = "tile_teal"
            f.box("floor_tile", mk, lx, ly, -3.5, 0.5, fx - joint, fy - joint)
    bump("checker floor tiles", nx * ny)


def tile_row_front(f, lx_c, ly_face, z0, z1, length, axis="x", tile=40.0, phase=0):
    """A row of glazed tile pieces proud of a wall/counter face at ly_face (facing -ly if axis x-run).
    axis 'x': tiles run along local x at fixed ly; axis 'y': tiles run along local y at fixed lx(=lx_c)."""
    n = max(1, int(round(length / tile)))
    step = length / n
    for i in range(n):
        mk = TILE_CYCLE[(i + phase) % len(TILE_CYCLE)]
        if axis == "x":
            f.box("glaze_tile", mk, lx_c - length / 2.0 + step * (i + 0.5), ly_face,
                  z0, z1, step - 3.0, 4.0)
        else:
            f.box("glaze_tile", mk, lx_c, ly_face - length / 2.0 + step * (i + 0.5),
                  z0, z1, 4.0, step - 3.0)
    bump("glazed tiles", n)


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)
def festoon_span(f, p0, p1, sag=45.0, step=220.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.7)
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.7, p[2] - 0.2, 1.6)
        f.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def arch_trim(f, lx, ly_c, z_spring, radius, tube_r, mk, label="arch_trim"):
    """A semicircular arch band in the ly-z plane at local lx: short cylinder segments along the arc."""
    n = max(8, int(math.ceil(math.pi * radius / 55.0)))
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((lx, ly_c + radius * math.cos(a), z_spring + radius * math.sin(a)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg(label, mk, a, c, tube_r)


def potted_orange(f, lx, ly, rng, big=True):
    """A potted orange tree on the frame surface: stone pot, trunk, leafy crown with fruit dots."""
    f.cyl("pot", "planter", lx, ly, -2.0, 48.0, 34.0)
    f.cyl("pot_soil", "soil", lx, ly, 44.0, 50.0, 28.0)
    top = 165.0 if big else 135.0
    f.cyl("pot_trunk", "dark_metal", lx, ly, 50.0, 120.0, 4.5)
    for k in range(4):
        a = rng.uniform(0.0, 360.0)
        cx, cy = rel(lx, ly, a, 26.0, 0.0)
        f.ell("pot_leaf", "leaf", cx, cy, top + rng.uniform(-8.0, 14.0), 38.0, 36.0, 30.0)
    for k in range(5):
        a = rng.uniform(0.0, 360.0)
        cx, cy = rel(lx, ly, a, 40.0, 0.0)
        f.ell("pot_fruit", "fabric_red", cx, cy, top + rng.uniform(-22.0, 10.0), 5.0, 5.0, 5.0)
    bump("potted orange trees")


def chair(ff):
    """A bistro chair facing +x of its frame: seat, back, brass top rail and four legs."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.5, 42.0, 40.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.5, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.0, 0.0, 84.0, 88.5, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "dark_metal", dx, dy, 0.0, 44.0, 2.5, 2.5)


def cafe_table(ff, rng, umbrella=None, chairs_n=2):
    """A round cafe table with chairs facing it and, if umbrella, a market umbrella. Frame origin at table centre."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 74.0, 42.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 67.0, 70.0, 44.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "bulb_amber", 10.0, 8.0, 73.5, 78.0, 2.2)
    ff.cyl("ct_glass", "glass", -14.0, -12.0, 73.5, 84.0, 3.5)
    ff.cyl("ct_bottle", "bottle", -8.0, 16.0, 73.5, 98.0, 4.0)
    step = 360.0 / max(chairs_n, 1)
    for k in range(chairs_n):
        a = k * step + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 80.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.5, 248.0, 2.2)
        ff.cone("umb_canopy", umbrella, 0.0, 0.0, 208.0, 244.0, 118.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 244.0, 256.0, 3.0)
    bump("cafe tables")


def tapas_bowl(f, lx, ly, ztop, seed):
    """A small tapas bowl with olives on a plate, standing on ztop."""
    rng = random.Random(seed)
    f.cyl("tapa_plate", "stone_white", lx, ly, ztop, ztop + 2.5, 12.0)
    f.cyl("tapa_bowl", "dark_metal", lx, ly, ztop + 2.5, ztop + 11.0, 10.0)
    for _ in range(3):
        f.ell("tapa_olive", "leaf", lx + rng.uniform(-5.0, 5.0), ly + rng.uniform(-5.0, 5.0),
              ztop + 13.0, 3.2, 3.2, 2.8)


def hanging_lantern(f, lx, ly, z_top, z_bot):
    """A Spanish hanging lantern: rod from the beam, dark cap cone, warm bulb core, brass base ring."""
    f.cyl("lant_rod", "black", lx, ly, z_bot + 16.0, z_top, 1.6)
    f.cone("lant_cap", "dark_metal", lx, ly, z_bot + 8.0, z_bot + 22.0, 13.0)
    f.ell("lant_bulb", "bulb_amber", lx, ly, z_bot - 2.0, 8.0, 8.0, 11.0)
    f.cyl("lant_base", "brass", lx, ly, z_bot - 15.0, z_bot - 11.0, 8.0)
    bump("hanging lanterns")


def guitar(ff):
    """An acoustic guitar upright in its frame (front faces +x): figured body, sound hole, neck and headstock.
    Frame origin at the guitar foot, z up from ff.oz."""
    ff.ell("gtr_lower", "wood_mid", 0.0, 0.0, 34.0, 11.0, 27.0, 30.0)
    ff.ell("gtr_upper", "wood_mid", 0.0, 0.0, 66.0, 10.0, 21.0, 22.0)
    ff.rod("gtr_hole", "black", 11.0, 0.0, 62.0, 4.0, 9.0, pitch=90.0)
    ff.box("gtr_bridge", "wood_dark", 11.5, 0.0, 26.0, 32.0, 5.0, 22.0)
    ff.boxc("gtr_neck", "wood_dark", -3.0, 0.0, 104.0, 8.0, 7.0, 62.0, pitch=-10.0)
    ff.boxc("gtr_head", "wood_dark", -9.0, 0.0, 138.0, 7.0, 9.0, 20.0, pitch=-10.0)
    bump("guitars")


def speaker_cabinet(ff):
    """A speaker cabinet in its frame facing +x: two stacked boxes, cone discs and a warm status strip."""
    ff.box("spk_cab", "black", 0.0, 0.0, 0.0, 104.0, 48.0, 92.0)
    ff.box("spk_cab2", "black", 0.0, 0.0, 104.0, 188.0, 42.0, 84.0)
    ff.box("spk_trim", "dark_metal", 0.0, 0.0, 104.0, 110.0, 46.0, 88.0)
    for zi in (52.0, 146.0):
        ff.rod("spk_cone", "dark_metal", 26.0, 0.0, zi, 8.0, 23.0, pitch=90.0)
        ff.rod("spk_dust", "black", 31.0, 0.0, zi, 4.0, 9.0, pitch=90.0)
    ff.box("spk_strip", "glow_warm", 22.0, 0.0, 178.0, 184.0, 4.0, 64.0)
    bump("speaker cabinets")


# ------------------------------------------------------------------ hall parts
def build_shell(f, W, HD, lx_b, lx_f, name):
    """Columns, back wall with mosaic tile panel, side walls, arched front, beams and roof."""
    half = W / 2.0
    post_xs = [lx_b + 45.0, (lx_b + lx_f) / 2.0, lx_f - 45.0]
    for px in post_xs:
        for sgn in (-1.0, 1.0):
            py = sgn * (half - 45.0)
            f.box("post", "stone_white", px, py, 0.0, WALL_H, 26.0, 26.0)
            f.box("post_plinth", "dark_metal", px, py, 0.0, 18.0, 34.0, 34.0)
            f.box("post_collar", "brass", px, py, 448.0, 460.0, 32.0, 32.0)
    # entrance porch posts on the front post line, framing the arched doorway
    porch_half = 320.0
    for sgn in (-1.0, 1.0):
        py = sgn * porch_half
        f.box("porch_post", "stone_white", lx_f - 45.0, py, 0.0, 470.0, 24.0, 24.0)
        f.box("porch_plinth", "tile_red", lx_f - 45.0, py, 0.0, 22.0, 32.0, 32.0)
        f.box("porch_collar", "brass", lx_f - 45.0, py, 430.0, 440.0, 30.0, 30.0)
    # back wall: whitewashed, glazed-tile wainscot low, brass rail, mosaic tile panel above the stage
    f.box("back_wall", "stone_light", lx_b + 18.0, 0.0, 0.0, WALL_H, 36.0, W - 64.0)
    stage_w = int(W * 0.60)
    panel_cx = lx_b + 38.0     # inner face of the back wall, tiles sit proud of it
    tile = 36.0
    rows = int(240.0 / tile)
    cols = int(stage_w / tile)
    for j in range(rows):
        z0 = 120.0 + j * tile
        for i in range(cols):
            ly = -stage_w / 2.0 + tile * (i + 0.5)
            mk = TILE_CYCLE[(i + 2 * j) % len(TILE_CYCLE)] if (i + j) % 2 else "tile_cream"
            f.box("mosaic_tile", mk, panel_cx, ly, z0 + 1.5, z0 + tile - 1.5, 4.0, tile - 3.0)
    f.box("mosaic_frame_t", "brass", panel_cx, 0.0, 360.0, 368.0, 6.0, stage_w + 16.0)
    f.box("mosaic_frame_b", "brass", panel_cx, 0.0, 112.0, 120.0, 6.0, stage_w + 16.0)
    for sgn in (-1.0, 1.0):
        f.box("mosaic_frame_s", "brass", panel_cx, sgn * (stage_w / 2.0 + 4.0), 112.0, 368.0, 6.0, 8.0)
    f.box("back_rail", "brass", lx_b + 38.0, 0.0, 386.0, 396.0, 6.0, W - 64.0)
    # wainscot tile rows on back and side low-wall inner faces
    tile_row_front(f, lx_b + 38.0, 0.0, 30.0, 66.0, W - 140.0, axis="y", tile=44.0, phase=1)
    tile_row_front(f, lx_b + 38.0, 0.0, 70.0, 106.0, W - 140.0, axis="y", tile=44.0, phase=3)
    # art tile panels flanking the mosaic on the back wall
    for sgn in (-1.0, 1.0):
        py = sgn * (stage_w / 2.0 + 230.0)
        if abs(py) + 120.0 < half - 70.0:
            f.box("art_frame", "brass", lx_b + 37.0, py, 190.0, 330.0, 5.0, 240.0)
            f.box("art_panel", "fabric_teal" if sgn > 0 else "fabric_red", lx_b + 41.0, py, 198.0, 322.0, 4.0, 222.0)
    # side walls: low stone wall with a glazed tile band, glass above with mullions and rails
    for sgn in (-1.0, 1.0):
        py = sgn * (half - 35.0)
        mid = (lx_b + lx_f) / 2.0
        f.box("side_low", "stone", mid, py, 0.0, 100.0, HD - 90.0, 30.0)
        f.box("side_coping", "stone_white", mid, py, 100.0, 112.0, HD - 90.0, 42.0)
        face_ly = py - sgn * 17.0     # inner face of the low wall, tiles proud toward the hall
        tile_row_front(f, mid, face_ly, 28.0, 62.0, HD - 160.0, axis="x", tile=44.0, phase=1 if sgn > 0 else 2)
        tile_row_front(f, mid, face_ly, 66.0, 100.0, HD - 160.0, axis="x", tile=44.0, phase=3 if sgn > 0 else 0)
        f.box("side_glass", "glass", mid, py, 111.0, 370.0, HD - 90.0, 4.0)
        f.box("side_rail_t", "dark_metal", mid, py, 370.0, 388.0, HD - 90.0, 14.0)
        f.box("side_rail_m", "dark_metal", mid, py, 236.0, 244.0, HD - 90.0, 8.0)
        nm = int((HD - 90.0) / 475.0)
        for i in range(nm + 1):
            px = lx_b + 45.0 + i * ((HD - 90.0) / max(nm, 1))
            f.box("side_mull", "dark_metal", px, py, 112.0, 370.0, 8.0, 9.0)
        f.box("side_topplate", "dark_metal", mid, py, WALL_H - 40.0, WALL_H, HD - 90.0, 16.0)
    # front header with the lit name, glass sidelights, arched entrance, brass threshold
    open_w = porch_half * 2.0
    f.box("header", "stone_white", lx_f - 47.0, 0.0, HEADER_Z0, WALL_H + 20.0, 30.0, W - 64.0)
    f.box("header_band", "dark_metal", lx_f - 29.0, 0.0, HEADER_Z0, HEADER_Z0 + 14.0, 6.0, W - 64.0)
    f.box("header_trim", "brass", lx_f - 29.0, 0.0, WALL_H + 2.0, WALL_H + 10.0, 6.0, W - 64.0)
    sign_w = min(1500.0, W - 300.0)
    f.box("sign_board", "black", lx_f - 29.0, 0.0, HEADER_Z0 + 24.0, HEADER_Z0 + 96.0, 6.0, sign_w)
    f.text("hall_sign", name, lx_f - 24.5, 0.0, HEADER_Z0 + 60.0, 40.0 if len(name) <= 12 else 33.0,
           (255, 230, 190), yaw=0.0)
    f.box("header_glow", "bulb_warm", lx_f - 47.0, 0.0, HEADER_Z0 - 8.0, HEADER_Z0, 10.0, W - 200.0)
    # red tile fascia row under the header, across the whole front
    tile_row_front(f, lx_f - 30.0, 0.0, HEADER_Z0 - 38.0, HEADER_Z0 - 12.0, W - 160.0, axis="y", tile=48.0, phase=0)
    f.box("threshold", "brass", lx_f - 45.0, 0.0, 0.0, 4.0, 60.0, open_w)
    # segmented entrance arch: stone band tube + brass inner tube + keystone, springing from the porch posts
    arch_r = porch_half - 12.0
    arch_trim(f, lx_f - 45.0, 0.0, 182.0, arch_r, 15.0, "stone_white", "arch_band")
    arch_trim(f, lx_f - 45.0, 0.0, 182.0, arch_r - 26.0, 6.0, "brass", "arch_band_in")
    f.boxc("arch_keystone", "tile_red", lx_f - 45.0, 0.0, 182.0 + arch_r + 6.0, 40.0, 34.0, 30.0)
    for sgn in (-1.0, 1.0):
        seg_w = (half - 45.0) - porch_half - 24.0
        if seg_w < 80.0:
            continue
        cy = sgn * (porch_half + 24.0 + seg_w / 2.0)
        f.box("front_glass", "glass", lx_f - 45.0, cy, 12.0, HEADER_Z0 - 38.0, 5.0, seg_w)
        f.box("front_glass_base", "dark_metal", lx_f - 45.0, cy, 0.0, 12.0, 12.0, seg_w)
        f.box("front_glass_top", "dark_metal", lx_f - 45.0, cy, HEADER_Z0 - 50.0, HEADER_Z0 - 38.0, 12.0, seg_w)
        for o in (0.25, 0.5, 0.75):
            f.box("front_mull", "dark_metal", lx_f - 45.0, cy + sgn * (o - 0.5) * seg_w, 12.0, HEADER_Z0 - 38.0, 9.0, 6.0)
        # glazed tile panel low on each sidelight bay, on dark backing
        f.box("front_tile_back", "black", lx_f - 38.0, cy, 30.0, 150.0, 4.0, seg_w - 60.0)
        tile_row_front(f, lx_f - 41.0, cy, 44.0, 136.0, seg_w - 110.0, axis="y", tile=46.0,
                       phase=1 if sgn > 0 else 3)
    # roof beams under the roof slab, lantern strips under the cross beams, parapet roof, tile ridge row
    beam_xs = [lx_b + 250.0, (lx_b + lx_f) / 2.0, lx_f - 250.0]
    for bx in beam_xs:
        f.box("beam", "dark_metal", bx, 0.0, WALL_H - 22.0, WALL_H, 18.0, W - 90.0)
        f.box("beam_led", "bulb_warm", bx, 0.0, WALL_H - 28.0, WALL_H - 22.0, 6.0, W - 240.0)
    f.box("beam_l", "dark_metal", (lx_b + lx_f) / 2.0, 0.0, WALL_H - 22.0, WALL_H, HD - 90.0, 18.0)
    roof_cx = (lx_b + lx_f) / 2.0
    f.box("roof", "stone_white", roof_cx, 0.0, WALL_H, WALL_H + 20.0, HD + 90.0, W + 90.0)
    f.box("roof_top", "dark_metal", roof_cx, 0.0, WALL_H + 20.0, WALL_H + 26.0, HD - 110.0, W - 110.0)
    f.box("parapet_f", "stone_light", lx_f + 36.0, 0.0, WALL_H + 20.0, WALL_H + 54.0, 18.0, W + 90.0)
    f.box("parapet_b", "stone_light", lx_b - 36.0, 0.0, WALL_H + 20.0, WALL_H + 54.0, 18.0, W + 90.0)
    f.box("parapet_l", "stone_light", roof_cx, half + 36.0, WALL_H + 20.0, WALL_H + 54.0, HD + 54.0, 18.0)
    f.box("parapet_r", "stone_light", roof_cx, -half - 36.0, WALL_H + 20.0, WALL_H + 54.0, HD + 54.0, 18.0)
    # red tile row proud of the front parapet face
    tile_row_front(f, lx_f + 47.0, 0.0, WALL_H + 28.0, WALL_H + 46.0, W - 60.0, axis="y", tile=52.0, phase=2)
    bump("hall shells")


def build_stage(f, dims):
    """The tablao stage: raised board platform, steps, red curtains, guitars and chairs, mic, cajon, amps."""
    lx_b, stage_d, stage_w = dims["lx_b"], dims["stage_d"], dims["stage_w"]
    stage_f = dims["stage_f"]
    scx = lx_b + 20.0 + stage_d / 2.0
    f.box("stage_base", "dark_metal", scx, 0.0, 0.0, 72.0, stage_d, stage_w)
    f.box("stage_top", "wood_mid", scx, 0.0, 72.0, 78.0, stage_d - 4.0, stage_w - 4.0)
    for gi in range(1, 4):
        gx = lx_b + 20.0 + gi * (stage_d / 4.0)
        f.box("stage_groove", "dark_metal", gx, 0.0, 78.0, 79.5, 3.0, stage_w - 8.0)
    f.box("stage_front", "dark_metal", stage_f + 2.0, 0.0, 8.0, 62.0, 6.0, stage_w)
    f.box("stage_led", "bulb_warm", stage_f + 5.5, 0.0, 62.0, 68.0, 3.0, stage_w)
    # glazed tile strip on the stage front face
    tile_row_front(f, stage_f + 6.0, 0.0, 18.0, 52.0, stage_w - 60.0, axis="y", tile=44.0, phase=1)
    for i, htop in enumerate((54.0, 36.0, 18.0)):
        f.box("stage_step", "stone_white", stage_f + 10.0 + i * 28.0, 0.0, 0.0, htop, 28.0, 150.0)
    top = 78.0
    # red curtain panels at both ends of the stage, navy valance and warm trim bulbs
    for sgn in (-1.0, 1.0):
        cy = sgn * (stage_w / 2.0 - 95.0)
        for k in range(4):
            mk = "fabric_red" if k % 2 == 0 else "fabric_navy"
            f.box("curtain_fold", mk, lx_b + 60.0, cy - sgn * 67.5 + sgn * k * 45.0, top, top + 250.0, 18.0, 42.0)
        f.box("curtain_valance", "fabric_navy", lx_b + 60.0, cy, top + 250.0, top + 292.0, 20.0, 190.0)
        f.box("curtain_trim", "bulb_warm", lx_b + 72.0, cy, top + 244.0, top + 250.0, 4.0, 190.0)
        f.cyl("curtain_rod_end", "brass", lx_b + 60.0, cy + sgn * 100.0, top + 258.0, top + 286.0, 7.0)
    # guitarist chairs with guitars on stands, facing the audience (+lx)
    for sgn in (-1.0, 1.0):
        gy = sgn * stage_w * 0.27
        gx = lx_b + 150.0
        cf = f.sub(gx, gy, 0.0, top)
        chair(cf)
        gf = f.sub(gx + 78.0, gy + sgn * 42.0, -18.0 * sgn, top)
        gf.cyl("gtr_stand_leg", "black", 0.0, 0.0, 0.0, 26.0, 3.0)
        guitar(gf.sub(0.0, 0.0, 0.0, 4.0))
    # singer microphone at the centre front edge of the stage
    mx, my = stage_f - 60.0, 0.0
    f.cyl("mic_base", "black", mx, my, top, top + 4.0, 15.0)
    f.cyl("mic_pole", "dark_metal", mx, my, top + 4.0, top + 155.0, 1.8)
    f.rod("mic_head", "black", mx + 8.0, my, top + 161.0, 20.0, 3.4, pitch=55.0)
    f.ell("mic_capsule", "steel", mx + 14.0, my, top + 168.0, 5.0, 5.0, 7.0)
    # cajon drum beside the left guitarist, front panel facing the audience
    cx0, cy0 = lx_b + 165.0, -stage_w * 0.13
    f.box("cajon_body", "wood_dark", cx0, cy0, top, top + 48.0, 42.0, 46.0)
    f.box("cajon_front", "wood_light", cx0 + 22.0, cy0, top + 4.0, top + 44.0, 3.0, 40.0)
    f.box("cajon_seat", "black", cx0, cy0, top + 48.0, top + 52.0, 44.0, 48.0)
    # small amps at the back corners and speaker cabinets flanking the stage front
    for sgn in (-1.0, 1.0):
        ay = sgn * (stage_w / 2.0 - 120.0)
        ax = lx_b + 120.0
        f.box("amp", "black", ax, ay, top, top + 50.0, 52.0, 92.0)
        f.box("amp_grille", "fabric_navy", ax + 27.0, ay, top + 8.0, top + 40.0, 4.0, 78.0)
        f.box("amp_strip", "bulb_amber", ax + 27.0, ay, top + 42.0, top + 46.0, 4.0, 78.0)
        sf = f.sub(stage_f + 75.0, sgn * (stage_w / 2.0 + 85.0), -24.0 * sgn)
        speaker_cabinet(sf)
    bump("tablao stages")


def build_counter(f, dims, sgn, length, label, back_name, rng, bowls=True):
    """A counter along a side wall: tiled front, stone top, foot rail and stools facing the hall,
    back-bar unit against the side glass with lit bottle shelves. sgn +1 = left (+ly), -1 = right."""
    W = dims["W"]
    bar_c = dims["bar_c"]
    half = W / 2.0
    counter_ly = sgn * (half - 335.0)
    unit_ly = sgn * (half - 135.0)
    face_ly = counter_ly - sgn * 42.0     # front face of the counter base, tiles proud toward the hall
    f.box(f"{label}_base", "dark_metal", bar_c, counter_ly, 0.0, 108.0, length, 80.0)
    tile_row_front(f, bar_c, face_ly, 16.0, 52.0, length - 30.0, axis="x", tile=40.0, phase=0 if sgn > 0 else 2)
    tile_row_front(f, bar_c, face_ly, 56.0, 92.0, length - 30.0, axis="x", tile=40.0, phase=2 if sgn > 0 else 1)
    f.box(f"{label}_top", "stone_white", bar_c, counter_ly, 108.0, 118.0, length + 20.0, 115.0)
    f.box(f"{label}_trim", "brass", bar_c, counter_ly - sgn * 42.0, 98.0, 106.0, length - 20.0, 5.0)
    f.rod(f"{label}_rail", "brass", bar_c, counter_ly - sgn * 80.0, 26.0, length - 60.0, 3.0, pitch=90.0)
    nstool = 5 if length > 1000.0 else 3
    for i in range(int(nstool)):
        sx = bar_c - length / 2.0 + 130.0 + i * ((length - 260.0) / max(nstool - 1, 1))
        sy = counter_ly - sgn * 165.0
        f.cyl(f"{label}_stool_seat", "fabric_red" if sgn > 0 else "fabric_teal", sx, sy, 74.0, 84.0, 25.0)
        f.cyl(f"{label}_stool_post", "steel", sx, sy, 6.0, 74.0, 3.5)
        f.cyl(f"{label}_stool_foot", "steel", sx, sy, 0.0, 6.0, 17.0)
    if bowls:
        nb = int(length / 170.0)
        for i in range(nb):
            bx = bar_c - length / 2.0 + 110.0 + i * 170.0
            tapas_bowl(f, bx, counter_ly - sgn * 22.0, 118.0, 111400 + i * 31 + (0 if sgn > 0 else 500))
            f.cyl(f"{label}_plate", "stone_white", bx + 55.0, counter_ly + sgn * 18.0, 118.0, 120.5, 11.0)
    for i in range(3):
        tx = bar_c - 200.0 + i * 200.0
        f.cyl(f"{label}_tap", "brass", tx, counter_ly + sgn * 30.0, 118.0, 144.0, 2.4)
        f.boxc(f"{label}_tap_head", "black", tx, counter_ly + sgn * 30.0, 149.0, 11.0, 11.0, 12.0)
    for i in range(4):
        gx = bar_c - length / 2.0 + 140.0 + i * ((length - 280.0) / 3.0)
        f.cyl(f"{label}_glass", "glass", gx, counter_ly - sgn * 30.0, 118.0, 129.0, 3.6)
    f.cyl(f"{label}_bottle1", "bottle", bar_c - length / 4.0, counter_ly, 118.0, 144.0, 4.4)
    # back-bar unit against the side wall
    f.box(f"{label}_back_base", "dark_metal", bar_c, unit_ly + sgn * 12.0, 0.0, 112.0, length, 56.0)
    f.box(f"{label}_back_trim", "brass", bar_c, unit_ly - sgn * 18.0, 92.0, 100.0, length - 40.0, 4.0)
    f.box(f"{label}_back_glow", "litwarm", bar_c, unit_ly + sgn * 44.0, 36.0, 272.0, length, 6.0)
    for s2 in (-1.0, 1.0):
        f.box(f"{label}_back_upright", "dark_metal", bar_c + s2 * (length / 2.0 - 5.0),
              unit_ly + sgn * 12.0, 36.0, 272.0, 10.0, 56.0)
    for zi in (112.0, 176.0, 240.0):
        f.box(f"{label}_back_shelf", "dark_metal", bar_c, unit_ly + sgn * 12.0, zi, zi + 6.0, length, 56.0)
        nb2 = int(length / 85.0)
        for i in range(nb2):
            bx = bar_c - length / 2.0 + 55.0 + i * 85.0 + (16.0 if (int(zi) // 64) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            f.cyl(f"{label}_back_bottle", mk, bx, unit_ly + sgn * 12.0, zi + 6.0, zi + 32.0, 4.6)
    f.box(f"{label}_back_top", "dark_metal", bar_c, unit_ly + sgn * 12.0, 272.0, 298.0, length, 56.0)
    f.text(f"{label}_menu", back_name, bar_c, unit_ly - sgn * 19.5, 285.0, 15.0, (255, 230, 190),
           yaw=-90.0 if sgn > 0 else 90.0)
    bump(f"{label} counters")


def build_terrace(f, dims, rng):
    """The patio in front of the open front: pergola, cafe tables, orange trees, festoon lights, bollards."""
    W, lx_f, lx_t = dims["W"], dims["lx_f"], dims["lx_t"]
    half = W / 2.0
    terr_c = (lx_f + lx_t) / 2.0
    for sgn in (-1.0, 1.0):
        py = sgn * (half - 140.0)
        f.box("terr_post", "black", lx_f + 90.0, py, 0.0, 300.0, 14.0, 14.0)
        f.box("terr_post_f", "black", lx_t - 85.0, py, 0.0, 300.0, 14.0, 14.0)
        f.box("terr_collar", "brass", lx_t - 85.0, py, 282.0, 294.0, 20.0, 20.0)
        f.box("terr_beam", "dark_metal", terr_c, py, 300.0, 318.0, lx_t - lx_f - 30.0, 16.0)
    f.box("terr_beam_f", "dark_metal", lx_t - 85.0, 0.0, 300.0, 318.0, 16.0, W - 260.0)
    ns = int((lx_t - lx_f - 120.0) / 210.0)
    for i in range(ns + 1):
        px = lx_f + 80.0 + i * ((lx_t - lx_f - 160.0) / max(ns, 1))
        f.box("terr_slat", "dark_metal", px, 0.0, 318.0, 326.0, 10.0, W - 260.0)
    tables_ly = (-W * 0.27, 0.0, W * 0.27)
    for ti, ty in enumerate(tables_ly):
        tf = f.sub(terr_c, ty, rng.choice((0.0, 90.0)))
        cafe_table(tf, rng, umbrella="fabric_red" if ti == 1 else None)
    for sgn in (-1.0, 1.0):
        py = sgn * W * 0.27
        f.box("terr_planter", "planter", lx_t - 75.0, py, 0.0, 45.0, 70.0, 520.0)
        f.box("terr_soil", "soil", lx_t - 75.0, py, 44.0, 50.0, 52.0, 490.0)
        for ox in (-33.0, 33.0):
            f.box("terr_planter_rim", "stone_white", lx_t - 75.0 + ox, py, 45.0, 52.0, 14.0, 540.0)
        for oy in (-263.0, 263.0):
            f.box("terr_planter_rim_e", "stone_white", lx_t - 75.0, py + oy, 45.0, 52.0, 82.0, 14.0)
        for k in range(3):
            f.ell("terr_shrub", "leaf", lx_t - 75.0, py - 160.0 + k * 160.0, 82.0, 42.0, 58.0, 38.0)
        f.cyl("terr_boll_pole", "black", lx_t - 60.0, sgn * (half - 120.0), 0.0, 66.0, 5.5)
        f.cyl("terr_boll_glass", "bulb_warm", lx_t - 60.0, sgn * (half - 120.0), 67.5, 84.0, 5.0)
        f.cyl("terr_boll_cap", "black", lx_t - 60.0, sgn * (half - 120.0), 83.5, 90.0, 7.0)
        festoon_span(f, (lx_f + 90.0, sgn * (half - 140.0), 300.0), (lx_t - 85.0, sgn * (half - 140.0), 300.0),
                     sag=40.0)
    bump("patios")


def build_hall(b, clear, block, cx, cy, yaw, name, size, rng, what):
    """One flamenco hall at (cx, cy) turned yaw (local +lx toward the patio/street side).
    Returns True when built (the footprint is checked and claimed; nothing is queued on failure)."""
    W, HD, TD = size[0], size[1], size[1] + size[2]
    lx_b, lx_f, lx_t = -TD / 2.0, -TD / 2.0 + HD, TD / 2.0
    r = deck_box(clear, block, cx, cy, TD, W, yaw, WALL_H + 120.0, what, margin=25.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    # structural stone slab reaching past the lowest ground, then hall checker tiles and patio flags
    f.box("deck_slab", "stone", 0.0, 0.0, low - top - 20.0, -3.0, TD, W)
    checker_floor(f, lx_b + 20.0, lx_f - 10.0, -W / 2.0 + 20.0, W / 2.0 - 20.0)
    laid_flags(f, lx_f + 6.0, lx_t - 6.0, -W / 2.0 + 20.0, W / 2.0 - 20.0)
    stage_d = max(300.0, HD * 0.20)
    stage_w = int(W * 0.64)
    stage_f = lx_b + 20.0 + stage_d
    bar_l = int(HD * 0.62)
    bar_c = stage_f + 260.0 + bar_l / 2.0 - 120.0
    dims = {"W": W, "HD": HD, "lx_b": lx_b, "lx_f": lx_f, "lx_t": lx_t,
            "stage_d": stage_d, "stage_w": stage_w, "stage_f": stage_f,
            "bar_c": bar_c}
    build_shell(f, W, HD, lx_b, lx_f, name)
    build_stage(f, dims)
    build_counter(f, dims, +1.0, bar_l, "tapas", "TAPAS VINOS", rng, bowls=True)
    build_counter(f, dims, -1.0, int(bar_l * 0.72), "drinks", "COPAS", rng, bowls=False)
    # audience tables facing the stage, with tapas bowls on two of them
    table_pts = [(stage_f + 330.0, -W * 0.20), (stage_f + 330.0, W * 0.20),
                 (stage_f + 760.0, -W * 0.20), (stage_f + 760.0, W * 0.20)]
    for ti, (tx, ty) in enumerate(table_pts):
        if tx > lx_f - 260.0:
            continue
        tf = f.sub(tx, ty, rng.choice((0.0, 90.0, -90.0)))
        cafe_table(tf, rng, chairs_n=3)
        tapas_bowl(tf, 18.0, -16.0, 74.0, 111700 + ti * 41)
    # orange trees flanking the entrance inside the front corners
    for sgn in (-1.0, 1.0):
        potted_orange(f, lx_f - 170.0, sgn * (W * 0.30 + 150.0), rng)
    # hanging lanterns over the floor and the tapas counter
    for fy in (-W * 0.22, 0.0, W * 0.22):
        hanging_lantern(f, stage_f + 480.0, fy, WALL_H - 22.0, 392.0)
    hanging_lantern(f, bar_c, W / 2.0 - 335.0, WALL_H - 22.0, 330.0)
    hanging_lantern(f, bar_c, -(W / 2.0 - 335.0), WALL_H - 22.0, 330.0)
    build_terrace(f, dims, rng)
    f.light("stage_light", stage_f - 180.0, 0.0, 380.0, 170.0, 950.0, (255, 190, 130))
    f.light("floor_light", stage_f + 520.0, 0.0, 400.0, 180.0, 1000.0, (255, 205, 150))
    f.light("counter_light", bar_c, W / 2.0 - 330.0, 300.0, 110.0, 750.0, (255, 200, 140))
    f.light("patio_light", (lx_f + lx_t) / 2.0, 0.0, 280.0, 110.0, 750.0, (255, 198, 132))
    bump("flamenco halls")
    log(f"hall '{name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} size {W:.0f}x{TD:.0f}")
    return True


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def try_hall(batch, clear, block, name, size, tag):
    """Try one hall on one block (four turns, offset grid) into its own Batch and merge only on success."""
    bcx, bcy = block_centre(block)
    base_yaw = front_yaw(block)
    for yaw in (base_yaw, base_yaw + 90.0, base_yaw - 90.0, base_yaw + 180.0):
        for (ox, oy) in OFFSETS:
            cx, cy = bcx + ox, bcy + oy
            rng = random.Random(OP.seed(f"pft2x-{block}-{int(cx)}-{int(cy)}-{int(yaw)}-{tag}"))
            local = Batch()
            snap = dict(COUNT)
            what = f"flamenco hall {block} off({ox:.0f},{oy:.0f}) yaw {yaw:.0f}"
            try:
                if not build_hall(local, clear, block, cx, cy, yaw, name, size, rng, what):
                    COUNT.clear()
                    COUNT.update(snap)
                    continue
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"FAILED hall on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"hall {block} (error)")
                return False
            batch.merge(local)
            return True
    log(f"skip {block}: no interior spot with room for a flamenco hall")
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    for bl in blocks:
        BLOCKS_INFO[bl] = OP.block(bl)
    bounds = (min(r[0] for r in BLOCKS_INFO.values()), max(r[1] for r in BLOCKS_INFO.values()),
              min(r[2] for r in BLOCKS_INFO.values()), max(r[3] for r in BLOCKS_INFO.values()))
    log(f"Old Town blocks {sorted(blocks)}; district bounds {bounds}")
    order = sorted(blocks, key=lambda bl: (OP.seed(bl), bl))
    batch = Batch()
    placed = []                 # (block, name, tag, cx, cy) - cx/cy filled from build log line; blocks tracked here
    used_blocks = set()

    def attempt(size, tag):
        for bl in order:
            if len(placed) >= MAX_HALLS:
                return
            if bl in used_blocks:
                continue
            name = HALL_NAMES[len(placed) % len(HALL_NAMES)]
            if try_hall(batch, clear, bl, name, size, tag):
                placed.append((bl, name, tag))
                used_blocks.add(bl)

    attempt(PRIMARY, "main")
    if len(placed) < MAX_HALLS:
        attempt(COMPACT, "compact")
    log(f"placed {len(placed)} flamenco hall(s): " +
        (", ".join(f"{n} on {b} ({t})" for b, n, t in placed) or "none"))
    batch.flush()
    log(f"done: {len(placed)} flamenco hall(s), {COUNT}")
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not placed:
        log("WARNING: no Old Town block passed every check this run; nothing was built")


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
