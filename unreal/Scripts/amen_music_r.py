"""amen_music_r: Apartment amenities (add-only) on Music Row's lofts (job 363 of the office swarm).

SWARM.md job table, row 363, word for word:
"| 363 | `amen_music_r` | Apartment amenities (add-only): Music Row lofts: rooftop pools with stage decks
and lounge seating, a hot tub terrace with a view of the concert hall | `ammux_` |
`City/Amenities/Music` | 196 (PC order) | open (re-issued Dec 13: the 11:04 claim never handed in) |"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13): add-only", word for word (the parts that bind this job):
"Ryan's apartment rule (Dec 13, top of this file): ... over-the-top amenities people can explore and use, everything
beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, Clearance, no
people, no real brands, logs, self-review passes, no final pass. ... Water that reads as water: the city's water
material, tiled or stone pool edges, steps and ledges you can see under the surface, sand beaches that slope into the
water, wet-edge darkening. Never water hidden inside a solid deck (see fix 264). ... rooftop and cliff-edge infinity
pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits, palms ... Rooftop pools: only on flat
free roofs at least 15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m from rooftop plant, cranes, helipads
and hatches, never on Ryan's tower. Rides (for job 290): for every slide or lazy river, write its centreline to
unreal/Content/Rides/<prefix><n>.json ..."

What it builds (label prefix ammux_, folder City/Amenities/Music; engine shapes instanced the way hang_music.py
does it, existing materials only, no new assets, no new files besides this script and its log). On the flat free
roofs of Music Row's loft slabs (r3_music.py's music_lofts, 8 storeys, the only roofs 15 m+ up in the district
outside the concert-hall block), three rooftop venues:
  "High Coda Pool":    a rooftop pool with a stage deck and lounge seating (open tiled basin with coping and entry
      steps, a low stage with backdrop glow, mic stand and speaker stacks, sofa lounge under a pergola, loungers
      with side tables and umbrellas, a drinks counter with back-bar shelves and lit bottles, planters, string
      lights, glass rail round the deck).
  "Golden Bridge Pool": a second rooftop pool with a stage deck and lounge seating (same kit, mirrored layout,
      fire pit instead of the second sofa group).
  "Green Room Overlook": a hot tub terrace with a view of the concert hall (two square hot tubs with benches and
      steps, loungers and the name sign all facing the hall bearing, a pergola lounge, a fire pit, planters,
      string lights, glass rail round the deck).
No slides and no lazy rivers, so (like amen_downtown.py) this job writes no Rides JSON and places no WurkRide
actors; there is nothing for job 290's ride system to carry the player down.

Rules this script keeps:
- Additions only. Destroys only actors whose label starts with ammux_, nothing else. Hides nothing.
- Every venue footprint is checked with city_clear.Clearance before anything is placed (footprint plus margin and
  full height) and claimed after; roofs are checked as flat free rectangles at roof level first, with a 4 m ring
  check that fails on rooftop plant (rtopx_). A spot with no ground, too steep, or in the way is skipped and
  logged. Stays inside the Music Row blocks from district_plan.theme_blocks("music"); never on Ryan's tower
  (the clearance check's protected area, far away anyway).
- Every piece stands on the venue's own deck slab or on the traced roof under it; deck tops sit 0.5 cm or more
  above what they touch. Pool and hot-tub water is an open basin (perimeter walls, tiled inner faces, coping
  strips round an open centre, entry steps, water below the coping over a tiled floor), never buried in a deck.
- No people, no real brands; names avoid every invented name r3_music.py and hang_music.py deal out. No browns
  on facades (timber-look tops only on furniture, as the other hangout scripts do).

Run in the live editor (PC session only, after jobs 196 r3_music and 208 fix_r3_music):
    py "Scripts/amen_music_r.py"
Log: amen_music_r.txt next to this script.
Model: Muse Spark 1.3 Contributor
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

P = "ammux_"
FOLDER = "City/Amenities/Music"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PK = "/Game/Bay/ParkDetail/"
OX = "/Game/City/Storefronts/"
PLZ = "/Game/City/Plazas/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "deck": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "deck_band": [SF + "MI_SF_BlackStone", SF + "MI_SF_Paving"],
    "plinth": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "pool_wall": [PLZ + "M_PLZ_Stone", SF + "MI_SF_PaleStone"],
    "pool_tile": [SF + "MI_SF_GlassUpper", SF + "MI_SF_Glass"],
    "pool_floor": [SF + "MI_SF_GlassUpper", PLZ + "M_PLZ_StoneDark"],
    "coping": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "water": [PLZ + "M_PLZ_Water"],
    "counter": [SF + "MI_SF_BlackStone", LX + "M_Lifex_Black"],
    "counter_top": [SF + "MI_SF_PaleStone", LX + "M_Lifex_TableTop"],
    "backwall": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_boutique"],
    "glass": [SF + "MI_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle"],
    "shelf_glow": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "sign": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "sign_cool": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "sign_back": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "neon_amber": [OX + "M_SF_NeonAmber", SG + "M_SGN_GlowWarm"],
    "neon_pink": [OX + "M_SF_NeonPink", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [OX + "M_SF_NeonCyan", SG + "M_SGN_GlowCool"],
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
}

VENUES = [
    ("High Coda Pool", "rooftop pool with stage deck and lounge seating", 2400.0, 1600.0),
    ("Golden Bridge Pool", "rooftop pool with stage deck and lounge seating", 2400.0, 1600.0),
    ("Green Room Overlook", "hot tub terrace with a view of the concert hall", 1700.0, 1300.0),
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

MARGIN = 100.0         # clearance margin round a venue footprint
ROOF_MIN_UP = 1500.0   # a roof must stand this far above its block's street level (15 m rule)
ROOF_FLAT = 80.0       # neighbours count as the same roof within this (cm)
ROOF_R = 700.0         # neighbour sampling radius for the flat test
ROOF_NEED = 7          # of the 8 neighbours that must match
ROOF_RING = 400.0      # ring kept clear of rooftop plant (rtopx_) round a roof deck
TOP_EXTRA = 900.0      # clear height above the deck (stage backdrop, pergola, festoon poles)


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
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    log("materials: %d existing assets loaded, none created" % len(M))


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
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "bulb", "water", "jet", "lens", "neon", "screen", "sign")


class Batch(object):
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk,
                  xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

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
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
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
        log("  text alignment not set for %s: %s" % (label, e))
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


class Frame(object):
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


def slug(name):
    return "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_")


# ------------------------------------------------------------------ small parts (all in a Frame at deck top 0)
def deck(f, w, d, skirt_dn):
    """A level stone deck: top at frame 0, a skirt down to skirt_dn, a dark band round the rim."""
    f.box("deck", "deck", 0.0, 0.0, -20.0, 0.0, w, d)
    if skirt_dn < -20.0:  # four skirt walls down toward the roof (a roof deck: short drop, never floats)
        for sx in (-1.0, 1.0):
            f.box("deck_skirt", "plinth", sx * (w / 2.0 - 10.0), 0.0, skirt_dn, -20.0, 20.0, d)
            f.box("deck_skirt", "plinth", 0.0, sx * (d / 2.0 - 10.0), skirt_dn, -20.0, w - 40.0, 20.0)
    for sx in (-1.0, 1.0):  # dark border strips sit 0.5 cm proud of the deck, never coplanar
        f.box("deck_band", "deck_band", sx * (w / 2.0 - 15.0), 0.0, -20.0, 0.5, 30.0, d)
        f.box("deck_band", "deck_band", 0.0, sx * (d / 2.0 - 15.0), -20.0, 0.5, w - 60.0, 30.0)
    bump("decks")


def glass_rail(f, w, d, h=110.0):
    """A glass balustrade round a w x d rectangle: steel shoes and top rails, glass panels, corner posts."""
    for sx in (-1.0, 1.0):  # thin steel shoes under each glass run (never a plate across the deck)
        f.box("rail_shoe", "steel", sx * (w / 2.0 - 4.0), 0.0, 0.0, 10.0, 10.0, d - 8.0)
        f.box("rail_shoe", "steel", 0.0, sx * (d / 2.0 - 4.0), 0.0, 10.0, w - 8.0, 10.0)
    for sx in (-1.0, 1.0):
        f.box("rail_glass", "glass", sx * (w / 2.0 - 4.0), 0.0, 10.0, h, 3.0, d - 16.0)
        f.box("rail_glass", "glass", 0.0, sx * (d / 2.0 - 4.0), 10.0, h, w - 16.0, 3.0)
        f.box("rail_top", "steel", sx * (w / 2.0 - 4.0), 0.0, h, h + 6.0, 8.0, d - 8.0)
        f.box("rail_top", "steel", 0.0, sx * (d / 2.0 - 4.0), h, h + 6.0, w - 8.0, 8.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("rail_post", "steel", px * (w / 2.0 - 4.0), py * (d / 2.0 - 4.0), 0.0, h + 6.0, 8.0, 8.0)
    bump("glass rails")


def pool(f, lx, ly, w, d, rng, rim=42.0):
    """An open rooftop pool basin: perimeter walls in pale stone, tiled inner faces, wide coping strips round
    an open centre, entry steps at the west end, water below the coping over a tiled floor. The water shows;
    nothing is buried in a solid deck (fix-264 rule)."""
    pf = f.sub(lx, ly)
    t = 26.0
    pf.box("pool_wall", "pool_wall", 0.0, -d / 2.0 + t / 2.0, 0.0, rim, w, t)
    pf.box("pool_wall", "pool_wall", 0.0, d / 2.0 - t / 2.0, 0.0, rim, w, t)
    pf.box("pool_wall", "pool_wall", -w / 2.0 + t / 2.0, 0.0, 0.0, rim, t, d - 2 * t)
    pf.box("pool_wall", "pool_wall", w / 2.0 - t / 2.0, 0.0, 0.0, rim, t, d - 2 * t)
    it = 3.0  # tiled inner faces on three sides; the west end holds the entry steps instead
    pf.box("pool_inner", "pool_tile", 0.0, -d / 2.0 + t + it / 2.0, 0.0, rim, w - 2 * t, it)
    pf.box("pool_inner", "pool_tile", 0.0, d / 2.0 - t - it / 2.0, 0.0, rim, w - 2 * t, it)
    pf.box("pool_inner", "pool_tile", w / 2.0 - t - it / 2.0, 0.0, 0.0, rim, it, d - 2 * t)
    cw = 40.0  # coping strips sit on the walls, proud of them, 7 cm above the rim
    pf.box("pool_cope", "coping", 0.0, -d / 2.0 + cw / 2.0 - 3.0, rim, rim + 7.0, w + 12.0, cw)
    pf.box("pool_cope", "coping", 0.0, d / 2.0 - cw / 2.0 + 3.0, rim, rim + 7.0, w + 12.0, cw)
    pf.box("pool_cope", "coping", -w / 2.0 + cw / 2.0 - 3.0, 0.0, rim, rim + 7.0, cw, d + 12.0 - 2 * cw)
    pf.box("pool_cope", "coping", w / 2.0 - cw / 2.0 + 3.0, 0.0, rim, rim + 7.0, cw, d + 12.0 - 2 * cw)
    ix0, ix1 = -w / 2.0 + t + it, w / 2.0 - t - it
    iy0, iy1 = -d / 2.0 + t + it, d / 2.0 - t - it
    pf.box("pool_floor", "pool_floor", (ix0 + ix1) / 2.0, 0.0, 0.0, 4.0, ix1 - ix0, iy1 - iy0)
    pf.box("pool_step", "pool_tile", -w / 2.0 + t + 45.0, 0.0, 4.0, 26.0, 90.0, iy1 - iy0)
    pf.box("pool_step", "pool_tile", -w / 2.0 + t + 135.0, 0.0, 4.0, 14.0, 90.0, iy1 - iy0)
    pf.box("pool_water", "water", (ix0 + 180.0 + ix1) / 2.0, 0.0, 5.0, 34.0, ix1 - ix0 - 180.0, iy1 - iy0)
    for sz in (-1.0, 1.0):  # grab rails at the east end, over the coping
        pf.rod("pool_ladder", "steel", w / 2.0 - t - 14.0, sz * 24.0, 54.0, 48.0, 3.2)
        pf.box("pool_ladder", "steel", w / 2.0 - 4.0, sz * 24.0, 44.0, 78.0, 8.0, 3.0)
    _ = rng
    bump("pools")


def hot_tub(f, lx, ly, size, rng):
    """A square hot tub: stone walls, tiled inner faces, coping round an open centre, an inside bench,
    entry steps over the west wall, water below the coping. Open basin, like the pools."""
    hf = f.sub(lx, ly)
    rim = 62.0
    t = 22.0
    hf.box("tub_wall", "pool_wall", 0.0, -size / 2.0 + t / 2.0, 0.0, rim, size, t)
    hf.box("tub_wall", "pool_wall", 0.0, size / 2.0 - t / 2.0, 0.0, rim, size, t)
    hf.box("tub_wall", "pool_wall", -size / 2.0 + t / 2.0, 0.0, 0.0, rim, t, size - 2 * t)
    hf.box("tub_wall", "pool_wall", size / 2.0 - t / 2.0, 0.0, 0.0, rim, t, size - 2 * t)
    it = 3.0
    hf.box("tub_inner", "pool_tile", 0.0, -size / 2.0 + t + it / 2.0, 0.0, rim, size - 2 * t, it)
    hf.box("tub_inner", "pool_tile", 0.0, size / 2.0 - t - it / 2.0, 0.0, rim, size - 2 * t, it)
    hf.box("tub_inner", "pool_tile", size / 2.0 - t - it / 2.0, 0.0, 0.0, rim, it, size - 2 * t)
    cw = 30.0  # coping proud of the walls, above the rim
    hf.box("tub_cope", "coping", 0.0, -size / 2.0 + cw / 2.0 - 2.0, rim, rim + 6.0, size + 8.0, cw)
    hf.box("tub_cope", "coping", 0.0, size / 2.0 - cw / 2.0 + 2.0, rim, rim + 6.0, size + 8.0, cw)
    hf.box("tub_cope", "coping", -size / 2.0 + cw / 2.0 - 2.0, 0.0, rim, rim + 6.0, cw, size + 8.0 - 2 * cw)
    hf.box("tub_cope", "coping", size / 2.0 - cw / 2.0 + 2.0, 0.0, rim, rim + 6.0, cw, size + 8.0 - 2 * cw)
    ix = size / 2.0 - t - it
    hf.box("tub_floor", "pool_floor", 0.0, 0.0, 0.0, 4.0, 2 * ix, 2 * ix)
    hf.box("tub_water", "water", 0.0, 0.0, 5.0, 52.0, 2 * ix, 2 * ix)
    hf.box("tub_bench", "pool_tile", 0.0, -ix + 25.0, 4.0, 36.0, 2 * ix - 10.0, 50.0)  # bench under the water
    hf.box("tub_bench", "pool_tile", -ix + 25.0, 25.0, 4.0, 36.0, 50.0, 2 * ix - 60.0)
    hf.box("tub_step", "coping", -size / 2.0 - 55.0, 0.0, 0.0, 30.0, 70.0, 120.0)  # step up over the west wall
    hf.box("tub_step", "coping", -size / 2.0 - 20.0, 0.0, 30.0, 62.0, 40.0, 120.0)
    # jets: small glow dots round the inner faces read as bubbles at dusk
    for i in range(5):
        u = -ix + 20.0 + (2 * ix - 40.0) * i / 4.0
        hf.ell("tub_jet", "bulb", u, -ix + 6.0, 40.0, 3.0, 3.0, 3.0)
        hf.ell("tub_jet", "bulb", u, ix - 6.0, 40.0, 3.0, 3.0, 3.0)
    _ = rng
    bump("hot tubs")


def stage_deck(f, lx, ly, yaw, w, rng, name):
    """A low stage deck: platform with a skirt to the deck, back wall with glow strips, side curtains,
    footlights along the front lip, speaker stacks flanking it, a mic stand centre stage."""
    st = f.sub(lx, ly, yaw)
    st.box("stage_floor", "counter_top", 0.0, 0.0, 0.0, 60.0, 800.0, 620.0)
    st.box("stage_skirt", "black", 0.0, 0.0, -8.0, 0.0, 796.0, 616.0)
    st.box("stage_back", "plinth", -380.0, 0.0, 60.0, 560.0, 36.0, 620.0)
    for sy in (-180.0, 0.0, 180.0):
        st.box("stage_glow", "sign_cool", -360.0, sy, 120.0, 500.0, 3.0, 110.0)
    for sx in (-1.0, 1.0):  # side curtains in deep navy cloth
        st.box("stage_curtain", "linen_navy", -340.0, sx * 280.0, 60.0, 500.0, 50.0, 60.0)
    st.box("stage_pelmet", "sign_back", -340.0, 0.0, 500.0, 556.0, 50.0, 620.0)
    st.box("stage_neon", "neon_pink", -336.0, 0.0, 502.0, 512.0, 4.0, 600.0)
    for i in range(5):  # footlights along the front lip
        u = -240.0 + i * 120.0
        st.box("stage_foot", "black", 390.0, u, 60.0, 74.0, 28.0, 22.0)
        st.ell("stage_foot_glow", "bulb_amber", 390.0, u, 78.0, 8.0, 8.0, 5.0)
    for sx in (-1.0, 1.0):  # speaker stacks flanking the stage
        sp = st.sub(500.0, sx * 420.0, 0.0)
        for k in range(3):
            sp.box("stage_speaker", "black", 0.0, 0.0, k * 100.0, k * 100.0 + 92.0, 80.0, 80.0)
            sp.box("stage_cone", "sign_back", 41.0, 0.0, k * 100.0 + 22.0, k * 100.0 + 68.0, 3.0, 54.0)
    st.cyl("mic_stand", "steel", 60.0, 0.0, 60.0, 200.0, 2.0)  # mic stand centre stage
    st.rod("mic_boom", "steel", 90.0, 0.0, 192.0, 60.0, 1.5, pitch=90.0)
    st.ell("mic_head", "black", 118.0, 0.0, 192.0, 6.0, 6.0, 8.0)
    _ = rng
    bump("stages")


def lounger_set(f, lx, ly, yaw, rng, umbrella=True):
    """Two daybed loungers facing local +x with a side table between, and a market umbrella over them."""
    lf = f.sub(lx, ly, yaw)
    for sy in (-110.0, 110.0):
        lf.box("lounge_base", "counter_top", 0.0, sy, 22.0, 34.0, 200.0, 90.0)
        lf.box("lounge_pad", "fabric_cream", 0.0, sy, 34.0, 46.0, 196.0, 86.0)
        lf.box("lounge_pillow", "linen_sage", -70.0, sy, 46.0, 58.0, 40.0, 60.0)
        for dx, dy in ((-90.0, -38.0), (-90.0, 38.0), (90.0, -38.0), (90.0, 38.0)):
            lf.box("lounge_leg", "black", dx, sy + dy, 0.0, 22.0, 4.0, 4.0)
    lf.cyl("side_top", "table_top", 0.0, 0.0, 48.0, 52.0, 22.0)
    lf.cyl("side_stem", "black", 0.0, 0.0, 0.0, 48.0, 3.0)
    if umbrella:
        lf.cyl("umb_pole", "black", 0.0, 0.0, 52.0, 240.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 130.0, 0.0)
            lf.boxc("umb_panel", "umbrella", cx, cy, 226.0, 190.0, 190.0, 2.0, yaw=a, pitch=-14.0)
        lf.cyl("umb_finial", "black", 0.0, 0.0, 234.0, 250.0, 4.0)
    _ = rng
    bump("lounger sets")


def sofa_group(f, lx, ly, yaw, cloth, accent, rng):
    """A sofa and two armchairs round a low table on a rug, facing the pool (local +x)."""
    gf = f.sub(lx, ly, yaw, 0.0)
    gf.box("rug", "linen_navy", 0.0, 0.0, 0.3, 1.3, 340.0, 300.0)
    gf.box("sofa_base", cloth, 120.0, 0.0, 9.0, 32.0, 92.0, 220.0)
    gf.box("sofa_back", cloth, 159.0, 0.0, 32.0, 80.0, 9.0, 220.0)
    for sgn in (-1.0, 1.0):
        gf.box("sofa_arm", cloth, 120.0, sgn * 101.0, 32.0, 62.0, 92.0, 18.0)
        gf.box("sofa_cush", cloth, 112.0, sgn * 52.5, 32.0, 46.0, 76.0, 95.0)
    for sgn in (-1.0, 1.0):
        arm = gf.sub(-115.0, sgn * 60.0, 0.0)
        arm.box("arm_base", accent, 0.0, 0.0, 9.0, 34.0, 86.0, 88.0)
        arm.box("arm_cush", accent, 6.0, 0.0, 34.0, 46.0, 66.0, 80.0)
        arm.box("arm_back", accent, -39.0, 0.0, 34.0, 80.0, 8.0, 88.0)
    gf.box("low_top", "table_top", -30.0, 0.0, 36.0, 40.0, 120.0, 62.0)
    gf.box("low_base", "black", -30.0, 0.0, 0.0, 36.0, 90.0, 40.0)
    _ = rng
    bump("sofa groups")


def bar_unit(f, z, length, rng, name):
    """A drinks counter along local y, stools facing it, gantry with pendants, back-bar with lit bottles."""
    hl = length / 2.0
    f.box("bar_plinth", "black", -32.0, 0.0, z, z + 8.0, 58.0, length)
    f.box("bar_body", "counter", -35.0, 0.0, z + 8.0, z + 101.0, 63.0, length)
    f.box("bar_top", "counter_top", -2.0, 0.0, z + 101.0, z + 106.0, 76.0, length + 6.0)
    f.box("bar_glow", "shelf_glow", 34.5, 0.0, z + 98.0, z + 100.0, 2.0, length - 20.0)
    f.rod("bar_rail", "brass", 52.0, 0.0, z + 24.0, length - 30.0, 2.5, roll=90.0)
    for sy in (-1.0, 1.0):  # gantry posts, beam and pendants
        f.box("bar_post", "black", -2.0, sy * (hl - 15.0), z + 106.0, z + 300.0, 10.0, 10.0)
    f.box("bar_beam", "black", -2.0, 0.0, z + 290.0, z + 300.0, 12.0, length - 20.0)
    for i in range(3):
        y = -hl + (i + 0.5) * length / 3.0
        f.cyl("pend_cord", "black", -2.0, y, z + 232.0, z + 290.0, 0.8)
        f.cyl("pend_shade", "brass", -2.0, y, z + 210.0, z + 232.0, 13.0)
        f.ell("pend_bulb", "bulb", -2.0, y, z + 206.0, 5.0, 5.0, 5.0)
    f.box("back_cab", "black", -157.0, 0.0, z, z + 92.0, 56.0, length)  # back-bar cabinet and glass
    f.box("back_top", "counter_top", -157.0, 0.0, z + 92.0, z + 96.0, 60.0, length + 4.0)
    f.box("back_glass", "glass", -184.0, 0.0, z + 96.0, z + 236.0, 3.0, length)
    nb = int((length - 30.0) / 11.0)
    for k, sz in enumerate((132.0, 172.0, 212.0)):  # three lit bottle shelves
        f.box("back_shelf", "glass", -170.0, 0.0, z + sz, z + sz + 2.0, 26.0, length - 20.0)
        f.box("back_strip", "shelf_glow", -182.0, 0.0, z + sz - 1.5, z + sz, 2.0, length - 20.0)
        for i in range(nb):
            if rng.random() < 0.15:
                continue
            y = -hl + 15.0 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            f.cyl("bottle", "bottle", -170.0 + rng.uniform(-4.0, 4.0), y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6)
            f.cyl("bottle", "bottle", -170.0, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3)
            bump("bottles")
    k = max(2, int((length - 40.0) / 70.0))  # stools facing the counter
    for i in range(k):
        y = -hl + 20.0 + (i + 0.5) * (length - 40.0) / k
        stool(f.sub(86.0, y, 180.0), z)
    f.text("sign_" + slug(name), name, -184.0, 0.0, z + 262.0, 52.0, (255, 214, 170), yaw=0.0)
    f.light("bar_light_" + slug(name), 0.0, 0.0, z + 260.0, 1200.0, 1400.0)
    bump("bars")


def stool(sf, z):
    """A backless bar stool facing local +x."""
    sf.cyl("stool_base", "black", 0.0, 0.0, z, z + 2.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, z + 2.0, z + 70.0, 2.5)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0)
    sf.cyl("stool_seat", "cloth_rust", 0.0, 0.0, z + 70.0, z + 77.0, 19.0)
    bump("stools")


def pergola(f, lx, ly, yaw, w, d, h=300.0):
    """Four black posts, two beams and a slatted top; string lights hang under it."""
    pf = f.sub(lx, ly, yaw, 0.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            pf.box("perg_post", "black", px * (w / 2.0 - 8.0), py * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
    for py in (-1.0, 1.0):
        pf.box("perg_beam", "black", 0.0, py * (d / 2.0 - 8.0), h, h + 14.0, w, 10.0)
    n = max(2, int(w / 45.0))
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        pf.box("perg_slat", "cloth_rust", x, 0.0, h + 14.0, h + 19.0, 8.0, d)
    string_lights(pf, -w / 2.0 + 8.0, w / 2.0 - 8.0, 0.0, h - 12.0, 3)
    bump("pergolas")


def string_lights(pf, x0, x1, y, z, rows=1):
    """Catenary bulb strings: small warm bulbs every 60 cm along a sagging wire between two points."""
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
            xa, xb = x0 + t0 * (x1 - x0), x0 + t1 * (x1 - x0)
            za = z - 42.0 * 4.0 * t0 * (1.0 - t0)
            zb = z - 42.0 * 4.0 * t1 * (1.0 - t1)
            ln = math.hypot(xb - xa, zb - za)
            pf.boxc("fest_wire", "black", (xa + xb) / 2.0, yy, (za + zb) / 2.0, ln + 4.0, 1.2, 1.2,
                    pitch=math.degrees(math.atan2(zb - za, xb - xa)))


def planter_bed(f, lx, ly, yaw, length, width, rng):
    """A low stone planter with clipped shrubs and a flower edge."""
    pf = f.sub(lx, ly, yaw, 0.0)
    pf.box("bed_wall", "planter", 0.0, 0.0, 0.0, 45.0, length, width)
    pf.box("bed_soil", "soil", 0.0, 0.0, 40.0, 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = -length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        pf.ell("bed_shrub", "shrub", x, rng.uniform(-8.0, 8.0), 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            pf.ell("bed_bloom", "linen_sage", x + 18.0, -width * 0.32, 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def court_tree(f, lx, ly, rng, h=420.0):
    """A small courtyard tree in a round stone planter: trunk, limbs, layered leaf clumps."""
    tf = f.sub(lx, ly, 0.0, 0.0)
    tf.cyl("tree_pot", "planter", 0.0, 0.0, 0.0, 62.0, 55.0)
    tf.cyl("tree_soil", "soil", 0.0, 0.0, 58.0, 62.0, 50.0)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 60.0, 60.0 + h * 0.45, 12.0)
    for k in range(3):
        a = k * 120.0 + rng.uniform(-20.0, 20.0)
        dx, dy = rel(0.0, 0.0, a, h * 0.18, 0.0)
        tf.rod("tree_limb", "bark", dx, dy, 60.0 + h * 0.5, h * 0.3, 6.0, yaw=a, pitch=-50.0)
    for i in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 110.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        s = rng.uniform(55.0, 95.0)
        tf.ell("tree_crown", "leaf", dx, dy, 60.0 + h * rng.uniform(0.55, 0.95), s, s * 0.9, s * 0.7, yaw=a)
    bump("court trees")


def fire_pit(f, lx, ly, rng):
    """A round stone fire bowl with embers and logs, stools round it facing the fire."""
    ff = f.sub(lx, ly, 0.0, 0.0)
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


def blade_sign(f, lx, ly, name, rng, neon="neon_amber"):
    """A music-row marquee blade: two posts, a dark panel with neon edge strips, the name on both faces."""
    bf = f.sub(lx, ly, 0.0)
    for sx in (-1.0, 1.0):
        bf.box("blade_post", "black", sx * 55.0, 0.0, 0.0, 520.0, 8.0, 8.0)
    bf.box("blade_panel", "sign_back", 0.0, 0.0, 300.0, 500.0, 14.0, 260.0)
    for sy in (8.0, -8.0):
        bf.box("blade_neon", neon, 0.0, sy, 310.0, 490.0, 16.0, 2.0)
    bf.box("blade_cap", "sign", 0.0, 0.0, 500.0, 512.0, 18.0, 264.0)
    bf.text("sign_" + slug(name) + "_a", name, 9.0, 0.0, 400.0, 44.0, (255, 214, 170), yaw=0.0)
    bf.text("sign_" + slug(name) + "_b", name, -9.0, 0.0, 400.0, 44.0, (255, 214, 170), yaw=180.0)
    bump("blade signs")


# ------------------------------------------------------------------ venue builders (f is a Frame at deck top 0)
def build_pool_venue(b, f, w, d, rng, name, hot_side=1.0):
    """Rooftop pool at the west end, stage deck at the east end, lounge seating between and round them."""
    pool(f, -w / 2.0 + 700.0, 0.0, 1300.0, 620.0, rng)
    lounger_set(f, -w / 2.0 + 700.0, -560.0, 90.0, rng, umbrella=True)
    lounger_set(f, -w / 2.0 + 700.0, 560.0, -90.0, rng, umbrella=True)
    stage_deck(f, w / 2.0 - 550.0, 0.0, 0.0, 800.0, rng, name)
    sofa_group(f, 60.0 * hot_side, -d / 2.0 + 300.0, 90.0, "linen_sage", "linen_navy", rng)
    pergola(f, 60.0 * hot_side, -d / 2.0 + 300.0, 0.0, 460.0, 420.0)
    sofa_group(f, 60.0 * hot_side, d / 2.0 - 300.0, 90.0, "linen_navy", "linen_sage", rng)
    fire_pit(f, 650.0, 555.0, rng)
    bar_unit(f.sub(w / 2.0 - 160.0, 0.0, 0.0), 0.0, 480.0, rng, name)
    planter_bed(f, -w / 2.0 + 200.0, -d / 2.0 + 110.0, 0.0, 260.0, 90.0, rng)
    planter_bed(f, -w / 2.0 + 200.0, d / 2.0 - 110.0, 0.0, 260.0, 90.0, rng)
    court_tree(f, w / 2.0 - 120.0, -d / 2.0 + 120.0, rng)
    court_tree(f, -100.0, d / 2.0 - 120.0, rng)
    blade_sign(f, w / 2.0 - 100.0, -d / 2.0 + 350.0, name, rng,
               neon="neon_cyan" if hot_side < 0 else "neon_amber")
    f.light("venue_light_" + slug(name), 0.0, 0.0, 320.0, 1100.0, 1700.0)


def build_tub_terrace(b, f, w, d, rng, name, hall_yaw):
    """Hot tub terrace: two hot tubs along the back, loungers and the sign facing the concert hall."""
    hot_tub(f, -w / 2.0 + 320.0, -290.0, 420.0, rng)
    hot_tub(f, -w / 2.0 + 320.0, 290.0, 420.0, rng)
    lounger_set(f, 120.0, -300.0, hall_yaw, rng, umbrella=True)
    lounger_set(f, 120.0, 300.0, hall_yaw, rng, umbrella=True)
    sofa_group(f, w / 2.0 - 380.0, -200.0, hall_yaw, "linen_navy", "linen_sage", rng)
    pergola(f, w / 2.0 - 380.0, -200.0, 0.0, 460.0, 420.0)
    fire_pit(f, w / 2.0 - 330.0, 320.0, rng)
    planter_bed(f, -w / 2.0 + 200.0, 0.0, 0.0, 90.0, 260.0, rng)
    court_tree(f, 100.0, -d / 2.0 + 120.0, rng)
    court_tree(f, 100.0, d / 2.0 - 120.0, rng)
    # the name sign on two posts, turned to face the hall so arrivals from the stair read it
    for sy in (-1.0, 1.0):
        f.box("sign_post", "black", w / 2.0 - 140.0, sy * 80.0, 0.0, 340.0, 8.0, 8.0)
    f.text("sign_" + slug(name), name, w / 2.0 - 140.0, 0.0, 340.0, 52.0, (255, 214, 170), yaw=hall_yaw)
    f.light("venue_light_" + slug(name), 120.0, 0.0, 320.0, 1000.0, 1500.0)
    f.light("tub_light_" + slug(name), -w / 2.0 + 320.0, 0.0, 220.0, 800.0, 1100.0, (170, 210, 255))


# ------------------------------------------------------------------ site finding
def rect_flat(clear, cx, cy, w, d, yaw, z):
    """True when a dense grid over the w x d rect traces the same roof level z (within ROOF_FLAT)."""
    for i in range(-2, 3):
        for j in range(-2, 3):
            x, y = rel(cx, cy, yaw, i * w / 4.0, j * d / 4.0)
            z2 = clear.ground(x, y)
            if z2 is None or abs(z2 - z) > ROOF_FLAT:
                return False
    return True


def find_roof_spot(clear, block, w, d, yaw, what):
    """A flat free roof in this block: lattice trace, 15 m+ above the block's street level, flat across the
    whole venue rect, clear above; a 4 m ring check fails on rooftop plant (rtopx_)."""
    x0, x1, y0, y1 = OP.block(block)
    pts = []
    nx = max(2, int((x1 - x0 - 4400.0) / 1200.0) + 1)
    ny = max(2, int((y1 - y0 - 4400.0) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + 2200.0 + i * (x1 - x0 - 4400.0) / max(1, nx - 1)
            y = y0 + 2200.0 + j * (y1 - y0 - 4400.0) / max(1, ny - 1)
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
            x2, y2 = x + math.cos(math.radians(a)) * ROOF_R, y + math.sin(math.radians(a)) * ROOF_R
            z2 = clear.ground(x2, y2)
            if z2 is not None and abs(z2 - z) <= ROOF_FLAT:
                ok += 1
        if ok < ROOF_NEED:
            continue
        if not rect_flat(clear, x, y, w, d, yaw, z):
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w + 2 * MARGIN, d + 2 * MARGIN, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, z, z + TOP_EXTRA, margin=0.0, what=what):
            continue
        rx0, rx1, ry0, ry1 = rect_bounds(x, y, w + 2 * ROOF_RING, d + 2 * ROOF_RING, yaw)
        why = clear.blocked_by(rx0, rx1, ry0, ry1, z, z + TOP_EXTRA, margin=0.0)
        if why is not None and why.startswith("rtopx_"):
            log("skip %s: rooftop plant %s inside the 4 m ring" % (what, why))
            continue
        clear.claim(bx0, bx1, by0, by1, z, z + TOP_EXTRA)
        return {"cx": x, "cy": y, "base": z + 21.0, "w": w, "d": d, "yaw": yaw, "roof": z}
    return None


def hall_centre():
    """The concert-hall block is the music block nearest the district centre (as r3_music.py deals it)."""
    blocks = DP.theme_blocks("music")
    centre = DP.DISTRICTS["music"]["centre"]

    def dist(b):
        x0, x1, y0, y1 = OP.block(b)
        return math.hypot((x0 + x1) / 2.0 - centre[0], (y0 + y1) / 2.0 - centre[1])

    b = sorted(blocks, key=dist)[0]
    x0, x1, y0, y1 = OP.block(b)
    return b, (x0 + x1) / 2.0, (y0 + y1) / 2.0


def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d old %s actors" % (removed, P))

    blocks = DP.theme_blocks("music")
    log("music blocks: %s" % ", ".join(sorted(blocks)))
    hall_block, hx, hy = hall_centre()
    log("concert hall block: %s at (%.0f, %.0f)" % (hall_block, hx, hy))
    loft_blocks = [b for b in sorted(blocks, key=lambda n: OP.seed(n)) if b != hall_block]

    b = Batch()
    built = 0
    for name, kind, w, d in VENUES:
        rng = random.Random(OP.seed(name))
        done = False
        for block in loft_blocks:
            yaw = 0.0 if rng.random() < 0.5 else 90.0
            what = "%s (%s) on %s" % (name, kind, block)
            s = find_roof_spot(clear, block, w, d, yaw, what)
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, w, d, -20.0)  # deck top sits 1 cm above the traced roof; no skirt needed on a roof
            if kind.startswith("hot tub"):
                # face the loungers and the sign toward the hall: bearing in the venue frame
                bearing = math.degrees(math.atan2(hy - s["cy"], hx - s["cx"])) - s["yaw"]
                build_tub_terrace(b, f, w, d, rng, name, bearing)
                log("built %s (%s) on %s at (%.0f, %.0f) roof %.0f, hall bearing %.0f deg"
                    % (name, kind, block, s["cx"], s["cy"], s["roof"], bearing))
            else:
                build_pool_venue(b, f, w, d, rng, name, hot_side=-1.0 if built % 2 else 1.0)
                log("built %s (%s) on %s at (%.0f, %.0f) roof %.0f"
                    % (name, kind, block, s["cx"], s["cy"], s["roof"]))
            glass_rail(f, w, d)
            built += 1
            bump("venues")
            done = True
            break
        if not done:
            SKIPPED.append(name)
            log("skip %s (%s): no clear flat loft roof in any music block" % (name, kind))

    b.flush()
    for k in sorted(COUNT):
        log("count %s: %d" % (k, COUNT[k]))
    log("venues built: %d of %d" % (built, len(VENUES)))
    if SKIPPED:
        log("skipped (%d): %s" % (len(SKIPPED), "; ".join(SKIPPED)))
    else:
        log("skipped none")


try:
    main()
except Exception:  # noqa: BLE001
    log("FATAL:\n" + traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
