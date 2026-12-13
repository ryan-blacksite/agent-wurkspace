"""Job 89 `arts_life`: the Arts District's street life (job 89 of the office swarm).

SWARM.md job table, row 89, word for word:
"The Arts District street life: invented murals, sculptures, food trucks, string lights, bike racks"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", word for word (the layer that binds this job):
"2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
`clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear."

SWARM.md, "Needs", word for word: 37, 82. This job builds on top of job 37 (`out_west`, prefix `owesx_`) and job 82
(`arts_infill`, prefix `artix_`): the PC runs the districts before the street life, so their buildings are in the
level when this runs and `Clearance` routes every piece round them.

What it builds (label prefix `artl_`, folder `City/Outskirts/West/Life`; engine shapes and existing materials only,
no new assets). On the west-district blocks from `district_plan.theme_blocks("arts")`, inside the block lines
(`LINE_KEEP` inside, so job 34's streets, sidewalks, kerbs and lamps stay clear and nothing touches asphalt):
  mural walls: freestanding double-sided art walls (stone base, black frame, two or three invented abstract canvas
      panels per side, cap slab, uplight lenses, a title plaque, shrub beds at both ends), one per block;
  sculptures: three invented abstract works in brushed steel, pale stone and lit glass (a blade, a stacked trio, a
      ring), one per block on a stone pad;
  bike racks: black steel staple rows on a stone strip with two or three painted bikes, one per block;
  string lights: pairs of black posts with a sagging catenary wire and warm bulbs over the forecourts;
  food truck courts: on every fourth block, a paved pad with a painted food truck (serving hatch, open striped
      shutter, counter, menu board, lit roof sign with an invented name), stools, a bistro set, bins, string
      lights and one warm point light.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with `artl_`, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or edits any existing actor. Its "Removes" is nothing, and its
  hide list is empty: it hides nothing.
- Every footprint is checked with `city_clear.Clearance` before anything is placed (footprint and full height) and
  claimed after. A spot with no ground, with ground varying too much under a pad, or in the way is skipped and
  logged. Every small part stands on `clear.ground(x, y)`; pads bury ground variation in a stone base.
- Pieces stay `LINE_KEEP` (60 cm) inside the block line. Nothing is placed on asphalt: trucks stand on paved pads.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after jobs 37 `out_west` and 82 `arts_infill`):
    py "Scripts/arts_life.py"
Log: arts_life.txt next to this script.

Fix job 129 (base swarm/arts_life, Dec 13): (a) Batch.bar() and Batch.seg() passed eight arguments
to the nine-argument xform() (yaw, then the scales, then pitch), so every bike, ring chord and string
wire raised TypeError and its whole block was lost: both now pass yaw, pitch, roll, sx, sy, sz in the
declared order. (b) food_court checked and claimed its pad with f.yaw but built it at f.yaw + yaw, so
the fallback spots reserved the wrong rectangle: the pad check now runs in a frame at the spot with the
final rotation, so the ground samples and the claimed box match what is built.

Fix job 152 (base main, Dec 13): (a) Batch.bar() negated the pitch, so every sloped bar sloped the
wrong way (positive pitch raises local +x): the negation is dropped in bar() only; seg() keeps its own
convention. (b) mural_wall and bike_rack checked a box along x in the caller's frame while the piece
runs along y in its own frame, so the yaw=0 fallbacks reserved the wrong rectangle: both now check and
claim the box from the final frame (final yaw) and the real footprint.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "artl_"
FOLDER = "City/Outskirts/West/Life"
THEME = "arts"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers", SF + "MI_SF_Paving"],
    "pale": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "darkstone": ["/Game/City/Plazas/M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "black": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "warmglass": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "MI_SF_Panel_restaurant"],
    "glowwhite": ["/Game/City/Signage/M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/RealBuildings/M_RB_Lantern"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "lens": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "awningred": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awningteal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "umbcream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "panel": ["/Game/City/Signage/M_SGN_Panel", SF + "MI_SF_BlackStone"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [SF + "MI_SF_Planter", "/Game/City/Shops/M_SHOP_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Shops/M_SHOP_Soil"],
    "shrub": ["/Game/City/Shops/M_SHOP_Shrub", "/Game/City/Plazas/M_PLZ_Shrub"],
    "frame": ["/Game/Art/Gallery/Materials/MI_Art_FrameBlack", SF + "MI_SF_BlackMetal"],
    "art1": ["/Game/Art/Gallery/Materials/MI_Art_canvas_field", SF + "MI_SF_ArtA"],
    "art2": ["/Game/Art/Gallery/Materials/MI_Art_canvas_forms", SF + "MI_SF_ArtB"],
    "art3": ["/Game/Art/Gallery/Materials/MI_Art_canvas_gesture", SF + "MI_SF_ArtC"],
    "art4": ["/Game/Art/Gallery/Materials/MI_Art_line_arcs", SF + "MI_SF_ArtA"],
    "art5": ["/Game/Art/Gallery/Materials/MI_Art_photo_ridges", SF + "MI_SF_ArtB"],
    "art6": ["/Game/Art/Gallery/Materials/MI_Art_photo_sea_dusk", SF + "MI_SF_ArtC"],
    "linenavy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linesage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "lineteal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "linechalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "head": [TR + "M_Traf_Head", LX + "M_Lifex_BulbWarm"],
    "tail": [TR + "M_Traf_Tail", "/Game/City/Rooftops/M_Roof_RedLight"],
    "tyre": [TR + "M_Traf_Tyre", SF + "MI_SF_BlackMetal"],
    "rim": [TR + "M_Traf_Rim_lux", LX + "M_Lifex_BrushedSteel"],
    "carglass": [TR + "M_Traf_Glass", SF + "MI_SF_Glass"],
    "paint_white": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_white"],
    "paint_silver": [TR + "M_Traf_Paint_argento", TR + "M_Traf_Paint_silver"],
    "paint_orange": [TR + "M_Traf_Paint_arancio", TR + "M_Traf_Paint_red"],
    "paint_blue": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_navy"],
    "paint_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "paint_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
}

# Invented names only (never a real business, gallery, truck or band).
MURAL_TITLES = ["CHROMATIC DRIFT", "HARBOUR STATIC", "GARDEN OF SIGNALS", "SLOW PARADE",
                "NIGHT MARKET STUDY", "TIDAL ALPHABET", "COMMON ORCHARD", "VELVET GRID",
                "PAPER HARBOUR", "SUNDAY VOLTAGE", "OPAL HOURS", "CIVIC BLOOM",
                "STATIC GARDEN", "MERIDIAN DREAM", "PALE FIRE PARADE"]
TRUCK_NAMES = ["SAFFRON ROUTE", "CRISP THEORY", "JUNIPER & SMOKE", "THE GILDED SKILLET",
               "PALOMA PRESS", "EMBER & IVY", "LITTLE COPPER POT", "WILD THYME"]
TRUCK_FOOD = ["SMASH BURGERS", "PORK BELLY BAO", "FLATBREADS", "FISH TACOS",
              "ARANCINI", "FRIED CHICKEN", "RICE BOWLS", "CREPES"]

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

RIM = 150.0            # a pad's stone base runs this far past its footprint on every side (cm)
LINE_KEEP = 60.0       # every piece stays this far inside the block line (streets, kerbs, lamps stay clear)
HALF = 3000.0          # a block's buildable half square (90 m less EDGE_KEEP each side, over 2)
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP   # local x of the block line, less LINE_KEEP (4440)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lens", "wire")   # emissive and hair-thin pieces never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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

    def boxc(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, x, y, zc, sx, sy, sz, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up, 100 cm tall, 50 cm radius cylinder mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                        pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                          pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def rod2(self, label, mk, ax, ay, az, bx, by, bz, w):
        """A square-section bar from local point a to local point b (both with z from this frame)."""
        ox, oy = self.world(ax, ay)
        px, py = self.world(bx, by)
        self.b.bar(label, mk, (ox, oy, self.oz + az), (px, py, self.oz + bz), w)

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


# ------------------------------------------------------------------ ground and spots
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """Every block faces the district's middle along the longer of the two axes (copied from out_west)."""
    cx, cy = block_centre(block)
    mx, my = DP.DISTRICTS[THEME]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def pad_ok(clear, f, lx, ly, w, d, h, what, slope=100.0):
    """Ground over a w x d pad (local, in frame f): (base, top) when every 3x3 sample has ground varying by no
    more than slope and the box is clear (then claimed). The pad's stone base buries the variation."""
    zs = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            wx, wy = f.world(lx + i * w / 2.0, ly + j * d / 2.0)
            z = clear.ground(wx, wy)
            if z is None:
                log(f"skip {what}: no ground under the pad")
                return None
            zs.append(z)
    if max(zs) - min(zs) > slope:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the pad")
        return None
    cx, cy = f.world(lx, ly)
    base, top = min(zs) - 16.0, max(zs) + 6.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, base, top + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, base, top + h)
    return base, top


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed)."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def shrub_bed(f, lx, ly, z0, length, width):
    """A low stone bed with soil and clipped shrubs at both ends of a mural wall."""
    f.box("mural_bed", "planter", lx, ly, z0 - 2.0, z0 + 42.0, length, width)
    f.box("mural_soil", "soil", lx, ly, z0 + 38.0, z0 + 41.0, length - 14.0, width - 14.0)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 45.0 + (length - 90.0) * i / max(1, n - 1)
        f.ell("mural_shrub", "shrub", x, ly, z0 + 66.0, 30.0, width * 0.30, 26.0)
    bump("shrub beds")


