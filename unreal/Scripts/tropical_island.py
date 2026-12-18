"""1189. tropical_island (label prefix tisx_, folder City/Attractions/Island).

Ryan's request, word for word: "A new tropical island on the `island` site: built landform with
beaches all round, palms, a lagoon, a volcano hill with a lookout, a cruise pier the liner docks
at (WurkShipBerth and WurkGangway), beach clubs, swim-up bars, a swimmable snorkel reef lagoon,
a zipline and a small water park, all usable."

SWARM.md row 1189, word for word: "A new tropical island on the `island` site: built landform
with beaches all round, palms, a lagoon, a volcano hill with a lookout, a cruise pier the liner
docks at (WurkShipBerth and WurkGangway), beach clubs, swim-up bars, a swimmable snorkel reef
lagoon, a zipline and a small water park, all usable. | `tisx_` | `City/Attractions/Island` |
1162 | open"

What it builds: SUNCREST ISLE, a new 1600 x 1000 m island in open ocean south of the city
(preferred centre x -20000, y -110000, about 6 km off the south shore; alternates are tried
when the spot is blocked). Built landform on fill run down to the traced seabed: an underwater
apron, a rock seawall ring, a dry sand beach all round, and an interior ground plate. On it:
a swimmable snorkel reef lagoon (WurkSwim) with reef rock, coral, a swim-up bar and a rental
hut; a volcano hill (EMBER PEAK, 110 m) with stairs, a crater glow and a lookout terrace bar;
a 550 m cruise pier on the north shore with a 450 m WurkShipBerth alongside and a covered
WurkGangway boarding bridge; two beach clubs (CORAL SANDS, PALM REEF) each with a pool,
swim-up bar, cabanas, daybeds, umbrellas and a fire-pit lounge; a small water park
(TIDEPOOL COVE) with a slide tower, three `track`+`slide` rides into a swimmable splash pool
and a kids splash pad; and a `cable` zipline (EMBER PLUNGE) from the volcano shoulder to an
east-beach landing deck with a beach bar. Palms, shrubs, paths, lamps, signs, lights.
Everything a visitor expects to use is tagged for the Dec 17 systems (rides, swim, movers,
voyage): WurkRideStation/WurkRidePoint/WurkRideCar with ride: ids, WurkSwim volumes,
WurkDoor doors, WurkShipBerth/WurkGangway.

Governing rules (SWARM.md "Everything works" + city build-out rules, Dec 17): additions only,
own prefix tisx_ (only tisx_ actors are ever destroyed, at the start of the run), every spot
checked with Scripts/city_clear.py before it is placed, invented names, no real brands, no
browns on furniture, never the tower, the office, the three empty downtown lots or another
job's pieces. New materials are made in /Game/City/Attractions/Island; shared materials are
reused, never edited.

Run in the live editor (PC session only): py "Scripts/tropical_island.py"
Log: tropical_island.txt next to this script. Safe to re-run (destroys only tisx_* first).
Units are centimetres, z is up. No save step.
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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "tisx_"
FOLDER = "City/Attractions/Island"
GAME = "/Game/City/Attractions/Island"
LOG = os.path.splitext(__file__)[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0      # ocean surface, same level as the bay
BEACH_TOP = -3650.0    # dry sand, 1 m over the water
GROUND_TOP = -3580.0   # interior ground plate top (70 cm over the beach, no flicker)
SEA_FALLBACK = -6000.0

RIDE_ZIP = "tisx_zip"
RIDE_SLIDES = ("tisx_slide_a", "tisx_slide_b", "tisx_slide_c")

# Reused meshes/materials (each checked with does_asset_exist before anything is destroyed).
REUSE = {
    "sand": "/Game/Bay/M_Bay_Sand",
    "rock": "/Game/Bay/MI_Bay_Rock",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "pool_water": "/Game/City/Plazas/M_PLZ_Water",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "tile": "/Game/City/Plazas/M_PLZ_StoneDark",
    "fabric_cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "fabric_sage": "/Game/City/StreetLife/M_Lifex_UmbSage",
    "fabric_navy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "bronze": "/Game/City/StreetLife/M_Lifex_Bronze",
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "text_mat": "/Game/City/Storefronts/M_SF_Text",
}
NEW_MATS = {           # key: (asset name, rgb linear, rough, metal, emissive gain)
    "sand_wet": ("M_Tisx_SandWet", (0.42, 0.34, 0.22), 0.55, 0.0, 0.0),
    "lava_rock": ("M_Tisx_LavaRock", (0.05, 0.045, 0.05), 0.95, 0.0, 0.0),
    "crater": ("M_Tisx_Crater", (0.03, 0.02, 0.02), 1.0, 0.0, 0.0),
    "ember": ("M_Tisx_Ember", (1.0, 0.30, 0.05), 0.60, 0.0, 5.0),
    "slide_coral": ("M_Tisx_SlideCoral", (0.55, 0.06, 0.04), 0.35, 0.0, 0.15),
    "slide_aqua": ("M_Tisx_SlideAqua", (0.0, 0.38, 0.45), 0.35, 0.0, 0.15),
    "slide_sun": ("M_Tisx_SlideSun", (0.72, 0.42, 0.02), 0.35, 0.0, 0.15),
    "coral_pink": ("M_Tisx_CoralPink", (0.55, 0.15, 0.20), 0.85, 0.0, 0.0),
    "coral_orange": ("M_Tisx_CoralOrange", (0.60, 0.25, 0.05), 0.85, 0.0, 0.0),
    "coral_grape": ("M_Tisx_CoralGrape", (0.25, 0.08, 0.35), 0.85, 0.0, 0.0),
    "hut_white": ("M_Tisx_HutWhite", (0.78, 0.77, 0.74), 0.60, 0.0, 0.0),
    "deck_wood": ("M_Tisx_DeckPale", (0.55, 0.47, 0.34), 0.80, 0.0, 0.0),
    "led_warm": ("M_Tisx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "pier_grey": ("M_Tisx_PierGrey", (0.25, 0.26, 0.28), 0.70, 0.1, 0.0),
}

M = {}
L = []
CNT = {}
TEXTS = []   # (label, text, x, y, z, yaw, size)
LIGHTS = []  # (label, x, y, z, intensity, radius, (r, g, b))
_sds = [None]
CLEAR = None
WORLD = None
WATER_IGNORE = []
CUBE_OBJ = None


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))


def make_mat(name, rgb, rough, metal, emit):
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: material %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def load_materials():
    """Reuse first, make the rest in GAME. Runs before anything is destroyed."""
    global CUBE_OBJ
    for key, path in REUSE.items():
        if key in ("palm", "shrub"):
            continue
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("missing existing material (should be on main): %s" % path)
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("existing material would not load: %s" % path)
        M[key] = mat
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for key, path in (("palm_mesh", REUSE["palm"]), ("shrub_mesh", REUSE["shrub"]),
                      ("cube", CUBE), ("cyl", CYL), ("cone", CONE), ("sphere", SPHERE)):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing %s (should be on main): %s" % (key, path))
    CUBE_OBJ = unreal.load_asset(CUBE)
    log("materials: %d reused from main, %d made in %s" % (len(REUSE) - 2, len(NEW_MATS), GAME))


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space, flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def _ok(self, key, *sizes):
        if min(sizes) < 0.3:
            log("WARNING: degenerate %s skipped" % key)
            bump("degenerate_skipped")
            return False
        return True

    def box(self, mk, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if self._ok(mk, x1 - x0, y1 - y0, z1 - z0):
            self.add(mk, CUBE, tf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                                  x1 - x0, y1 - y0, z1 - z0, yaw), shadow)

    def obox(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, shadow=True):
        if self._ok(mk, sx, sy, sz):
            self.add(mk, CUBE, tf(x, y, z, sx, sy, sz, yaw, pitch), shadow)

    def cyl(self, mk, x, y, z0, z1, d, d2=None, yaw=0.0, shadow=True):
        d2 = d if d2 is None else d2
        if self._ok(mk, d, d2, z1 - z0):
            self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, d, d2, z1 - z0, yaw), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, rx=None, ry=None, shadow=True):
        rx = r if rx is None else rx
        ry = r if ry is None else ry
        if self._ok(mk, rx * 2.0, ry * 2.0, h):
            self.add(mk, CONE, tf(x, y, z, rx * 2.0, ry * 2.0, h, yaw), shadow)

    def sphere(self, mk, x, y, z, d, dy=None, dz=None, shadow=True):
        dy = d if dy is None else dy
        dz = d if dz is None else dz
        if self._ok(mk, d, dy, dz):
            self.add(mk, SPHERE, tf(x, y, z, d, dy, dz), shadow)

    def bar(self, mk, x0, y0, z0, x1, y1, z1, thick, shadow=True):
        """A square-section bar from one world point to another (rails, cables, braces)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        pitch = -math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz < 0 else -90.0)
        self.obox(mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                  ln, thick, thick, yaw=yaw, pitch=pitch, shadow=shadow)

    def mesh(self, mk, path, x, y, z, yaw, scale, shadow=True):
        self.add(mk, path, tf(x, y, z, 100.0 * scale, 100.0 * scale, 100.0 * scale, yaw), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], k[2])):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = "%s_%s" % (mk or "own", short) + ("" if shadow else "_ns")
            ism_actor(P + label, mesh, [M[mk]] if (mk and mk in M) else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v])
        self.q = {}
        log("tropical_island: flushed %d instanced actors, %d instances" % (k, n))
        bump("instances", n)
        return k, n


