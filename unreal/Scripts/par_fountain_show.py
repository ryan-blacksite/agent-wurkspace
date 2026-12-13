"""399. par_fountain_show (label prefix pfsx_, folder City/Paradise/FountainShow).

SWARM.md table row 399, Ryan's request word for word:
    "A dancing-fountain lake in front of The Strip (`out_south.py`): rows of jets and underwater
    lights, a viewing promenade with seating and two bars (jets stand still; PC animates later)"

Governing section "Water and Vegas touches (396-405, Dec 13): add-only", in substance: still Ryan's
utopia rule, in new places only; additions only, own prefix and folder; city_clear.Clearance before
every piece, stand on clear.ground(x, y), and where that finds nothing usable skip the spot and log
it; invented names, no people, no real brands, no browns on furniture; never build on Ryan's tower or
inside another job's footprint, skip and log instead; 399 sits in open ground in front of The Strip's
hotels and leaves their doors and drives clear. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

What it builds and where (runtime-checked, nothing guessed in advance): one Bellagio-style
dancing-fountain show lake on the boulevard axis in the open gateway east of The Strip (site centre
found at run time, preferred (1500, -48000): east of the Paseo/tram corridor, west of the bay water,
south of the River Walk site). A raised black-floor basin (46 x 114 m water) with a stone coping ring
and balustrade, 54 nozzles in five rows (a tall centre spine, two leaning arc rows, two bubbler rows,
an outward fan at each end) with foam collars and submerged uplights, cool point lights over the
water; a pale-stone viewing terrace wrapping the basin with a ground-following skirt, benches facing
the water, bistro sets with cream umbrellas, uplit palms in stone planters, lamp posts, catenary bulb
wires, two entry pylons with chase bulbs and the show name; two glass bar pavilions ("THE BLUE HOUR"
north, "LUMEN BAR" south) with lit back bars, counters, stools and warm light. Jets stand still; the
PC animates later. All pieces are instanced engine shapes with existing materials only (verified
under unreal/Content/ on this branch, re-checked at run time before any of this job's old actors are
destroyed, so a missing asset leaves the old build intact).

Safety: the ONLY actors ever destroyed are pfsx_* from a previous run of this script; nothing
existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):
    py "Scripts/par_fountain_show.py"
Log: par_fountain_show.txt next to this script. Never saves. Safe to re-run. Units are cm, z is up.
Model: Muse Spark 1.3
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pfsx_"
FOLDER = "City/Paradise/FountainShow"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path below exists under unreal/Content/.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "glass": [SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "screen": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
}

SHOW_NAME = "AQUA LUMIERE"
BAR_NAMES = ("THE BLUE HOUR", "LUMEN BAR")   # north bar, south bar on the west terrace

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

RIM = 150.0            # the lake plinth runs this far past the basin walls on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)

# Hard exclusion rectangles (x0, x1, y0, y1): a candidate site overlapping one is refused, even when
# Clearance sees nothing there (the tram and the River Walk may not be built yet at run time).
TRAM_CORRIDOR = (-5330.0, -3330.0, -72000.0, 61500.0)   # the Paseo tram guideway, stations and columns
RW_SITE = (-3290.0, 20000.0, -40000.0, -12400.0)        # district_plan.RW_SITE


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, n) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "bulb", "uplight")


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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx east, ly north, z up from oz. Parts take z0..z1 (bottom and top)."""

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