def mural_wall(b, clear, f, lx, ly, yaw, arts, title, block):
    """A freestanding double-sided mural wall: stone base, black frame, invented canvas panels on both faces
    (offset, never coplanar), a cap slab, uplight lenses and a title plaque, with shrub beds at both ends."""
    w = 200.0 * len(arts) + 60.0
    fyaw = f.yaw + yaw                       # the wall builds turned yaw, so the check uses the final yaw
    cx, cy = f.world(lx, ly)
    z = clear.ground(cx, cy)
    if z is None:
        return False
    x0, x1, y0, y1 = rect_bounds(cx, cy, 240.0, w + 460.0, fyaw)   # real footprint: 120 half-depth
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + 420.0, margin=10.0,   # along x, w/2+230 half-length along y
                           what=f"mural wall {block}"):
        return False
    clear.claim(x0, x1, y0, y1, z - 10.0, z + 420.0)
    mf = Frame(b, cx, cy, z, fyaw)
    mf.box("mural_base", "pale", 0.0, 0.0, -14.0, 46.0, 120.0, w + 40.0)
    for sx in (-1.0, 1.0):                       # end posts
        mf.box("mural_post", "black", 0.0, sx * (w / 2.0 - 15.0), 46.0, 350.0, 60.0, 30.0)
    mf.box("mural_rail", "black", 0.0, 0.0, 330.0, 350.0, 40.0, w - 20.0)
    mf.box("mural_cap", "pale", 0.0, 0.0, 350.0, 362.0, 70.0, w + 10.0)
    for i, art in enumerate(arts):
        y = -((len(arts) - 1) * 200.0) / 2.0 + i * 200.0
        mf.box("mural_frame", "frame", 0.0, y, 60.0, 322.0, 26.0, 190.0)
        for s in (-1.0, 1.0):                    # one canvas per face, 3 cm proud of the frame face
            mf.box("mural_canvas", art, s * 14.5, y, 66.0, 316.0, 3.0, 178.0)
    for s in (-1.0, 1.0):                        # uplight lenses washing both faces, flush in the base top
        for i in range(len(arts)):
            y = -((len(arts) - 1) * 200.0) / 2.0 + i * 200.0
            mf.box("mural_uplight", "lens", s * 48.0, y, 46.0, 50.0, 26.0, 40.0)
    mf.box("mural_plaque", "panel", 62.0, 0.0, 8.0, 40.0, 4.0, 200.0)
    mf.text(f"mural_title_{block}", title, 64.5, 0.0, 24.0, 17.0, (235, 230, 220), yaw=0.0)
    for sx in (-1.0, 1.0):
        shrub_bed(mf.sub(0.0, sx * (w / 2.0 + 130.0)), 0.0, 0.0, 0.0, 170.0, 90.0)
    bump("mural walls")
    return True


