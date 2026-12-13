"""par_poolside_bowling: Bowling and pool halls with a terrace (job 825 of the office swarm).

SWARM.md job row 825, word for word:
"| 825 | `par_poolside_bowling` | Bowling and pool halls with a terrace: lanes, billiard tables,
a long bar, a patio over the water | `ppbwx_` | `City/Paradise/BowlingHalls` |  | open |"

Governing text (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)"), word for
word: "797-817 are photoreal passes on done scripts ... 818-837 are add-only hangouts for every
family, with the same rules as 739-758: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md
pass holds. No final pass." Plus the Dec 13 utopia rule at the top of SWARM.md (hangout places
everywhere, additions only, never tear out a built building).

What it builds (label prefix ppbwx_, folder City/Paradise/BowlingHalls; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two floating bowling-and-billiards halls on steel pontoon platforms in open bay water
  (the whole venue floats, so the terrace patio stands over open water). Each hall: a glass
  bowling hall with four pale lanes, dark gutters, arrows and dots, ten pins per lane, masking
  units with glow strips and ball returns with glossy balls; a lounge bar with a lit back-bar,
  bottles and stools; two billiard tables with cues and balls, two arcade cabinets and a
  dartboard; sofas and tables along the lanes; an open-air terrace patio over the water with
  loungers, parasols, a fire-pit lounge, planters and festoon lights behind glass rails; a
  finger dock with a moored tender; mooring piles, cleats, rub strips and LED deck edging; a
  lit name band and a blade sign carrying the hall's invented name. Repeated parts are
  instanced (one ISM actor per part and material); point lights cast no shadows. No people, no
  real brands, no browns.
- Where (runtime-checked, nothing guessed in advance): open bay water in the north basin
  (tower_city_bay WATER_B), clear of the marina berths (job 29), the port island search
  (job 61), the three island clubs (job 371), the four party barges (job 372), the three
  floating restaurants (job 710), the floating cinema fields (job 563), the water-taxi stops
  (job 394), the sunset deck (job 270), the shipping lane and the River Walk keep-out
  (rw_keepout.py). Each candidate centre is tried with a nudge grid; the first fully clear
  field wins and is claimed, the rest are logged and skipped. A hall whose site never clears
  is not built (the log says so).

Run in the live editor (PC session only):
    py "Scripts/par_poolside_bowling.py"
Log: par_poolside_bowling.txt next to this script. Safe to re-run: it destroys every ppbwx_
actor first, then rebuilds. Units are cm, z is up. Bay water surface z -3750.
Model: Muse Spark 1.3 Contributor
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
import city_plan as CP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "ppbwx_"
FOLDER = "City/Paradise/BowlingHalls"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = CP.WATER_Z          # bay water surface, -3750
DECK = WZ + 75.0         # pontoon deck top, 75 cm over the water (the floating-job habit)
MARGIN = 50.0            # clearance margin, cm

# The bay as tower_city_bay.py lays it out: A = x >= 6500, y >= -9000; B = -2500..6500, y >= 6500.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm). Tight boxes round the documented built
# positions; the live Clearance scan then guards every actor actually in the level (including
# the floating cinema's single built site, whichever of its four candidates it took).
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)    # city_marina berths (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)     # port_entry island search (job 61)
SUNSET_EXCL = (16906.0, 20106.0, 7020.0, 8980.0)   # hang_marina sunset deck (job 270) + 500
ISLAND_EXCL = (                                     # par_island_clubs cays (job 371) + pier/boats
    (12000.0, 18000.0, -7500.0, -3500.0),           # A SOLSTICE CAY (15000, -5500)
    (17000.0, 23000.0, -3500.0, 500.0),            # B PALMIRA CAY (20000, -1500)
    (18500.0, 24500.0, 1500.0, 5500.0),            # C CORALINE CAY (21500, 3500)
)
BARGE_EXCL = (                                      # par_party_barges 30x12 m hulls (job 372)
    (19500.0, 24500.0, 1000.0, 4000.0),            # A NEON TIDE (22000, 2500)
    (18000.0, 23000.0, -5000.0, -2000.0),          # B VELVET CURRENT (20500, -3500)
    (19500.0, 24500.0, -9000.0, -6000.0),          # C GOLDEN WAKE (22000, -7500)
    (18000.0, 23000.0, 4000.0, 7000.0),            # D HARBOUR LIGHT (20500, 5500)
)
REST_EXCL = (                                       # par_marina_restaurants decks (job 710)
    (9500.0, 13500.0, 4050.0, 7050.0),             # (11500, 5550)
    (12600.0, 16600.0, 4050.0, 7050.0),           # (14600, 5550)
    (15400.0, 19400.0, 4050.0, 7050.0),           # (17400, 5550)
)
TAXI_EXCL = (                                       # par_water_taxis stops + boats (job 394)
    (7100.0, 10100.0, 3100.0, 6100.0),            # HARBOUR STEPS (8600, 4600)
    (6700.0, 9700.0, -9100.0, -6100.0),           # BAYFRONT LANDING (8200, -7600)
    (6300.0, 9300.0, 14500.0, 17500.0),           # NORTH BASIN (7800, 16000)
)
CINEMA_EXCL = (                                     # par_floating_cinema fields (job 563)
    (11000.0, 17000.0, -2500.0, 3500.0),          # site 1 (14000, 500)
    (9500.0, 15500.0, -1200.0, 4800.0),           # site 2 (12500, 1800)
    (10000.0, 16000.0, -5500.0, 500.0),           # site 3 (13000, -2500)
    (8000.0, 14000.0, -2500.0, 3500.0),           # site 4 (11000, 500)
)

# Candidate hall sites (cx, cy, yaw deg, invented name), first clear one wins per hall.
# The north basin (WATER_B) is clear of every documented floating job above.
SITES = (
    (2500.0, 10300.0, 0.0, "STRIKE TIDE"),
    (1500.0, 16500.0, 0.0, "SPARE HARBOUR"),
    (2000.0, 13000.0, 0.0, "GUTTER PEARL"),
)
NUDGES = ((0.0, 0.0), (1200.0, 0.0), (-1200.0, 0.0), (0.0, 1200.0), (0.0, -1200.0),
          (1200.0, 1200.0), (-1200.0, 1200.0), (1200.0, -1200.0), (-1200.0, -1200.0),
          (2400.0, 0.0), (-2400.0, 0.0), (0.0, 2400.0), (0.0, -2400.0))
MAX_HALLS = 2

# Whole-site box in the site frame (platform + piles, hall, patio + mast, finger + tender).
FIELD = (-3700.0, 3700.0, -3100.0, 1950.0)

# Existing materials only (every path verified under unreal/Content/ on this branch; a missing
# one raises before anything is destroyed). No browns anywhere.
MATS = {
    "deck": "/Game/Bay/MI_Bay_PaveLight",
    "hull": "/Game/Bay/M_Bay_Steel",
    "white": "/Game/Bay/M_Bay_BoatWhite",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "glass": "/Game/Bay/M_Bay_BoatGlass",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "navy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "sage": "/Game/City/StreetLife/M_Lifex_UmbSage",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "counter": "/Game/City/Plazas/M_PLZ_White",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "dark_metal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "shop_glass": "/Game/City/Storefronts/M_SF_Glass",
    "shop_black": "/Game/City/Storefronts/M_SF_BlackMetal",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "candle": "/Game/City/StreetLife/M_Lifex_Candle",
    "counter_glow": "/Game/City/StreetLife/M_Lifex_CounterGlow",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "neon": "/Game/City/Storefronts/M_SF_NeonCyan",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "leaf": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane",
    "leaf_lime": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime",
    "shrub": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
    "bloom": "/Game/Bay/ParkDetail/M_ParkX_Bloom",
    "flower_w": "/Game/City/StreetLife/M_Lifex_FlowerWhite",
    "flower_r": "/Game/City/StreetLife/M_Lifex_FlowerRed",
    "flower_g": "/Game/City/StreetLife/M_Lifex_FlowerGold",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
}

LOG = []
STAT = {}
TEXT_Q = []          # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []         # (label, x, y, z, candela, radius)
WORLD = None
M = {}

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print("[ppbwx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


def load_materials():
    """Existing assets only. A missing one stops the run before anything is destroyed."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError("no existing material for '%s' (%s)" % (key, path))
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("material failed to load: %s" % path)
        M[key] = mat
    log("materials: %d existing assets loaded, none created" % len(M))


