"""par_art_walks: art walks along pedestrian paths (SWARM.md job 390).

SWARM.md job table, row 390, word for word:
"| 390 | `par_art_walks` | Art walks along pedestrian paths in old town and ring 2 pockets:
freestanding mural walls, sculptures, lit benches, small gallery kiosks | `pawx_` |
`City/Paradise/ArtWalks` |  | open |"

Governing text (SWARM.md, "Play and wonder (386-395, Dec 13): add-only"):
"Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` ..., and where that
finds nothing usable, skip the spot and log it. Invented names, no people, no real brands, no
browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log
instead. ... 387, 388 and 390 read blocks from `outskirts_plan.py` and stay off asphalt."
Plus the city build-out rules (RULES.md): additions only, whites/greys/glass/dark metal, every
spot checked with city_clear, real proportions.

What it builds (label prefix pawx_, folder City/Paradise/ArtWalks; existing materials and engine
shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed except
its own prefix):
- Old Town (outskirts_plan DISTRICTS_RING2 "oldtown", 8 blocks): one art walk per block in the
  pedestrian forecourt band inside the block line: a freestanding double-sided mural wall
  (stone plinth, black steel frame, invented gallery canvas panels on both faces, cap slab,
  uplight lenses, a lit title plaque, shrub beds at both ends), one sculpture on a stone pad
  (steel blade, stacked stone trio, or steel ring with a warm glass heart), lit stone-and-steel
  benches facing the art, and on alternate blocks a small open gallery kiosk (stone pad, steel
  posts, glass sides, art panels on its back wall, display plinths, a counter, a lit fascia
  sign with an invented gallery name, one warm shadowless light).
- Ring 2 pockets (all six ring 2 districts, the four 26 m pocket-park corners of every block):
  one art stop per corner where it fits, a smaller mural wall or a sculpture at the pocket's
  path edge with a lit bench facing it across the path side.
- Every piece stays at least 1 m inside its block line (never on asphalt: the block interior plus
  an explicit check against every plan carriageway rectangle), is checked with
  Clearance.is_clear over its whole footprint and height and claimed before the next piece, and
  stands on traced ground (pads and plinths bury the traced variation; spots with no ground,
  water, or too much variation are skipped and logged).

Run in the live editor (PC session only, after the ring 2 districts and pockets it dresses):
    py "Scripts/par_art_walks.py"
Log: par_art_walks.txt next to this script. Safe to re-run: it destroys every pawx_ actor first.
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

P = "pawx_"
FOLDER = "City/Paradise/ArtWalks"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SHOP = "/Game/City/Shops/"
ART = "/Game/Art/Gallery/Materials/"
EXT = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SFMI + "MI_SF_BlackStone"],
    "white": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SFMI + "MI_SF_Glass"],
    "warmglass": [SHOP + "M_SHOP_WarmGlass", SFMI + "MI_SF_Glass"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "warmstrip": [EXT + "M_Ext_WarmStrip", SG + "M_SGN_GlowWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "panel": [SG + "M_SGN_Panel", SG + "M_SGN_Black"],
    "soil": [LX + "M_Lifex_Soil", SHOP + "M_SHOP_Soil"],
    "shrub": [PLZ + "M_PLZ_Shrub", PD + "MI_ParkX_Leaf_shrub_a"],
    "frame": [ART + "MI_Art_FrameBlack", SFMI + "MI_SF_BlackMetal"],
    "art1": [ART + "MI_Art_canvas_field", SFMI + "MI_SF_ArtA"],
    "art2": [ART + "MI_Art_canvas_forms", SFMI + "MI_SF_ArtB"],
    "art3": [ART + "MI_Art_canvas_gesture", SFMI + "MI_SF_ArtC"],
    "art4": [ART + "MI_Art_line_arcs", SFMI + "MI_SF_ArtA"],
    "art5": [ART + "MI_Art_line_contour", SFMI + "MI_SF_ArtB"],
    "art6": [ART + "MI_Art_photo_ridges", SFMI + "MI_SF_ArtC"],
    "art7": [ART + "MI_Art_photo_sea_dusk", SFMI + "MI_SF_ArtB"],
    "art8": [ART + "MI_Art_photo_sea_dawn", SFMI + "MI_SF_ArtA"],
}
ART_KEYS = ["art1", "art2", "art3", "art4", "art5", "art6", "art7", "art8"]

# Invented names only (never a real gallery or artwork title).
MURAL_TITLES = ["CHROMATIC DRIFT", "HARBOUR STATIC", "GARDEN OF SIGNALS", "SLOW PARADE",
                "TIDAL ALPHABET", "VELVET GRID", "OPAL HOURS", "COMMON ORCHARD"]
KIOSK_NAMES = ["HALCYON GALLERY", "THE VELLUM ROOM", "MERIDIAN ART KIOSK", "OPAL FRAME GALLERY",
               "THE QUIET WALL", "CINDER & CO. GALLERY", "PAPER HARBOUR GALLERY", "STUDIO LUMEN"]

DISTRICT_ORDER = ["oldtown", "sports", "gardens", "techpark", "wellness", "hillside"]
BLOCK_MARGIN = 100.0        # every footprint stays this far inside the block line (off street)
ROAD_PAD = 100.0            # footprints must also clear every carriageway rectangle by this
MAX_LIGHTS = 16

LOG = []
COUNT = {}
BUILT_BLOCKS = []
SKIPPED_BLOCKS = []
SEQ = {"text": 0, "light": 0}
KIOSK_SEQ = [0]
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): an art piece
# must not overlap any of them, grown by ROAD_PAD. Belt and braces on top of staying inside a
# block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))

# Old Town walk anchors, block-local (block centre 0,0; +/-4500 is the block line). The mural
# spots sit in the forecourt band between the building line (+/-3000) and the block line; the
# mural's long axis runs along the street (faces +/-x on the east/west bands, +/-y on the
# north/south bands). Sculpture spots are offset so a walk reads along the path, not in a row.
MURAL_SPOTS = [(3650.0, -1600.0, 0.0), (3650.0, 1600.0, 0.0), (-3650.0, 1600.0, 0.0),
               (-3650.0, -1600.0, 0.0), (-1600.0, 3650.0, 90.0), (1600.0, 3650.0, 90.0),
               (-1600.0, -3650.0, 90.0), (1600.0, -3650.0, 90.0)]
SCULPT_SPOTS = [(3650.0, 2400.0), (-3650.0, -2400.0), (2400.0, 3650.0), (-2400.0, -3650.0),
                (-3650.0, 2400.0), (3650.0, -2400.0), (2400.0, -3650.0), (-2400.0, 3650.0),
                (0.0, 3650.0), (0.0, -3650.0), (3650.0, 0.0), (-3650.0, 0.0)]
KIOSK_SPOTS = [(3300.0, 3300.0), (3300.0, -3300.0), (-3300.0, 3300.0), (-3300.0, -3300.0)]
CORNERS = [(1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0)]   # pocket-park corner signs


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged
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


NO_SHADOW = ("glow", "lens", "glass", "strip", "wire")   # emissive and thin pieces cast no shadow


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A piece builds into its own Batch, merged only
    when the whole piece succeeds."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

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
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ spot gates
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


def spot_gate(brect, x0, x1, y0, y1, what):
    """Cheapest rejects first: footprint inside its block by BLOCK_MARGIN, clear of every road
    rectangle, and clear of the River Walk keep-out at its corners and centre."""
    if x0 < brect[0] + BLOCK_MARGIN or x1 > brect[1] - BLOCK_MARGIN \
            or y0 < brect[2] + BLOCK_MARGIN or y1 > brect[3] - BLOCK_MARGIN:
        log(f"skip {what}: footprint outside its block margin")
        return False
    if on_road(x0, x1, y0, y1):
        log(f"skip {what}: footprint overlaps a road rectangle")
        return False
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for (px, py) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1), (cx, cy)):
        if keepout(px, py):
            log(f"skip {what}: inside the River Walk keep-out")
            return False
    return True


def pad_ok(clear, cx, cy, yaw, w, d, h, what, slope=80.0, rim=30.0):
    """Ground over a w x d pad centred at cx, cy turned yaw: (base, top) when every 3x3 sample
    has land varying by no more than slope and the claimed box (pad plus rim) is clear (then
    claimed). The pad's stone base buries the variation."""
    zs = []
    for lx in (-w / 2.0, 0.0, w / 2.0):
        for ly in (-d / 2.0, 0.0, d / 2.0):
            wx, wy = rel(cx, cy, yaw, lx, ly)
            z = land(clear, wx, wy)
            if z is None:
                log(f"skip {what}: no land under the pad")
                return None
            zs.append(z)
    if max(zs) - min(zs) > slope:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the pad (limit {slope:.0f})")
        return None
    base, top = min(zs) - 16.0, max(zs) + 6.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * rim, d + 2 * rim, yaw)
    if not clear.is_clear(x0, x1, y0, y1, base, top + h, what=what):
        return None
    clear.claim(x0, x1, y0, y1, base, top + h)
    return base, top