def sculpture(b, clear, f, lx, ly, yaw, kind, block):
    """One of three invented abstract sculptures on a stone pad: a steel blade, a stacked trio, a ring."""
    z = spot_ok(clear, f, lx, ly, 320.0, 320.0, 620.0, f"sculpture {block}")
    if z is None:
        return False
    sf = Frame(b, *f.world(lx, ly), z, f.yaw + yaw)
    sf.box("sculp_pad", "pale", 0.0, 0.0, -14.0, 4.0, 560.0, 560.0)
    for s in (-1.0, 1.0):                        # a dark border course round the pad's edge
        sf.box("sculp_pad_edge", "darkstone", 0.0, s * 270.0, -14.0, 4.0, 576.0, 20.0)
        sf.box("sculp_pad_edge", "darkstone", s * 270.0, 0.0, -14.0, 4.0, 20.0, 520.0)
    if kind == 0:                                # Signal Blade: a dark stone foot with a tall brushed-steel blade
        sf.box("sculp_foot", "darkstone", 0.0, 0.0, 4.0, 124.0, 150.0, 150.0)
        sf.box("sculp_blade", "steel", 0.0, 0.0, 124.0, 560.0, 34.0, 90.0, yaw=14.0)
        sf.box("sculp_blade_edge", "black", 0.0, 0.0, 124.0, 560.0, 38.0, 12.0, yaw=14.0)
        sf.box("sculp_glow", "glowwarm", 0.0, 0.0, 560.0, 572.0, 40.0, 96.0, yaw=14.0)
        for s in (-1.0, 1.0):
            sf.box("sculp_uplight", "lens", s * 120.0, 0.0, 4.0, 8.0, 30.0, 44.0)
    elif kind == 1:                              # Stacked Rooms: three offset pale cubes split by dark slabs
        sizes = (210.0, 160.0, 120.0)
        offs = ((0.0, 0.0, 0.0), (28.0, -22.0, 9.0), (-24.0, 20.0, -7.0))
        y = 4.0
        for (sx, sy, yw), s in zip(offs, sizes):
            sf.box("sculp_block", "pale", sx, sy, y, y + s, s, s, yaw=yw)
            y += s
            sf.box("sculp_slab", "black", sx, sy, y, y + 10.0, s + 16.0, s + 16.0, yaw=yw)
            y += 10.0
        sf.box("sculp_glow", "shelfglow", offs[1][0], offs[1][1] + sizes[1] / 2.0 + 1.5, y - sizes[0] - 10.0 + 60.0,
               y - sizes[0] - 10.0 + 110.0, 4.0, 120.0)
        sf.box("sculp_uplight", "lens", 170.0, 150.0, 4.0, 8.0, 30.0, 44.0)
    else:                                        # Meridian Ring: twelve steel chords round a lit glass heart
        r, n = 190.0, 12
        sf.box("sculp_foot", "darkstone", 0.0, 0.0, 4.0, 120.0, 150.0, 150.0)
        for k in range(n):
            a0, a1 = math.radians(360.0 * k / n), math.radians(360.0 * (k + 1) / n)
            p0 = (r * math.cos(a0), 0.0, 300.0 + r * math.sin(a0))
            p1 = (r * math.cos(a1), 0.0, 300.0 + r * math.sin(a1))
            ox, oy = sf.world(p0[0], p0[1])
            px, py = sf.world(p1[0], p1[1])
            sf.b.bar("sculp_ring", "steel", (ox, oy, sf.oz + p0[2]), (px, py, sf.oz + p1[2]), 26.0)
        sf.ell("sculp_heart", "warmglass", 0.0, 0.0, 300.0, 42.0, 42.0, 42.0)
        sf.box("sculp_uplight", "lens", 0.0, 0.0, 4.0, 8.0, 40.0, 40.0)
    bump("sculptures")
    return True