# ------------------------------------------------------------------ ground and spot checks
def rects_overlap(a, b):
    """True when plan rectangles (x0, x1, y0, y1) overlap."""
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def sample_ground(clear, cx, cy, w, d, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample
    has no ground (traces start at z 20000, just above any roof nearby, never from the sky)."""
    zs = []
    for i in range(n):
        for j in range(n):
            z = clear.ground(cx + (i / (n - 1.0) - 0.5) * w, cy + (j / (n - 1.0) - 0.5) * d, 20000.0)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def place_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot whose hx x hy footprint stands h tall there, else None (logged, no
    claim: the site was group-checked clear first, and fixed layout gaps keep our own pieces apart)."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy, 20000.0)
    if z is None:
        log(f"skip {what}: no ground")
        SKIPPED.append(f"{what}: no ground")
        return None
    if not clear.is_clear(wx - hx, wx + hx, wy - hy, wy + hy, z - 10.0, z + h, margin=10.0, what=what):
        SKIPPED.append(f"{what}: blocked")
        return None
    return z


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def bench(f, lx, ly, z0, yaw):
    """A stone park bench, 1.8 m: three seat slats, two back slats, dark end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "stone_white", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "stone_white", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a pole, a warm lantern and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round stone cafe table with chairs facing it and a square cream market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A slim ringed palm with a slight lean and a full crown of drooping fronds, an uplight at its foot.
    light is False or the unique label for its warm point light."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            label = light if isinstance(light, str) else "palm_light"
            f.light(label, lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def palm_planter(tf, rng, lx, ly, z0, h, light=False):
    """A square stone planter (base, body, lip, soil) with a palm in it. z0 is the terrace top."""
    tf.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, 216.0, 216.0)
    tf.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 88.0, 200.0, 200.0)
    tf.box("planter_lip", "planter", lx, ly, z0 + 88.0, z0 + 100.0, 212.0, 212.0)
    tf.box("planter_soil", "soil", lx, ly, z0 + 92.0, z0 + 96.0, 190.0, 190.0)
    pf = tf.sub(lx, ly, yaw=0.0, z=z0 + 96.0)
    palm(pf, rng, 0.0, 0.0, 0.0, h, uplight=True,
         light=(f"terrace_palm_light_{lx:.0f}_{ly:.0f}" if light else False))
    bump("planters")