# ------------------------------------------------------------------ small parts
def shrub_bed(b, cx, cy, gz, yaw):
    """A low stone planter bed with soil and three clipped shrubs, standing on traced ground gz.
    Long axis along local ly (the mural wall's length), 90 cm deep, 170 cm long."""
    f = Frame(b, cx, cy, gz - 6.0, yaw)
    f.box("bed_wall", "stone", 0.0, 0.0, 0.0, 44.0, 90.0, 170.0)
    f.box("bed_soil", "soil", 0.0, 0.0, 40.0, 43.0, 76.0, 156.0)
    for dy in (-55.0, 0.0, 55.0):
        f.ell("bed_shrub", "shrub", 0.0, dy, 66.0, 28.0, 26.0, 24.0)
    bump("shrub beds")


def build_mural(b, cx, cy, oz, yaw, panel_keys, title, bed_gzs):
    """A freestanding double-sided mural wall on a Frame at oz (plinth bottom). Long axis local
    ly, faces +/-local lx. Canvas panels sit 1 cm embedded in their black frames, 3 cm proud of
    the frame faces, never coplanar. bed_gzs are the traced grounds at the two end beds."""
    w = len(panel_keys) * 200.0 + 60.0
    mf = Frame(b, cx, cy, oz, yaw)
    mf.box("mural_foot", "stone_dark", 0.0, 0.0, 0.0, 10.0, 112.0, w + 30.0)
    mf.box("mural_base", "stone", 0.0, 0.0, 10.0, 62.0, 120.0, w + 40.0)
    for s in (-1.0, 1.0):
        mf.box("mural_post", "black", 0.0, s * (w / 2.0 - 15.0), 62.0, 350.0, 60.0, 30.0)
    mf.box("mural_rail", "black", 0.0, 0.0, 62.0, 74.0, 40.0, w - 20.0)
    mf.box("mural_rail", "black", 0.0, 0.0, 330.0, 350.0, 40.0, w - 20.0)
    mf.box("mural_trim", "black", 0.0, 0.0, 342.0, 350.0, 44.0, w - 10.0)
    mf.box("mural_cap", "stone", 0.0, 0.0, 350.0, 364.0, 70.0, w + 10.0)
    for i, art in enumerate(panel_keys):
        y = -((len(panel_keys) - 1) * 200.0) / 2.0 + i * 200.0
        mf.box("mural_frame", "frame", 0.0, y, 74.0, 330.0, 26.0, 190.0)
        for s in (-1.0, 1.0):
            mf.box("mural_canvas", art, s * 14.0, y, 80.0, 324.0, 4.0, 178.0)
        for s in (-1.0, 1.0):
            mf.box("mural_uplight", "lens", s * 44.0, y, 62.0, 66.0, 26.0, 40.0)
    mf.box("mural_plaque", "panel", 62.0, 0.0, 18.0, 50.0, 4.0, 200.0)
    if title:
        mf.text("mural_title", title, 66.0, 0.0, 34.0, 17.0, (235, 230, 220))
    for sgn, gz in ((-1.0, bed_gzs[0]), (1.0, bed_gzs[1])):
        bx, by = mf.world(0.0, sgn * (w / 2.0 + 130.0))
        shrub_bed(b, bx, by, gz, yaw)
    bump("mural walls")