def bike(f, lx, ly, z0, yaw, paint):
    """A simple painted city bike on its stand: two wheels with light rims, a rod frame, seat and bars."""
    bf = f.sub(lx, ly, yaw, z0)
    for dx in (-55.0, 55.0):
        bf.cyl("bike_tyre", "tyre", dx, 0.0, 31.0, 37.0, 34.0)
        bf.cyl("bike_rim", "rim", dx, 0.0, 31.0, 37.0, 27.0)
    bf.rod2("bike_frame", paint, -50.0, 0.0, 86.0, 52.0, 0.0, 94.0, 6.5)     # top tube
    bf.rod2("bike_frame", paint, -55.0, 0.0, 34.0, -48.0, 0.0, 86.0, 6.5)    # seat tube
    bf.rod2("bike_frame", paint, 55.0, 0.0, 34.0, 50.0, 0.0, 92.0, 6.5)      # down tube
    bf.rod2("bike_frame", paint, -48.0, 0.0, 86.0, -52.0, 0.0, 96.0, 5.0)    # seat post
    bf.rod("bike_bars", "black", 54.0, 0.0, 100.0, 36.0, 3.0, roll=90.0)    # crossbar
    bf.box("bike_grips", "black", 54.0, 0.0, 96.0, 104.0, 4.0, 40.0)
    bf.box("bike_seat", "black", -52.0, 0.0, 94.0, 100.0, 26.0, 10.0)
    bf.rod2("bike_stand", "black", -30.0, 6.0, 26.0, -46.0, 15.0, 2.0, 4.0)
    bump("bikes")