B = Batch()


class Frame:
    """Local frame at (ox, oy) turned by yaw: lx east-ish forward, ly left. Boxes keep the frame yaw."""

    def __init__(self, ox, oy, yaw=0.0):
        self.ox, self.oy, self.yaw = float(ox), float(oy), float(yaw)
        a = math.radians(yaw)
        self.c, self.s = math.cos(a), math.sin(a)

    def pt(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, mk, lx0, lx1, ly0, ly1, z0, z1, shadow=True):
        (x0, y0), (x1, y1) = self.pt(lx0, ly0), self.pt(lx1, ly1)
        B.box(mk, x0, x1, y0, y1, z0, z1, self.yaw, shadow)

    def obox(self, mk, lx, ly, z, sx, sy, sz, dyaw=0.0, pitch=0.0, shadow=True):
        x, y = self.pt(lx, ly)
        B.obox(mk, x, y, z, sx, sy, sz, self.yaw + dyaw, pitch, shadow)

    def cyl(self, mk, lx, ly, z0, z1, d, d2=None, shadow=True):
        x, y = self.pt(lx, ly)
        B.cyl(mk, x, y, z0, z1, d, d2, self.yaw, shadow)

    def cone(self, mk, lx, ly, z, r, h, dyaw=0.0, shadow=True):
        x, y = self.pt(lx, ly)
        B.cone(mk, x, y, z, r, h, self.yaw + dyaw, shadow=shadow)

    def bar(self, mk, lx0, ly0, z0, lx1, ly1, z1, thick, shadow=True):
        (x0, y0), (x1, y1) = self.pt(lx0, ly0), self.pt(lx1, ly1)
        B.bar(mk, x0, y0, z0, x1, y1, z1, thick, shadow)


def set_tags(a, tags):
    names = [unreal.Name(t) for t in tags]
    try:
        a.set_editor_property("tags", names)
    except Exception:  # noqa: BLE001
        try:
            a.tags = names
        except Exception:  # noqa: BLE001
            for n in names:
                try:
                    a.add_tag(n)
                except Exception:  # noqa: BLE001
                    pass