def build_sculpture(b, cx, cy, oz, yaw, kind):
    """One invented abstract sculpture on its pad (oz is the pad top): 0 a steel blade,
    1 a stacked trio of stone cubes split by dark slabs, 2 a steel ring round a warm glass heart."""
    sf = Frame(b, cx, cy, oz, yaw)
    if kind == 0:
        sf.box("sculp_foot", "stone_dark", 0.0, 0.0, 0.0, 110.0, 150.0, 150.0)
        sf.box("sculp_blade", "steel", 0.0, 0.0, 110.0, 520.0, 34.0, 90.0, yaw=14.0)
        sf.box("sculp_blade_edge", "black", 0.0, 0.0, 110.0, 520.0, 38.0, 12.0, yaw=14.0)
        sf.box("sculp_tip", "glow_warm", 0.0, 0.0, 520.0, 532.0, 40.0, 96.0, yaw=14.0)
        for s in (-1.0, 1.0):
            sf.box("sculp_uplight", "lens", s * 120.0, 0.0, 0.0, 6.0, 30.0, 44.0)
    elif kind == 1:
        sizes = (210.0, 160.0, 120.0)
        offs = ((0.0, 0.0, 0.0), (28.0, -22.0, 9.0), (-24.0, 20.0, -7.0))
        y = 0.0
        for (ox, oy, yw), sz in zip(offs, sizes):
            sf.box("sculp_block", "white", ox, oy, y, y + sz, sz, sz, yaw=yw)
            y += sz
            sf.box("sculp_slab", "black", ox, oy, y, y + 10.0, sz + 16.0, sz + 16.0, yaw=yw)
            y += 10.0
        # lit slit on the middle cube's front face, turned with the cube so it stays embedded
        sf.box("sculp_glow", "shelfglow", 108.0, -22.0, 265.0, 315.0, 4.0, 116.0, yaw=9.0)
        sf.box("sculp_uplight", "lens", 170.0, 150.0, 0.0, 6.0, 30.0, 44.0)
    else:
        sf.box("sculp_foot", "stone_dark", 0.0, 0.0, 0.0, 110.0, 150.0, 150.0)
        r, n = 190.0, 12
        for k in range(n):
            a0 = math.radians(360.0 * k / n)
            a1 = math.radians(360.0 * (k + 1) / n)
            p0 = (r * math.cos(a0), 0.0, 300.0 + r * math.sin(a0))
            p1 = (r * math.cos(a1), 0.0, 300.0 + r * math.sin(a1))
            wx0, wy0 = sf.world(p0[0], p0[1])
            wx1, wy1 = sf.world(p1[0], p1[1])
            wz0, wz1 = oz + p0[2], oz + p1[2]
            dx, dy, dz = wx1 - wx0, wy1 - wy0, wz1 - wz0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            if ln < 1e-6:
                continue
            ux, uy, uz = dx / ln, dy / ln, dz / ln
            ext = 13.0     # stretch each chord past both ends so ring joints stay closed
            b.bar("sculp_ring", "steel", (wx0 - ux * ext, wy0 - uy * ext, wz0 - uz * ext),
                  (wx1 + ux * ext, wy1 + uy * ext, wz1 + uz * ext), 26.0)
        sf.cyl("sculp_stem", "steel", 0.0, 0.0, 110.0, 262.0, 10.0)   # foot -> ring bottom -> heart
        sf.ell("sculp_heart", "warmglass", 0.0, 0.0, 300.0, 42.0, 42.0, 42.0)
        for s in (-1.0, 1.0):
            sf.box("sculp_uplight", "lens", s * 120.0, 0.0, 0.0, 6.0, 30.0, 44.0)
    bump("sculptures")