def bike_rack(b, clear, f, lx, ly, yaw, paints, block):
    """A black steel staple row for five bikes on a stone strip, with three painted bikes in it."""
    n, gap = 5, 95.0
    w = n * gap + 60.0
    fyaw = f.yaw + yaw                       # the rack builds turned yaw, so the check uses the final yaw
    cx, cy = f.world(lx, ly)
    z = clear.ground(cx, cy)
    if z is None:
        return False
    x0, x1, y0, y1 = rect_bounds(cx, cy, 260.0, w + 120.0, fyaw)   # real footprint: 130 half-depth
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + 130.0, margin=10.0,   # along x, w/2+60 half-length along y
                           what=f"bike rack {block}"):
        return False
    clear.claim(x0, x1, y0, y1, z - 10.0, z + 130.0)
    rf = Frame(b, cx, cy, z, fyaw)
    rf.box("rack_pad", "pavers", 0.0, 0.0, -12.0, 2.0, 130.0, w)
    for i in range(n):
        y = -(n - 1) * gap / 2.0 + i * gap
        rf.box("rack_post", "black", 0.0, y - 3.0, 2.0, 82.0, 7.0, 7.0)
        rf.box("rack_post", "black", 0.0, y + 3.0, 2.0, 82.0, 7.0, 7.0)
        rf.box("rack_top", "black", 0.0, y, 78.0, 86.0, 7.0, 13.0)
    for i, paint in enumerate(paints):
        y = -142.5 + i * 95.0
        if abs(y) > (n - 1) * gap / 2.0:
            continue
        bike(rf, 0.0, y, 2.0, 90.0, paint)
    bump("bike racks")
    return True