def topiary(f, lx, ly, z0, kind=0):
    """A carved stone planter with a clipped leaf topiary: a ball, a cone or a two-ball stack."""
    f.box("topiary_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, 96.0, 96.0)
    f.box("topiary_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0, 80.0, 80.0)
    f.box("topiary_lip", "planter", lx, ly, z0 + 72.0, z0 + 82.0, 92.0, 92.0)
    f.box("topiary_soil", "soil", lx, ly, z0 + 76.0, z0 + 80.0, 76.0, 76.0)
    top = z0 + 80.0
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0, 50.0, 50.0, 50.0)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0, 42.0)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0, 34.0, 34.0, 34.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0, 26.0, 26.0, 26.0)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def low_balustrade(f, u0, u1, x, z, h=90.0, mk="stone_trim"):
    """A low stone balustrade along a frame's y from u0 to u1 at local x: plinth, balusters, piers, coping."""
    w = u1 - u0
    f.box("bal_base", mk, x, (u0 + u1) / 2.0, z, z + 14.0, 30.0, w)
    f.box("bal_coping", mk, x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 36.0, w)
    n = int(w / 18.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 12 == 0:
            f.box("bal_pier", mk, x, y, z + 14.0, z + h - 12.0, 30.0, 30.0)
        else:
            f.cyl("baluster", mk, x, y, z + 14.0, z + h - 12.0, 4.8)
    bump("balustrade runs")


# ------------------------------------------------------------------ the show lake
WATER_W = 4600.0     # water sheet, x (the lake's long axis runs north-south, facing the Strip)
WATER_D = 11400.0    # water sheet, y
LAKE_W = WATER_W + 300.0    # basin outer walls (rim walls 150 each side)
LAKE_D = WATER_D + 300.0


def jet_column(f, lx, ly, h, r=4.5, pitch=0.0, roll=0.0):
    """One leaning show jet rising from the water: a dark nozzle, two stacked water columns (the upper
    wider, like a spray head opening) and a foam collar at the waterline. pitch leans the top toward
    +x, positive roll toward -y; the column base stays on the nozzle by recentring each segment."""
    sp, sr = math.sin(math.radians(pitch)), math.sin(math.radians(roll))
    wt = 68.0                                   # water top above the lake base
    f.cyl("lake_nozzle", "black", lx, ly, 42.0, 74.0, 7.0)
    t1, t2 = 0.30 * h, 0.78 * h                 # centres of the lower and upper column along the jet
    x1, y1 = f.world(lx + sp * t1, ly - sr * t1)
    x2, y2 = f.world(lx + sp * t2, ly - sr * t2)
    f.b.cyl("lake_jet", "jet", x1, y1, f.oz + wt + t1, 0.60 * h, r, f.yaw, pitch, roll)
    f.b.cyl("lake_jet", "jet", x2, y2, f.oz + wt + t2, 0.46 * h, r * 1.9, f.yaw, pitch, roll)
    f.ell("lake_foam", "jet", lx + sp * 30.0, ly - sr * 30.0, wt + 2.0, 30.0, 30.0, 8.0)
    bump("fountain jets")


def build_lake(b, lf, lake_mn):
    """The basin on its plinth: stone walls, a black floor, still water, a coping ring, a balustrade,
    five rows of jets with foam collars and submerged uplights, cool light over the water."""
    w, d = LAKE_W + 2 * RIM, LAKE_D + 2 * RIM
    base = lf.oz
    z_plinth = lake_mn - PLINTH_BELOW - base
    lf.box("lake_plinth", "plinth", 0.0, 0.0, z_plinth, -6.0, w, d)
    lf.box("lake_plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)
    hw, hd = LAKE_W / 2.0, LAKE_D / 2.0
    for sx in (-1.0, 1.0):                      # basin outer walls, east and west
        lf.box("lake_wall", "stone_trim", sx * (hw - 75.0), 0.0, -6.0, 46.0, 150.0, LAKE_D)
    for sy in (-1.0, 1.0):                      # north and south walls, sunk 2 cm into the side walls
        lf.box("lake_wall", "stone_trim", 0.0, sy * (hd - 75.0), -6.0, 46.0, LAKE_W - 300.0 + 4.0, 150.0)
    lf.box("lake_floor", "black_marble", 0.0, 0.0, 40.0, 44.0, WATER_W + 4.0, WATER_D + 4.0)
    lf.box("lake_water", "water", 0.0, 0.0, 66.0, 68.0, WATER_W + 4.0, WATER_D + 4.0)
    for sx in (-1.0, 1.0):                      # coping ring on the walls
        lf.box("lake_coping", "stone_trim", sx * (hw - 75.0), 0.0, 40.0, 98.0, 150.0, LAKE_D)
    for sy in (-1.0, 1.0):
        lf.box("lake_coping", "stone_trim", 0.0, sy * (hd - 75.0), 40.0, 98.0, LAKE_W - 300.0 + 4.0, 150.0)
    wx = hw - 75.0                              # balustrade on the coping: long sides full, short sides inset
    low_balustrade(lf, -hd + 75.0, hd - 75.0, -wx, 98.0)
    low_balustrade(lf, -hd + 75.0, hd - 75.0, wx, 98.0)
    nlf = lf.sub(0.0, 0.0, 90.0)                # short sides run along x: same builder, turned frame
    low_balustrade(nlf, -hw + 111.0, hw - 111.0, hd - 75.0, 98.0)
    low_balustrade(nlf, -hw + 111.0, hw - 111.0, -(hd - 75.0), 98.0)
    bump("lake basins")
    # centre spine: tall vertical shooters, tallest in the middle
    spine_h = [900.0, 1100.0, 1300.0, 1450.0, 1450.0, 1300.0, 1100.0, 900.0]
    for i, h in enumerate(spine_h):
        y = -4900.0 + i * 1400.0
        jet_column(lf, 0.0, y, h, r=5.5)
        lf.cyl("lake_uplight", "uplight", 60.0, y, 44.0, 46.0, 12.0)
    # arc rows: lean outward, a frozen curtain of water
    arc_h = [700.0, 800.0, 900.0, 1000.0, 1000.0, 900.0, 800.0, 700.0]
    for i, h in enumerate(arc_h):
        y = -4900.0 + i * 1400.0
        jet_column(lf, 1200.0, y, h, r=4.0, pitch=14.0)
        jet_column(lf, -1200.0, y, h, r=4.0, pitch=-14.0)
        if i % 2 == 0:
            lf.cyl("lake_uplight", "uplight", 1260.0, y, 44.0, 46.0, 12.0)
            lf.cyl("lake_uplight", "uplight", -1260.0, y, 44.0, 46.0, 12.0)
    # bubbler rows: low foam domes along the outer edges
    for i in range(10):
        y = -4950.0 + i * 1100.0
        h = 380.0 if i % 2 == 0 else 260.0
        jet_column(lf, 1900.0, y, h, r=6.0)
        jet_column(lf, -1900.0, y, h, r=6.0)
        if i % 3 == 0:
            lf.cyl("lake_uplight", "uplight", 1960.0, y, 44.0, 46.0, 12.0)
            lf.cyl("lake_uplight", "uplight", -1960.0, y, 44.0, 46.0, 12.0)
    # end fans: five jets at each short end leaning outward, edges highest
    for sy in (1.0, -1.0):
        for k in range(5):
            x = -1600.0 + k * 800.0
            jet_column(lf, x, sy * 5200.0, 600.0 + 100.0 * abs(k - 2), r=4.5, roll=-sy * (10.0 + 5.0 * abs(k - 2)))
    # cool light pooled on the water (no shadows)
    for i in range(6):
        lf.light(f"water_light_{i}", 0.0, -4500.0 + i * 1800.0, 300.0, 1200.0, 2400.0, (215, 230, 255))


# ------------------------------------------------------------------ terrace, bars, dressing
TERRACE_W = 1600.0   # west terrace depth (holds the bars and the main viewing line)
TERRACE_E = 1000.0   # east terrace depth
TERRACE_NS = 1000.0  # north/south terrace depth
SITE_HX = 4400.0     # half extents of the checked site rectangle (lake, terraces, bars, pylons)
SITE_HY = 7200.0


def pave_terrace(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Pale stone paving tiles over a site-frame rectangle, each tilted to the ground under it and
    sunk to stay closed (check-only per tile: the site was group-checked clear first)."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                   ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = clear.ground(wx, wy, 20000.0)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            if clear.blocked_by(wx - tx / 2.0, wx + tx / 2.0, wy - ty / 2.0, wy + ty / 2.0,
                                pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0) is not None:
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            b.box("terrace_pave", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("terrace paving tiles", n)
    return n


def skirt_line(b, clear, f, x0, y0, x1, y1):
    """A stone curb wall along the terrace outer edge, per 300 cm segment from under the ground to a
    lip above the paving (inside the group-checked site, heights traced per segment)."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(round(length / 300.0)))
    for i in range(n):
        t = (i + 0.5) / n
        lx, ly = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy, 20000.0)
        if gz is None:
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = length / n
        b.box("terrace_skirt", "plinth", wx, wy, gz - 11.0, seg + 2.0, 40.0, 38.0, yaw=yaw)
        bump("terrace skirt segments")


def string_span(b, f, x0, y0, z0a, x1, y1, z0b, bulbs="bulb"):
    """A catenary bulb wire between two pole tops (each end at its own pole's height): five sagging
    dark segments, warm bulbs hung under the wire points."""
    pts = []
    for k in range(6):
        t = k / 5.0
        sag = math.sin(math.pi * t) * 45.0
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0a + (z0b - z0a) * t - sag))
    for k in range(5):
        ax, ay, az = pts[k]
        cx, cy, cz = pts[k + 1]
        mx, my, mz = (ax + cx) / 2.0, (ay + cy) / 2.0, (az + cz) / 2.0
        ln = math.sqrt((cx - ax) ** 2 + (cy - ay) ** 2 + (cz - az) ** 2)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(cy - ay, cx - ax))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, (cz - az) / ln))))
        wx0, wy0 = f.world(mx, my)
        b.cyl("fest_wire", "black", wx0, wy0, f.oz + mz, ln, 1.2, yaw=f.yaw + yaw, pitch=pitch)
        if k < 5:
            wx1, wy1 = f.world(cx, cy)
            b.ell("fest_bulb", bulbs, wx1, wy1, f.oz + cz - 8.0, 5.0, 5.0, 5.0)
    bump("string light spans")


def build_bar(b, clear, f, rng, name, side, idx):
    """One glass bar pavilion on the west terrace: a stone pad and plinth, a lit back bar with bottle
    shelves, a counter with stools, glass side walls, a roof slab with a glowing name band, warm light."""
    lx, ly = -3400.0, side * 5400.0
    wx, wy = f.world(lx, ly)
    zs = [clear.ground(wx + dx, wy + dy, 20000.0) for dx in (-700.0, 700.0) for dy in (-450.0, 450.0)]
    if any(z is None for z in zs):
        log(f"skip bar {name}: no ground under the pad")
        SKIPPED.append(f"bar {name}: no ground")
        return
    base = max(zs) + Z_STEP
    bf = Frame(b, wx, wy, base, 0.0)
    w, d = 1400.0 + 2 * RIM, 900.0 + 2 * RIM
    bf.box("bar_plinth", "plinth", 0.0, 0.0, min(zs) - PLINTH_BELOW - base, -6.0, w, d)
    bf.box("bar_plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)
    bf.box("bar_floor", "interior_floor", 0.0, 0.0, 0.5, 10.0, 1400.0, 900.0)
    bf.box("bar_back", "interior_warm", -640.0, 0.0, 10.0, 300.0, 20.0, 900.0)   # lit back wall
    for sz in (110.0, 180.0, 250.0):                                            # bottle shelves
        bf.box("bar_shelf", "dark_metal", -610.0, 0.0, sz - 4.0, sz, 30.0, 860.0)
        for k in range(8):
            for m, mk in (("bar_bottle_a", "screen"), ("bar_bottle_b", "bulb")):
                bf.box(m, mk, -610.0, -350.0 + k * 100.0 + (15.0 if m == "bar_bottle_b" else 0.0),
                       sz, sz + 30.0, 12.0, 12.0)
    bf.box("bar_counter_top", "table_top", -300.0, 0.0, 102.0, 110.0, 120.0, 760.0)
    bf.box("bar_counter", "black", -300.0, 0.0, 10.0, 102.0, 100.0, 740.0)
    bf.box("bar_footrail", "brass", -230.0, 0.0, 22.0, 26.0, 6.0, 700.0)
    for k in range(5):                                                          # stools face the counter (west)
        sy = -280.0 + k * 140.0
        bf.cyl("bar_stool_seat", "chair", -120.0, sy, 70.0, 78.0, 22.0)
        bf.cyl("bar_stool_stem", "black", -120.0, sy, 10.0, 70.0, 3.0)
        bf.cyl("bar_stool_foot", "black", -120.0, sy, 10.0, 14.0, 18.0)
    for sy in (-450.0, 450.0):                                                  # glass side walls in dark frames
        bf.box("bar_glass", "shop_glass", 0.0, sy, 10.0, 300.0, 1300.0, 8.0)
        for k in range(7):
            bf.box("bar_mullion", "black", -600.0 + k * 200.0, sy, 10.0, 300.0, 10.0, 10.0)
        bf.box("bar_beam", "black", 0.0, sy, 292.0, 308.0, 1340.0, 16.0)
    bf.box("bar_roof", "concrete", 0.0, 0.0, 320.0, 345.0, 1500.0, 1000.0)
    bf.box("bar_skylight", "glass", 0.0, 0.0, 345.0, 349.0, 800.0, 500.0)        # glass roof light
    for sy in (-260.0, 260.0):
        bf.box("bar_skylight_curb", "black", 0.0, sy, 343.0, 353.0, 840.0, 20.0)
    for sx in (-410.0, 410.0):
        bf.box("bar_skylight_curb", "black", sx, 0.0, 343.0, 353.0, 20.0, 500.0)
    bf.box("bar_soffit", "soffit_glow", 0.0, 0.0, 310.0, 318.0, 1300.0, 800.0)   # warm ceiling under the roof
    bf.box("bar_fascia", "sign_glow", 752.0, 0.0, 300.0, 320.0, 4.0, 960.0)      # glowing band, faces the lake
    bf.box("bar_sign", "black", 700.0, 0.0, 236.0, 322.0, 30.0, 900.0)          # hanging name panel under the roof
    bf.text(f"bar_name_{idx}", name, 718.0, 0.0, 278.0, 55.0, (255, 246, 230), yaw=0.0)
    bf.box("bar_menu", "screen", -100.0, 460.0, 120.0, 200.0, 200.0, 6.0)        # menu board, mounted off the glass
    bf.box("bar_menu_frame", "black", -100.0, 457.0, 112.0, 208.0, 214.0, 4.0)
    bf.light(f"bar_light_{idx}_a", -300.0, -200.0, 280.0, 800.0, 900.0, (255, 214, 170))
    bf.light(f"bar_light_{idx}_b", -300.0, 200.0, 280.0, 800.0, 900.0, (255, 214, 170))
    bump("bars")


def build_pylon(b, clear, f, side, idx):
    """One show entry pylon at a west terrace corner: a white tower with chase-bulb strips, a glowing
    screen and the show name on both faces, topiary flanking it."""
    lx, ly = -3900.0, side * 6500.0
    wx, wy = f.world(lx, ly)
    gz = clear.ground(wx, wy, 20000.0)
    if gz is None:
        log(f"skip entry pylon {idx}: no ground")
        SKIPPED.append(f"entry pylon {idx}: no ground")
        return None
    pf = Frame(b, wx, wy, gz, 0.0)
    pf.box("pylon_base", "plinth", 0.0, 0.0, -102.0, -2.0, 500.0, 500.0)
    pf.box("pylon_base_cap", "plinth_cap", 0.0, 0.0, -2.0, 4.0, 508.0, 508.0)
    pf.box("pylon_tower", "stone_white", 0.0, 0.0, 4.0, 860.0, 120.0, 120.0)
    pf.box("pylon_crown", "dark_metal", 0.0, 0.0, 860.0, 900.0, 150.0, 150.0)
    for face, fx in ((0.0, 62.0), (180.0, -62.0)):                              # chase-bulb strips, both faces
        for k in range(10):                                                       # stay below the screen (starts at 700)
            mk = "bulb" if (k + idx) % 2 == 0 else "sign_glow"
            pf.boxc(f"pylon_chase_{idx}", mk, fx, 0.0, 130.0 + k * 58.0, 14.0, 14.0, 14.0, yaw=face)
    for face, fx in ((0.0, 64.0), (180.0, -64.0)):                              # screen + name, both faces
        pf.box(f"pylon_screen_{idx}", "screen", fx, 0.0, 700.0, 830.0, 6.0, 340.0, yaw=face)
    for side, fy in ((90.0, 61.0), (-90.0, -61.0)):                              # lit slots on the side faces
        pf.box(f"pylon_slot_{idx}", "window_lit", 0.0, fy, 180.0, 640.0, 60.0, 4.0, yaw=side)
    pf.text(f"pylon_name_{idx}_e", SHOW_NAME, 70.0, 0.0, 765.0, 45.0, (230, 242, 255), yaw=0.0)
    pf.text(f"pylon_name_{idx}_w", SHOW_NAME, -70.0, 0.0, 765.0, 45.0, (230, 242, 255), yaw=180.0)
    bump("entry pylons")
    return gz


def build_site(b, clear, rng, f, site):
    """Everything inside the group-checked site rectangle. Lake on its levelled plinth; terraces,
    skirt, bars, pylons and dressing traced to the ground per piece."""
    cx, cy = site["cx"], site["cy"]
    # lake base from the ground under the basin footprint alone
    gs = sample_ground(clear, cx, cy, LAKE_W + 2 * RIM, LAKE_D + 2 * RIM)
    if gs is None:
        log("build_site: no ground under the basin; nothing built")
        return False
    lake_mn, lake_mx = gs
    lf = Frame(b, cx, cy, lake_mx + Z_STEP, 0.0)
    build_lake(b, lf, lake_mn)
    hw, hd = LAKE_W / 2.0, LAKE_D / 2.0
    # viewing terraces round the basin (west deep enough for the bars; no two rects share ground)
    pave_terrace(b, clear, f, -hw - RIM - TERRACE_W, -hw - RIM, -hd - RIM - TERRACE_NS, hd + RIM + TERRACE_NS)
    pave_terrace(b, clear, f, hw + RIM, hw + RIM + TERRACE_E, -hd - RIM - TERRACE_NS, hd + RIM + TERRACE_NS)
    pave_terrace(b, clear, f, -hw - RIM, hw + RIM, hd + RIM, hd + RIM + TERRACE_NS, mk="pavers_light")
    pave_terrace(b, clear, f, -hw - RIM, hw + RIM, -hd - RIM - TERRACE_NS, -hd - RIM, mk="pavers_light")
    # ground-following skirt round the terrace outer edge
    xw, xe = -hw - RIM - TERRACE_W, hw + RIM + TERRACE_E
    yn, ys = hd + RIM + TERRACE_NS, -hd - RIM - TERRACE_NS
    skirt_line(b, clear, f, xw, ys, xw, yn)
    skirt_line(b, clear, f, xe, ys, xe, yn)
    skirt_line(b, clear, f, xw + 20.0, yn, xe - 20.0, yn)
    skirt_line(b, clear, f, xw + 20.0, ys, xe - 20.0, ys)
    # two bars on the west terrace
    for idx, (name, side) in enumerate(zip(BAR_NAMES, (1.0, -1.0))):
        build_bar(b, clear, f, rng, name, side, idx)
    # entry pylons at the west corners, topiary flanking them
    for idx, side in enumerate((1.0, -1.0)):
        gz = build_pylon(b, clear, f, side, idx)
        if gz is not None:
            for dy in (-260.0, 260.0):
                z = place_ok(clear, f, -3520.0, side * 6500.0 + dy, 60.0, 60.0, 260.0,
                             f"pylon topiary {idx}")
                if z is not None:
                    topiary(Frame(b, *f.world(-3520.0, side * 6500.0 + dy), z, 0.0), 0.0, 0.0, 0.0,
                            kind=idx % 3)
    # benches facing the water (west faces east, east faces west, north faces south, south faces north)
    for y in (-6000.0, -4800.0, -3600.0, -2400.0, -1200.0, 0.0, 1200.0, 2400.0, 3600.0, 4800.0, 6000.0):
        if abs(abs(y) - 5400.0) < 1000.0:
            continue                                    # keep the bar fronts clear
        z = place_ok(clear, f, -3050.0, y, 100.0, 110.0, 120.0, f"west bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(-3050.0, y), z, 0.0), 0.0, 0.0, 0.0, 180.0)
        z = place_ok(clear, f, 3050.0, y, 100.0, 110.0, 120.0, f"east bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(3050.0, y), z, 0.0), 0.0, 0.0, 0.0, 0.0)
    for x in (-3300.0, -2000.0, -700.0, 700.0, 2000.0, 3300.0):
        z = place_ok(clear, f, x, 6480.0, 110.0, 100.0, 120.0, f"north bench {x:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(x, 6480.0), z, 0.0), 0.0, 0.0, 0.0, 90.0)
        z = place_ok(clear, f, x, -6480.0, 110.0, 100.0, 120.0, f"south bench {x:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(x, -6480.0), z, 0.0), 0.0, 0.0, 0.0, -90.0)
    # bistro sets with cream umbrellas: a quiet row on the east terrace, two by each bar
    for y in (-4200.0, -1800.0, 1800.0, 4200.0):
        z = place_ok(clear, f, 3100.0, y, 160.0, 160.0, 300.0, f"east bistro {y:.0f}")
        if z is not None:
            bistro_set(Frame(b, *f.world(3100.0, y), z, 0.0), rng, 0.0, 0.0, 0.0)
    for side in (1.0, -1.0):
        for y in (side * 4400.0, side * 6400.0):
            z = place_ok(clear, f, -3400.0, y, 160.0, 160.0, 300.0, f"bar bistro {y:.0f}")
            if z is not None:
                bistro_set(Frame(b, *f.world(-3400.0, y), z, 0.0), rng, 0.0, 0.0, 0.0)
    # uplit palms in stone planters along the terrace outer edge
    palm_spots = ([(-4000.0, y) for y in (-2700.0, -900.0, 900.0, 2700.0)]
                  + [(3100.0, y) for y in (-2700.0, -900.0, 900.0, 2700.0)]
                  + [(x, 6780.0) for x in (-3400.0, -1700.0, 0.0, 1700.0, 3400.0)]
                  + [(x, -6780.0) for x in (-3400.0, -1700.0, 0.0, 1700.0, 3400.0)])
    for i, (lx, ly) in enumerate(palm_spots):
        z = place_ok(clear, f, lx, ly, 120.0, 120.0, 1100.0, f"terrace palm {i}")
        if z is not None:
            palm_planter(Frame(b, *f.world(lx, ly), z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(700.0, 900.0), light=(i % 3 == 0))
    # lamp posts between the palms; every third carries a warm light
    lamp_spots = ([(-4000.0, y) for y in (-3600.0, -1800.0, 0.0, 1800.0, 3600.0)]
                  + [(2800.0, y) for y in (-3600.0, -1800.0, 0.0, 1800.0, 3600.0)])
    for i, (lx, ly) in enumerate(lamp_spots):
        z = place_ok(clear, f, lx, ly, 40.0, 40.0, 500.0, f"terrace lamp {i}")
        if z is not None:
            lf2 = Frame(b, *f.world(lx, ly), z, 0.0)
            lamp_post(lf2, 0.0, 0.0, 0.0)
            if i % 3 == 0:
                lf2.light(f"terrace_light_{i}", 0.0, 0.0, 430.0, 900.0, 900.0, (255, 214, 170))
    # planter beds beside each bar
    for side in (1.0, -1.0):
        for y in (side * 4730.0, side * 6070.0):
            z = place_ok(clear, f, -3400.0, y, 170.0, 60.0, 140.0, f"bar bed {y:.0f}")
            if z is not None:
                planter_bed(Frame(b, *f.world(-3400.0, y), z, 0.0), rng, 0.0, 0.0, 0.0, 300.0, 80.0)
    # catenary bulb wires over the west promenade and the north/south terraces
    for k, y in enumerate((-6300.0, -4500.0, -2700.0, -900.0, 900.0, 2700.0, 4500.0, 6300.0)):
        pz = {}
        for px in (-4100.0, -2700.0):
            z = place_ok(clear, f, px, y, 30.0, 30.0, 620.0, f"fest pole west {k}")
            if z is None:
                break
            pz[px] = z
        else:
            for px, z in pz.items():
                pole = Frame(b, *f.world(px, y), z, 0.0)
                pole.cyl("fest_pole", "steel", 0.0, 0.0, -2.0, 558.0, 5.0)
                pole.cyl("fest_pole_base", "black", 0.0, 0.0, -2.0, 30.0, 12.0)
            string_span(b, f, -4100.0, y, pz[-4100.0] + 550.0, -2700.0, y, pz[-2700.0] + 550.0)
            bump("string light poles", 2)
    for side, yy in ((1.0, 6480.0), (-1.0, -6480.0)):
        for k, x in enumerate((-3400.0, -1700.0, 0.0, 1700.0, 3400.0)):
            pz = {}
            for py in (yy - 390.0, yy + 390.0):
                z = place_ok(clear, f, x, py, 30.0, 30.0, 620.0, f"fest pole {k}")
                if z is None:
                    break
                pz[py] = z
            else:
                for py, z in pz.items():
                    pole = Frame(b, *f.world(x, py), z, 0.0)
                    pole.cyl("fest_pole", "steel", 0.0, 0.0, -2.0, 558.0, 5.0)
                    pole.cyl("fest_pole_base", "black", 0.0, 0.0, -2.0, 30.0, 12.0)
                string_span(b, f, x, yy - 390.0, pz[yy - 390.0] + 550.0, x, yy + 390.0, pz[yy + 390.0] + 550.0)
                bump("string light poles", 2)
    log(f"show lake built: basin {LAKE_W / 100:.0f}x{LAKE_D / 100:.0f} m, "
        f"{COUNT.get('fountain jets', 0)} jets, {COUNT.get('benches', 0)} benches, "
        f"{COUNT.get('cafe tables', 0)} bistro sets, {COUNT.get('palms', 0)} palms, "
        f"{COUNT.get('bars', 0)} bars, {COUNT.get('entry pylons', 0)} pylons; "
        f"hotel doors and drives untouched (site sits {abs(cx - -7330.0) / 100:.0f} m east of the Strip blocks)")
    return True


# ------------------------------------------------------------------ site search and run
CANDIDATES = [(1500.0, -48000.0), (1500.0, -56000.0), (1500.0, -61000.0)]


def candidate_ok(clear, cx, cy):
    """The first candidate whose whole site rectangle is clear of everything (group check), stands on
    ground varying by no more than OP.SLOPE_BUILD, and touches none of the hard exclusions."""
    x0, x1, y0, y1 = cx - SITE_HX, cx + SITE_HX, cy - SITE_HY, cy + SITE_HY
    site = (x0, x1, y0, y1)
    if rects_overlap(site, TRAM_CORRIDOR):
        return None, "tram corridor"
    if rects_overlap(site, RW_SITE):
        return None, "River Walk site"
    gs = sample_ground(clear, cx, cy, 2 * SITE_HX, 2 * SITE_HY)
    if gs is None:
        return None, "no ground"
    mn, mx = gs
    if mx - mn > OP.SLOPE_BUILD:
        return None, f"ground varies {mx - mn:.0f} cm"
    base = mx + Z_STEP
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 1700.0)
    if why is not None:
        return None, f"blocked by {why}"
    return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base}, None


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(OP.seed("par_fountain_show"))
    site = None
    for cx, cy in CANDIDATES:
        site, why = candidate_ok(clear, cx, cy)
        if site is not None:
            log(f"site: centre ({cx:.0f}, {cy:.0f}), ground {site['mn']:.0f}..{site['mx']:.0f}, base {site['base']:.0f}")
            break
        log(f"site candidate ({cx:.0f}, {cy:.0f}) refused: {why}; next")
        SKIPPED.append(f"candidate ({cx:.0f}, {cy:.0f}): {why}")
    if site is None:
        log("NO SITE: no candidate passed every check; nothing built")
        return
    b = Batch()
    f = Frame(b, site["cx"], site["cy"], 0.0, 0.0)
    if not build_site(b, clear, rng, f, site):
        log("build_site failed; nothing kept")
        return
    clear.claim(site["cx"] - SITE_HX, site["cx"] + SITE_HX, site["cy"] - SITE_HY, site["cy"] + SITE_HY,
                site["mn"] - PLINTH_BELOW, site["base"] + 1700.0)
    b.flush()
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