def build_bench(b, cx, cy, gz, facing):
    """A lit bench facing local +lx: pale stone seat and back slats on black steel legs, with a
    warm emissive strip recessed under the seat's front edge. Legs bury 20 cm into the ground."""
    bf = Frame(b, cx, cy, gz, facing)
    for s in (-1.0, 1.0):
        bf.box("bench_leg", "black", 0.0, s * 95.0, -20.0, 38.0, 44.0, 6.0)
        bf.box("bench_post", "black", -22.0, s * 95.0, 38.0, 86.0, 6.0, 8.0)
    bf.box("bench_seat", "white", 0.0, 0.0, 38.0, 46.0, 52.0, 220.0)
    bf.box("bench_strip", "warmstrip", 21.0, 0.0, 32.0, 38.0, 6.0, 190.0)
    bf.box("bench_back", "white", -24.0, 0.0, 58.0, 68.0, 6.0, 220.0)
    bf.box("bench_back", "white", -24.0, 0.0, 74.0, 84.0, 6.0, 220.0)
    bump("lit benches")


def build_kiosk(b, cx, cy, oz, yaw, name, panel_keys):
    """A small open gallery kiosk on its pad (oz is the pad top), front facing local +lx: stone
    feet and black posts, a back wall with two art panels facing in, glass side walls, a stone
    roof slab over a black fascia with under-strips and a lit name sign, two display plinths
    and a counter inside, one warm roof light."""
    kf = Frame(b, cx, cy, oz, yaw)
    for lx_ in (190.0, -190.0):
        for ly_ in (150.0, -150.0):
            kf.box("kiosk_foot", "stone_dark", lx_, ly_, 0.0, 18.0, 36.0, 36.0)
            kf.box("kiosk_post", "black", lx_, ly_, 18.0, 308.0, 14.0, 14.0)
    # back wall: backing panel between the rear posts, a pale lower panel, a dark mid rail,
    # and two framed canvases facing into the kiosk (embedded 1 cm, 3 cm proud of the frames)
    kf.box("kiosk_back", "white", -183.0, 0.0, 18.0, 308.0, 6.0, 314.0)
    kf.box("kiosk_backlow", "white", -174.0, 0.0, 18.0, 110.0, 16.0, 314.0)
    kf.box("kiosk_backrail", "black", -168.0, 0.0, 110.0, 120.0, 24.0, 314.0)
    for i, art in enumerate(panel_keys):
        ly_ = -95.0 + i * 190.0
        kf.box("kiosk_frame", "frame", -172.0, ly_, 120.0, 280.0, 20.0, 170.0)
        kf.box("kiosk_canvas", art, -161.0, ly_, 128.0, 272.0, 4.0, 158.0)
    # glass side walls with rails and mullions; the front bays stay open
    for s in (-1.0, 1.0):
        kf.box("kiosk_glass", "glass", -55.0, s * 160.0, 60.0, 260.0, 270.0, 3.0)
        kf.box("kiosk_glassrail", "black", -55.0, s * 160.0, 44.0, 60.0, 280.0, 10.0)
        kf.box("kiosk_glassrail", "black", -55.0, s * 160.0, 260.0, 276.0, 280.0, 10.0)
        for mx in (-140.0, -40.0, 60.0):
            kf.box("kiosk_mullion", "black", mx, s * 160.0, 60.0, 260.0, 6.0, 8.0)
    # roof: black fascia band under a pale stone slab (fascia tops touch the slab underside),
    # warm strips under the fascia on three sides, a lit sign face on the front fascia
    kf.box("kiosk_fascia", "black", 225.0, 0.0, 286.0, 308.0, 10.0, 400.0)
    kf.box("kiosk_fascia", "black", -235.0, 0.0, 286.0, 308.0, 10.0, 400.0)
    for s in (-1.0, 1.0):
        kf.box("kiosk_fascia", "black", 0.0, s * 195.0, 286.0, 308.0, 440.0, 10.0)
    kf.box("kiosk_roof", "white", 0.0, 0.0, 308.0, 322.0, 480.0, 400.0)
    kf.box("kiosk_strip", "glow_warm", 225.0, 0.0, 282.0, 286.0, 10.0, 340.0)
    for s in (-1.0, 1.0):
        kf.box("kiosk_strip", "glow_warm", 0.0, s * 195.0, 282.0, 286.0, 340.0, 10.0)
    kf.box("kiosk_signface", "glow_white", 231.0, 0.0, 288.0, 306.0, 3.0, 300.0)
    kf.text("kiosk_name", name, 235.0, 0.0, 297.0, 15.0, (52, 36, 16))
    kf.cyl("kiosk_can", "black", 0.0, 0.0, 286.0, 308.0, 18.0)
    kf.cyl("kiosk_lens", "lens", 0.0, 0.0, 282.0, 286.0, 14.0)
    kf.light("kiosk_light", 0.0, 0.0, 272.0, 180.0, 900.0)
    # display plinths facing the back-wall art, and the front counter with cards on it
    for ly_, kind in ((-80.0, 0), (80.0, 1)):
        pf = kf.sub(-60.0, ly_)
        pf.box("kiosk_plinth", "white", 0.0, 0.0, 0.0, 92.0, 64.0, 64.0)
        pf.box("kiosk_plinth_top", "stone_dark", 0.0, 0.0, 92.0, 98.0, 72.0, 72.0)
        if kind == 0:
            pf.box("kiosk_object", "steel", 0.0, 0.0, 98.0, 166.0, 10.0, 36.0, yaw=20.0)
        else:
            pf.cyl("kiosk_stem", "steel", 0.0, 0.0, 98.0, 138.0, 6.0)
            pf.ell("kiosk_orb", "glow_warm", 0.0, 0.0, 160.0, 22.0, 22.0, 22.0)
    kf.box("kiosk_counter", "dark_metal", 120.0, 0.0, 0.0, 96.0, 40.0, 220.0)
    kf.box("kiosk_counter_top", "stone", 120.0, 0.0, 96.0, 102.0, 48.0, 236.0)
    for dy in (-60.0, 0.0, 60.0):
        kf.box("kiosk_card", "white", 118.0, dy, 102.0, 128.0, 4.0, 28.0, yaw=10.0)
    bump("gallery kiosks")