def string_run(b, clear, f, ax, ay, bx, by, block, check=True):
    """Two black posts with one sagging catenary wire of warm bulbs between their tops (bulbs stay 4.25 m up).
    With check=False the wire is built without a clear check (the caller already claimed the ground, as on the
    food court pad)."""
    za = clear.ground(*f.world(ax, ay))
    zb = clear.ground(*f.world(bx, by))
    if za is None or zb is None:
        return False
    sag = min(0.06 * math.hypot(bx - ax, by - ay), max(za, zb) + 550.0 - min(za, zb) - 431.0)
    if sag < 40.0:
        log(f"skip string lights {block}: heads too low over the dip")
        return False
    a = f.world(ax, ay) + (za + 550.0,)
    c = f.world(bx, by) + (zb + 550.0,)
    x0, x1 = min(a[0], c[0]) - 60.0, max(a[0], c[0]) + 60.0
    y0, y1 = min(a[1], c[1]) - 60.0, max(a[1], c[1]) + 60.0
    z0, z1 = min(za, zb) - 10.0, max(a[2], c[2]) + 40.0
    if check and not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=10.0, what=f"string lights {block}"):
        return False
    for (lx, ly, gz) in ((ax, ay, za), (bx, by, zb)):
        pf = Frame(b, *f.world(lx, ly), gz, f.yaw)
        pf.cyl("string_base", "black", 0.0, 0.0, -2.0, 30.0, 14.0)
        pf.cyl("string_pole", "black", 0.0, 0.0, 28.0, 550.0, 5.0)
        pf.box("string_cap", "black", 0.0, 0.0, 550.0, 562.0, 14.0, 14.0)
        pf.box("string_hook", "lens", 0.0, 0.0, 540.0, 550.0, 7.0, 7.0)
    n = 9
    pts = [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t,
            a[2] + (c[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)) for t in [k / n for k in range(n + 1)]]
    for j in range(n):
        b.seg("string_wire", "wire", pts[j], pts[j + 1], 0.9)
        if j:
            x, y, z = pts[j]
            b.ell("string_bulb", "bulb", x, y, z - 6.0, 3.2, 3.2, 4.2)
            b.cyl("string_socket", "black", x, y, z - 1.0, 4.0, 1.3)
    if check:
        clear.claim(x0, x1, y0, y1, z0, z1)
    bump("string runs")
    return True


def food_truck(tf, name, food, paint, block, serving=-1.0):
    """A painted food truck, long axis local x, serving hatch on local -y (serving=+1 flips it to +y)."""
    sy = serving
    tf.box("truck_body", paint, 0.0, 0.0, 55.0, 295.0, 620.0, 230.0)
    tf.box("truck_roof", "white", 0.0, 0.0, 295.0, 307.0, 624.0, 234.0)
    tf.box("truck_stripe", "linechalk", 0.0, sy * 116.0, 120.0, 165.0, 560.0, 2.0)
    tf.box("truck_skirt", "black", 0.0, 0.0, 30.0, 58.0, 560.0, 234.0)
    tf.box("truck_cab", paint, 350.0, 0.0, 55.0, 210.0, 110.0, 226.0)          # cab nose past the body end
    tf.box("truck_windshield", "carglass", 398.0, 0.0, 150.0, 200.0, 30.0, 190.0, pitch=18.0)
    tf.box("truck_bumper", "black", 408.0, 0.0, 55.0, 80.0, 14.0, 230.0)
    for dys in (-70.0, 70.0):
        tf.box("truck_head", "head", 415.0, dys, 95.0, 110.0, 3.0, 44.0)
        tf.box("truck_tail", "tail", -311.0, dys, 110.0, 126.0, 3.0, 40.0)
    for dx in (-200.0, 200.0):
        for dy in (-108.0, 108.0):
            tf.rod("truck_tyre", "tyre", dx, dy, 45.0, 30.0, 45.0, roll=90.0)
            tf.rod("truck_rim", "rim", dx, dy + (16.0 if dy > 0 else -16.0), 45.0, 3.0, 27.0, roll=90.0)
    tf.box("truck_hatch", "panel", 20.0, sy * 114.0, 130.0, 230.0, 420.0, 4.0)  # dark serving opening
    tf.box("truck_shelf", "shelfglow", 20.0, sy * 110.0, 150.0, 156.0, 400.0, 12.0)
    for gx in (-140.0, 60.0):
        tf.box("truck_goods", "linenavy" if gx < 0 else "linesage", gx, sy * 108.0, 156.0, 176.0, 60.0, 10.0)
    tf.box("truck_shutter", "awningred", 20.0, sy * 178.0, 252.0, 260.0, 440.0, 150.0, roll=-sy * 24.0)
    for sx in (-200.0, 240.0):
        tf.rod2("truck_shutter_arm", "black", sx, sy * 118.0, 235.0, sx, sy * 170.0, 254.0, 4.0)
    tf.box("truck_counter", "tabletop", 20.0, sy * 130.0, 96.0, 102.0, 440.0, 40.0)
    for i in (-1, 0, 1):
        tf.box("truck_bracket", "black", -160.0 + i * 180.0, sy * 130.0, 60.0, 110.0, 6.0, 6.0)
    tf.box("truck_menu", "panel", -260.0, sy * 118.0, 130.0, 220.0, 4.0, 130.0)
    tf.text(f"truck_menu_{block}", food, -260.0, sy * 121.0, 175.0, 14.0, (240, 235, 225), yaw=sy * 90.0)
    tf.box("truck_vent", "steel", -272.0, 0.0, 307.0, 345.0, 60.0, 60.0)
    tf.box("truck_signband", "panel", 20.0, 0.0, 307.0, 352.0, 460.0, 236.0)
    tf.text(f"truck_sign_{block}", name, 20.0, sy * 119.0, 330.0, 32.0, (255, 214, 160), yaw=sy * 90.0)
    bump("food trucks")