def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# city_ocean.py's ship channel (cited, not imported: that script builds on import).
CHC, CHW, CHF, CHR0 = 40.0, 12.0, 10.0, 40000.0


def in_shipping_lane(x, y):
    if math.hypot(x, y) < CHR0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - CHC + 180.0) % 360.0 - 180.0)
    return d <= CHW + CHF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log("  note: ISM usage not flagged: %s" % e)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "glass", "screen",
             "flame", "rope", "bloom", "flower", "candle", "counter", "neon",
             "bar_glow", "mask_glow", "mask_name", "hall_strip", "hall_art",
             "hall_band", "mast_face")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else "%s_%s" % (key, mname)
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx forward, +ly left, z up from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def light(self, label, lx, ly, lz, inten, rad):
        x, y = self.w(lx, ly)
        LIGHT_Q.append((label, x, y, self.oz + lz, float(inten), float(rad)))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on a point at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log("  text alignment not set for %s: %s" % (label, e))
            a.set_actor_label(P + "%s_%d" % (label, n))
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("text %s not made: %s" % (label, e))
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            try:
                c.set_editor_property("use_temperature", True)
                c.set_editor_property("temperature", 2700.0)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + "%s_%d" % (label, n))
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s not made: %s" % (label, e))
    count("lights", n)


# ------------------------------------------------------------------ level work
def floor_z(x, y):
    """Traced floor just below the water surface (starts under the water so the water is not the hit)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def drive_pile(b, x, y, z_top):
    """A steel mooring pile driven into the traced seabed (or 3 m under the water when no floor)."""
    fz = floor_z(x, y)
    z0 = (fz - 50.0) if fz is not None else (WZ - 300.0)
    b.cyl("moor_pile", M["hull"], x, y, z0, z_top, 18.0)
    b.cyl("moor_cap", M["black"], x, y, z_top, z_top + 8.0, 21.0)
    count("piles")


def pile_with_line(f, lx, ly, cx_off, cy_off, deck_z):
    """A pile outside the platform with a rope to a deck bollard (local coords)."""
    wx, wy = f.w(lx, ly)
    z_top = f.oz + deck_z + 80.0
    drive_pile(f.b, wx, wy, z_top)
    ex, ey = f.w(lx + cx_off, ly + cy_off)
    f.b.cyl("moor_bollard", M["hull"], ex, ey, f.oz + deck_z, f.oz + deck_z + 26.0, 7.0)
    f.b.cyl("moor_bollard_cap", M["black"], ex, ey, f.oz + deck_z + 26.0, f.oz + deck_z + 30.0, 8.5)
    world_rod(f.b, "rope", M["black"], (wx, wy, z_top - 10.0), (ex, ey, f.oz + deck_z + 28.0), 4.0)


# ------------------------------------------------------------------ small parts
def planter(f, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_body", M["planter"], lx, ly, z0, z0 + 54.0, 38.0)
    f.cyl("pl_lip", M["planter"], lx, ly, z0 + 54.0, z0 + 62.0, 42.0)
    f.cyl("pl_soil", M["soil"], lx, ly, z0 + 56.0, z0 + 58.0, 34.0)
    f.ell("pl_shrub", M["shrub"], lx, ly, z0 + 88.0, 32.0, 32.0, 26.0)
    f.ell("pl_leaf", M["leaf"], lx, ly, z0 + 104.0, 22.0, 22.0, 14.0)
    f.ell("pl_leaf_lime", M["leaf_lime"], lx + 10.0, ly - 8.0, z0 + 112.0, 14.0, 14.0, 9.0)
    for i, mk in enumerate(("flower_w", "flower_r", "flower_g", "bloom")):
        a = i * 90.0 + 30.0
        fx = lx + 26.0 * math.cos(math.radians(a))
        fy = ly + 26.0 * math.sin(math.radians(a))
        f.ell("pl_flower", M[mk], fx, fy, z0 + 66.0, 6.0, 6.0, 5.0)
    count("planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", M["black"], (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", M["black"], p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", M["bulb"] if i % 3 else M["amber"], p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    count("festoon spans")


def lounge_sofa(f, lx, ly, z0, yaw=0.0):
    """A low lounge sofa facing +lx at yaw 0: seat block, backrest, arms, cushions, legs."""
    sf = f.sub(lx, ly, yaw, z0)
    W, D = 220.0, 95.0
    sf.box("sofa_base", M["black"], 0.0, 0.0, 19.0, W, D, 38.0)
    sf.box("sofa_back", M["navy"], -W / 2.0 + 12.0, 0.0, 65.0, 24.0, D, 54.0)
    sf.box("sofa_arm", M["navy"], 0.0, -D / 2.0 + 12.0, 58.0, W, 24.0, 40.0)
    sf.box("sofa_arm", M["navy"], 0.0, D / 2.0 - 12.0, 58.0, W, 24.0, 40.0)
    sf.box("sofa_cush", M["sage"], 8.0, -D / 4.0, 44.0, W / 2.0 - 30.0, D / 2.0 - 22.0, 12.0)
    sf.box("sofa_cush", M["sage"], 8.0, D / 4.0, 44.0, W / 2.0 - 30.0, D / 2.0 - 22.0, 12.0)
    count("sofas")


def lane_table(f, lx, ly, z0):
    """A small round side table with a candle and two glasses."""
    f.cyl("tbl_base", M["black"], lx, ly, z0, z0 + 4.0, 30.0)
    f.cyl("tbl_stem", M["black"], lx, ly, z0, z0 + 62.0, 3.0)
    f.cyl("tbl_top", M["counter"], lx, ly, z0 + 62.0, z0 + 67.0, 55.0)
    f.cyl("tbl_candle", M["candle"], lx + 8.0, ly - 6.0, z0 + 67.0, z0 + 80.0, 3.0)
    f.ell("tbl_flame", M["bulb"], lx + 8.0, ly - 6.0, z0 + 83.0, 2.0, 2.0, 3.0)
    f.cyl("glass_tbl", M["shop_glass"], lx - 12.0, ly + 10.0, z0 + 67.0, z0 + 78.0, 3.2)
    f.cyl("glass_tbl", M["shop_glass"], lx - 2.0, ly + 16.0, z0 + 67.0, z0 + 77.0, 3.2)
    count("side tables")


def lounger(f, lx, ly, z0, yaw=0.0):
    """A poolside lounger facing +lx at yaw 0: frame, fabric pad, stepped headrest, pillow."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lg_frame", M["dark_metal"], 0.0, 0.0, 34.0, 190.0, 70.0, 12.0)
    lf.box("lg_pad", M["cream"], 0.0, 0.0, 46.0, 185.0, 64.0, 12.0)
    lf.box("lg_step1", M["cream"], -85.0, 0.0, 58.0, 40.0, 64.0, 12.0)
    lf.box("lg_step2", M["cream"], -95.0, 0.0, 70.0, 30.0, 60.0, 12.0)
    lf.box("lg_pillow", M["navy"], -97.0, 0.0, 82.0, 24.0, 50.0, 12.0)
    lf.box("lg_towel", M["sage"], 30.0, 0.0, 53.5, 60.0, 66.0, 3.0)
    for sx in (-80.0, 80.0):
        for sy in (-28.0, 28.0):
            lf.box("lg_leg", M["black"], sx, sy, 14.0, 5.0, 5.0, 28.0)
    count("loungers")