# ------------------------------------------------------------------ piece attempts
def attempt_mural(bt, clear, brect, cx, cy, yaw, n_panels, title, rng, tag):
    """Try one mural wall at cx, cy (world) turned yaw (long axis local ly). Whole footprint
    (wall plus both end beds) checked and claimed as one box, then built into a sub-batch."""
    w = n_panels * 200.0 + 60.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, 240.0, w + 460.0, yaw)
    if not spot_gate(brect, x0, x1, y0, y1, tag):
        return False
    local_pts = [(0.0, -(w / 2.0 + 130.0)), (0.0, -w / 2.0), (0.0, 0.0), (0.0, w / 2.0),
                 (0.0, w / 2.0 + 130.0), (-60.0, 0.0), (60.0, 0.0)]
    zs = []
    for (lx, ly) in local_pts:
        wx, wy = rel(cx, cy, yaw, lx, ly)
        z = land(clear, wx, wy)
        if z is None:
            log(f"skip {tag}: no land under the wall")
            return False
        zs.append(z)
    if max(zs) - min(zs) > 40.0:
        log(f"skip {tag}: ground varies {max(zs) - min(zs):.0f} cm under the wall (limit 40)")
        return False
    oz, top = min(zs) - 16.0, max(zs) + 430.0
    if not clear.is_clear(x0, x1, y0, y1, oz, top, what=tag):
        return False
    clear.claim(x0, x1, y0, y1, oz, top)
    sub = Batch()
    snap = dict(COUNT)
    try:
        build_mural(sub, cx, cy, oz, yaw, rng.sample(ART_KEYS, n_panels), title, (zs[0], zs[4]))
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip {tag}: builder failed ({e}); its pieces were dropped")
        return False
    bt.merge(sub)
    return True