def stool(f, lx, ly, z0, seat="linechalk"):
    f.cyl("stool_seat", seat, lx, ly, z0 + 62.0, z0 + 70.0, 22.0)
    f.cyl("stool_post", "black", lx, ly, z0, z0 + 62.0, 2.6)
    f.cyl("stool_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 20.0)
    bump("stools")


def litter_bin(f, lx, ly, z0):
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 88.0, 34.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 86.0, z0 + 94.0, 36.0)
    f.box("bin_slot", "panel", lx, ly + 30.0, z0 + 55.0, z0 + 75.0, 4.0, 30.0)
    bump("bins")


def bistro_set(f, lx, ly, z0, umbrella="umbcream"):
    """A round stone-top table with two chairs facing it and a market umbrella over it."""
    f.cyl("cafe_top", "tabletop", lx, ly, z0 + 70.0, z0 + 74.0, 38.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 70.0, 3.2)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(2):
        a = k * 180.0 + 20.0
        cf = f.sub(*rel(lx, ly, a, 66.0, 0.0), yaw=a + 180.0, z=z0)
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    f.cyl("umb_pole", "black", lx, ly, z0 + 74.0, z0 + 252.0, 2.6)
    for k in range(4):
        a = k * 90.0 + 45.0
        cx, cy = rel(lx, ly, a, 72.0, 0.0)
        f.boxc("umb_panel", umbrella, cx, cy, z0 + 236.0, 152.0, 212.0, 2.0, yaw=a, pitch=-14.0)
    f.cyl("umb_finial", "black", lx, ly, z0 + 248.0, z0 + 264.0, 4.0)
    bump("cafe tables")


def food_court(b, clear, f, lx, ly, yaw, name, food, paint, block):
    """A paved food truck court: pad, one truck, stools at the hatch, a bistro set, bins, string lights, one light."""
    fyaw = f.yaw + yaw                       # the court builds at the final rotation, so the pad check does too
    cx, cy = f.world(lx, ly)
    got = pad_ok(clear, Frame(b, cx, cy, 0.0, fyaw), 0.0, 0.0, 1500.0, 950.0, 420.0, f"food court {block}")
    if got is None:
        return False
    base, top = got
    cf = Frame(b, cx, cy, top, fyaw)
    cf.box("court_pad", "pavers", 0.0, 0.0, base - top - 16.0, 0.5, 1500.0, 950.0)
    for s in (-1.0, 1.0):                        # a dark border course round the pad's edge
        cf.box("court_edge", "darkstone", 0.0, s * 466.0, base - top - 16.0, 0.5, 1520.0, 18.0)
        cf.box("court_edge", "darkstone", s * 741.0, 0.0, base - top - 16.0, 0.5, 18.0, 914.0)
    food_truck(cf.sub(60.0, 130.0, 0.0), name, food, paint, block, serving=-1.0)
    for i in (-1, 0, 1):
        stool(cf, -60.0 + i * 130.0, -230.0, 0.0, seat=("linechalk", "linenavy", "linesage")[i + 1])
    bistro_set(cf, -420.0, 220.0, 0.0)
    litter_bin(cf, 620.0, -350.0, 0.0)
    litter_bin(cf, -620.0, -350.0, 0.0)
    string_run(b, clear, cf, -650.0, 330.0, 650.0, 330.0, block, check=False)
    cf.light(f"court_light_{block}", -350.0, -150.0, 420.0, 1400.0, 1700.0)
    bump("food courts")
    return True