def solid_box(label, cx, cy, z0, z1, sx, sy, yaw=0.0, tags=(), folder=FOLDER):
    """One standalone box actor (stations, berths, gangways, swim volumes)."""
    a = eas.spawn_actor_from_object(CUBE_OBJ, unreal.Vector(float(cx), float(cy), (float(z0) + float(z1)) / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
    a.set_actor_label(P + label)
    a.set_actor_scale3d(unreal.Vector(abs(sx) / 100.0, abs(sy) / 100.0, abs(float(z1) - float(z0)) / 100.0))
    a.set_folder_path(folder)
    if tags:
        set_tags(a, list(tags))
    bump("solid_boxes")
    return a


def swim_volume(label, x0, x1, y0, y1, surf_z, floor_z, extra=()):
    """A hidden, no-collision WurkSwim box from the surface down to the floor."""
    a = solid_box(label, (x0 + x1) / 2.0, (y0 + y1) / 2.0, floor_z, surf_z,
                  abs(x1 - x0), abs(y1 - y0), tags=["WurkSwim"] + list(extra), folder=FOLDER + "/Swim")
    try:
        comp = a.static_mesh_component
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        comp.set_editor_property("cast_shadow", False)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(False)
    except Exception as ex:  # noqa: BLE001
        log("  note: swim volume %s flags not all set (%s)" % (label, ex))
    bump("swim_volumes")
    return a


def ride_actor(label, x, y, z, yaw, tags, pitch=0.0, folder=FOLDER + "/Rides"):
    """One ride-contract actor (station box, route point, car) with its tags."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(x), float(y), float(z)),
                                   unreal.Rotator(roll=0.0, pitch=float(pitch), yaw=float(yaw)))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    set_tags(a, list(tags))
    bump("ride_marks")
    return a


def sign(label, text, x, y, z, yaw, size=120.0, post=None):
    TEXTS.append((label, text, float(x), float(y), float(z), float(yaw), float(size), post))
    bump("signs")


def light(label, x, y, z, intensity=60.0, radius=1200.0, rgb=(255, 214, 150)):
    LIGHTS.append((label, float(x), float(y), float(z), float(intensity), float(radius), rgb))
    bump("lights")


# ------------------------------------------------------------------ site
# Open ocean south of the city (shore is y -104000; the island site is 4-6 km offshore).
SITE_CANDIDATES = [(-20000.0, -110000.0), (-45000.0, -112000.0), (5000.0, -112000.0)]
ISLAND_HX = 80000.0
ISLAND_HY = 50000.0

ICX = ICY = None      # island centre, picked at runtime
SEABED = None


def seabed_at(x, y):
    """Seabed height under x, y: a downward trace from just above the water, ignoring
    water-surface actors (the par_island_clubs recipe). Falls back to SEA_FALLBACK."""
    for _ in range(6):
        try:
            r = unreal.SystemLibrary.line_trace_single(
                WORLD, unreal.Vector(float(x), float(y), WATER_Z + 300.0),
                unreal.Vector(float(x), float(y), -20000.0),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
                unreal.DrawDebugTrace.NONE, True)
        except Exception as ex:  # noqa: BLE001
            log("seabed trace failed at (%.0f, %.0f): %s" % (x, y, ex))
            return SEA_FALLBACK
        h = CC.hit_of(r)
        if h is None:
            return SEA_FALLBACK
        t = h.to_tuple()
        if not t[0]:
            return SEA_FALLBACK
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        if a is None:
            return z
        if "water" in a.get_actor_label().lower():
            WATER_IGNORE.append(a)
            continue
        return z
    return SEA_FALLBACK


def site_rects(cx, cy):
    """Two plan rects hugging the build: the island disc and the pier/berth arm."""
    return ((cx - 95000.0, cx + 95000.0, cy - 65000.0, cy + 65000.0),
            (cx + 5000.0, cx + 45000.0, cy + 45000.0, cy + 110000.0))


def pick_site():
    """The first candidate whose rects are clear of every other job's pieces (water never blocks)."""
    global ICX, ICY, SEABED
    for (cx, cy) in SITE_CANDIDATES:
        blocked = None
        for (x0, x1, y0, y1) in site_rects(cx, cy):
            blocked = CLEAR.blocked_by(x0, x1, y0, y1, WATER_Z - 3000.0, 9000.0)
            if blocked is not None:
                break
        if blocked is None:
            ICX, ICY = cx, cy
            SEABED = seabed_at(cx, cy)
            if SEABED is None or SEABED > WATER_Z - 500.0:
                SEABED = SEA_FALLBACK
            log("site: SUNCREST ISLE at (%.0f, %.0f), seabed %.0f" % (ICX, ICY, SEABED))
            return True
        log("site candidate (%.0f, %.0f) blocked by %s" % (cx, cy, blocked))
    return False


# ------------------------------------------------------------------ shared piece builders (local island coords, cm)
def hut(f, key, lx, ly, yaw, w=1200.0, d=900.0, wall_h=320.0, name=None, doors=True,
        z0=None):
    """Open bar hut: slab, corner posts, counter, back shelf with bottles, hip roof, sign."""
    if z0 is None:
        z0 = GROUND_TOP
    f.box("hut_white", lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly + d / 2.0, z0, z0 + 30.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.obox("deck_wood", lx + sx * (w / 2.0 - 60.0), ly + sy * (d / 2.0 - 60.0),
                   z0 + wall_h / 2.0, 24.0, 24.0, wall_h, dyaw=yaw)
    f.box("deck_wood", lx - w / 2.0, lx + w / 2.0, ly - 140.0, ly + 140.0, z0 + 110.0, z0 + 220.0)
    f.box("deck_wood", lx - w / 2.0 + 100.0, lx - w / 2.0 + 700.0, ly - d / 2.0 + 60.0,
          ly - d / 2.0 + 200.0, z0 + 180.0, z0 + 320.0)
    rng = random.Random(sum(ord(c) for c in key) & 0xffffffff)
    for i in range(6):
        bx = lx - w / 2.0 + 160.0 + i * 100.0
        bh = 40.0 + rng.random() * 50.0
        f.obox("glass", bx, ly - d / 2.0 + 130.0, z0 + 320.0 + bh / 2.0, 22.0, 22.0, bh, dyaw=yaw)
    f.box("fabric_sage", lx - w / 2.0 - 150.0, lx + w / 2.0 + 150.0,
          ly - d / 2.0 - 150.0, ly + d / 2.0 + 150.0, z0 + wall_h, z0 + wall_h + 60.0)
    f.cone("fabric_sage", lx, ly, z0 + wall_h + 240.0, max(w, d) * 0.72, 360.0, dyaw=yaw)
    if doors:
        for i, dx in enumerate((-w / 4.0, w / 4.0)):
            x, y = f.pt(lx + dx, ly + d / 2.0)
            solid_box("door_%s_%d" % (key, i), x, y, z0, z0 + 240.0, 140.0, 12.0,
                      yaw=yaw, tags=["WurkDoor"], folder=FOLDER + "/Doors")
    if name:
        x, y = f.pt(lx, ly + d / 2.0 + 220.0)
        sign("sign_" + key, name, x, y, z0 + wall_h - 40.0, yaw + 90.0, 90.0, post=z0)
        light("lamp_" + key, x, y, z0 + wall_h + 120.0, 55.0, 900.0)
    bump("huts")


def cabana(f, key, lx, ly, yaw, fabric="fabric_cream"):
    """Curtained cabana with a daybed inside."""
    z0 = GROUND_TOP
    f.box("deck_wood", lx - 350.0, lx + 350.0, ly - 280.0, ly + 280.0, z0, z0 + 40.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.obox("deck_wood", lx + sx * 320.0, ly + sy * 250.0, z0 + 150.0, 20.0, 20.0, 300.0, dyaw=yaw)
    f.box(fabric, lx - 380.0, lx + 380.0, ly - 310.0, ly + 310.0, z0 + 300.0, z0 + 350.0)
    f.box(fabric, lx - 380.0, lx - 330.0, ly - 310.0, ly + 310.0, z0 + 40.0, z0 + 300.0)
    f.box(fabric, lx + 330.0, lx + 380.0, ly - 310.0, ly + 310.0, z0 + 40.0, z0 + 300.0)
    f.obox("white", lx, ly, z0 + 110.0, 420.0, 200.0, 60.0, dyaw=yaw)
    f.obox("fabric_navy", lx, ly, z0 + 160.0, 400.0, 190.0, 50.0, dyaw=yaw)
    bump("cabanas")


def daybed(f, lx, ly, yaw):
    z0 = GROUND_TOP
    f.obox("deck_wood", lx, ly, z0 + 25.0, 220.0, 110.0, 50.0, dyaw=yaw)
    f.obox("fabric_cream", lx, ly, z0 + 65.0, 210.0, 105.0, 30.0, dyaw=yaw)
    f.obox("fabric_sage", lx + 60.0, ly, z0 + 95.0, 60.0, 80.0, 25.0, dyaw=yaw)
    bump("daybeds")


def umbrella(f, lx, ly, fabric="fabric_navy"):
    z0 = GROUND_TOP
    f.cyl("deck_wood", lx, ly, z0, z0 + 260.0, 14.0)
    f.cone(fabric, lx, ly, z0 + 330.0, 190.0, 140.0)
    bump("umbrellas")


def firepit(f, key, lx, ly):
    z0 = GROUND_TOP
    f.cyl("stone", lx, ly, z0, z0 + 60.0, 220.0)
    f.cone("ember", lx, ly, z0 + 90.0, 80.0, 70.0)
    x, y = f.pt(lx, ly)
    light("fire_" + key, x, y, z0 + 260.0, 70.0, 1100.0, (255, 140, 60))
    for i, (dx, dy, dyaw) in enumerate(((-420.0, 0.0, 90.0), (420.0, 0.0, -90.0),
                                        (0.0, 420.0, 0.0), (0.0, -420.0, 180.0))):
        f.obox("deck_wood", lx + dx, ly + dy, z0 + 45.0, 200.0, 90.0, 60.0, dyaw=dyaw)
    bump("firepits")


def pool_with_swimup(f, key, lx, ly, yaw, w, d, name=None):
    """Raised stone pool with a swim-up counter, stools, canopy and a WurkSwim volume."""
    z0 = GROUND_TOP
    depth = 150.0
    f.box("stone", lx - w / 2.0 - 60.0, lx + w / 2.0 + 60.0, ly - d / 2.0 - 60.0,
          ly + d / 2.0 + 60.0, z0, z0 + 40.0)
    f.box("white", lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly + d / 2.0, z0 - depth, z0 + 40.0)
    f.box("pool_water", lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly + d / 2.0,
          z0 - 30.0, z0 + 10.0, shadow=False)
    f.box("deck_wood", lx - w / 2.0, lx + w / 2.0, ly - 160.0, ly + 160.0, z0 - 40.0, z0 + 60.0)
    for i in range(max(2, int(w / 500.0))):
        sx = lx - w / 2.0 + 300.0 + i * 500.0
        f.cyl("stone", sx, ly + 420.0, z0 - depth, z0 + 10.0, 70.0)
    for sx in (-w / 2.0 + 100.0, w / 2.0 - 100.0):
        for sy in (-d / 2.0 + 300.0, d / 2.0 - 300.0):
            f.obox("deck_wood", lx + sx, ly + sy, z0 + 190.0, 20.0, 20.0, 300.0, dyaw=yaw)
    f.box("fabric_cream", lx - w / 2.0, lx + w / 2.0, ly - d / 2.0 + 200.0,
          ly + d / 2.0 - 200.0, z0 + 340.0, z0 + 390.0)
    x0, y0 = f.pt(lx - w / 2.0, ly - d / 2.0)
    x1, y1 = f.pt(lx + w / 2.0, ly + d / 2.0)
    swim_volume("swim_pool_" + key, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                z0 + 10.0, z0 - depth)
    if name:
        x, y = f.pt(lx, ly + d / 2.0 + 260.0)
        sign("sign_pool_" + key, name, x, y, z0 + 320.0, yaw + 90.0, 80.0, post=GROUND_TOP)
        light("lamp_pool_" + key, x, y, z0 + 420.0, 50.0, 900.0)
    bump("pools")


# ------------------------------------------------------------------ landform
LAGOON = (-65000.0, -25000.0, -10000.0, 10000.0)  # local lx0, lx1, ly0, ly1
LAGOON_FLOOR = -4100.0
LAGOON_SURF = -3700.0


def build_landform(f):
    """Fill, apron, rock seawall ring, beach plate and interior ground plates with a lagoon hole."""
    zb = SEABED
    f.box("sand", -ISLAND_HX, ISLAND_HX, -ISLAND_HY, ISLAND_HY, zb, BEACH_TOP - 30.0)
    f.box("sand_wet", -ISLAND_HX - 10000.0, ISLAND_HX + 10000.0,
          -ISLAND_HY - 10000.0, ISLAND_HY + 10000.0, zb, WATER_Z - 200.0)
    f.box("sand", -ISLAND_HX, ISLAND_HX, -ISLAND_HY, ISLAND_HY, BEACH_TOP - 30.0, BEACH_TOP)
    t = 1200.0
    for (x0, x1, y0, y1) in ((-ISLAND_HX - t, ISLAND_HX + t, ISLAND_HY - t, ISLAND_HY + t),
                             (-ISLAND_HX - t, ISLAND_HX + t, -ISLAND_HY - t, -ISLAND_HY + t),
                             (-ISLAND_HX - t, -ISLAND_HX + t, -ISLAND_HY, ISLAND_HY),
                             (ISLAND_HX - t, ISLAND_HX + t, -ISLAND_HY, ISLAND_HY)):
        f.box("rock", x0, x1, y0, y1, WATER_Z - 450.0, BEACH_TOP)
    lx0, lx1, ly0, ly1 = LAGOON
    m = 6000.0  # beach margin between the waterline and the interior ground
    f.box("sand_wet", lx0 - 800.0, lx1 + 800.0, ly0 - 800.0, ly1 + 800.0, LAGOON_FLOOR - 100.0, LAGOON_FLOOR)
    f.box("white", lx0 - 800.0, lx1 + 800.0, ly0 - 800.0, ly1 + 800.0, LAGOON_FLOOR, LAGOON_FLOOR + 40.0)
    f.box("pool_water", lx0, lx1, ly0, ly1, LAGOON_SURF - 25.0, LAGOON_SURF, shadow=False)
    f.box("sand", lx0 - 1500.0, lx1 + 1500.0, ly1, ly1 + 2200.0, BEACH_TOP, BEACH_TOP + 30.0)
    f.box("sand", lx0 - 1500.0, lx1 + 1500.0, ly0 - 2200.0, ly0, BEACH_TOP, BEACH_TOP + 30.0)
    f.box("sand", lx0 - 2200.0, lx0, ly0, ly1, BEACH_TOP, BEACH_TOP + 30.0)
    f.box("sand", lx1, lx1 + 2200.0, ly0, ly1, BEACH_TOP, BEACH_TOP + 30.0)
    # interior ground plates round the lagoon hole (top GROUND_TOP, 70 cm over the beach)
    f.box("sand", -ISLAND_HX + m, ISLAND_HX - m, ly1 + 2200.0, ISLAND_HY - m,
          BEACH_TOP, GROUND_TOP)
    f.box("sand", -ISLAND_HX + m, ISLAND_HX - m, -ISLAND_HY + m, ly0 - 2200.0,
          BEACH_TOP, GROUND_TOP)
    f.box("sand", -ISLAND_HX + m, lx0 - 2200.0, ly0 - 2200.0, ly1 + 2200.0,
          BEACH_TOP, GROUND_TOP)
    f.box("sand", lx1 + 2200.0, ISLAND_HX - m, ly0 - 2200.0, ly1 + 2200.0,
          BEACH_TOP, GROUND_TOP)
    log("landform: fill %.0f..%.0f, apron, rock ring, beach %.0f, ground %.0f, lagoon 400x200 m"
        % (zb, BEACH_TOP, BEACH_TOP, GROUND_TOP))
    bump("landform")


def build_lagoon_reef(f):
    """Snorkel reef inside the lagoon: rock clusters, coral, a swim volume, steps, rental hut."""
    lx0, lx1, ly0, ly1 = LAGOON
    cx, cy = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
    rng = random.Random(1189)
    corals = ("coral_pink", "coral_orange", "coral_grape")
    for i in range(14):
        rx = lx0 + 4000.0 + rng.random() * (lx1 - lx0 - 8000.0)
        ry = ly0 + 4000.0 + rng.random() * (ly1 - ly0 - 8000.0)
        if abs(rx - cx) < 9000.0 and abs(ry - cy) < 5000.0:
            continue  # keep the middle clear for swimmers
        rr = 500.0 + rng.random() * 700.0
        f.sphere("rock", rx, ry, LAGOON_FLOOR + rr * 0.35, rr * 2.0, rr * 2.0, rr * 1.1)
        for j in range(3):
            f.cone(corals[(i + j) % 3], rx + (rng.random() - 0.5) * rr * 2.0,
                   ry + (rng.random() - 0.5) * rr * 2.0,
                   LAGOON_FLOOR + 120.0 + rng.random() * 120.0,
                   90.0 + rng.random() * 90.0, 260.0 + rng.random() * 200.0)
    for i in range(5):
        rx = lx0 + 6000.0 + i * ((lx1 - lx0 - 12000.0) / 4.0)
        f.sphere("rock", rx, ly0 + 1500.0, LAGOON_FLOOR + 200.0, 900.0, 900.0, 700.0)
    # entry steps on the east rim down into the water
    for i in range(5):
        f.box("stone", lx1 + 400.0 + i * 260.0, lx1 + 660.0 + i * 260.0, cy - 1500.0, cy + 1500.0,
              LAGOON_SURF - 60.0 - i * 90.0, LAGOON_SURF + 20.0 - i * 90.0)
    x0, y0 = f.pt(lx0, ly0)
    x1, y1 = f.pt(lx1, ly1)
    swim_volume("swim_lagoon", min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                LAGOON_SURF, LAGOON_FLOOR)
    hut(f, "reef", lx1 + 6500.0, cy + 5500.0, 0.0, w=1000.0, d=800.0, name="REEF HUT")
    for i in range(6):
        f.obox("deck_wood", lx1 + 4800.0 + i * 220.0, cy + 5500.0, GROUND_TOP + 60.0,
               40.0, 340.0, 12.0, dyaw=0.0)
    x, y = f.pt(cx, ly1 + 3400.0)
    sign("sign_lagoon", "REEF LAGOON - SNORKEL", x, y, GROUND_TOP + 420.0, 90.0, 110.0, post=GROUND_TOP)
    light("lamp_lagoon", x, y, GROUND_TOP + 560.0, 60.0, 1400.0)
    bump("reef")


# ------------------------------------------------------------------ volcano + lookout
VOLCANO = (35000.0, 5000.0)   # local centre
VOLCANO_H = 11000.0


def build_volcano(f):
    """EMBER PEAK: stepped lava-rock cone, crater glow, stair climb, summit lookout bar."""
    vcx, vcy = VOLCANO
    z0 = GROUND_TOP
    rings = 9
    base_r = 14000.0
    for i in range(rings):
        r0 = base_r * (1.0 - i / rings) + 1800.0
        r1 = base_r * (1.0 - (i + 1) / rings) + 1800.0
        f.cyl("lava_rock", vcx, vcy, z0 + i * VOLCANO_H / rings,
              z0 + (i + 1) * VOLCANO_H / rings + 60.0, r0 * 2.0, r1 * 2.0)
    summit = z0 + VOLCANO_H
    # summit lookout terrace: stone disc, crater bowl on top, rail ring, telescope
    f.cyl("stone", vcx, vcy, summit, summit + 120.0, 4400.0)
    f.cyl("crater", vcx, vcy, summit + 120.0, summit + 320.0, 3000.0)
    f.cyl("ember", vcx, vcy, summit + 140.0, summit + 280.0, 2000.0, shadow=False)
    wx, wy = f.pt(vcx, vcy)
    light("crater_glow", wx, wy, summit + 900.0, 120.0, 4500.0, (255, 110, 40))
    for i in range(28):
        a = math.radians(i * 360.0 / 28.0)
        f.obox("steel", vcx + math.cos(a) * 2050.0, vcy + math.sin(a) * 2050.0,
               summit + 170.0, 30.0, 30.0, 220.0, dyaw=math.degrees(a))
    for i in range(28):
        a0 = math.radians(i * 360.0 / 28.0)
        a1 = math.radians((i + 1) * 360.0 / 28.0)
        f.bar("steel", vcx + math.cos(a0) * 2050.0, vcy + math.sin(a0) * 2050.0, summit + 280.0,
              vcx + math.cos(a1) * 2050.0, vcy + math.sin(a1) * 2050.0, summit + 280.0, 12.0)
    f.cyl("steel", vcx + 1700.0, vcy + 600.0, summit + 120.0, summit + 320.0, 30.0)
    f.cyl("black", vcx + 1700.0, vcy + 600.0, summit + 320.0, summit + 420.0, 60.0, 90.0)
    light("lamp_peak", wx, wy, summit + 1100.0, 70.0, 2000.0)
    # lookout bar hut on its own pad off the north side of the summit
    f.box("lava_rock", vcx - 1000.0, vcx + 1000.0, vcy + 2800.0, vcy + 3800.0, z0 + 8500.0, summit + 120.0)
    hut(f, "peakbar", vcx, vcy + 3300.0, 0.0, w=900.0, d=700.0, wall_h=300.0,
        name="EMBER PEAK LOOKOUT", doors=False, z0=summit + 120.0)
    x, y = f.pt(vcx + 800.0, vcy + 3300.0)
    sign("sign_peak", "EMBER PEAK", x, y, summit + 820.0, 90.0, 130.0, post=summit + 120.0)
    # stair climb up the south face: 40 steps with handrails
    sx, sy = vcx, vcy - base_r - 2500.0
    rise = (summit + 120.0) - z0
    run = (vcy - 2300.0) - sy
    n = 40
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        f.box("stone", sx - 300.0, sx + 300.0, sy + run * t0, sy + run * t1 + 40.0,
              z0 + rise * t0, z0 + rise * t0 + 90.0)
    for side in (-360.0, 360.0):
        f.bar("steel", sx + side, sy, z0 + 200.0, sx + side, vcy - 2300.0, summit + 320.0, 18.0)
        for i in range(0, n, 5):
            t = i / n
            f.bar("steel", sx + side, sy + run * t, z0 + rise * t,
                  sx + side, sy + run * t, z0 + rise * t + 200.0, 14.0)
    log("volcano: EMBER PEAK %.0f m cone, crater, lookout bar, %d stairs" % (VOLCANO_H / 100.0, n))
    bump("volcano")


# ------------------------------------------------------------------ cruise pier + berth + gangway
PIER = (10000.0, 50000.0, 105000.0)  # local x, shore ly, sea-end ly
PIER_TOP = -3500.0


def build_pier(f):
    """SUNCREST PIER: 550 m pile pier, terminal hut, 450 m WurkShipBerth, covered WurkGangway."""
    px, shore_ly, sea_ly = PIER
    for py in range(int(shore_ly), int(sea_ly) + 1, 3000):
        for side in (-1000.0, 1000.0):
            f.cyl("pier_grey", px + side, py, WATER_Z - 800.0, PIER_TOP - 40.0, 120.0)
    f.box("pier_grey", px - 1200.0, px + 1200.0, shore_ly, sea_ly, PIER_TOP - 60.0, PIER_TOP)
    f.box("deck_wood", px - 1000.0, px + 1000.0, shore_ly, sea_ly, PIER_TOP, PIER_TOP + 15.0)
    for side in (-1120.0, 1120.0):
        f.box("steel", px + side - 15.0, px + side + 15.0, shore_ly, sea_ly, PIER_TOP + 15.0, PIER_TOP + 135.0)
    for i, py in enumerate(range(int(shore_ly) + 6000, int(sea_ly), 30000)):
        f.cyl("steel", px - 900.0, py, PIER_TOP, PIER_TOP + 500.0, 24.0)
        f.sphere("led_warm", px - 900.0, py, PIER_TOP + 560.0, 60.0, shadow=False)
    hut(f, "pierhut", px - 3200.0, shore_ly - 4500.0, 90.0, w=1400.0, d=1000.0, name="SUNCREST PIER",
        z0=BEACH_TOP)
    x, y = f.pt(px, shore_ly - 1500.0)
    sign("sign_pier", "SUNCREST PIER", x, y, GROUND_TOP + 600.0, 90.0, 130.0, post=BEACH_TOP)
    light("lamp_pier", x, y, GROUND_TOP + 760.0, 70.0, 2000.0)
    # berth: the water box the liner docks in, east of the pier
    bx = px + 22000.0
    by0, by1 = 54000.0, 99000.0
    wx0, wy0 = f.pt(bx - 4000.0, by0)
    wx1, wy1 = f.pt(bx + 4000.0, by1)
    solid_box("berth_liner", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, WATER_Z - 600.0, WATER_Z + 100.0,
              8000.0, 45000.0, tags=["WurkShipBerth", "berth:liner"], folder=FOLDER + "/Pier")
    for i in range(8):
        my = by0 + 3000.0 + i * 5500.0
        f.cyl("black", bx - 5500.0, my, WATER_Z - 200.0, PIER_TOP + 80.0, 150.0)
    # gangway: covered boarding bridge from the pier deck toward the berth
    gx0, gx1 = px + 1200.0, bx - 5500.0
    gy = 76500.0
    f.box("hut_white", gx0, gx1, gy - 350.0, gy + 350.0, PIER_TOP, PIER_TOP + 60.0)
    f.box("glass", gx0, gx1, gy - 350.0, gy - 320.0, PIER_TOP + 60.0, PIER_TOP + 380.0)
    f.box("glass", gx0, gx1, gy + 320.0, gy + 350.0, PIER_TOP + 60.0, PIER_TOP + 380.0)
    f.box("hut_white", gx0, gx1, gy - 350.0, gy + 350.0, PIER_TOP + 380.0, PIER_TOP + 440.0)
    for i in range(6):
        gx = gx0 + (gx1 - gx0) * i / 5.0
        f.cyl("pier_grey", gx, gy - 200.0, WATER_Z - 800.0, PIER_TOP, 90.0)
        f.cyl("pier_grey", gx, gy + 200.0, WATER_Z - 800.0, PIER_TOP, 90.0)
    wx, wy = f.pt((gx0 + gx1) / 2.0, gy)
    solid_box("gangway_liner", wx, wy, PIER_TOP, PIER_TOP + 440.0, gx1 - gx0, 700.0,
              tags=["WurkGangway", "berth:liner"], folder=FOLDER + "/Pier")
    log("pier: 550 m pier, terminal hut, WurkShipBerth 450 m, covered WurkGangway")
    bump("pier")


# ------------------------------------------------------------------ beach clubs
def build_club(f, key, island_name, clx, cly, yaw, fabric):
    """A beach club: pool with swim-up bar, dry bar hut, cabanas, daybeds, fire pit."""
    if not CLEAR.is_clear(*(f.pt(clx - 9000.0, cly - 7000.0) + f.pt(clx + 9000.0, cly + 7000.0)),
                           GROUND_TOP - 500.0, GROUND_TOP + 900.0, what=island_name + " club"):
        log("SKIP %s club: blocked" % island_name)
        return False
    pool_with_swimup(f, key, clx, cly, yaw, 3000.0, 1500.0, name=island_name + " SWIM-UP")
    hut(f, key, clx - 4500.0, cly + 4200.0, yaw, w=1200.0, d=900.0, name=island_name)
    cabana(f, key + "_a", clx + 4200.0, cly + 3800.0, yaw, fabric)
    cabana(f, key + "_b", clx + 4200.0, cly - 500.0, yaw + 12.0, fabric)
    daybed(f, clx - 1500.0, cly - 3800.0, yaw)
    daybed(f, clx + 800.0, cly - 3800.0, yaw)
    umbrella(f, clx - 1500.0, cly - 4600.0)
    umbrella(f, clx + 800.0, cly - 4600.0)
    firepit(f, key, clx - 4200.0, cly - 3200.0)
    x, y = f.pt(clx, cly + 6800.0)
    sign("sign_club_" + key, island_name, x, y, GROUND_TOP + 480.0, yaw + 90.0, 120.0, post=GROUND_TOP)
    light("lamp_club_" + key, x, y, GROUND_TOP + 620.0, 65.0, 1600.0)
    CLEAR.claim(*(f.pt(clx - 9000.0, cly - 7000.0) + f.pt(clx + 9000.0, cly + 7000.0)),
                GROUND_TOP - 500.0, GROUND_TOP + 900.0)
    log("club: %s at local (%.0f, %.0f)" % (island_name, clx, cly))
    return True


# ------------------------------------------------------------------ water park
WATERPARK = (-23000.0, -35750.0)   # slide tower base, local
WP_POOL = (-20000.0, -14000.0, -37500.0, -34000.0)  # splash pool rect local
WP_FLOOR = -4100.0
WP_SURF = -3700.0


def slide_path(top, end, dip):
    """A flume centreline: top platform -> S-curve -> splash entry, with a mid dip."""
    (tx, ty, tz), (ex, ey, ez) = top, end
    pts = []
    for i in range(13):
        t = i / 12.0
        x = tx + (ex - tx) * t + math.sin(t * math.pi * 1.5) * dip
        y = ty + (ey - ty) * t
        z = tz + (ez - tz) * (t ** 1.6)
        pts.append((x, y, z))
    return pts


def build_flume(f, key, mat, points):
    """Flume trough along a centreline (world coords): floor + two walls per segment."""
    for i in range(len(points) - 1):
        (x0, y0, z0), (x1, y1, z1) = points[i], points[i + 1]
        dx, dy = x1 - x0, y1 - y0
        horiz = math.hypot(dx, dy)
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
        pitch = -math.degrees(math.atan2(z1 - z0, horiz)) if horiz > 0.01 else 0.0
        B.obox(mat, mx, my, mz - 40.0, horiz + 60.0, 260.0, 40.0, yaw=yaw, pitch=pitch)
        px, py = -dy / (horiz or 1.0), dx / (horiz or 1.0)
        for side in (-1.0, 1.0):
            B.obox(mat, mx + px * 140.0 * side, my + py * 140.0 * side, mz + 60.0,
                   horiz + 60.0, 40.0, 220.0, yaw=yaw, pitch=pitch)
    bump("flumes")


def build_slide_ride(f, ride, mat, top, end):
    """One `track`+`slide` ride: station, route points along the flume, a car at the top."""
    ox, oy = f.ox, f.oy
    top = (top[0] + ox, top[1] + oy, top[2])
    end = (end[0] + ox, end[1] + oy, end[2])
    points = slide_path(top, end, 1200.0 if ride.endswith("_b") else -1200.0)
    build_flume(f, ride, mat, points)
    yaw = math.degrees(math.atan2(end[1] - top[1], end[0] - top[0]))
    ride_actor("station_" + ride, top[0], top[1], top[2], yaw,
               ("WurkRideStation", "type:track", "slide", "ride:" + ride))
    cum = [0.0]
    for i in range(1, len(points)):
        cum.append(cum[-1] + math.dist(points[i - 1], points[i]))
    total = cum[-1]
    n = max(2, int(math.ceil(total / 400.0)))
    prev = None
    for i in range(n + 1):
        s = total * i / n
        j = 0
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        seg = max(1e-6, cum[j + 1] - cum[j])
        t = min(1.0, max(0.0, (s - cum[j]) / seg))
        a, b = points[j], points[min(j + 1, len(points) - 1)]
        x, y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
        if prev is not None:
            pitch = math.degrees(math.atan2(z - prev[2], math.hypot(x - prev[0], y - prev[1]) or 1.0))
        else:
            pitch = 0.0
        prev = (x, y, z)
        seg_yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) if (b[0], b[1]) != (a[0], a[1]) else yaw
        tags = ["WurkRidePoint", "i:%d" % i, "ride:" + ride]
        if i == 2:
            tags.append("lift")
        if i == n - 1:
            tags.append("brake")
        ride_actor("trk_%s_%04d" % (ride, i), x, y, z, seg_yaw, tags, pitch=pitch)
    ride_actor("car_%s_1" % ride, top[0], top[1], top[2] + 60.0, yaw,
               ("WurkRideCar", "car:1", "seat:60", "ride:" + ride))
    log("slide ride %s: station, %d points over %.0f cm, 1 car" % (ride, n + 1, total))


def build_waterpark(f):
    """TIDEPOOL COVE: slide tower, three slide rides, splash pool, kids pad, lockers."""
    tx, ty = WATERPARK
    z0 = GROUND_TOP
    if not CLEAR.is_clear(*(f.pt(tx - 9000.0, ty - 9000.0) + f.pt(tx + 26000.0, ty + 9000.0)),
                           z0 - 600.0, z0 + 2600.0, what="TIDEPOOL COVE"):
        log("SKIP water park: blocked")
        return False
    tw = 1600.0
    f.box("pier_grey", tx - tw / 2.0, tx + tw / 2.0, ty - tw / 2.0, ty + tw / 2.0, z0, z0 + 1800.0)
    f.box("deck_wood", tx - tw / 2.0 - 400.0, tx + tw / 2.0 + 400.0,
          ty - tw / 2.0 - 400.0, ty + tw / 2.0 + 400.0, z0 + 1800.0, z0 + 1950.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.obox("steel", tx + sx * (tw / 2.0 + 200.0), ty + sy * (tw / 2.0 + 200.0),
                   z0 + 2400.0, 24.0, 24.0, 900.0)
    f.box("fabric_cream", tx - tw / 2.0 - 600.0, tx + tw / 2.0 + 600.0,
          ty - tw / 2.0 - 600.0, ty + tw / 2.0 + 600.0, z0 + 2850.0, z0 + 2950.0)
    for i in range(10):
        f.box("stone", tx - 250.0, tx + 250.0, ty + tw / 2.0 - 400.0 - i * 190.0,
              ty + tw / 2.0 - 220.0 - i * 190.0, z0 + i * 180.0, z0 + i * 180.0 + 60.0)
    lx0, lx1, ly0, ly1 = WP_POOL
    f.box("white", lx0 - 300.0, lx1 + 300.0, ly0 - 300.0, ly1 + 300.0, WP_FLOOR, WP_FLOOR + 40.0)
    f.box("stone", lx0 - 300.0, lx1 + 300.0, ly0 - 300.0, ly1 + 300.0, WP_FLOOR, z0 + 40.0)
    f.box("pool_water", lx0, lx1, ly0, ly1, WP_SURF - 25.0, WP_SURF, shadow=False)
    x0, y0 = f.pt(lx0, ly0)
    x1, y1 = f.pt(lx1, ly1)
    swim_volume("swim_wavepool", min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                WP_SURF, WP_FLOOR)
    top_z = z0 + 2050.0
    ends = [(lx0 + 1500.0, ly0 + 2500.0), ((lx0 + lx1) / 2.0, ly0 + 1500.0), (lx1 - 1500.0, ly0 + 2500.0)]
    for (ride, mat, dx, end) in ((RIDE_SLIDES[0], "slide_coral", -500.0, ends[0]),
                                 (RIDE_SLIDES[1], "slide_aqua", 0.0, ends[1]),
                                 (RIDE_SLIDES[2], "slide_sun", 500.0, ends[2])):
        build_slide_ride(f, ride, mat, (tx + dx, ty + 400.0, top_z), (end[0], end[1], WP_SURF + 40.0))
    # kids splash pad: jets, tipping bucket tower, shade sails
    kx, ky = tx + 15000.0, ty
    f.box("tile", kx - 1500.0, kx + 1500.0, ky - 1200.0, ky + 1200.0, z0, z0 + 25.0)
    rng = random.Random(321)
    for i in range(8):
        jx = kx - 1100.0 + rng.random() * 2200.0
        jy = ky - 800.0 + rng.random() * 1600.0
        f.cone("pool_water", jx, jy, z0 + 130.0, 55.0, 220.0, shadow=False)
    f.box("slide_coral", kx - 600.0, kx + 600.0, ky - 500.0, ky + 500.0, z0 + 25.0, z0 + 700.0)
    f.cone("slide_sun", kx, ky, z0 + 950.0, 500.0, 420.0)
    for i, (sx, sy) in enumerate(((-1800.0, -1500.0), (1800.0, -1500.0), (0.0, 1500.0))):
        f.cyl("steel", kx + sx, ky + sy, z0, z0 + 420.0, 20.0)
        f.obox("fabric_cream", kx + sx, ky + sy, z0 + 480.0, 900.0, 900.0, 25.0,
               dyaw=15.0 * i, pitch=8.0)
    hut(f, "covebar", tx + 7500.0, ty + 6500.0, 0.0, w=1000.0, d=800.0, name="TIDEPOOL COVE")
    x, y = f.pt(tx + 6000.0, ty - 6500.0)
    sign("sign_cove", "TIDEPOOL COVE WATER PARK", x, y, z0 + 500.0, 90.0, 110.0, post=GROUND_TOP)
    light("lamp_cove", x, y, z0 + 640.0, 60.0, 1500.0)
    CLEAR.claim(*(f.pt(tx - 9000.0, ty - 9000.0) + f.pt(tx + 26000.0, ty + 9000.0)),
                z0 - 600.0, z0 + 2600.0)
    log("water park: tower, 3 slide rides, splash pool, kids pad, lockers hut")
    return True


# ------------------------------------------------------------------ zipline
def build_zipline(f):
    """EMBER PLUNGE: launch tower by the volcano shoulder, cable to the east beach deck."""
    vcx, vcy = VOLCANO
    s0 = (vcx + 15000.0, vcy + 11000.0, GROUND_TOP + VOLCANO_H - 1400.0)
    land = (72000.0, -12000.0, BEACH_TOP + 500.0)
    if CLEAR.blocked_by(*(f.pt(min(s0[0], land[0]) - 3000.0, min(s0[1], land[1]) - 3000.0) +
                          f.pt(max(s0[0], land[0]) + 3000.0, max(s0[1], land[1]) + 3000.0)),
                        BEACH_TOP, s0[2] + 1500.0) is not None:
        log("SKIP zipline: cable corridor blocked")
        return False
    f.box("pier_grey", s0[0] - 400.0, s0[0] + 400.0, s0[1] - 400.0, s0[1] + 400.0,
          GROUND_TOP, s0[2] - 60.0)
    f.box("deck_wood", s0[0] - 700.0, s0[0] + 700.0, s0[1] - 700.0, s0[1] + 700.0,
          s0[2] - 60.0, s0[2] + 60.0)
    for sx in (-1.0, 1.0):
        f.bar("steel", s0[0] + sx * 650.0, s0[1] - 650.0, s0[2] + 60.0,
              s0[0] + sx * 650.0, s0[1] + 650.0, s0[2] + 1060.0, 16.0)
    f.box("fabric_sage", s0[0] - 800.0, s0[0] + 800.0, s0[1] - 800.0, s0[1] + 800.0,
          s0[2] + 1060.0, s0[2] + 1120.0)
    hut(f, "ziplaunch", 50000.0, 11000.0, 45.0, w=900.0, d=700.0, name="EMBER PLUNGE LAUNCH")
    f.box("deck_wood", land[0] - 900.0, land[0] + 900.0, land[1] - 700.0, land[1] + 700.0,
          BEACH_TOP, land[2])
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("pier_grey", land[0] + sx * 800.0, land[1] + sy * 600.0,
                  WATER_Z - 400.0, land[2], 90.0)
    f.box("steel", land[0] - 900.0, land[0] + 900.0, land[1] - 60.0, land[1] + 60.0,
          land[2], land[2] + 500.0)
    hut(f, "zipbeach", 70500.0, -5000.0, -30.0, w=1000.0, d=800.0, name="PLUNGE BEACH BAR")
    ox, oy = f.ox, f.oy
    s0w = (s0[0] + ox, s0[1] + oy, s0[2])
    landw = (land[0] + ox, land[1] + oy, land[2])
    n = max(2, int(math.ceil(math.dist(s0w, landw) / 400.0)))
    yaw = math.degrees(math.atan2(landw[1] - s0w[1], landw[0] - s0w[0]))
    seat = 120.0
    cable = [(s0w[0] + (landw[0] - s0w[0]) * i / n,
              s0w[1] + (landw[1] - s0w[1]) * i / n,
              s0w[2] + 60.0 + (landw[2] + 260.0 - s0w[2] - 60.0) * (i / n) - math.sin(math.pi * i / n) * 900.0 + seat)
             for i in range(n + 1)]
    for i in range(len(cable) - 1):
        B.bar("black", cable[i][0], cable[i][1], cable[i][2] - seat,
              cable[i + 1][0], cable[i + 1][1], cable[i + 1][2] - seat, 10.0)
    ride_actor("station_ziplaunch", s0w[0], s0w[1], s0w[2] + 60.0 + seat, yaw,
               ("WurkRideStation", "type:cable", "ride:" + RIDE_ZIP))
    ride_actor("station_zipland", landw[0], landw[1], landw[2] + 260.0 + seat, yaw,
               ("WurkRideStation", "type:cable", "ride:" + RIDE_ZIP))
    for i, (x, y, z) in enumerate(cable):
        if i < len(cable) - 1:
            nx, ny, nz = cable[i + 1]
            pitch = math.degrees(math.atan2(nz - z, math.hypot(nx - x, ny - y) or 1.0))
        else:
            pitch = 0.0
        ride_actor("trk_%s_%04d" % (RIDE_ZIP, i), x, y, z, yaw,
                   ("WurkRidePoint", "i:%d" % i, "ride:" + RIDE_ZIP), pitch=pitch)
    ride_actor("car_zip_1", cable[0][0], cable[0][1], cable[0][2], yaw,
               ("WurkRideCar", "car:1", "seat:%d" % int(seat), "ride:" + RIDE_ZIP))
    x, y = f.pt((s0[0] + land[0]) / 2.0, (s0[1] + land[1]) / 2.0 + 2500.0)
    sign("sign_zip", "EMBER PLUNGE ZIPLINE", x, y, GROUND_TOP + 500.0, 90.0, 110.0, post=GROUND_TOP)
    log("zipline: launch tower, %d cable points over %.0f m, landing deck, beach bar"
        % (n + 1, math.dist(s0w, landw) / 100.0))
    return True


# ------------------------------------------------------------------ paths, palms, lamps
def path_seg(f, x0, y0, x1, y1, w=400.0):
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 100.0:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    f.obox("concrete", (x0 + x1) / 2.0, (y0 + y1) / 2.0, GROUND_TOP + 13.0,
           ln + w, w, 22.0, dyaw=yaw)
    bump("paths")


def lamp_post(f, lx, ly, with_light=False, key="path"):
    x, y = f.pt(lx, ly)
    f.cyl("steel", lx, ly, GROUND_TOP, GROUND_TOP + 420.0, 22.0)
    f.sphere("led_warm", lx, ly, GROUND_TOP + 470.0, 55.0, shadow=False)
    if with_light:
        light("lamp_%s_%d_%d" % (key, int(lx), int(ly)), x, y, GROUND_TOP + 530.0, 50.0, 1000.0)
    bump("lamp_posts")


def build_paths(f):
    segs = [((10000.0, 43000.0), (10000.0, 14000.0)),
            ((10000.0, 14000.0), (-62000.0, 14000.0)),
            ((-62000.0, 14000.0), (-62000.0, 22000.0)),
            ((10000.0, 14000.0), (35000.0, 14000.0)),
            ((35000.0, 14000.0), (52000.0, 14000.0)),
            ((52000.0, 14000.0), (52000.0, -10500.0)),
            ((52000.0, -10500.0), (38500.0, -10500.0)),
            ((52000.0, -10500.0), (62000.0, -10500.0)),
            ((52000.0, -10500.0), (52000.0, -18000.0)),
            ((52000.0, -18000.0), (60000.0, -18000.0)),
            ((10000.0, 14000.0), (-18000.0, 14000.0)),
            ((-18000.0, 14000.0), (-18500.0, 5500.0)),
            ((0.0, 14000.0), (0.0, -29250.0)),
            ((0.0, -29250.0), (-15500.0, -29250.0)),
            ((62000.0, -10500.0), (72000.0, -10500.0)),
            ((72000.0, -10500.0), (72000.0, -12000.0))]
    for (a, b) in segs:
        if CLEAR.blocked_by(*(f.pt(min(a[0], b[0]) - 500.0, min(a[1], b[1]) - 500.0) +
                              f.pt(max(a[0], b[0]) + 500.0, max(a[1], b[1]) + 500.0)),
                            GROUND_TOP, GROUND_TOP + 200.0) is None:
            path_seg(f, a[0], a[1], b[0], b[1])
        else:
            log("path skipped (blocked): (%.0f, %.0f) -> (%.0f, %.0f)" % (a[0], a[1], b[0], b[1]))
    for i, (lx, ly) in enumerate(((10000.0, 38000.0), (10000.0, 24000.0), (-20000.0, 14000.0),
                                 (-50000.0, 14000.0), (22000.0, 14000.0), (52000.0, 2000.0),
                                 (52000.0, -6000.0), (48000.0, -10500.0), (0.0, 2000.0),
                                 (0.0, -14000.0), (-8000.0, -29250.0))):
        lamp_post(f, lx, ly, with_light=(i % 3 == 0))
    # pier root steps: beach up to the pier deck
    for i in range(3):
        f.box("pier_grey", 10000.0 - 1200.0, 10000.0 + 1200.0,
              48800.0 + i * 400.0, 49200.0 + i * 400.0,
              BEACH_TOP + i * 55.0, BEACH_TOP + 55.0 + i * 55.0)
    log("paths: stone loop, lamp posts, pier steps")


def palm_keepout(lx, ly):
    lx0, lx1, ly0, ly1 = LAGOON
    if lx0 - 3000.0 < lx < lx1 + 3000.0 and ly0 - 3000.0 < ly < ly1 + 3000.0:
        return True
    if math.hypot(lx - VOLCANO[0], ly - VOLCANO[1]) < 18000.0:
        return True
    if -32000.0 < lx < 3000.0 and -45000.0 < ly < -26000.0:
        return True
    if abs(lx - 10000.0) < 3500.0 and ly > 40000.0:
        return True
    for (cx, cy) in ((-62000.0, 22000.0), (62000.0, -18000.0)):
        if abs(lx - cx) < 9500.0 and abs(ly - cy) < 7500.0:
            return True
    return False


def build_vegetation(f):
    rng = random.Random(1189)
    count = 0
    for i in range(46):
        t = i / 45.0
        for (lx, ly) in (((-74000.0 + t * 148000.0, 46000.0), (-74000.0 + t * 148000.0, -46000.0))):
            if not palm_keepout(lx, ly):
                B.mesh(None, REUSE["palm"], *f.pt(lx, ly), BEACH_TOP,
                       rng.uniform(0.0, 360.0), rng.uniform(0.9, 1.2))
                count += 1
    for i in range(26):
        t = i / 25.0
        for (lx, ly) in (((-76000.0, -46000.0 + t * 92000.0), (76000.0, -46000.0 + t * 92000.0))):
            if not palm_keepout(lx, ly):
                B.mesh(None, REUSE["palm"], *f.pt(lx, ly), BEACH_TOP,
                       rng.uniform(0.0, 360.0), rng.uniform(0.9, 1.2))
                count += 1
    inner = 0
    for _ in range(160):
        lx = rng.uniform(-74000.0, 74000.0)
        ly = rng.uniform(-44000.0, 44000.0)
        if palm_keepout(lx, ly):
            continue
        x, y = f.pt(lx, ly)
        B.mesh(None, REUSE["palm"], x, y, GROUND_TOP, rng.uniform(0.0, 360.0), rng.uniform(0.85, 1.1))
        inner += 1
        if inner >= 60:
            break
    for _ in range(120):
        lx = rng.uniform(-74000.0, 74000.0)
        ly = rng.uniform(-44000.0, 44000.0)
        if palm_keepout(lx, ly):
            continue
        x, y = f.pt(lx, ly)
        B.mesh(None, REUSE["shrub"], x, y, GROUND_TOP, rng.uniform(0.0, 360.0), rng.uniform(0.7, 1.0))
        bump("shrubs")
    log("vegetation: %d beach palms, %d interior palms, shrubs" % (count, inner))
    bump("palms", count + inner)


# ------------------------------------------------------------------ spawn + run
def spawn_texts():
    mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(REUSE["text_mat"]):
        mat = unreal.load_asset(REUSE["text_mat"])
    else:
        log("text material %s missing: signs use the default text material" % REUSE["text_mat"])
    for (label, txt, x, y, z, yaw, size, post) in TEXTS:
        if post is not None and z - post > 50.0:
            B.bar("steel", float(x), float(y), float(post), float(x), float(y), float(z) - 20.0, 18.0)
    B.flush()
    for (label, txt, x, y, z, yaw, size, post) in TEXTS:
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=236, b=205, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as ex:  # noqa: BLE001
            log("text %s: alignment not set (%s)" % (label, ex))
        if mat is not None:
            c.set_editor_property("text_material", mat)
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
    log("signs: %d lit invented-name text signs (posts where needed)" % len(TEXTS))


def spawn_lights():
    for (label, x, y, z, inten, radius, rgb) in LIGHTS:
        lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
        lamp.set_actor_label(P + label)
        lamp.set_folder_path(FOLDER + "/Lights")
        c = lamp.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(inten))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color",
                              unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        c.set_editor_property("cast_shadows", False)
    log("lights: %d warm/cool point lights (no shadows)" % len(LIGHTS))


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    load_materials()
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("removed %d old %s* actors (only %s* actors are ever destroyed)" % (removed, P, P))
    if not pick_site():
        raise RuntimeError("no clear ocean site for SUNCREST ISLE; logged blockers above")
    for (x0, x1, y0, y1) in site_rects(ICX, ICY):
        CLEAR.claim(x0, x1, y0, y1, WATER_Z - 3000.0, 9000.0)
    f = Frame(ICX, ICY, 0.0)
    build_landform(f)
    build_lagoon_reef(f)
    build_volcano(f)
    build_pier(f)
    clubs = 0
    clubs += 1 if build_club(f, "coral", "CORAL SANDS", -62000.0, 22000.0, 0.0, "fabric_navy") else 0
    clubs += 1 if build_club(f, "palm", "PALM REEF", 62000.0, -18000.0, 180.0, "fabric_sage") else 0
    waterpark = build_waterpark(f)
    zipline = build_zipline(f)
    build_paths(f)
    build_vegetation(f)
    spawn_texts()
    spawn_lights()
    if clubs < 2:
        log("ERROR: only %d beach club(s) built; row 1189 asks for beach clubs" % clubs)
    if not waterpark:
        log("ERROR: water park blocked; row 1189 asks for a small water park")
    if not zipline:
        log("ERROR: zipline blocked; row 1189 asks for a zipline")
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden; only %s* actors from the previous run removed" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("TISX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