def attempt_sculpture(bt, clear, brect, cx, cy, yaw, kind, tag):
    x0, x1, y0, y1 = rect_bounds(cx, cy, 620.0, 620.0, yaw)
    if not spot_gate(brect, x0, x1, y0, y1, tag):
        return False
    got = pad_ok(clear, cx, cy, yaw, 560.0, 560.0, 560.0, tag)
    if got is None:
        return False
    base, top = got
    sub = Batch()
    snap = dict(COUNT)
    try:
        pf = Frame(sub, cx, cy, top, yaw)
        pf.box("sculp_pad", "stone", 0.0, 0.0, base - top, 0.5, 560.0, 560.0)
        for s in (-1.0, 1.0):
            pf.box("sculp_pad_edge", "stone_dark", 0.0, s * 270.0, -8.0, 2.5, 576.0, 20.0)
            pf.box("sculp_pad_edge", "stone_dark", s * 270.0, 0.0, -8.0, 2.5, 20.0, 520.0)
        build_sculpture(sub, cx, cy, top + 0.5, yaw, kind)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip {tag}: builder failed ({e}); its pieces were dropped")
        return False
    bt.merge(sub)
    return True


def attempt_kiosk(bt, clear, brect, cx, cy, yaw, name, rng, tag):
    x0, x1, y0, y1 = rect_bounds(cx, cy, 580.0, 480.0, yaw)
    if not spot_gate(brect, x0, x1, y0, y1, tag):
        return False
    got = pad_ok(clear, cx, cy, yaw, 520.0, 420.0, 340.0, tag)
    if got is None:
        return False
    base, top = got
    sub = Batch()
    snap = dict(COUNT)
    try:
        pf = Frame(sub, cx, cy, top, yaw)
        pf.box("kiosk_pad", "stone", 0.0, 0.0, base - top, 0.5, 520.0, 420.0)
        for s in (-1.0, 1.0):
            pf.box("kiosk_pad_edge", "stone_dark", 0.0, s * 200.0, -8.0, 2.5, 520.0, 20.0)
            pf.box("kiosk_pad_edge", "stone_dark", s * 250.0, 0.0, -8.0, 2.5, 20.0, 380.0)
        build_kiosk(sub, cx, cy, top + 0.5, yaw, name, rng.sample(ART_KEYS, 2))
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip {tag}: builder failed ({e}); its pieces were dropped")
        return False
    bt.merge(sub)
    bump("kiosk pads")
    return True