def parasol(f, lx, ly, z0, h=240.0, mk="cream"):
    """A poolside parasol: black pole, four sloped fabric panels, brass finial."""
    f.cyl("par_pole", M["black"], lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx = lx + 70.0 * math.cos(math.radians(a))
        cy = ly + 70.0 * math.sin(math.radians(a))
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.box("par_panel", M[mk], cx, cy, z0 + h - 8.0 + k * 0.12, 150.0, 200.0, 2.0,
              yaw=a, pitch=-12.0)
    f.cyl("par_finial", M["brass"], lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    count("parasols")


def lane_pin(f, lx, ly, z0):
    """One standing pin: white body with a red neck band, on the pin deck."""
    f.cyl("pin_foot", M["counter"], lx, ly, z0, z0 + 2.5, 6.0)
    f.cyl("pin_body", M["counter"], lx, ly, z0 + 2.5, z0 + 30.0, 5.2)
    f.cyl("pin_neck", M["flower_r"], lx, ly, z0 + 22.0, z0 + 27.0, 5.6)
    f.ell("pin_head", M["counter"], lx, ly, z0 + 33.0, 4.2, 4.2, 4.5)


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: kerb ring, dark coals, ember bed, flames, seat ring."""
    f.cyl("fire_base", M["stone"], lx, ly, z0, z0 + 6.0, 130.0)
    f.cyl("fire_wall", M["stone"], lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
    f.cyl("fire_coals", M["black"], lx, ly, z0 + 52.0, z0 + 58.0, 96.0)
    f.cyl("fire_ember", M["counter_glow"], lx, ly, z0 + 58.0, z0 + 62.0, 70.0)
    for k in range(5):
        a = k * 72.0
        fx = lx + 34.0 * math.cos(math.radians(a))
        fy = ly + 34.0 * math.sin(math.radians(a))
        f.ell("fire_flame", M["amber"], fx, fy, z0 + 72.0, 7.0, 7.0, 14.0)
    for k in range(5):
        a = k * 72.0
        bx = lx + 210.0 * math.cos(math.radians(a))
        by = ly + 210.0 * math.sin(math.radians(a))
        f.box("fire_seat", M["dark_metal"], bx, by, z0 + 45.0, 60.0, 60.0, 6.0, yaw=a)
        for off in (-22.0, 22.0):
            ex, ey = rel(bx, by, a, 0.0, off)
            f.box("fire_seat_leg", M["black"], ex, ey, z0 + 20.0, 5.0, 5.0, 44.0)
    count("fire pits")


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The long lounge bar: counter with brass foot rail, lit back-bar with bottles on glass
    shelves, bar stools and warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 2000.0
    bf.box("bar_front", M["black"], 0.0, 0.0, 54.0, W, 60.0, 108.0)
    bf.box("bar_face", M["dark_metal"], 0.0, 30.5, 53.0, W - 40.0, 2.0, 86.0)
    bf.box("bar_top", M["counter"], 0.0, 0.0, 111.0, W + 20.0, 90.0, 6.0)
    bf.box("bar_rail", M["brass"], 0.0, 33.0, 21.0, W - 20.0, 4.0, 6.0)
    bf.box("bar_back", M["black"], 0.0, -260.0, 130.0, W, 30.0, 260.0)
    bf.box("bar_glow", M["counter_glow"], 0.0, -244.0, 135.0, W - 60.0, 1.5, 210.0)
    for szv in (90.0, 160.0):
        bf.box("glass_shelf", M["shop_glass"], 0.0, -240.0, szv, W - 80.0, 16.0, 3.0)
    for i in range(24):
        bx = -W / 2.0 + 80.0 + i * ((W - 160.0) / 23.0)
        low = (i % 2 == 0)
        bf.cyl("bar_bottle", M["bottle"], bx, -240.0, 91.5 if low else 161.5,
               (103.5 if low else 173.5) + (i % 3) * 4.0, 4.5)
    bf.box("glass_mirror", M["shop_glass"], 0.0, -275.75, 140.0, W - 100.0, 1.5, 160.0)
    for i in range(6):
        gx = -W / 2.0 + 260.0 + i * ((W - 520.0) / 5.0)
        bf.cyl("glass_bar", M["shop_glass"], gx, 20.0, 114.0, 122.0, 2.5)
    for i in range(6):
        sx = -W / 2.0 + 180.0 + i * ((W - 360.0) / 5.0)
        bf.cyl("bar_stool", M["dark_metal"], sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", M["black"], sx, 110.0, 0.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", M["steel"], sx, 110.0, 12.0, 15.0, 14.0)
    for sx in (-600.0, 0.0, 600.0):
        bf.cyl("bar_canopy", M["black"], sx, 0.0, 622.0, 629.0, 6.0)
        bf.cyl("bar_cord", M["black"], sx, 0.0, 300.0, 622.0, 1.2)
        bf.cyl("bar_shade", M["brass"], sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", M["bulb"], sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    count("bars")


def arcade_cabinet(f, lx, ly, z0, yaw=0.0, marquee="neon"):
    """A stand-up arcade cabinet facing +lx at yaw 0: body, glowing screen, lit marquee."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("arc_body", M["black"], 0.0, 0.0, 85.0, 90.0, 80.0, 170.0)
    cf.box("arc_bezel", M["black"], 46.0, 0.0, 122.5, 6.0, 72.0, 65.0)
    cf.box("arc_screen", M[marquee], 46.0, 0.0, 122.5, 2.0, 62.0, 55.0)
    cf.box("arc_deck", M["dark_metal"], 60.0, 0.0, 82.0, 40.0, 90.0, 8.0)
    cf.cyl("arc_button", M["flower_r"], 60.0, -12.0, 86.0, 89.0, 2.5)
    cf.cyl("arc_button", M["bulb"], 60.0, 12.0, 86.0, 89.0, 2.5)
    cf.box("arc_marquee", M["glow"], 46.0, 0.0, 185.0, 4.0, 80.0, 30.0)
    cf.box("arc_top", M["black"], 10.0, 0.0, 204.0, 94.0, 84.0, 8.0)
    count("arcade cabinets")


def pool_table(f, lx, ly, z0, yaw=0.0):
    """A billiard table: dark body, teal felt, white cushions, balls, cue rack with cues."""
    pf = f.sub(lx, ly, yaw, z0)
    L, W = 254.0, 140.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("pool_leg", M["black"], sx * (L / 2.0 - 20.0), sy * (W / 2.0 - 20.0),
                   37.0, 12.0, 12.0, 74.0)
    pf.box("pool_body", M["dark_metal"], 0.0, 0.0, 70.0, L, W, 20.0)
    pf.box("pool_felt", M["teal"], 0.0, 0.0, 82.0, L - 24.0, W - 24.0, 4.0)
    for sy in (-1.0, 1.0):
        pf.box("pool_cush", M["counter"], 0.0, sy * (W / 2.0 - 8.0), 88.0, L - 8.0, 12.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_cush", M["counter"], sx * (L / 2.0 - 8.0), 0.0, 88.0, 12.0, W - 8.0, 8.0)
    for i in range(3):
        pf.ell("pool_ball", M["counter"] if i else M["flower_r"],
               -40.0 + i * 40.0, 10.0, 88.0, 4.0, 4.0, 4.0)
    pf.box("pool_rack", M["black"], L / 2.0 + 160.0, 0.0, 75.0, 30.0, 120.0, 150.0)
    pf.rod("pool_cue", M["steel"], (L / 2.0 + 150.0, 10.0, 80.0), (L / 2.0 + 150.0, 10.0, 225.0), 3.2)
    pf.rod("pool_cue", M["steel"], (L / 2.0 + 170.0, -10.0, 80.0), (L / 2.0 + 170.0, -10.0, 225.0), 3.2)
    count("pool tables")


def dartboard(f, lx, ly, z0, yaw=0.0):
    """A dartboard facing +ly at yaw 0: dark board, pale rings, lit surround, throw line."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("dart_back", M["black"], 0.0, 0.0, 155.0, 90.0, 8.0, 130.0)
    df.ell("dart_board", M["black"], 0.0, 8.0, 160.0, 34.0, 2.5, 34.0)
    df.ell("dart_ring", M["counter"], 0.0, 8.0, 160.0, 20.0, 2.9, 20.0)
    df.ell("dart_bull", M["flower_r"], 0.0, 8.0, 160.0, 7.0, 3.3, 7.0)
    df.box("dart_oche", M["brass"], 0.0, 300.0, 2.0, 120.0, 8.0, 4.0)
    count("dartboards")


# ------------------------------------------------------------------ the venue
LANES = 4
LANE_W = 150.0          # one lane plus its share of gutter, centre to centre
LANE_LEN = 1850.0        # the lane surface itself
APPR = 480.0            # the approach bowlers walk on
PIN_D = 340.0           # the pin deck past the lane end
HALL_L = 4400.0         # hall length (x): seating + approach + lanes + pins + billiards
HALL_W = 3000.0         # hall depth (y)
HALL_H = 550.0          # wall height over the deck
FL = 79.0               # interior floor top over the water (deck 75 + 4 plate)


def lanes_block(f):
    """Four lanes running forward +x: approach, pale lane surfaces with dark gutters,
    arrows and dots, pin decks with ten pins each, masking units with glow strips."""
    total_w = LANES * LANE_W
    y0 = -1100.0                    # lanes strip south of centre, bar along the north wall
    x_app0 = -1900.0
    x_lane0 = x_app0 + APPR
    x_pin1 = x_lane0 + LANE_LEN
    f.slab("appr_floor", M["dark_metal"], x_app0, x_app0 + APPR, y0, y0 + total_w, FL, FL + 3.0)
    for i in range(LANES):
        yc = y0 + LANE_W * (i + 0.5)
        f.box("lane_surf", M["counter"], x_lane0 + LANE_LEN / 2.0, yc, FL + 1.0,
              LANE_LEN, LANE_W - 34.0, 2.5)
        for sy in (-1.0, 1.0):
            f.box("lane_gut", M["black"], x_lane0 + LANE_LEN / 2.0, yc + sy * (LANE_W / 2.0 - 8.0),
                  FL + 0.5, LANE_LEN, 16.0, 1.5)
        for k, (ax, alen) in enumerate(((1250.0, 60.0), (1330.0, 44.0), (1410.0, 30.0))):
            f.box("lane_arrow", M["black"], x_lane0 + ax + k * 8.0, yc, FL + 2.5, alen, 5.0, 0.6)
        for dx in (300.0, 1650.0):
            f.box("lane_dot", M["black"], x_lane0 + dx, yc, FL + 2.5, 8.0, 8.0, 0.6)
        # pin deck past the lane end (tucked 10 cm under the lane end so the seam never
        # flickers), with a full ten-pin triangle
        f.box("pin_deck", M["dark_metal"], x_pin1 + PIN_D / 2.0 - 5.0, yc, FL + 0.2,
              PIN_D + 10.0, LANE_W - 34.0, 1.9)
        f.box("pin_back", M["black"], x_pin1 + PIN_D - 20.0, yc, FL + 72.0, 40.0, LANE_W - 34.0, 144.0)
        rows = (4, 3, 2, 1)
        px = x_pin1 + PIN_D - 90.0
        for r, nrows in enumerate(rows):
            for j in range(nrows):
                py = yc + (j - (nrows - 1) / 2.0) * 30.0
                lane_pin(f, px - r * 26.0, py, FL + 1.1)
        # masking unit over the pins with a warm glow strip, on two support posts
        f.box("mask_unit", M["black"], x_pin1 + PIN_D / 2.0, yc, FL + 150.0,
              PIN_D + 30.0, LANE_W - 20.0, 110.0)
        for sy in (-1.0, 1.0):
            f.box("mask_post", M["black"], x_pin1 + 10.0, yc + sy * (LANE_W / 2.0 - 25.0),
                  FL + 75.5, 30.0, 12.0, 149.0)
        f.box("mask_glow", M["counter_glow"], x_pin1 - 16.0, yc, FL + 170.0, 1.5, LANE_W - 60.0, 30.0)
        f.box("mask_name", M["glow"], x_pin1 - 16.0, yc, FL + 205.0, 1.5, 120.0, 30.0)
    # ball returns between the lane pairs: twin rails on legs with three balls between
    for i in (0, 2):
        yr = y0 + LANE_W * (i + 1)
        rx = x_app0 + APPR / 2.0 + 60.0
        for ry in (yr - 19.0, yr + 19.0):
            f.box("ret_rail", M["dark_metal"], rx, ry, FL + 60.0, APPR - 60.0, 6.0, 36.0)
        for dlx in (-170.0, 170.0):
            f.box("ret_leg", M["black"], rx + dlx, yr, FL + 21.5, 8.0, 8.0, 41.0)
        for k, mk in enumerate(("black", "teal", "steel")):
            f.ell("ball", M[mk], x_app0 + 140.0 + k * 90.0, yr, FL + 89.0, 11.0, 11.0, 11.0)
    count("lanes", LANES)


def hall_shell(f, hall_name):
    """The hall around the lanes: charcoal walls, a glass entry front with mullions, a deep
    roof slab with an overhang, and a lit name band over the door."""
    x1 = HALL_L / 2.0
    y0, y1 = -HALL_W / 2.0, HALL_W / 2.0
    f.slab("hall_floor", M["concrete"], -x1, x1, y0, y1, DECK - WZ, FL)
    f.slab("hall_roof", M["concrete"], -x1 - 80.0, x1 + 80.0, y0 - 80.0, y1 + 80.0,
           FL + HALL_H, FL + HALL_H + 36.0)
    f.slab("hall_edge", M["shop_black"], -x1 - 84.0, x1 + 84.0, y0 - 84.0, y1 + 84.0,
           FL + HALL_H - 26.0, FL + HALL_H)
    # solid back (north) and end walls; the front (south, -y) is glass with an entry
    f.slab("hall_back", M["dark_metal"], -x1, x1, y1 - 50.0, y1, FL, FL + HALL_H - 180.0)
    f.slab("hall_back_top", M["dark_metal"], -x1, x1, y1 - 50.0, y1, FL + HALL_H - 60.0, FL + HALL_H - 26.0)
    f.slab("glass_clere", M["shop_glass"], -x1, x1, y1 - 51.0, y1 + 1.0,
           FL + HALL_H - 180.0, FL + HALL_H - 60.0)
    for sx in (-1.0, 1.0):
        f.slab("hall_end", M["dark_metal"], sx * x1 - 25.0, sx * x1 + 25.0, y0, y1,
               FL, FL + HALL_H - 26.0)
        f.slab("hall_trim", M["brass"], sx * x1 - 27.0, sx * x1 + 27.0, y0 - 2.0, y1 + 2.0,
               FL + HALL_H - 60.0, FL + HALL_H - 26.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("hall_pier", M["white"], sx * (x1 - 25.0), sy * (y1 - 25.0), FL + 274.5,
                  60.0, 60.0, 549.0)
    f.slab("glass_wall", M["glass"], -x1 + 60.0, x1 - 60.0, y0, y0 + 4.0, FL, FL + HALL_H - 26.0)
    f.slab("hall_sill", M["black"], -x1 + 60.0, x1 - 60.0, y0, y0 + 8.0, FL, FL + 26.0)
    f.slab("hall_head", M["black"], -x1 + 60.0, x1 - 60.0, y0, y0 + 8.0,
           FL + HALL_H - 48.0, FL + HALL_H - 26.0)
    f.slab("hall_glow", M["counter_glow"], -x1 + 100.0, x1 - 100.0, y0 + 36.0, y0 + 37.5,
           FL + 40.0, FL + 320.0)
    n = 28
    for i in range(n + 1):
        mx = -x1 + 60.0 + i * ((HALL_L - 120.0) / n)
        f.box("hall_mull", M["black"], mx, y0 + 4.0, FL + 264.0, 10.0, 8.0, 476.0)
    # entry doors centred on the front glass, with brass pulls
    f.box("hall_door", M["glass"], -95.0, y0 + 4.0, FL + 150.0, 88.0, 3.0, 296.0)
    f.box("hall_door", M["glass"], 95.0, y0 + 4.0, FL + 150.0, 88.0, 3.0, 296.0)
    f.box("hall_dframe", M["brass"], 0.0, y0 + 4.0, FL + 153.0, 8.0, 8.0, 302.0)
    for dx in (-190.0, 190.0):
        f.box("hall_pull", M["brass"], dx, y0 + 12.0, FL + 170.0, 4.0, 4.0, 100.0)
    # patio doors on the east wall, opening onto the terrace, with brass pulls
    f.box("patio_door", M["glass"], x1 - 30.0, -95.0, FL + 150.0, 5.0, 88.0, 296.0)
    f.box("patio_door", M["glass"], x1 - 30.0, 95.0, FL + 150.0, 5.0, 88.0, 296.0)
    f.box("patio_dframe", M["brass"], x1 - 30.0, 0.0, FL + 153.0, 6.0, 8.0, 302.0)
    for dy in (-190.0, 190.0):
        f.box("patio_pull", M["brass"], x1 - 34.0, dy, FL + 170.0, 4.0, 4.0, 100.0)
    # lit name band mounted on the front glass head, over the doors
    f.slab("hall_fascia", M["black"], -x1 + 100.0, x1 - 100.0, y0, y0 + 6.0,
           FL + HALL_H - 104.0, FL + HALL_H - 52.0)
    f.slab("hall_band", M["glow"], -x1 + 140.0, x1 - 140.0, y0 - 3.5, y0 - 2.0,
           FL + HALL_H - 96.0, FL + HALL_H - 60.0)
    f.text("hall_name", hall_name, 0.0, y0 - 6.0, FL + HALL_H - 78.0, -90.0, 22.0, WHITE_TEXT)
    # roof plant: a vent box with grille slats and a hatch
    f.box("roof_hvac", M["dark_metal"], -1400.0, 600.0, FL + HALL_H + 86.0, 220.0, 140.0, 100.0)
    for i in range(4):
        f.box("roof_grille", M["black"], -1400.0 - 113.5, 600.0 - 52.5 + i * 35.0,
              FL + HALL_H + 86.0, 4.0, 30.0, 80.0)
    f.box("roof_vent", M["steel"], -1000.0, 600.0, FL + HALL_H + 36.0, 60.0, 60.0, 90.0)
    # ceiling light strips and lit art panels on the north wall for the night look
    for ay in (-1000.0, 1000.0):
        f.box("hall_strip", M["counter_glow"], 0.0, ay, FL + HALL_H - 2.0, HALL_L - 400.0, 8.0, 3.0)
    for ax in (-1200.0, -200.0, 800.0):
        f.box("hall_art", M["glow"], ax, y1 - 54.0, FL + 280.0, 120.0, 4.0, 200.0)
        f.box("hall_art_frame", M["brass"], ax, y1 - 52.0, FL + 280.0, 128.0, 2.0, 208.0)
    count("hall shells")


def seating_lounge(f):
    """Sofas and tables along the south wall, facing the lanes."""
    for hx in (-1000.0, 0.0, 1000.0):
        lounge_sofa(f, hx, -1250.0, FL, yaw=90.0)
        lane_table(f, hx + 240.0, -1250.0, FL)
    count("seating lounges")


def games_corner(f):
    """The billiards end of the hall: two pool tables, arcade cabinets, dartboard."""
    pool_table(f, 1450.0, -500.0, FL, yaw=90.0)
    pool_table(f, 1450.0, 500.0, FL, yaw=90.0)
    arcade_cabinet(f, -2120.0, 800.0, FL, yaw=0.0, marquee="neon")
    arcade_cabinet(f, -2120.0, 950.0, FL, yaw=0.0, marquee="glow")
    f.box("arc_carpet", M["black"], -2050.0, 875.0, FL + 1.0, 220.0, 320.0, 2.0)
    dartboard(f, 2170.0, -1000.0, FL, yaw=90.0)
    count("games corners")


def platform(f):
    """The steel pontoon platform: hull, rub strips, pale deck with joints, LED edging,
    cleats and mooring piles with lines."""
    x0, x1, y0, y1 = -3400.0, 3400.0, -1600.0, 1600.0
    f.slab("hull", M["hull"], x0, x1, y0, y1, DECK - WZ - 225.0, DECK - WZ - 15.0)
    f.slab("hull_strake", M["shop_black"], x0 - 8.0, x1 + 8.0, y0 - 8.0, y0, DECK - WZ - 55.0, DECK - WZ - 35.0)
    f.slab("hull_strake", M["shop_black"], x0 - 8.0, x1 + 8.0, y1, y1 + 8.0, DECK - WZ - 55.0, DECK - WZ - 35.0)
    f.slab("hull_strake", M["shop_black"], x0 - 8.0, x0, y0, y1, DECK - WZ - 55.0, DECK - WZ - 35.0)
    f.slab("hull_strake", M["shop_black"], x1, x1 + 8.0, y0, y1, DECK - WZ - 55.0, DECK - WZ - 35.0)
    f.slab("hull_boot", M["white"], x0, x1, y0 - 1.5, y0 + 0.5, DECK - WZ - 75.0, DECK - WZ - 65.0)
    f.slab("hull_boot", M["white"], x0, x1, y1 - 0.5, y1 + 1.5, DECK - WZ - 75.0, DECK - WZ - 65.0)
    f.slab("deck", M["deck"], x0, x1, y0, y1, DECK - WZ - 15.0, DECK - WZ)
    for jx in (-1133.0, 0.0, 1133.0):
        f.slab("deck_joint", M["black"], jx - 2.0, jx + 2.0, y0, y1, DECK - WZ - 1.5, DECK - WZ - 0.5)
    f.slab("deck_led", M["neon"], x0, x1, y0 - 4.0, y0, DECK - WZ - 4.0, DECK - WZ - 1.0)
    f.slab("deck_led", M["neon"], x0, x1, y1, y1 + 4.0, DECK - WZ - 4.0, DECK - WZ - 1.0)
    for cx in range(-2500, 2501, 1000):
        for cy in (y0 + 60.0, y1 - 60.0):
            f.cyl("deck_cleat", M["steel"], cx, cy, DECK - WZ, DECK - WZ + 18.0, 5.0)
    # mooring piles at the four corners, tied back to deck bollards
    pile_with_line(f, x0 - 200.0, y0 - 200.0, 200.0, 200.0, DECK - WZ)
    pile_with_line(f, x1 + 200.0, y0 - 200.0, -200.0, 200.0, DECK - WZ)
    pile_with_line(f, x0 - 200.0, y1 + 200.0, 200.0, -200.0, DECK - WZ)
    pile_with_line(f, x1 + 200.0, y1 + 200.0, -200.0, -200.0, DECK - WZ)
    count("platforms")


def patio(f, hall_name):
    """The open-air terrace patio over the water at the hall's east end: loungers, parasols,
    fire-pit lounge, planters, festoon lights, glass rails and a blade sign mast."""
    # pale border inlay round the patio deck
    f.slab("pat_border", M["counter"], 1200.0, 3300.0, -1500.0, -1380.0, DECK - WZ, DECK - WZ + 1.5)
    f.slab("pat_border", M["counter"], 1200.0, 3300.0, 1380.0, 1500.0, DECK - WZ, DECK - WZ + 1.5)
    f.slab("pat_border", M["counter"], 3180.0, 3300.0, -1500.0, 1500.0, DECK - WZ, DECK - WZ + 1.5)
    lounger(f, 1750.0, -700.0, DECK - WZ, yaw=0.0)
    lounger(f, 1750.0, 700.0, DECK - WZ, yaw=0.0)
    lounger(f, 2400.0, -700.0, DECK - WZ, yaw=0.0)
    lounger(f, 2400.0, 700.0, DECK - WZ, yaw=0.0)
    lane_table(f, 2075.0, -350.0, DECK - WZ)
    lane_table(f, 2075.0, 350.0, DECK - WZ)
    parasol(f, 2000.0, -700.0, DECK - WZ, mk="navy")
    parasol(f, 2000.0, 700.0, DECK - WZ, mk="navy")
    parasol(f, 2650.0, -700.0, DECK - WZ, mk="cream")
    parasol(f, 2650.0, 700.0, DECK - WZ, mk="cream")
    fire_pit(f, 2650.0, 0.0, DECK - WZ)
    for px, py in ((1350.0, 1250.0), (1350.0, -1250.0), (2450.0, 1250.0), (2450.0, -1250.0)):
        planter(f, px, py, DECK - WZ)
    # glass rails on the east, north and south patio edges (a gap on the south for the dock)
    for rx in range(1300, 3301, 250):
        for ry in (-1500.0, 1500.0):
            f.box("rail_post", M["steel"], rx, ry, DECK - WZ + 55.0, 8.0, 8.0, 110.0)
    for ry in range(-1250, 1251, 250):
        f.box("rail_post", M["steel"], 3300.0, ry, DECK - WZ + 55.0, 8.0, 8.0, 110.0)
    f.slab("glass_rail", M["glass"], 1300.0, 3300.0, -1500.0, -1496.0, DECK - WZ + 10.0, DECK - WZ + 100.0)
    f.slab("glass_rail", M["glass"], 1300.0, 3300.0, 1496.0, 1500.0, DECK - WZ + 10.0, DECK - WZ + 100.0)
    f.slab("glass_rail", M["glass"], 3296.0, 3300.0, -1500.0, 1500.0, DECK - WZ + 10.0, DECK - WZ + 100.0)
    for ry in (-1500.0, 1500.0):
        f.slab("rail_top", M["steel"], 1300.0, 3300.0, ry - 6.0, ry + 6.0,
               DECK - WZ + 100.0, DECK - WZ + 108.0)
    f.slab("rail_top", M["steel"], 3294.0, 3306.0, -1500.0, 1500.0, DECK - WZ + 100.0, DECK - WZ + 108.0)
    # festoon posts and strands across the patio
    posts = []
    for px, py in ((1300.0, -1400.0), (1300.0, 1400.0), (3100.0, -1400.0), (3100.0, 1400.0)):
        f.cyl("pat_post", M["black"], px, py, DECK - WZ, DECK - WZ + 460.0, 3.5)
        f.cyl("pat_cap", M["brass"], px, py, DECK - WZ + 456.0, DECK - WZ + 462.0, 5.0)
        wx, wy = f.w(px, py)
        posts.append((wx, wy))
    pz = DECK + 460.0
    festoon(f.b, posts[0][0], posts[0][1], pz, posts[2][0], posts[2][1], pz)
    festoon(f.b, posts[1][0], posts[1][1], pz, posts[3][0], posts[3][1], pz)
    festoon(f.b, posts[0][0], posts[0][1], pz, posts[1][0], posts[1][1], pz)
    # blade sign mast in the south-east corner, double-faced glow panel with the hall name
    f.cyl("mast_pole", M["steel"], 3150.0, -1250.0, DECK - WZ, DECK - WZ + 900.0, 9.0)
    f.box("mast_panel", M["black"], 3150.0, -1250.0, DECK - WZ + 620.0, 30.0, 260.0, 200.0)
    f.box("mast_face", M["glow"], 3150.0 - 16.0, -1250.0, DECK - WZ + 640.0, 1.5, 220.0, 160.0)
    f.box("mast_face", M["glow"], 3150.0 + 16.0, -1250.0, DECK - WZ + 640.0, 1.5, 220.0, 160.0)
    f.text("mast_name", hall_name, 3150.0 - 18.0, -1250.0, DECK - WZ + 640.0, 180.0, 20.0, WHITE_TEXT)
    f.text("mast_name", hall_name, 3150.0 + 18.0, -1250.0, DECK - WZ + 640.0, 0.0, 20.0, WHITE_TEXT)
    count("patios")


def dock_and_tender(f):
    """A finger pier off the patio's south edge with a ladder, lamps and cleats, and a small
    tender moored alongside with nav lights red to port (+y) and green to starboard (-y)."""
    # finger pier: deck, fenders, end piles, ladder down the east face, lamps, cleats
    f.slab("dock_deck", M["deck"], 1500.0, 2700.0, -2000.0, -1600.0, DECK - WZ - 15.0, DECK - WZ)
    f.slab("dock_rub", M["black"], 1500.0, 2700.0, -2008.0, -2000.0, DECK - WZ - 35.0, DECK - WZ - 5.0)
    for px in (1600.0, 2600.0):
        wx, wy = f.w(px, -2000.0)
        drive_pile(f.b, wx, wy, DECK + 80.0)
    for i in range(6):
        rz = -10.0 + i * 14.0
        f.rod("dock_rung", M["steel"], (2704.0, -1900.0, rz), (2704.0, -1700.0, rz), 3.0)
    for rl in (-1900.0, -1700.0):
        f.cyl("dock_ladder", M["steel"], 2704.0, rl, DECK - WZ - 190.0, DECK - WZ + 60.0, 1.5)
    for px in (1600.0, 2600.0):
        f.cyl("dock_lamp", M["black"], px, -1650.0, DECK - WZ, DECK - WZ + 90.0, 3.0)
        f.ell("dock_bulb", M["bulb"], px, -1650.0, DECK - WZ + 96.0, 4.0, 4.0, 5.5)
        f.cyl("dock_cleat", M["steel"], px, -1950.0, DECK - WZ, DECK - WZ + 14.0, 4.0)
    # tender alongside the finger, bow to +lx
    t = f.sub(2400.0, -2600.0, 0.0)
    t.box("ten_hull", M["white"], 0.0, 0.0, -10.0, 1100.0, 320.0, 100.0)
    t.box("ten_bow", M["white"], 620.0, 0.0, -10.0, 320.0, 200.0, 100.0, yaw=25.0)
    t.box("ten_bow", M["white"], 620.0, 0.0, -10.0, 320.0, 200.0, 100.0, yaw=-25.0)
    t.slab("ten_rim", M["hull"], -560.0, 560.0, -165.0, -145.0, 40.0, 62.0)
    t.slab("ten_rim", M["hull"], -560.0, 560.0, 145.0, 165.0, 40.0, 62.0)
    t.slab("ten_solo", M["deck"], -500.0, 500.0, -140.0, 140.0, 45.0, 55.0)
    t.box("ten_console", M["black"], 100.0, 0.0, 102.5, 60.0, 120.0, 95.0)
    t.box("ten_screen", M["glass"], 132.0, 0.0, 150.0, 3.0, 100.0, 45.0, pitch=-18.0)
    t.box("ten_bench", M["navy"], -250.0, 0.0, 82.5, 80.0, 240.0, 55.0)
    t.box("ten_back", M["navy"], -292.0, 0.0, 140.0, 30.0, 240.0, 60.0)
    t.box("ten_motor", M["black"], -580.0, 0.0, 45.0, 40.0, 30.0, 90.0)
    t.box("ten_fin", M["black"], -580.0, 0.0, -30.0, 30.0, 6.0, 60.0)
    for fx in (-350.0, 0.0, 350.0):
        for fy in (-170.0, 170.0):
            t.cyl("ten_fender", M["black"], fx, fy, -20.0, 40.0, 8.0)
    for cx in (-450.0, 450.0):
        for cy in (-120.0, 120.0):
            t.cyl("ten_cleat", M["steel"], cx, cy, 55.0, 69.0, 4.0)
    for ny in (150.0, -150.0):
        t.cyl("ten_nav_post", M["black"], 0.0, ny, 62.0, 118.0, 2.0)
    t.ell("ten_nav_red", M["flower_r"], 0.0, 150.0, 122.0, 4.0, 4.0, 5.0)
    t.ell("ten_nav_grn", M["leaf"], 0.0, -150.0, 122.0, 4.0, 4.0, 5.0)
    t.cyl("ten_stern_post", M["black"], -560.0, 0.0, 40.0, 116.0, 2.0)
    t.ell("ten_stern", M["bulb"], -560.0, 0.0, 120.0, 3.5, 3.5, 4.5)
    # mooring lines from the tender's cleats to the finger's cleats
    world_rod(f.b, "rope", M["black"],
              f.w(2400.0 - 450.0, -2600.0 + 120.0) + (DECK + 69.0,),
              f.w(1600.0, -1950.0) + (DECK + 14.0,), 3.0)
    world_rod(f.b, "rope", M["black"],
              f.w(2400.0 + 450.0, -2600.0 + 120.0) + (DECK + 69.0,),
              f.w(2600.0, -1950.0) + (DECK + 14.0,), 3.0)
    count("docks")


def build_hall(b, cx, cy, yaw, hall_name):
    """The whole floating venue on its site frame (axis-aligned, centre cx, cy)."""
    f = Frame(b, cx, cy, WZ, yaw)
    platform(f)
    hall = f.sub(-1100.0, 0.0, 0.0)     # hall centre: platform west part
    hall_shell(hall, hall_name)
    lanes_block(hall)
    seating_lounge(hall)
    games_corner(hall)
    club_bar(hall, -800.0, 1000.0, FL, yaw=180.0)
    hall.light("hall_light_w", -1500.0, -200.0, FL + 445.0, 220.0, 1000.0)
    hall.light("hall_light_e", 1200.0, 0.0, FL + 445.0, 220.0, 1000.0)
    hall.light("bar_light", -800.0, 1000.0, FL + 380.0, 180.0, 800.0)
    patio(f, hall_name)
    f.light("pat_light", 2200.0, 0.0, DECK - WZ + 420.0, 200.0, 1100.0)
    dock_and_tender(f)


# ------------------------------------------------------------------ siting
def site_ok_for_water(cx, cy, field):
    x0, x1, y0, y1 = field
    pts = ((cx, cy), (x0, y0), (x0, y1), (x1, y0), (x1, y1))
    for px, py in pts:
        if not on_water(px, py):
            return "reaches out of the bay water at (%.0f,%.0f)" % (px, py)
        if keepout(px, py):
            return "inside the River Walk keep-out at (%.0f,%.0f)" % (px, py)
    if in_shipping_lane(cx, cy):
        return "inside the shipping lane"
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        return "overlaps the marina berths (job 29)"
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        return "overlaps the port island search (job 61)"
    if rects_overlap((x0, x1, y0, y1), SUNSET_EXCL):
        return "overlaps the sunset deck (job 270)"
    for r in ISLAND_EXCL:
        if rects_overlap((x0, x1, y0, y1), r):
            return "overlaps an island club (job 371)"
    for r in BARGE_EXCL:
        if rects_overlap((x0, x1, y0, y1), r):
            return "overlaps a party barge (job 372)"
    for r in REST_EXCL:
        if rects_overlap((x0, x1, y0, y1), r):
            return "overlaps a floating restaurant (job 710)"
    for r in TAXI_EXCL:
        if rects_overlap((x0, x1, y0, y1), r):
            return "overlaps a water-taxi stop (job 394)"
    for r in CINEMA_EXCL:
        if rects_overlap((x0, x1, y0, y1), r):
            return "overlaps a floating cinema field (job 563)"
    return None


def try_site(b, clear, cx, cy, yaw, hall_name):
    """Try one candidate centre with the nudge grid. Returns the built centre or None."""
    for nx, ny in NUDGES:
        qx, qy = cx + nx, cy + ny
        f = Frame(b, qx, qy, WZ, yaw)
        x0, x1, y0, y1 = f.aabb(*FIELD)
        what = "hall %s at (%.0f,%.0f)" % (hall_name, qx, qy)
        why = site_ok_for_water(qx, qy, (x0, x1, y0, y1))
        if why is not None:
            log("skip %s: %s" % (what, why))
            continue
        dry = False
        for px, py in ((qx, qy), (x0, y0), (x0, y1), (x1, y0), (x1, y1)):
            gz = clear.ground(px, py)
            if gz is not None and gz > WZ + 30.0:
                log("skip %s: dry ground at z %.0f (water %.0f)" % (what, gz, WZ))
                dry = True
                break
        if dry:
            continue
        fz = floor_z(qx, qy)
        if fz is not None and fz > WZ - 150.0:
            log("skip %s: water too shallow (floor %.0f, water %.0f)" % (what, fz, WZ))
            continue
        if not clear.is_clear(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0, margin=MARGIN, what=what):
            continue
        build_hall(b, qx, qy, yaw, hall_name)
        clear.claim(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0)
        log("built %s at (%.0f, %.0f)" % (hall_name, qx, qy))
        return (qx, qy)
    return None


# ------------------------------------------------------------------ run
def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = []
    for cx, cy, yaw, hall_name in SITES:
        if len(built) >= MAX_HALLS:
            break
        at = try_site(b, clear, cx, cy, yaw, hall_name)
        if at is not None:
            built.append((hall_name, at[0], at[1]))

    b.flush()
    spawn_texts()
    spawn_lights()
    log("halls built: %d/%d" % (len(built), MAX_HALLS) +
        (" (" + ", ".join("%s" % n for n, _, _ in built) + ")" if built else " (none)"))
    for key in sorted(STAT):
        log("count %s: %s" % (key, STAT[key]))
    log("spots not clear: %d" % clear.skipped)
    log("nothing hidden, no existing actor moved or removed; only %s* actors from the previous run destroyed" % P)


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
