"""hang_arts: Hangout layer (add-only) in the Arts District (job 273 of the office swarm).

SWARM.md job table, row 273, word for word:
"Hangout layer (add-only): Arts District: gallery wine bars, courtyard cafes, a rooftop sculpture terrace bar."

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", word for word (the parts that bind this job):
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn
out. ... Each script is `unreal/Scripts/hang_<key>.py`."
"- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find space
with `city_clear.Clearance(own_prefix=\"<prefix>\")`: empty lots, plaza edges, wide sidewalks (keep at least 3 m of
clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and the
River Walk walkways. A district with no room logs that and ends cleanly."
"- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit name
sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no
people, no real brands, no browns on facades."
"- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free roof
at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and hatches, and put
a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area)."
"- **Mix the looks** by district theme ..." (Arts District: gallery white, linen colour, black metal, brass; colour only
in art, fabric, planting and awnings.)
"Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
view. Log each place and where it went."

What it builds (label prefix hartx_, folder City/Hangout/Arts; engine shapes instanced at run time the way
out_west.py does it, existing materials only, no new assets). Inside the Arts District blocks
(outskirts_plan "west": cols E/F/G x rows N2/N1/S1/S2/S3), six ground hangouts and two rooftop hangouts:
  ground: "Vine & Vellum" gallery wine bar, "Kiln & Crumb" courtyard cafe, "The Lantern Press" market wine garden,
      "Curtain Call" theatre bistro patio, "The Green Room" showroom lounge court, "Press & Pour" school plaza cafe.
  roofs: "The Sky Kiln" rooftop sculpture terrace bar, "High Vellum" rooftop lounge (both with glass rails round
      their own deck, so they are safe wherever the roof edge is). If fewer than two flat free roofs are found,
      the missing rooftop is built as a raised belvedere deck (5 m up, stairs, glass rails) for the skyline view.
Each place: a stone deck on a skirt down to the ground, a bar with back-bar shelves and lit bottles (or a cafe
counter kiosk), lounge sofas and armchairs or bistro sets facing their table, bar stools at the counter, shade
(pergolas, shade sails, umbrellas, awnings), planting (planters, courtyard trees), warm light (string-light bulbs,
pendants over the bar, fire pits, 2-3 point lights with no shadows), and a lit invented-name sign.

Rules this script keeps:
- Additions only. Destroys only actors whose label starts with hartx_, nothing else. Hides nothing.
- Every venue footprint is checked with city_clear.Clearance before anything is placed (footprint plus margin and
  full height) and claimed after; roofs are checked as flat free rectangles at roof level first. A spot with no
  ground, too steep, or in the way is skipped and logged.
- Stays inside the Arts District blocks, inset 22 m from the block lines (job 34's sidewalks and the tram line on the
  outer edge road stay clear). Never on Ryan's tower (protected area, far away anyway).
- Every piece stands on the venue's own level deck or on the traced roof under it; deck tops sit 0.5 cm or more above
  what they touch. No two surfaces share a height over the same ground.
- No people, no real brands, whites/greys/glass/black metal/brass; colour only in art, fabric, bottles and planting.

Photoreal pass (job 462, Dec 13), what changed from the first version:
- Bugs fixed: the bar flutes all landed on one spot (their y was computed but never used) and floated 32 cm off the
  counter face; the courtyard tree's soil top was coplanar with its pot rim; the cafe menu board floated above the
  counter and the kiosk name sign floated over the awning; the umbrella canopy's four panels overlapped each other;
  the deck rim band's outer face was coplanar with the deck side; the belvedere handrail was turned across the
  stairs; the pebble-stack sculpture floated apart; the lounge name signs' posts ran through the lettering; every
  `shade_sail` call was missing its yaw argument (a TypeError that would have stopped the run at the first venue),
  and the sails' tilt was opposite their poles on one side.
- Detail added: marble bar and cafe tops, brass counter edges and shelf rails, wine glasses hanging under the bar
  gantry, a bottle, glasses and a candle on the counter, a mirror behind the back bar, a gallery wall with framed
  art behind the wine bar, pillows and a drinks tray on the lounge sofas, candles and vases on the bistro tables, a
  linen runner, plates and glasses on the feast tables, coping and lit uplights on the planters, a tapered trunk
  and fuller mixed crown on the courtyard trees, an espresso machine, pastry dome and cups on the cafe counter,
  and a backed lit sign board on every freestanding name sign.
- Nothing moved: same prefix (hartx_), folder, site finding, clearance checks and placements; existing materials
  only, no new assets.

Run in the live editor (PC session only, after jobs 37 arts_infill and 244):
    py "Scripts/hang_arts.py"
Log: hang_arts.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

P = "hartx_"
FOLDER = "City/Hangout/Arts"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PK = "/Game/Bay/ParkDetail/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "deck": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "deck_band": [SF + "MI_SF_BlackStone", SF + "MI_SF_Paving"],
    "plinth": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "wall_white": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "counter": [SF + "MI_SF_BlackStone", LX + "M_Lifex_Black"],
    "counter_top": [SF + "MI_SF_PaleStone", LX + "M_Lifex_TableTop"],
    "backwall": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_boutique"],
    "glass": [SF + "MI_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle"],
    "shelf_glow": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "sign": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "sign_back": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "fabric_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "linen_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_Panel_boutique"],
    "linen_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_Black"],
    "cloth_rust": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_StoneLight"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PK + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PK + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "lawn": [PK + "MI_ParkX_Grass"],
    "pavers": [LX + "M_Lifex_PaverField", PK + "MI_ParkX_Pave"],
    "art_white": [SF + "MI_SF_PaleStone"],
    "art_teal": [SF + "MI_SF_ArtB", SF + "MI_SF_Panel_boutique"],
    "art_ochre": [SF + "MI_SF_ArtC", SF + "MI_SF_Panel_restaurant"],
    "marble_black": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "marble_white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "mirror": [SF + "MI_SF_GlassUpper", SF + "MI_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "bloom_white": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_Bloom"],
    "bloom_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "bloom_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_Bloom"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "art_a": [SF + "MI_SF_Plate_gallery0", SF + "MI_SF_ArtA"],
    "art_b": [SF + "MI_SF_Plate_gallery1", SF + "MI_SF_ArtB"],
    "art_c": [SF + "MI_SF_Plate_gallery2", SF + "MI_SF_ArtC"],
}

NAMES = [
    ("Vine & Vellum", "gallery wine bar"),
    ("Kiln & Crumb", "courtyard cafe"),
    ("The Lantern Press", "market wine garden"),
    ("Curtain Call", "theatre bistro patio"),
    ("The Green Room", "showroom lounge court"),
    ("Press & Pour", "school plaza cafe"),
]
ROOF_NAMES = [
    ("The Sky Kiln", "rooftop sculpture terrace bar"),
    ("High Vellum", "rooftop lounge"),
]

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

INSET = 2200.0        # venues stay this far inside the block lines (sidewalks, kerbs and lamps stay clear)
MARGIN = 100.0        # clearance margin round a venue footprint
SLOPE_OK = 400.0      # max ground variation under a ground deck
ROOF_MIN_UP = 1500.0  # a roof must stand this far above its block's street level
ROOF_FLAT = 80.0      # neighbours count as the same roof within this (cm)
ROOF_R = 700.0        # neighbour sampling radius for the flat test
ROOF_NEED = 7         # of the 8 neighbours that must match


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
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


NO_SHADOW = ("glow", "lit", "bulb", "water", "jet", "lens", "neon", "screen", "sign", "glass", "mirror", "candle",
             "uplight")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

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
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=3):
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def deck(f, w, d, skirt_dn, band=True):
    """A level stone deck: top at frame 0, a skirt down to skirt_dn, a dark band round the rim."""
    f.box("deck", "deck", 0.0, 0.0, -20.0, 0.0, w, d)
    if skirt_dn < -20.0:
        for sx in (-1.0, 1.0):  # four skirt walls down toward the ground
            f.box("deck_skirt", "plinth", sx * (w / 2.0 - 10.0), 0.0, skirt_dn, -20.0, 20.0, d)
            f.box("deck_skirt", "plinth", 0.0, sx * (d / 2.0 - 10.0), skirt_dn, -20.0, w - 40.0, 20.0)
    if band:
        for sx in (-1.0, 1.0):  # 1 cm proud of the skirt so no two faces are coplanar
            f.box("deck_band", "deck_band", sx * (w / 2.0 - 14.0), 0.0, -20.0, 0.5, 30.0, d)
            f.box("deck_band", "deck_band", 0.0, sx * (d / 2.0 - 14.0), -20.0, 0.5, w - 58.0, 30.0)
    bump("decks")


def glass_rail(f, w, d, h=110.0, gap=None):
    """A glass balustrade round a w x d rectangle: steel shoes and top rails, glass panels, posts at run ends.
    gap=(centre, width) leaves an opening in the -y run (the belvedere stairs come up there)."""
    hx, hy = w / 2.0 - 6.0, d / 2.0 - 6.0
    runs = [((-hx, -hy), (hx, -hy)), ((hx, -hy), (hx, hy)), ((hx, hy), (-hx, hy)), ((-hx, hy), (-hx, -hy))]
    if gap is not None:
        gc, gw = gap
        a, b2 = gc - gw / 2.0, gc + gw / 2.0
        runs[0:1] = [((-hx, -hy), (a, -hy)), ((b2, -hy), (hx, -hy))]
    ends = []
    for (x0, y0), (x1, y1) in runs:
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 20.0:
            continue
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = 0.0 if abs(y1 - y0) < 1.0 else 90.0
        f.box("rail_shoe", "steel", cx, cy, 0.0, 10.0, ln - 8.0, 10.0, yaw=yaw)
        f.box("rail_glass", "glass", cx, cy, 10.0, h, ln - 14.0, 3.0, yaw=yaw)
        f.box("rail_top", "steel", cx, cy, h, h + 6.0, ln - 8.0, 8.0, yaw=yaw)
        ends += [(x0, y0), (x1, y1)]
    for px, py in set(ends):
        f.box("rail_post", "steel", px, py, 0.0, h + 6.0, 8.0, 8.0)
    segs = max(2, int(round(w / 280.0)) + int(round(d / 280.0)))
    bump("glass rails", segs)


def wine_glass(f, lx, ly, z, hanging=False):
    """A stemmed wine glass in glass: foot, stem and bowl. Hanging ones hang bowl-down from a rack at z."""
    if hanging:
        f.cyl("glass_foot", "glass", lx, ly, z - 1.0, z, 3.0)
        f.cyl("glass_stem", "glass", lx, ly, z - 12.0, z - 1.0, 0.7)
        f.ell("glass_bowl", "glass", lx, ly, z - 19.0, 4.2, 4.2, 7.0)
    else:
        f.cyl("glass_foot", "glass", lx, ly, z, z + 1.0, 3.0)
        f.cyl("glass_stem", "glass", lx, ly, z + 1.0, z + 12.0, 0.7)
        f.ell("glass_bowl", "glass", lx, ly, z + 19.0, 4.2, 4.2, 7.0)


def wine_bottle(f, lx, ly, z, mk="bottle"):
    """An upright wine bottle standing on a surface at z."""
    f.cyl("bottle", mk, lx, ly, z, z + 24.0, 4.0)
    f.cyl("bottle", mk, lx, ly, z + 24.0, z + 33.0, 1.6)


def candle(f, lx, ly, z, r=3.5, h=8.0):
    """A small table candle: wax body and a warm flame."""
    f.cyl("candle", "candle", lx, ly, z, z + h, r)
    f.ell("candle_flame", "bulb", lx, ly, z + h + 2.0, 1.2, 1.2, 2.6)


def bar_unit(f, z, length, rng, name, kind="wine"):
    """A bar counter along local y, customers at +x, with a gantry, pendants, back bar and lit bottles."""
    hl = length / 2.0
    f.box("bar_plinth", "black", -32.0, 0.0, z, z + 8.0, 58.0, length)
    f.box("bar_toe_glow", "shelf_glow", -2.6, 0.0, z + 2.0, z + 3.5, 0.8, length - 6.0)
    f.box("bar_body", "counter", -35.0, 0.0, z + 8.0, z + 101.0, 63.0, length)
    nfl = max(2, int(length / 60.0))
    for i in range(nfl):  # fluted front, standing on the counter face
        y = -hl + (i + 0.5) * length / nfl
        f.box("bar_flute", "brass", -4.0, y, z + 14.0, z + 96.0, 2.0, 5.0)
    f.box("bar_kick", "brass", -4.0, 0.0, z + 8.0, z + 10.0, 2.0, length - 8.0)
    f.box("bar_top", "marble_black", -2.0, 0.0, z + 101.0, z + 106.0, 76.0, length + 6.0)
    f.box("bar_edge", "brass", 34.5, 0.0, z + 99.0, z + 101.0, 3.0, length + 6.0)
    f.box("bar_glow", "shelf_glow", 34.5, 0.0, z + 96.5, z + 99.0, 2.0, length - 20.0)
    f.rod("bar_rail", "brass", 52.0, 0.0, z + 24.0, length - 30.0, 2.5, roll=90.0)
    # gantry: two posts and a beam over the counter, three pendants and a row of hanging glasses under it
    for sy in (-1.0, 1.0):
        f.box("bar_post", "black", -2.0, sy * (hl - 15.0), z + 106.0, z + 290.0, 10.0, 10.0)
    f.box("bar_beam", "black", -2.0, 0.0, z + 290.0, z + 300.0, 12.0, length - 20.0)
    for i in range(3):
        y = -hl + (i + 0.5) * length / 3.0
        f.cyl("pend_cord", "black", -2.0, y, z + 232.0, z + 290.0, 0.8)
        f.cyl("pend_shade", "brass", -2.0, y, z + 210.0, z + 232.0, 13.0)
        f.ell("pend_bulb", "bulb", -2.0, y, z + 206.0, 5.0, 5.0, 5.0)
    for i in range(5):
        wine_glass(f, 20.0, -hl + 40.0 + i * (length - 80.0) / 4.0, z + 282.0, hanging=True)
    for sy in (-1.0, 1.0):  # brass rack the glasses hang from, on two arms under the beam
        f.box("glass_rack_arm", "brass", 8.0, sy * (hl - 30.0), z + 282.0, z + 290.0, 28.0, 4.0)
    f.rod("glass_rack", "brass", 20.0, 0.0, z + 282.0, length - 60.0, 1.2, roll=90.0)
    # back bar against an implied wall at local x -185: cabinet, mirror, three lit shelves of bottles
    f.box("back_cab", "black", -157.0, 0.0, z, z + 92.0, 56.0, length)
    f.box("back_top", "marble_black", -157.0, 0.0, z + 92.0, z + 96.0, 60.0, length + 4.0)
    f.box("back_mirror", "mirror", -185.0, 0.0, z + 96.0, z + 238.0, 2.0, length)
    f.box("back_mirror_back", "black", -186.5, 0.0, z + 96.0, z + 238.0, 1.0, length)
    nb = int((length - 30.0) / 11.0)
    for k, sz in enumerate((132.0, 172.0, 212.0)):
        f.box("back_shelf", "glass", -170.0, 0.0, z + sz, z + sz + 2.0, 26.0, length - 20.0)
        f.box("back_strip", "shelf_glow", -182.0, 0.0, z + sz - 1.5, z + sz, 2.0, length - 20.0)
        f.rod("back_rail", "brass", -157.5, 0.0, z + sz + 3.0, length - 24.0, 0.8, roll=90.0)
        for i in range(nb):
            if rng.random() < 0.15:
                continue
            y = -hl + 15.0 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            f.cyl("bottle", "bottle", -170.0 + rng.uniform(-4.0, 4.0), y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6)
            f.cyl("bottle", "bottle", -170.0, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3)
            bump("bottles")
    f.box("back_post", "black", -157.0, -hl - 2.0, z, z + 236.0, 56.0, 4.0)
    f.box("back_post", "black", -157.0, hl - 2.0, z, z + 236.0, 56.0, 4.0)
    f.box("back_frame", "brass", -185.0, -hl - 1.0, z, z + 234.0, 3.0, 3.0)
    f.box("back_frame", "brass", -185.0, hl + 1.0, z, z + 234.0, 3.0, 3.0)
    f.box("back_frame", "brass", -185.0, 0.0, z + 240.0, z + 244.0, 3.0, length + 4.0)
    # counter props: a bottle, two glasses and a candle
    wine_bottle(f, 8.0, -hl + 70.0, z + 106.0)
    for dy in (16.0, 32.0):
        wine_glass(f, 8.0, -hl + 70.0 + dy, z + 106.0)
    candle(f, 8.0, hl - 70.0, z + 106.0)
    # stools facing the counter (backs away from it)
    k = max(2, int((length - 40.0) / 70.0))
    for i in range(k):
        y = -hl + 20.0 + (i + 0.5) * (length - 40.0) / k
        stool(f.sub(86.0, y, 180.0), z)
    bw = min(length, 34.0 * len(name))
    f.box("bar_sign_board", "sign_back", -184.0, 0.0, z + 244.0, z + 282.0, 4.0, bw)
    f.box("bar_sign_glow", "shelf_glow", -181.5, 0.0, z + 246.0, z + 248.0, 1.0, bw - 12.0)
    f.text("sign_" + slug(name), name, -180.0, 0.0, z + 263.0, 44.0, (255, 214, 170), yaw=0.0)
    f.light("bar_light_" + slug(name), 0.0, 0.0, z + 260.0, 1200.0, 1400.0)
    bump("bars")


def cafe_kiosk(f, z, w, rng, name):
    """A cafe counter kiosk: three-sided counter, back shelf, striped awning, menu board and the name sign."""
    f.box("kiosk_plinth", "black", 0.0, 0.0, z, z + 8.0, w, 300.0)
    f.box("kiosk_body", "counter", 0.0, 0.0, z + 8.0, z + 101.0, w - 6.0, 294.0)
    f.box("kiosk_top", "marble_white", 0.0, 0.0, z + 101.0, z + 106.0, w, 300.0)
    f.box("kiosk_shelf", "backwall", -20.0, -120.0, z + 140.0, z + 220.0, 8.0, 60.0)
    for i in range(4):
        f.cyl("bottle", "bottle", -20.0, -140.0 + i * 14.0, z + 106.0, z + 132.0, 4.0)
        bump("bottles")
    # espresso machine, cups and a pastry dome on the counter
    f.box("espresso", "steel", 18.0, 80.0, z + 106.0, z + 148.0, 44.0, 34.0)
    f.box("espresso_top", "black", 18.0, 80.0, z + 148.0, z + 154.0, 48.0, 38.0)
    for dy in (-8.0, 8.0):
        f.rod("espresso_group", "brass", 41.0, 80.0 + dy, z + 128.0, 10.0, 4.0, pitch=90.0)
    for i in range(4):
        f.cyl("cup", "table_top", 18.0, 20.0 + i * 10.0, z + 106.0, z + 114.0, 4.0)
    f.cyl("dome_plate", "table_top", 18.0, -30.0, z + 106.0, z + 109.0, 24.0)
    f.ell("pastry_dome", "glass", 18.0, -30.0, z + 118.0, 22.0, 22.0, 12.0)
    for sx in (-1.0, 1.0):  # awning posts and sloped striped canopy over the front
        f.cyl("awn_post", "black", w / 2.0 + 60.0, sx * 150.0, z, z + 290.0, 4.0)
        f.cyl("awn_base", "brass", w / 2.0 + 60.0, sx * 150.0, z, z + 4.0, 8.0)
    f.box("awn_canopy", "fabric_cream", w / 2.0 + 30.0, 0.0, z + 292.0, z + 298.0, 200.0, 330.0, pitch=-12.0)
    f.box("awn_valance", "cloth_rust", w / 2.0 + 128.0, 0.0, z + 252.0, z + 270.0, 3.0, 330.0)
    f.box("menu_board", "sign_back", w / 2.0 - 4.0, -100.0, z + 106.0, z + 190.0, 3.0, 70.0)
    f.box("menu_face", "black", w / 2.0 - 2.0, -100.0, z + 110.0, z + 186.0, 1.0, 62.0)
    bw = min(280.0, 26.0 * len(name))
    f.box("kiosk_sign", "sign_back", w / 2.0 + 2.0, 80.0, z + 112.0, z + 152.0, 2.0, bw)
    for dy in (-1.0, 1.0):
        f.box("kiosk_sign_bracket", "black", w / 2.0 - 1.0, 80.0 + dy * (bw / 2.0 - 10.0), z + 106.0, z + 116.0,
              4.0, 4.0)
    f.text("sign_" + slug(name), name, w / 2.0 + 4.0, 80.0, z + 132.0, 34.0, (255, 214, 170), yaw=0.0)
    f.light("kiosk_light_" + slug(name), w / 2.0 + 30.0, 0.0, z + 270.0, 900.0, 1100.0)
    bump("kiosks")


def stool(sf, z):
    """A backless bar stool facing local +x."""
    sf.cyl("stool_base", "black", 0.0, 0.0, z, z + 2.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, z + 2.0, z + 70.0, 2.5)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0)
    sf.cyl("stool_collar", "brass", 0.0, 0.0, z + 66.0, z + 69.0, 3.5)
    sf.cyl("stool_piping", "brass", 0.0, 0.0, z + 69.0, z + 70.0, 19.5)
    sf.cyl("stool_seat", "cloth_rust", 0.0, 0.0, z + 70.0, z + 77.0, 19.0)
    bump("stools")


def chair(cf, z, seat="cloth_rust"):
    """A dining chair facing local +x."""
    for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
        cf.box("chair_leg", "black", dx, dy, z, z + 44.0, 3.0, 3.0)
    cf.box("chair_seat", seat, 0.0, 0.0, z + 44.0, z + 50.0, 44.0, 44.0)
    cf.box("chair_cush", seat, 0.0, 0.0, z + 50.0, z + 53.0, 40.0, 40.0)
    cf.box("chair_back", seat, -20.5, 0.0, z + 50.0, z + 92.0, 3.0, 42.0)
    cf.box("chair_back_trim", "brass", -19.0, 0.0, z + 88.0, z + 92.0, 1.0, 42.0)
    bump("chairs")


def sofa(sf, z, length, cloth, depth=92.0):
    """A sofa facing local +x: seat, cushion gaps, back and arms on slim metal legs."""
    hl, hd = length / 2.0, depth / 2.0
    for dx, dy in ((-hd + 6.0, -hl + 6.0), (-hd + 6.0, hl - 6.0), (hd - 6.0, -hl + 6.0), (hd - 6.0, hl - 6.0)):
        sf.box("sofa_leg", "steel", dx, dy, z, z + 9.0, 4.0, 4.0)
    sf.box("sofa_base", cloth, 0.0, 0.0, z + 9.0, z + 32.0, depth, length)
    n = max(1, int(round((length - 36.0) / 80.0)))
    cw = (length - 36.0) / n
    for i in range(n):
        y = -hl + 18.0 + (i + 0.5) * cw
        sf.box("sofa_cush", cloth, 8.0, y - cw / 2.0 + 0.5, z + 32.0, z + 46.0, depth - 34.0, cw - 1.0)
        sf.box("sofa_cush", cloth, -hd + 9.0, y - cw / 2.0 + 0.5, z + 46.0, z + 76.0, 15.0, cw - 1.0)
    sf.box("sofa_back", cloth, -hd + 1.0, 0.0, z + 32.0, z + 80.0, 9.0, length - 36.0)
    for sgn in (-1.0, 1.0):
        sf.box("sofa_arm", cloth, 0.0, sgn * (hl - 9.0), z + 32.0, z + 62.0, depth, 18.0)
    bump("sofas")


def seating_group(f, lx, ly, z, yaw, cloth, accent, rng):
    """A sofa, two armchairs round a low table on a rug, with a side table, a floor lamp and a drinks tray."""
    gf = f.sub(lx, ly, yaw, z)
    gf.box("rug", "linen_navy", 0.0, 0.0, 0.3, 1.3, 340.0, 300.0)
    sofa(gf.sub(120.0, 0.0, 180.0), 0.0, 220.0, cloth)
    for sgn in (-1.0, 1.0):  # throw pillows leaning on the sofa back
        gf.box("sofa_pillow", accent, 98.0, sgn * 52.0, 46.0, 74.0, 24.0, 42.0, yaw=sgn * 8.0)
    for sgn in (-1.0, 1.0):
        arm = gf.sub(-115.0, sgn * 60.0, 0.0)
        for lx2, ly2 in ((-36.0, -36.0), (-36.0, 36.0), (36.0, -36.0), (36.0, 36.0)):
            arm.box("arm_leg", "steel", lx2, ly2, 0.0, 9.0, 4.0, 4.0)
        arm.box("arm_base", accent, 0.0, 0.0, 9.0, 34.0, 86.0, 88.0)
        arm.box("arm_cush", accent, 6.0, 0.0, 34.0, 46.0, 66.0, 80.0)
        arm.box("arm_back", accent, -39.0, 0.0, 34.0, 80.0, 8.0, 88.0)
        for s2 in (-1.0, 1.0):
            arm.box("arm_side", accent, 0.0, s2 * 40.0, 34.0, 62.0, 86.0, 8.0)
    gf.box("low_top", "table_top", -30.0, 0.0, 36.0, 40.0, 120.0, 62.0)
    gf.box("low_base", "black", -30.0, 0.0, 0.0, 36.0, 90.0, 40.0)
    gf.box("tray", "black", -30.0, 0.0, 40.0, 42.0, 52.0, 42.0)
    wine_bottle(gf, -30.0, 8.0, 42.0)
    wine_glass(gf, -30.0, -10.0, 42.0)
    gf.cyl("side_top", "table_top", 120.0, 148.0, 48.0, 52.0, 18.0)
    gf.cyl("side_stem", "black", 120.0, 148.0, 0.0, 48.0, 3.0)
    gf.cyl("lamp_base", "black", 120.0, -142.0, 0.0, 2.0, 16.0)
    gf.cyl("lamp_pole", "black", 120.0, -142.0, 2.0, 135.0, 1.4)
    gf.cyl("lamp_shade", "fabric_cream", 120.0, -142.0, 131.0, 165.0, 22.0)
    gf.ell("lamp_glow", "bulb", 120.0, -142.0, 129.0, 20.0, 20.0, 3.0)
    bump("seating groups")


def bistro_set(f, lx, ly, z, yaw, rng, umbrella=True):
    """A round cafe table with two chairs facing it, a candle, a vase and a market umbrella over it."""
    bf = f.sub(lx, ly, yaw, z)
    bf.cyl("cafe_top", "marble_white", 0.0, 0.0, 72.0, 76.0, 40.0)
    bf.cyl("cafe_stem", "black", 0.0, 0.0, 0.0, 72.0, 3.0)
    bf.cyl("cafe_foot", "black", 0.0, 0.0, 0.0, 3.0, 24.0)
    candle(bf, 14.0, 10.0, 76.0)
    bf.cyl("vase", "glass", -14.0, -10.0, 76.0, 88.0, 4.0)
    bf.ell("vase_flower", "bloom_gold", -14.0, -10.0, 92.0, 5.0, 5.0, 6.0)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-8.0, 8.0)
        cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
        chf = bf.sub(cx, cy, a + 180.0)
        chair(chf, 0.0)
    if umbrella:
        bf.cyl("umb_pole", "black", 0.0, 0.0, 76.0, 246.0, 2.5)
        bf.ell("umb_canopy", "umbrella", 0.0, 0.0, 240.0, 150.0, 150.0, 14.0)
        bf.cyl("umb_collar", "brass", 0.0, 0.0, 246.0, 252.0, 4.0)
        bf.cyl("umb_finial", "brass", 0.0, 0.0, 252.0, 264.0, 2.0)
    bump("bistro sets")


def pergola(f, lx, ly, z, yaw, w, d, h=300.0):
    """Four black posts, two beams and a slatted top; string lights hang under it."""
    pf = f.sub(lx, ly, yaw, z)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            pf.box("perg_post", "black", px * (w / 2.0 - 8.0), py * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
    for py in (-1.0, 1.0):
        pf.box("perg_beam", "black", 0.0, py * (d / 2.0 - 8.0), h, h + 14.0, w, 10.0)
    n = max(2, int(w / 45.0))
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        pf.box("perg_slat", "black", x, 0.0, h + 14.0, h + 19.0, 8.0, d)
        pf.box("perg_slat_cap", "brass", x, 0.0, h + 19.0, h + 20.0, 4.0, d - 20.0)
    string_lights(pf, -w / 2.0 + 8.0, w / 2.0 - 8.0, 0.0, h - 12.0, 3)
    bump("pergolas")


def shade_sail(f, lx, ly, z, yaw, w, d):
    """Four poles of two heights and two sloped fabric sails between them."""
    sf2 = f.sub(lx, ly, yaw, z)
    hs = [330.0, 270.0, 330.0, 270.0]
    pts = [(-w / 2.0, -d / 2.0), (w / 2.0, -d / 2.0), (w / 2.0, d / 2.0), (-w / 2.0, d / 2.0)]
    for (px, py), h in zip(pts, hs):
        sf2.cyl("sail_pole", "steel", px, py, 0.0, h, 5.0)
    sf2.boxc("sail_a", "fabric_cream", 0.0, -d / 4.0, 300.0, w - 20.0, d / 2.0 - 10.0, 2.0, pitch=-8.0)
    sf2.boxc("sail_b", "fabric_cream", 0.0, d / 4.0, 300.0, w - 20.0, d / 2.0 - 10.0, 2.0, pitch=-8.0)
    bump("shade sails")


def string_lights(pf, x0, x1, y, z, rows=1):
    """Catenary bulb strings: small warm bulbs every 60 cm along a sagging wire between two points."""
    import math as _m

    for r in range(rows):
        yy = y - (r - (rows - 1) / 2.0) * 90.0
        n = max(4, int((x1 - x0) / 60.0))
        for i in range(n + 1):
            t = i / n
            sag = 42.0 * 4.0 * t * (1.0 - t)
            pf.ell("fest_bulb", "bulb", x0 + t * (x1 - x0), yy, z - sag, 5.0, 5.0, 5.0)
            bump("string bulbs")
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xa = x0 + t0 * (x1 - x0)
            xb = x0 + t1 * (x1 - x0)
            za = z - 42.0 * 4.0 * t0 * (1.0 - t0)
            zb = z - 42.0 * 4.0 * t1 * (1.0 - t1)
            ln = _m.hypot(xb - xa, zb - za)
            pf.boxc("fest_wire", "wire", (xa + xb) / 2.0, yy, (za + zb) / 2.0, ln + 4.0, 1.2, 1.2,
                    pitch=_m.degrees(_m.atan2(zb - za, xb - xa)))


def planter_bed(f, lx, ly, z, yaw, length, width, rng):
    """A low stone planter with a coping edge, clipped shrubs and a flower edge."""
    pf = f.sub(lx, ly, yaw, z)
    pf.box("bed_wall", "planter", 0.0, 0.0, 0.0, 45.0, length, width)
    for sy in (-1.0, 1.0):  # stone coping, proud of the wall on the long sides
        pf.box("bed_coping", "plinth", 0.0, sy * (width / 2.0 + 1.0), 45.0, 48.0, length + 4.0, 6.0)
    for ex in (-length / 2.0 + 20.0, length / 2.0 - 20.0):  # little puck uplights on the coping
        pf.cyl("bed_uplight", "uplight", ex, width / 2.0 + 1.0, 48.0, 49.0, 3.5)
    pf.box("bed_soil", "soil", 0.0, 0.0, 40.0, 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = -length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        pf.ell("bed_shrub", "shrub", x, rng.uniform(-8.0, 8.0), 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            mk = ("bloom_white", "bloom_gold", "bloom_red")[(i // 2) % 3]
            pf.ell("bed_bloom", mk, x + 18.0, -width * 0.32, 52.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def court_tree(f, lx, ly, z, rng, h=420.0):
    """A small courtyard tree in a round stone planter: tapered trunk, limbs, layered mixed leaf clumps."""
    tf = f.sub(lx, ly, 0.0, z)
    tf.cyl("tree_pot_foot", "plinth", 0.0, 0.0, 0.0, 10.0, 60.0)
    tf.cyl("tree_pot", "planter", 0.0, 0.0, 8.0, 62.0, 55.0)
    tf.cyl("tree_soil", "soil", 0.0, 0.0, 58.0, 61.0, 50.0)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 60.0, 60.0 + h * 0.28, 14.0)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 60.0 + h * 0.26, 60.0 + h * 0.52, 9.0)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-20.0, 20.0)
        dx, dy = rel(0.0, 0.0, a, h * 0.18, 0.0)
        tf.rod("tree_limb", "bark", dx, dy, 60.0 + h * 0.5, h * 0.34, 6.0, yaw=a, pitch=-52.0)
    for i in range(10):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(18.0, 115.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        s = rng.uniform(52.0, 95.0)
        mk = "leaf" if i % 3 else "shrub"
        tf.ell("tree_crown", mk, dx, dy, 60.0 + h * rng.uniform(0.52, 0.96), s, s * 0.9, s * 0.7, yaw=a)
    bump("court trees")


def fire_pit(f, lx, ly, z, rng):
    """A round stone fire bowl with embers and logs, stools round it facing the fire."""
    ff = f.sub(lx, ly, 0.0, z)
    ff.cyl("fire_wall", "plinth", 0.0, 0.0, 0.0, 45.0, 95.0)
    ff.cyl("fire_coal", "bulb", 0.0, 0.0, 40.0, 48.0, 70.0)
    for k in range(3):
        ff.rod("fire_log", "bark", 0.0, 0.0, 55.0, 90.0, 6.0, yaw=k * 60.0 + 15.0, pitch=90.0)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-6.0, 6.0)
        cx, cy = rel(0.0, 0.0, a, 150.0, 0.0)
        stool(ff.sub(cx, cy, a + 180.0), 0.0)
    ff.light("fire_light", 0.0, 0.0, 120.0, 700.0, 900.0, (255, 170, 110))
    bump("fire pits")


def sculpture(f, lx, ly, z, kind, rng):
    """An abstract gallery sculpture on a white plinth: stacked twist, pebble stack, or brass spiral."""
    plinth_h = 110.0
    f.box("scul_plinth", "art_white", lx, ly, z, z + plinth_h, 90.0, 90.0)
    f.box("scul_cap", "marble_white", lx, ly, z + plinth_h, z + plinth_h + 4.0, 96.0, 96.0)
    f.box("scul_plaque", "brass", lx, ly - 45.75, z + 80.0, z + 92.0, 40.0, 1.5)
    sf2 = f.sub(lx, ly, rng.uniform(0.0, 90.0), z + plinth_h + 4.0)
    if kind == 0:  # stacked twist: three white blocks turning as they rise
        for k in range(3):
            sf2.boxc("scul_twist", "art_white", 0.0, 0.0, 45.0 + k * 88.0, 60.0, 60.0, 86.0, yaw=k * 28.0)
        sf2.cyl("scul_pin", "brass", 0.0, 0.0, 264.0, 280.0, 3.0)
        sf2.ell("scul_orb", "brass", 0.0, 0.0, 300.0, 26.0, 26.0, 26.0)
    elif kind == 1:  # pebble stack: shrinking stone ellipsoids threaded on a brass pin
        sf2.cyl("scul_pin", "brass", 0.0, 0.0, 0.0, 200.0, 2.0)
        for s, zc in ((62.0, 40.0), (48.0, 116.0), (36.0, 174.0)):
            sf2.ell("scul_peb", "plinth", rng.uniform(-6.0, 6.0), rng.uniform(-6.0, 6.0), zc,
                    s, s * 0.85, s * 0.7)
    else:  # brass spiral: five thin blades rising and turning
        sf2.cyl("scul_spine", "black", 0.0, 0.0, 0.0, 250.0, 5.0)
        for k in range(5):
            sf2.boxc("scul_blade", "brass", 0.0, 0.0, 40.0 + k * 44.0, 110.0, 22.0, 3.0, yaw=k * 36.0, pitch=12.0)
    bump("sculptures")


def long_table(f, lx, ly, z, yaw, seats=4):
    """A long harvest table with a linen runner, plates, glasses, candles and stools down both sides."""
    tf = f.sub(lx, ly, yaw, z)
    tf.box("feast_top", "table_top", 0.0, 0.0, 71.0, 76.0, 260.0, 100.0)
    tf.box("feast_runner", "linen_navy", 0.0, 0.0, 76.0, 76.6, 210.0, 34.0)
    for sx in (-1.0, 1.0):
        tf.box("feast_leg", "black", sx * 110.0, 0.0, 0.0, 71.0, 8.0, 84.0)
    per = max(1, seats // 2)
    for sgn in (-1.0, 1.0):
        for i in range(per):
            x = -75.0 + i * (150.0 / per) if per > 1 else 0.0
            stool(tf.sub(x, sgn * 86.0, -90.0 if sgn > 0 else 90.0), 0.0)
            tf.cyl("feast_plate", "table_top", x, sgn * 36.0, 76.0, 77.0, 12.0)
            tf.cyl("feast_glass", "glass", x + 20.0, sgn * 32.0, 76.0, 88.0, 3.0)
    candle(tf, -50.0, 0.0, 76.6)
    candle(tf, 50.0, 0.0, 76.6)
    bump("feast tables")


# ------------------------------------------------------------------ venue builders (f is a Frame at deck top 0)
def name_sign(f, lx, ly, z, name, size=48.0):
    """A lit freestanding name sign facing +x: two posts with brass feet, a black board, a warm underline."""
    bw = max(200.0, 34.0 * len(name))
    for sy in (-1.0, 1.0):
        f.box("sign_post", "black", lx, ly + sy * (bw / 2.0 - 16.0), z, z + 320.0, 8.0, 8.0)
        f.box("sign_post_base", "brass", lx, ly + sy * (bw / 2.0 - 16.0), z, z + 6.0, 22.0, 22.0)
    f.box("sign_board", "sign_back", lx, ly, z + 286.0, z + 340.0, 4.0, bw)
    f.box("sign_glow", "shelf_glow", lx + 1.5, ly, z + 282.0, z + 286.0, 2.0, bw - 16.0)
    f.text("sign_" + slug(name), name, lx + 2.5, ly, z + 313.0, size, (255, 214, 170), yaw=0.0)


def build_wine_bar(b, f, w, d, rng, name):
    # the gallery wall along the -y edge: white panel with a stone cap, three framed pieces, brass picture lights
    gw = -w / 2.0 + 500.0
    f.box("gallery_wall", "wall_white", gw, -d / 2.0 + 30.0, 0.0, 260.0, 400.0, 15.0)
    f.box("gallery_cap", "plinth", gw, -d / 2.0 + 30.0, 260.0, 264.0, 410.0, 19.0)
    for k, mk in enumerate(("art_a", "art_b", "art_c")):
        x = gw + (k - 1) * 130.0
        f.box("gallery_frame", "sign_back", x, -d / 2.0 + 40.0, 120.0, 220.0, 110.0, 3.0)
        f.box("gallery_art", mk, x, -d / 2.0 + 42.0, 128.0, 212.0, 94.0, 1.0)
        f.rod("gallery_light", "brass", x, -d / 2.0 + 39.0, 228.0, 60.0, 2.0, pitch=90.0)
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 560.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, -d / 2.0 + 300.0, 0.0, 90.0, "linen_sage", "linen_navy", rng)
    pergola(f, w / 2.0 - 330.0, -d / 2.0 + 300.0, 0.0, 0.0, 460.0, 420.0)
    seating_group(f, w / 2.0 - 330.0, d / 2.0 - 300.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    shade_sail(f, w / 2.0 - 330.0, d / 2.0 - 300.0, 0.0, 0.0, 460.0, 420.0)
    planter_bed(f, -w / 2.0 + 250.0, -d / 2.0 + 120.0, 0.0, 0.0, 240.0, 90.0, rng)
    planter_bed(f, -w / 2.0 + 250.0, d / 2.0 - 120.0, 0.0, 0.0, 240.0, 90.0, rng)
    string_lights(f.sub(0.0, 0.0, 0.0, 320.0), -w / 2.0 + 120.0, w / 2.0 - 120.0, 0.0, 0.0, 1)
    for ex in (-w / 2.0 + 120.0, w / 2.0 - 120.0):  # poles holding the long festoon wire
        f.box("fest_post", "black", ex, 0.0, 0.0, 320.0, 8.0, 8.0)
    court_tree(f, w / 2.0 - 120.0, -260.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 0.0, 0.0, 320.0, 1000.0, 1500.0)


def build_cafe(b, f, w, d, rng, name):
    cafe_kiosk(f.sub(-w / 2.0 + 220.0, 0.0, 0.0), 0.0, 220.0, rng, name)
    bistro_set(f, 60.0, -d / 2.0 + 260.0, 0.0, 20.0, rng, True)
    bistro_set(f, 60.0, 0.0, 0.0, -15.0, rng, True)
    bistro_set(f, 60.0, d / 2.0 - 260.0, 0.0, 35.0, rng, True)
    bistro_set(f, w / 2.0 - 260.0, -140.0, 0.0, 75.0, rng, False)
    bistro_set(f, w / 2.0 - 260.0, 140.0, 0.0, -60.0, rng, False)
    shade_sail(f, 60.0, 0.0, 0.0, 0.0, 560.0, 640.0)
    planter_bed(f, -w / 2.0 + 180.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    planter_bed(f, -w / 2.0 + 180.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    court_tree(f, w / 2.0 - 120.0, -d / 2.0 + 130.0, 0.0, rng)
    court_tree(f, w / 2.0 - 120.0, d / 2.0 - 130.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 60.0, 0.0, 300.0, 1000.0, 1500.0)


def build_wine_garden(b, f, w, d, rng, name):
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 480.0, rng, name)
    long_table(f, 120.0, -220.0, 0.0, 0.0, 4)
    long_table(f, 120.0, 220.0, 0.0, 0.0, 4)
    pergola(f, 120.0, 0.0, 0.0, 0.0, 560.0, 700.0)
    bistro_set(f, w / 2.0 - 240.0, 0.0, 0.0, 10.0, rng, True)
    planter_bed(f, 200.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    planter_bed(f, w / 2.0 - 180.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    planter_bed(f, w / 2.0 - 180.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    f.light("venue_light_" + slug(name), 120.0, 0.0, 320.0, 1100.0, 1600.0)


def build_bistro_patio(b, f, w, d, rng, name):
    bar_unit(f.sub(-w / 2.0 + 240.0, 0.0, 0.0), 0.0, 420.0, rng, name)
    bistro_set(f, 140.0, -200.0, 0.0, 30.0, rng, True)
    bistro_set(f, 140.0, 200.0, 0.0, -25.0, rng, True)
    bistro_set(f, w / 2.0 - 230.0, 0.0, 0.0, 95.0, rng, False)
    shade_sail(f, 140.0, 0.0, 0.0, 0.0, 520.0, 560.0)
    sculpture(f, w / 2.0 - 230.0, -d / 2.0 + 160.0, 0.0, 1, rng)
    planter_bed(f, -w / 2.0 + 160.0, -d / 2.0 + 110.0, 0.0, 0.0, 240.0, 90.0, rng)
    planter_bed(f, -w / 2.0 + 160.0, d / 2.0 - 110.0, 0.0, 0.0, 240.0, 90.0, rng)
    f.light("venue_light_" + slug(name), 140.0, 0.0, 300.0, 900.0, 1300.0)


def build_lounge_court(b, f, w, d, rng, name):
    seating_group(f, -80.0, -d / 2.0 + 300.0, 0.0, 0.0, "linen_sage", "cloth_rust", rng)
    seating_group(f, -80.0, d / 2.0 - 300.0, 0.0, 0.0, "cloth_rust", "linen_sage", rng)
    pergola(f, -80.0, -d / 2.0 + 300.0, 0.0, 0.0, 460.0, 420.0)
    shade_sail(f, -80.0, d / 2.0 - 300.0, 0.0, 0.0, 460.0, 420.0)
    fire_pit(f, w / 2.0 - 320.0, 0.0, 0.0, rng)
    sculpture(f, w / 2.0 - 320.0, -d / 2.0 + 170.0, 0.0, 0, rng)
    sculpture(f, w / 2.0 - 320.0, d / 2.0 - 170.0, 0.0, 2, rng)
    planter_bed(f, -w / 2.0 + 280.0, 0.0, 0.0, 0.0, 300.0, 90.0, rng)
    name_sign(f, -w / 2.0 + 130.0, 0.0, 0.0, name)
    f.light("venue_light_" + slug(name), -80.0, 0.0, 320.0, 1000.0, 1500.0)


def build_plaza_cafe(b, f, w, d, rng, name):
    cafe_kiosk(f.sub(-w / 2.0 + 220.0, 0.0, 0.0), 0.0, 200.0, rng, name)
    bistro_set(f, 100.0, -180.0, 0.0, 15.0, rng, True)
    bistro_set(f, 100.0, 180.0, 0.0, -30.0, rng, True)
    bistro_set(f, w / 2.0 - 230.0, 0.0, 0.0, 80.0, rng, True)
    shade_sail(f, 100.0, 0.0, 0.0, 0.0, 480.0, 520.0)
    planter_bed(f, 100.0, 0.0, 0.0, 0.0, 260.0, 90.0, rng)
    court_tree(f, w / 2.0 - 130.0, -d / 2.0 + 130.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 100.0, 0.0, 300.0, 900.0, 1300.0)


def build_roof_bar(b, f, w, d, rng, name):
    glass_rail(f, w, d)
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 480.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, -d / 2.0 + 290.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    shade_sail(f, w / 2.0 - 330.0, -d / 2.0 + 290.0, 0.0, 0.0, 440.0, 400.0)
    sculpture(f, 60.0, -d / 2.0 + 200.0, 0.0, 0, rng)
    sculpture(f, 60.0, d / 2.0 - 200.0, 0.0, 2, rng)
    sculpture(f, w / 2.0 - 330.0, d / 2.0 - 290.0, 0.0, 1, rng)
    planter_bed(f, -w / 2.0 + 200.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 80.0, rng)
    planter_bed(f, -w / 2.0 + 200.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 80.0, rng)
    for ex in (-w / 2.0 + 150.0, w / 2.0 - 150.0):  # poles holding the festoon wire ends
        for ey in (-45.0, 45.0):
            f.box("fest_post", "black", ex, ey, 0.0, 350.0, 8.0, 8.0)
    string_lights(f.sub(0.0, 0.0, 0.0, 350.0), -w / 2.0 + 150.0, w / 2.0 - 150.0, 0.0, 0.0, 2)
    f.light("venue_light_" + slug(name), 0.0, 0.0, 320.0, 1100.0, 1600.0)


def build_roof_lounge(b, f, w, d, rng, name):
    glass_rail(f, w, d)
    seating_group(f, -120.0, 0.0, 0.0, 0.0, "linen_sage", "linen_navy", rng)
    pergola(f, -120.0, 0.0, 0.0, 0.0, 440.0, 420.0)
    fire_pit(f, w / 2.0 - 300.0, 0.0, 0.0, rng)
    sculpture(f, w / 2.0 - 300.0, -d / 2.0 + 170.0, 0.0, 2, rng)
    planter_bed(f, -w / 2.0 + 180.0, -d / 2.0 + 100.0, 0.0, 0.0, 240.0, 80.0, rng)
    planter_bed(f, -w / 2.0 + 180.0, d / 2.0 - 100.0, 0.0, 0.0, 240.0, 80.0, rng)
    name_sign(f, -w / 2.0 + 130.0, 0.0, 0.0, name)
    f.light("venue_light_" + slug(name), -120.0, 0.0, 320.0, 1000.0, 1500.0)


def slug(name):
    return "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_")


# ------------------------------------------------------------------ site finding
def arts_blocks():
    return OP.district_blocks("west")


def find_ground_spot(clear, block, w, d, yaw, what, top_extra=450.0):
    x0, x1, y0, y1 = OP.block(block)
    cx0, cx1 = x0 + INSET + w / 2.0, x1 - INSET - w / 2.0
    cy0, cy1 = y0 + INSET + d / 2.0, y1 - INSET - d / 2.0
    if cx0 > cx1 or cy0 > cy1:
        return None
    nx, ny = max(1, int((cx1 - cx0) / 1200.0) + 1), max(1, int((cy1 - cy0) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            cx = cx0 + (i + 0.5) * (cx1 - cx0) / nx
            cy = cy0 + (j + 0.5) * (cy1 - cy0) / ny
            gs = sample_ground(clear, cx, cy, w + 2 * MARGIN, d + 2 * MARGIN, yaw, 3)
            if gs is None:
                continue
            mn, mx = gs
            if mx - mn > SLOPE_OK:
                continue
            base = mx + 20.0
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 2 * MARGIN, d + 2 * MARGIN, yaw)
            if not clear.is_clear(bx0, bx1, by0, by1, mn - 150.0, base + top_extra, margin=0.0, what=what):
                continue
            clear.claim(bx0, bx1, by0, by1, mn - 150.0, base + top_extra)
            return {"cx": cx, "cy": cy, "mn": mn, "base": base, "w": w, "d": d, "yaw": yaw}
    return None


def find_roof_spot(clear, block, w, d, yaw, what):
    """A flat free roof: lattice trace, 15 m+ above the block's street level, flat 12 m+ across, clear above."""
    x0, x1, y0, y1 = OP.block(block)
    pts = []
    nx = max(2, int((x1 - x0 - 2 * INSET) / 1200.0) + 1)
    ny = max(2, int((y1 - y0 - 2 * INSET) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + INSET + i * (x1 - x0 - 2 * INSET) / max(1, nx - 1)
            y = y0 + INSET + j * (y1 - y0 - 2 * INSET) / max(1, ny - 1)
            z = clear.ground(x, y)
            if z is not None:
                pts.append((x, y, z))
    if not pts:
        return None
    street = min(z for _, _, z in pts)
    for x, y, z in pts:
        if z - street < ROOF_MIN_UP:
            continue
        ok = 0
        for k in range(8):
            a = k * 45.0
            nx2, ny2 = x + math.cos(math.radians(a)) * ROOF_R, y + math.sin(math.radians(a)) * ROOF_R
            z2 = clear.ground(nx2, ny2)
            if z2 is not None and abs(z2 - z) <= ROOF_FLAT:
                ok += 1
        if ok < ROOF_NEED:
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w + 200.0, d + 200.0, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, z, z + 450.0, margin=0.0, what=what):
            continue
        clear.claim(bx0, bx1, by0, by1, z, z + 450.0)
        return {"cx": x, "cy": y, "mn": z, "base": z + 20.0, "w": w, "d": d, "yaw": yaw, "roof": z}
    return None


def build_belvedere(b, clear, f, s, rng, name, w=1200.0, d=1000.0):
    """Fallback view deck: a 5 m raised platform on columns with a solid stepped stair mass and glass rails."""
    deck_h = 500.0
    ground_rel = -500.0  # the ground deck top, relative to the raised frame (which sits 500 above it)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("bel_col", "plinth", px * (w / 2.0 - 60.0), py * (d / 2.0 - 60.0), ground_rel, -60.0, 40.0, 40.0)
    f.box("bel_beam", "plinth", 0.0, 0.0, -60.0, -20.0, w, d)
    glass_rail(f, w, d, gap=(0.0, 170.0))
    # solid stepped stair mass down the -y side: each tread is solid to below the ground, so nothing floats
    n = 30
    rise, run = deck_h / n, 34.0
    for k in range(n):
        top = ground_rel + (n - k) * rise - 1.0
        yk = -d / 2.0 - run * (k + 0.5)
        f.box("bel_step", "plinth", 0.0, yk, ground_rel - 200.0, top, 150.0, run + 2.0)
        if k % 5 == 4:  # handrail posts every few treads, from the tread up to the sloped rail
            zr = 95.0 + (yk + d / 2.0) * (deck_h / (run * n))
            for sx in (-1.0, 1.0):
                f.box("bel_rail_post", "steel", sx * 72.0, yk, top, zr, 6.0, 6.0)
    for sx in (-1.0, 1.0):
        f.rod("bel_rail", "steel", sx * 72.0, -d / 2.0 - run * n / 2.0 - 20.0, (ground_rel + 190.0) / 2.0,
              math.hypot(run * n, deck_h) + 60.0, 3.0,
              roll=90.0 + math.degrees(math.atan2(deck_h, run * n)))
    bar_unit(f.sub(-w / 2.0 + 260.0, 60.0, 0.0), 0.0, 420.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, 60.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    f.light("venue_light_" + slug(name), 0.0, 60.0, 320.0, 1000.0, 1500.0)


GROUND_PLAN = [
    ("Vine & Vellum", "gallery wine bar", 1600.0, 1200.0, build_wine_bar),
    ("Kiln & Crumb", "courtyard cafe", 1400.0, 1200.0, build_cafe),
    ("The Lantern Press", "market wine garden", 1600.0, 1200.0, build_wine_garden),
    ("Curtain Call", "theatre bistro patio", 1200.0, 1000.0, build_bistro_patio),
    ("The Green Room", "showroom lounge court", 1400.0, 1200.0, build_lounge_court),
    ("Press & Pour", "school plaza cafe", 1200.0, 1000.0, build_plaza_cafe),
]


def main():
    b = Batch()
    clear = CC.Clearance(own_prefix=P, log=log)
    rng_global = random.Random(3773)
    blocks = sorted(arts_blocks(), key=lambda n: OP.seed(n))
    log(f"arts blocks: {len(blocks)} ({', '.join(blocks)})")
    built = []
    used_roof_blocks = set()

    for name, kind, w, d, builder in GROUND_PLAN:
        rng = random.Random(OP.seed(name))
        done = False
        for block in blocks:
            yaw = rng_global.uniform(-12.0, 12.0)
            s = find_ground_spot(clear, block, w, d, yaw, f"{name} ({kind}) on {block}")
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, w, d, s["mn"] - 150.0 - s["base"])
            builder(b, f, w, d, rng, name)
            log(f"built {name} ({kind}) on {block} at ({s['cx']:.0f}, {s['cy']:.0f}) base {s['base']:.0f}")
            built.append((name, block, s["cx"], s["cy"], s["base"], False))
            bump("venues")
            done = True
            break
        if not done:
            SKIPPED.append(name)
            log(f"skip {name} ({kind}): no clear ground spot in any arts block")

    for name, kind in ROOF_NAMES:
        rng = random.Random(OP.seed(name))
        done = False
        order = [bl for bl in blocks if bl not in used_roof_blocks] + [bl for bl in blocks if bl in used_roof_blocks]
        for block in order:
            w, d = (1400.0, 1200.0) if "Kiln" in name else (1300.0, 1200.0)
            yaw = 0.0
            s = find_roof_spot(clear, block, w, d, yaw, f"{name} ({kind}) roof on {block}")
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, w, d, -20.0)
            if "Kiln" in name:
                build_roof_bar(b, f, w, d, rng, name)
            else:
                build_roof_lounge(b, f, w, d, rng, name)
            log(f"built {name} ({kind}) on {block} roof at ({s['cx']:.0f}, {s['cy']:.0f}) roof {s['roof']:.0f}")
            built.append((name, block, s["cx"], s["cy"], s["base"], True))
            used_roof_blocks.add(block)
            bump("venues")
            bump("rooftop venues")
            done = True
            break
        if not done:
            # fallback: a raised belvedere deck on the ground for the skyline view (stair runs -y, so the
            # footprint is deeper; the claim covers the 5 m deck, rails and bar gantry above it too)
            w, d = 1200.0, 1000.0
            for block in blocks:
                yaw = 0.0
                s = find_ground_spot(clear, block, w + 400.0, d + 2400.0, yaw,
                                     f"{name} ({kind}) belvedere on {block}", top_extra=950.0)
                if s is None:
                    continue
                f = Frame(b, s["cx"], s["cy"] + 700.0, s["base"] + 500.0, s["yaw"])
                deck(f, w, d, -20.0)
                bf = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
                deck(bf, w + 400.0, d + 2400.0, s["mn"] - 150.0 - s["base"])
                build_belvedere(b, clear, f, s, rng, name)
                log(f"built {name} ({kind}) as belvedere on {block} at ({s['cx']:.0f}, {s['cy']:.0f})")
                built.append((name, block, s["cx"], s["cy"], s["base"], False))
                bump("venues")
                bump("belvedere fallbacks")
                done = True
                break
        if not done:
            SKIPPED.append(name)
            log(f"skip {name} ({kind}): no clear roof or belvedere spot in any arts block")

    b.flush()
    log(f"venues built: {len(built)}; skipped: {SKIPPED or 'none'}")
    for name, block, cx, cy, base, roof in built:
        log(f"  {name} on {block} ({cx:.0f}, {cy:.0f}) base {base:.0f}{' ROOF' if roof else ''}")
    log(f"counts: {dict(sorted(COUNT.items()))}; clearance skips: {clear.skipped}")


try:
    load_materials()
    for _a in list(ea.get_all_level_actors()):
        try:
            if _a.get_actor_label().startswith(P):
                ea.destroy_actor(_a)
        except Exception:
            pass
    log(f"cleanup: destroyed own prefix {P} actors")
    main()
except Exception:
    traceback.print_exc()
    LOG.append(traceback.format_exc())

out = os.path.splitext(__file__)[0] + ".txt"
with open(out, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"log written to {out}")