def attempt_bench(bt, clear, brect, cx, cy, facing, tag):
    """One lit bench at cx, cy facing `facing` degrees (sitter looks that way). Ground sampled
    at the centre and both seat ends; too much variation and the legs would float, so skip."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, 140.0, 260.0, facing)
    if not spot_gate(brect, x0, x1, y0, y1, tag):
        return False
    zs = []
    for (lx, ly) in ((0.0, 0.0), (0.0, -95.0), (0.0, 95.0)):
        wx, wy = rel(cx, cy, facing, lx, ly)
        z = land(clear, wx, wy)
        if z is None:
            log(f"skip {tag}: no land under the bench")
            return False
        zs.append(z)
    if max(zs) - min(zs) > 30.0:
        log(f"skip {tag}: ground varies {max(zs) - min(zs):.0f} cm under the bench (limit 30)")
        return False
    gz = zs[0]
    if not clear.is_clear(x0, x1, y0, y1, gz - 20.0, gz + 95.0, what=tag):
        return False
    clear.claim(x0, x1, y0, y1, gz - 20.0, gz + 95.0)
    sub = Batch()
    snap = dict(COUNT)
    try:
        build_bench(sub, cx, cy, gz, facing)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"skip {tag}: builder failed ({e}); its pieces were dropped")
        return False
    bt.merge(sub)
    return True


def try_bench_near(bt, clear, brect, art_cx, art_cy, anchor_x, anchor_y, offset, front_yaw, tag):
    """A lit bench facing an art piece, on the anchor (path) side of it. For a mural (front_yaw
    given) the bench goes on whichever face looks toward the anchor; otherwise radially toward
    the anchor. Falls back to spots offset along the piece, then to its far side."""
    dx, dy = anchor_x - art_cx, anchor_y - art_cy
    if math.hypot(dx, dy) < 1.0:
        return False
    if front_yaw is not None:
        dirx = diry = None
        best = None
        for fy in (front_yaw, front_yaw + 180.0):
            vx = math.cos(math.radians(fy))
            vy = math.sin(math.radians(fy))
            if best is None or vx * dx + vy * dy > best:
                best = vx * dx + vy * dy
                dirx, diry = vx, vy
    else:
        d = math.hypot(dx, dy)
        dirx, diry = dx / d, dy / d
    facing_main = math.degrees(math.atan2(-diry, -dirx))   # bench looks back at the art
    facing_opp = math.degrees(math.atan2(diry, dirx))
    tx, ty = -diry, dirx
    bx, by = art_cx + dirx * offset, art_cy + diry * offset
    cands = [(bx, by, facing_main),
             (bx + tx * 260.0, by + ty * 260.0, facing_main),
             (bx - tx * 260.0, by - ty * 260.0, facing_main),
             (art_cx - dirx * offset, art_cy - diry * offset, facing_opp)]
    for (cx, cy, fy) in cands:
        if attempt_bench(bt, clear, brect, cx, cy, fy, tag):
            return True
    return False


# ------------------------------------------------------------------ per-block builds
def build_walk(bt, clear, block, brect, rng, idx):
    """One Old Town art walk: mural wall, sculpture, their lit benches, and (on alternate
    blocks) a gallery kiosk with its bench. Returns the piece kinds built, in order."""
    bcx, bcy = (brect[0] + brect[1]) / 2.0, (brect[2] + brect[3]) / 2.0
    built = []
    mural_at = None
    mural_yaw = 0.0
    spots = list(MURAL_SPOTS)
    rng.shuffle(spots)
    for (lx, ly, yaw) in spots:
        if attempt_mural(bt, clear, brect, bcx + lx, bcy + ly, yaw, 3,
                         MURAL_TITLES[idx % len(MURAL_TITLES)], rng, f"{block} mural wall"):
            mural_at = (bcx + lx, bcy + ly)
            mural_yaw = yaw
            built.append("mural wall")
            break
    sculpt_at = None
    kind = rng.randrange(3)
    spots2 = list(SCULPT_SPOTS)
    rng.shuffle(spots2)
    for (lx, ly) in spots2:
        if attempt_sculpture(bt, clear, brect, bcx + lx, bcy + ly, rng.uniform(-15.0, 15.0), kind,
                             f"{block} sculpture"):
            sculpt_at = (bcx + lx, bcy + ly)
            built.append("sculpture")
            break
    if mural_at is not None and try_bench_near(bt, clear, brect, mural_at[0], mural_at[1], bcx, bcy,
                                               410.0, mural_yaw, f"{block} bench at mural"):
        built.append("lit bench")
    if sculpt_at is not None and try_bench_near(bt, clear, brect, sculpt_at[0], sculpt_at[1], bcx, bcy,
                                                500.0, None, f"{block} bench at sculpture"):
        built.append("lit bench")
    if idx % 2 == 0:
        kspots = list(KIOSK_SPOTS)
        rng.shuffle(kspots)
        for (lx, ly) in kspots:
            cx, cy = bcx + lx, bcy + ly
            kyaw = math.degrees(math.atan2(bcy - cy, bcx - cx))   # kiosk front faces the block centre
            name = KIOSK_NAMES[KIOSK_SEQ[0] % len(KIOSK_NAMES)]
            if attempt_kiosk(bt, clear, brect, cx, cy, kyaw, name, rng, f"{block} gallery kiosk"):
                KIOSK_SEQ[0] += 1
                built.append("gallery kiosk")
                fx = math.cos(math.radians(kyaw))
                fy = math.sin(math.radians(kyaw))
                if try_bench_near(bt, clear, brect, cx, cy, cx + fx * 1000.0, cy + fy * 1000.0,
                                  470.0, kyaw, f"{block} bench at kiosk"):
                    built.append("lit bench")
                break
    return built


def build_pocket(bt, clear, block, brect, rng, sx, sy):
    """One art stop at a pocket-park corner (signs sx, sy): a 2-panel mural wall or a sculpture
    at the pocket's path edges, with a lit bench facing it from the pocket-centre side.
    Returns the kind built, or None when nothing fitted."""
    bcx, bcy = (brect[0] + brect[1]) / 2.0, (brect[2] + brect[3]) / 2.0
    pcx, pcy = bcx + sx * 2900.0, bcy + sy * 2900.0      # the pocket park's centre (its cross paths)
    cands = [("mural", sx * 3850.0, sy * 2900.0, 0.0),
             ("sculpture", sx * 2900.0, sy * 3850.0, 0.0),
             ("mural", sx * 2900.0, sy * 3850.0, 90.0),
             ("sculpture", sx * 3850.0, sy * 2900.0, 0.0)]
    rng.shuffle(cands)
    for (kind, lx, ly, yaw) in cands:
        cx, cy = bcx + lx, bcy + ly
        if kind == "mural":
            ok = attempt_mural(bt, clear, brect, cx, cy, yaw, 2, None, rng, f"{block} pocket mural")
            off, fy = 410.0, yaw
        else:
            ok = attempt_sculpture(bt, clear, brect, cx, cy, rng.uniform(-10.0, 10.0),
                                   rng.randrange(3), f"{block} pocket sculpture")
            off, fy = 500.0, None
        if ok:
            try_bench_near(bt, clear, brect, cx, cy, pcx, pcy, off, fy, f"{block} pocket bench")
            return kind
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    oldtown_idx = 0
    for district in DISTRICT_ORDER:
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED_BLOCKS.append(f"{district} (no blocks)")
            continue
        log(f"district {district}: {len(blocks)} blocks ({', '.join(blocks)})")
        for block in blocks:
            brect = OP.block(block)
            rng = random.Random(OP.seed(block))
            pieces = []
            try:
                if district == "oldtown":
                    pieces += build_walk(batch, clear, block, brect, rng, oldtown_idx)
                    oldtown_idx += 1
                for (sx, sy) in CORNERS:
                    got = build_pocket(batch, clear, block, brect, rng, sx, sy)
                    if got is not None:
                        pieces.append(f"pocket {got}")
            except Exception as e:  # noqa: BLE001
                log(f"ERROR on {block} ({district}): {e}\n{traceback.format_exc()[-1500:]}")
            if pieces:
                BUILT_BLOCKS.append(block)
                log(f"{block} ({district}): built {', '.join(pieces)}")
            else:
                SKIPPED_BLOCKS.append(block)
                log(f"{block} ({district}): nothing fitted, block left empty")
    batch.flush()
    log(f"blocks built: {len(BUILT_BLOCKS)}; blocks with nothing fitted: "
        + (", ".join(SKIPPED_BLOCKS) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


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