# ------------------------------------------------------------------ per-block build
def build_block(b, clear, rng, block, mural_i, truck_i):
    f = Frame(b, *block_centre(block), 0.0, front_yaw(block))
    arts = ["art1", "art2", "art3", "art4", "art5", "art6"]
    rng.shuffle(arts)
    # mural wall on the front band, long axis along the street
    for lx, ly, yaw in ((3350.0, -1500.0, 90.0), (3350.0, 1500.0, 90.0), (-3350.0, 1500.0, 90.0),
                        (0.0, 3350.0, 0.0), (0.0, -3350.0, 0.0)):
        if mural_wall(b, clear, f, lx, ly, yaw, arts[:3], MURAL_TITLES[mural_i % len(MURAL_TITLES)], block):
            break
    # sculpture on the opposite side of the front band
    for lx, ly in ((3350.0, 1500.0), (3350.0, -1500.0), (-3350.0, -1500.0), (3350.0, 0.0), (-3350.0, 500.0)):
        if sculpture(b, clear, f, lx, ly, rng.uniform(-12.0, 12.0), mural_i % 3, block):
            break
    # bike rack near a front corner
    for lx, ly, yaw in ((3900.0, 3450.0, 90.0), (3900.0, -3450.0, 90.0), (-3900.0, 3450.0, 90.0),
                        (-3900.0, -3450.0, 90.0), (3450.0, 3900.0, 0.0)):
        if bike_rack(b, clear, f, lx, ly, yaw, [rng.choice(("paint_red", "paint_blue", "paint_green",
                                                            "paint_orange")) for _ in range(3)], block):
            break
    # string lights across the forecourt in front of the middle
    for (ax, ay, bx, by) in ((1800.0, -1700.0, 1800.0, 1700.0), (800.0, -1900.0, 800.0, 1900.0),
                             (-1800.0, -1700.0, -1800.0, 1700.0), (2500.0, -1500.0, 2500.0, 1500.0)):
        if string_run(b, clear, f, ax, ay, bx, by, block):
            break
    # food truck courts on every fourth block only (keeps light actors few)
    court_built = False
    if truck_i is not None:
        paints = ["paint_orange", "paint_blue", "paint_green", "paint_red"]
        for lx, ly, yaw in ((-1200.0, 0.0, 0.0), (0.0, -2200.0, 90.0), (0.0, 2200.0, 90.0)):
            if food_court(b, clear, f, lx, ly, yaw, TRUCK_NAMES[truck_i % len(TRUCK_NAMES)],
                          TRUCK_FOOD[truck_i % len(TRUCK_FOOD)], paints[truck_i % len(paints)], block):
                court_built = True
                break
    return court_built


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    n_courts = 0
    for i, block in enumerate(blocks):
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            truck_i = n_courts if i % 4 == 2 else None
            if build_block(local, clear, rng, block, i, truck_i) and truck_i is not None:
                n_courts += 1
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if local.count() > 0 or local.texts or local.lights:
            batch.merge(local)
            log(f"{block}: built")
        else:
            SKIPPED.append(block)
            log(f"{block}: nothing clear, block left empty")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
