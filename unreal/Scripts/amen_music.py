"""amen_music: Apartment amenities (add-only) for the Music Row lofts, ring 3 west (job 363).

SWARM.md job table, row 363, word for word:
"| 363 | `amen_music` | Apartment amenities (add-only): Music Row lofts: rooftop pools with stage decks and
lounge seating, a hot tub terrace with a view of the concert hall | `ammux_` | `City/Amenities/Music` |
196 (PC order) | open |"

Ryan (Dec 13, apartments, word for word): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water
parks (that the user can actually go on). all the ridiculous amenities of the top societies in the
world. And everything beautiful! LFG"

Governing rules (SWARM.md "Apartment amenities (290-299, 360-368)" plus the hangout-layer rules they
inherit): additions only, destroy only the own prefix first, `city_clear.Clearance` before every piece,
no people, no real brands, invented names, logs, self-review passes, no final pass. Water that reads as
water (the city water material, stone pool edges, steps and ledges under the surface, wet-edge
darkening, never water hidden inside a solid deck). Rooftop pools only on flat free roofs at least
15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m from rooftop plant, cranes, helipads and
hatches, never on Ryan's tower. Every slide would need a Rides json; this job builds no slides.

What it builds (label prefix ammux_, folder City/Amenities/Music; engine shapes and existing
materials and meshes only, nothing new, nothing hidden, nothing removed except ammux_* from a
previous run):
on the Music Row loft block that job 196 (`r3_music.py`, prefix musx_) actually put in the level,
found at run time by reading its instance transforms (never guessed from the plan):
  1. a rooftop pool venue on the loft's flat roof: a raised paver deck with a granite border, an
     infinity pool (stone basin, pale floor with a piano-key mosaic, submerged steps and a bench
     ledge under the city's water material, a wet-edge band, a full glass edge with a brass cap,
     a ladder, underwater lights), a stage deck with a full backline (drum riser and kit, grand
     piano, amp stacks, mic stands, monitors, a lighting truss with par cans, a slatted acoustic
     back wall and a lit stage sign), a lit dance floor, a poolside bar with a back-bar of lit
     bottles, a lounge set, sun loungers and umbrellas, a cabana daybed, palms in planters, festoon
     strings, lanterns and a lit invented-name entry blade.
  2. a hot tub terrace on the roof side that faces the concert hall: a paver deck with a privacy
     screen, a round stone hot tub (visible water, coping ring, submerged bench, steps, jets, a
     handrail), two tub chairs, a daybed, a champagne table, a planter, a lantern and a brass view
     marker naming the hall and its distance.
The loft roof is a flat 26.8 m x 40.8 m expanse round its penthouse crown and vents; the 15 m x 15 m
roof rule is met by the roof, and every venue module is a smaller footprint inside a free strip of it,
checked flat and clear. A place that finds no flat clear field logs why and is skipped.

Run in the live editor (PC session only, after job 196 r3_music):
    py "Scripts/amen_music.py"
Log: amen_music.txt next to this script. Safe to re-run (destroys only ammux_* first).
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
PL = "/Game/City/Plazas/"
RO = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
TR = "/Game/City/Traffic/"

# Existing materials only, first choice first. Every path below was checked under unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_dark": [SF + "MI_SF_BlackStone", PL + "M_PLZ_StoneDark"],
    "granite": [RB + "M_RB_PathGranite", PL + "M_PLZ_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", SF + "MI_SF_Paving"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "wet_edge": [PL + "M_PLZ_StoneDark", PL + "M_PLZ_Concrete"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "shrub": [LX + "MI_Lifex_Leaf_shrub_a", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "amber": [LX + "M_Lifex_BulbAmber"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
    "backbar": [SF + "MI_SF_Panel_restaurant"],
    "bottle": [SF + "MI_SF_Bottle"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "stage": [RO + "M_Roof_Black", LX + "M_Lifex_Black"],
    "stage_top": [RO + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "speaker": [SF + "MI_SF_Black", LX + "M_Lifex_Black"],
    "grille": [SF + "MI_SF_ClothA", SF + "MI_SF_Black"],
    "paint_red": [TR + "M_Traf_Paint_red"],
    "paint_white": [TR + "M_Traf_Paint_perla"],
}

# Invented names only (never a real business, act or brand).
POOL_NAME = "UPPER REGISTER"
STAGE_NAME = "SKYLINE SESSIONS"
BAR_NAME = "ALTITUDE"
TUB_NAME = "THE VANTAGE"

# Existing project meshes (already in unreal/Content): the real 9.5 m palm and the 1 m shrub.
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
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
        for path in paths:
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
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


def _new_ism_actor():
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    return a, comp


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a, comp = _new_ism_actor()
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    # Map Check: flag ISM use on every base material (ours and a reused mesh's own)
    try:
        for m_ in comp.get_materials():
            if m_ is None:
                continue
            base = m_.get_base_material() if hasattr(m_, "get_base_material") else None
            if base is None or base.get_path_name() in _flagged:
                continue
            _flagged.add(base.get_path_name())
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage not flagged: {e}")
    comp.set_editor_property("cast_shadow", bool(shadow))
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "amber", "lantern", "water", "jet", "glass", "bottle", "neon", "backbar")


class Batch:
    """Queues instances by (part label, mesh, material key), the real-mesh props, the text signs and the
    lights that go with them. flush() makes one ISM actor per queue. A venue builds into its own Batch,
    merged only if it succeeds, so a failed venue leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.meshes = {}         # (label, mesh path) -> [transforms] for existing project meshes, own materials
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

    def mesh(self, label, mesh, x, y, z, yaw=0.0, s=1.0):
        """An existing project mesh placed with its own materials (palms, shrubs): one ISM per mesh and label."""
        self.meshes.setdefault((label, mesh), []).append(xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for k, ts in other.meshes.items():
            self.meshes.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for (label, mesh), ts in sorted(self.meshes.items()):
            ism_actor(label, mesh, None, ts, shadow=True)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q) + len(self.meshes)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} lights")
        self.q, self.meshes, self.texts, self.lights = {}, {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its readable side's normal)."""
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

    def mesh(self, label, mesh, lx, ly, zc, yaw=0.0, s=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, x, y, self.oz + zc, self.yaw + yaw, s)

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


# ------------------------------------------------------------------ shared part builders
def glass_rail(b, x0, y0, x1, y1, z, h=105.0):
    """A frameless glass balustrade with a steel cap and posts between two world points at height z."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 50.0:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ff = Frame(b, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z, yaw - 90.0)   # local y along the run
    ff.box("rail_glass", "glass", 0.0, 0.0, 0.0, h - 8.0, 1.5, ln)
    ff.box("rail_cap", "steel", 0.0, 0.0, h - 8.0, h, 4.0, ln + 2.0)
    n = max(2, int(ln / 120.0) + 1)
    for i in range(n):
        u = -ln / 2.0 + ln * i / (n - 1)
        ff.cyl("rail_post", "steel", 0.0, u, 0.0, h - 8.0, 2.5)


def ring_seg(f, label, mk, cx, cy, r, n, z0, z1, t):
    """A ring of n butted boxes round (cx, cy): r is the mid radius, t the radial thickness."""
    w = 2.0 * r * math.sin(math.pi / n) + 2.0
    for k in range(n):
        a = 360.0 * k / n
        bx, by = rel(cx, cy, a, r, 0.0)
        f.box(label, mk, bx, by, z0, z1, w, t, yaw=a + 90.0)


def pave_deck(f, w, d, mk="pavers", edge="granite"):
    """A raised paver deck with a thin stone edge trim and a recessed dark shadow line under it."""
    f.box("deck_shadow", "black", 0.0, 0.0, 0.0, 2.0, w - 16.0, d - 16.0)
    f.box("deck_slab", mk, 0.0, 0.0, 2.0, 14.0, w, d)
    f.box("deck_border", edge, 0.0, d / 2.0 - 15.0, 14.0, 14.6, w, 30.0)
    f.box("deck_border", edge, 0.0, -d / 2.0 + 15.0, 14.0, 14.6, w, 30.0)
    f.box("deck_border", edge, w / 2.0 - 15.0, 0.0, 14.0, 14.6, 30.0, d - 60.0)
    f.box("deck_border", edge, -w / 2.0 + 15.0, 0.0, 14.0, 14.6, 30.0, d - 60.0)


def palm(f, rng, lx, ly, z0, s=0.5):
    """An existing real palm mesh in a stone planter with an uplight (its own materials, no new ones)."""
    f.box("palm_planter", "planter", lx, ly, z0, z0 + 60.0, 150.0, 150.0)
    f.box("palm_soil", "soil", lx, ly, z0 + 56.0, z0 + 60.0, 130.0, 130.0)
    f.cyl("palm_uplight", "glow", lx + 58.0, ly + 58.0, z0 + 60.0, z0 + 63.0, 10.0)
    f.mesh("palm", PALM, lx, ly, z0 + 58.0, yaw=rng.uniform(0.0, 360.0), s=s)
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter with a clipped shrub ball, cone or two-ball stack."""
    pf = f.sub(lx, ly, 0.0, z0)
    s = 80.0 * size
    pf.box("topiary_base", "planter", 0.0, 0.0, 0.0, 12.0, s + 16.0, s + 16.0)
    pf.box("topiary_body", "planter", 0.0, 0.0, 12.0, 72.0 * size, s, s)
    pf.box("topiary_lip", "planter", 0.0, 0.0, 72.0 * size, 82.0 * size, s + 12.0, s + 12.0)
    pf.box("topiary_soil", "soil", 0.0, 0.0, 78.0 * size, 81.5 * size, s - 4.0, s - 4.0)
    top = 82.0 * size
    if kind == 0:
        pf.ell("topiary_leaf", "leaf", 0.0, 0.0, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        pf.cone("topiary_leaf", "leaf", 0.0, 0.0, top, top + 150.0 * size, 44.0 * size)
    else:
        pf.cyl("topiary_stem", "black", 0.0, 0.0, top, top + 70.0 * size, 3.0)
        pf.ell("topiary_leaf", "leaf", 0.0, 0.0, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        pf.ell("topiary_leaf", "leaf", 0.0, 0.0, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiary")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="cushion"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 42.0, z0 + 45.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 80.0, 30.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 54.0, 14.0, 12.0, 8.0)
    f.mesh("bed_shrub_mesh", SHRUB, lx, ly, z0 + 44.0, yaw=rng.uniform(0.0, 360.0), s=0.55)
    bump("planter beds")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A market umbrella: a steel pole and four sloping fabric panels with a finial."""
    f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "brass", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def lounger(f, lx, ly, z0, yaw, cushion="cushion"):
    """A poolside chaise: a cushioned pad on a dark frame, a tilted backrest, four legs (feet at +x)."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_pad", cushion, 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", cushion, -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    lf.box("lounger_frame", "black_metal", 0.0, 0.0, 32.0, 38.0, 176.0, 64.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "black_metal", sx, sy, 0.0, 32.0, 5.0, 5.0)
    bump("loungers")


def side_table(f, lx, ly, z0):
    """A small round side table with a stone top and a brass stem."""
    f.cyl("side_top", "table_top", lx, ly, z0 + 48.0, z0 + 54.0, 22.0)
    f.cyl("side_stem", "brass", lx, ly, z0 + 4.0, z0 + 48.0, 2.5)
    f.cyl("side_foot", "black", lx, ly, z0, z0 + 4.0, 13.0)
    bump("side tables")


def sofa(f, lx, ly, z0, yaw, width=220.0, mk="cushion"):
    """A low lounge sofa, its long axis along local y, facing local +x."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "cream", 0.0, 0.0, 8.0, 36.0, 80.0, width)
    sf.box("sofa_seat", mk, 0.0, 0.0, 36.0, 50.0, 74.0, width - 20.0)
    sf.box("sofa_back", "cream", -32.0, 0.0, 50.0, 96.0, 16.0, width - 20.0)
    for s in (-1.0, 1.0):
        sf.box("sofa_arm", "cream", 0.0, s * (width / 2.0 - 5.0), 36.0, 66.0, 80.0, 10.0)
    for k in range(3):
        sf.ell("sofa_pillow", "cream", -8.0, -width / 3.0 + k * width / 3.0, 72.0, 12.0, 22.0, 18.0)
    bump("sofas")


def armchair(f, lx, ly, z0, yaw, mk="cream"):
    """A lounge chair facing local +x."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", mk, 0.0, 0.0, 34.0, 44.0, 56.0, 56.0)
    cf.box("chair_back", mk, -26.0, 0.0, 44.0, 92.0, 8.0, 52.0)
    for s in (-1.0, 1.0):
        cf.box("chair_arm", "black", 0.0, s * 27.0, 44.0, 60.0, 50.0, 5.0)
    for dx in (-20.0, 20.0):
        for dy in (-22.0, 22.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 34.0, 3.0, 3.0)
    bump("chairs")


def coffee_table(f, lx, ly, z0):
    """A stone coffee table on a brass frame."""
    f.box("coffee_top", "table_top", lx, ly, z0 + 30.0, z0 + 36.0, 130.0, 70.0)
    for sx in (-55.0, 55.0):
        for sy in (-28.0, 28.0):
            f.box("coffee_leg", "brass", lx + sx, ly + sy, z0, z0 + 30.0, 4.0, 4.0)
    f.box("coffee_shelf", "black", lx, ly, z0 + 8.0, z0 + 10.0, 104.0, 48.0)
    bump("coffee tables")


def rug(f, lx, ly, w, d, mk="wet_edge"):
    f.box("rug", mk, lx, ly, 0.0, 1.5, w, d)
    f.box("rug_border", "cream", lx, ly, 1.5, 2.0, w - 20.0, d - 20.0)


def champagne_table(f, lx, ly, z0):
    """A round stand with an ice bucket, a bottle and two coupes."""
    f.cyl("champ_top", "table_top", lx, ly, z0 + 62.0, z0 + 68.0, 25.0)
    f.cyl("champ_stem", "brass", lx, ly, z0 + 4.0, z0 + 62.0, 2.5)
    f.cyl("champ_foot", "black", lx, ly, z0, z0 + 4.0, 15.0)
    ring_seg(f, "ice_bucket", "steel", lx, ly, 13.0, 10, z0 + 68.0, z0 + 92.0, 2.0)   # open bucket
    f.cyl("ice_bucket_floor", "steel", lx, ly, z0 + 68.0, z0 + 70.0, 13.0)
    f.cyl("ice", "glow_white", lx, ly, z0 + 84.0, z0 + 86.0, 10.0)
    f.cyl("champ_bottle", "bottle", lx, ly, z0 + 86.0, z0 + 118.0, 3.6)
    for s in (-1.0, 1.0):
        f.cyl("coupe_bowl", "glass", lx + s * 22.0, ly + 8.0, z0 + 72.0, z0 + 80.0, 4.0)
        f.cyl("coupe_stem", "glass", lx + s * 22.0, ly + 8.0, z0 + 68.0, z0 + 72.0, 0.8)
    bump("champagne tables")


def lantern_post(f, lx, ly, z0, h=400.0, lit=True):
    """A black lantern post: stepped base, pole, warm glass lantern, cap."""
    lf = f.sub(lx, ly, 0.0, z0)
    lf.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 28.0, 15.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 28.0, h - 52.0, 5.5)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 52.0, h - 44.0, 8.0)
    lf.box("lamp_glass", "lantern", 0.0, 0.0, h - 44.0, h + 14.0, 30.0, 30.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 40.0, 50.0, 50.0)
    if lit:
        lf.light("lamp", 0.0, 0.0, h - 10.0, 500.0, 700.0)
    bump("lanterns")


def festoon(f, x0, y0, x1, y1, z0, pole_h=320.0):
    """A sagging wire with warm bulbs between two poles (frame-local endpoints)."""
    for px, py in ((x0, y0), (x1, y1)):
        f.cyl("fest_pole", "black_metal", px, py, z0 - 2.0, z0 + pole_h, 4.0)
        f.cyl("fest_pole_cap", "brass", px, py, z0 + pole_h, z0 + pole_h + 6.0, 5.0)
    span = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(span / 130.0))
    prev = None
    for i in range(n + 1):
        t = i / float(n)
        sag = math.sin(t * math.pi) * -50.0
        wx, wy = f.world(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        pz = f.oz + z0 + pole_h + sag
        if prev is not None:
            ln = math.hypot(wx - prev[0], wy - prev[1], pz - prev[2])
            ang = math.degrees(math.atan2(wy - prev[1], wx - prev[0]))
            f.b.box("fest_wire", "wire", (wx + prev[0]) / 2.0, (wy + prev[1]) / 2.0,
                    (pz + prev[2]) / 2.0, ln + 4.0, 1.5, 1.5, yaw=ang)
        if 0 < i < n:
            f.ell("fest_bulb", "bulb", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + pole_h + sag - 8.0,
                  5.0, 5.0, 7.0)
        prev = (wx, wy, pz)
    bump("festoon spans")


def name_blade(f, name, lx, ly, z0, facing=0.0):
    """A double-sided lit name blade: dark panel on brass posts, a glow cap and the name both ways."""
    sf = f.sub(lx, ly, facing, z0)
    for sy in (-90.0, 90.0):
        sf.cyl("name_post", "brass", -8.0, sy, 0.0, 300.0, 3.0)
    sf.box("name_blade", "black", 0.0, 0.0, 120.0, 268.0, 8.0, 220.0)
    sf.box("name_cap", "glow", 0.0, 0.0, 268.0, 274.0, 10.0, 224.0)
    key = name.lower().replace(" ", "_")[:20]
    sf.text("name_" + key + "_a", name, 5.0, 0.0, 200.0, 34.0, (255, 224, 180), yaw=0.0)
    sf.text("name_" + key + "_b", name, -5.0, 0.0, 200.0, 34.0, (255, 224, 180), yaw=180.0)
    bump("name blades")


# ------------------------------------------------------------------ 1. the pool venue
def pool(f, cx, cy, w, d):
    """An infinity pool: stone basin with a pale floor and a piano-key mosaic, submerged steps and a
    bench ledge under the city's water material, a wet-edge band, a full glass edge with a brass cap,
    a ladder and underwater lights. Water is a sheet over the open basin, never inside a solid deck."""
    hx, hy = w / 2.0, d / 2.0
    f.box("pool_floor", "pool_floor", cx, cy, 2.0, 8.0, w - 40.0, d - 40.0)
    # walls (-x, +-y), 20 thick, up to the coping
    f.box("pool_wall", "stone", cx - (hx - 10.0), cy, 0.0, 86.0, 20.0, d)
    for s in (-1.0, 1.0):
        f.box("pool_wall", "stone", cx, cy + s * (hy - 10.0), 0.0, 86.0, w - 40.0, 20.0)
    # glass infinity edge on +x
    f.box("pool_glass", "glass", cx + hx - 2.0, cy, 6.0, 82.0, 4.0, d - 40.0)
    for i in range(7):
        f.box("pool_glass_post", "steel", cx + hx - 6.5, cy - hy + 30.0 + (d - 60.0) * i / 6.0, 6.0, 82.0,
              5.0, 5.0)
    f.box("pool_glass_cap", "brass", cx + hx - 2.0, cy, 82.0, 88.0, 7.0, d - 40.0)
    # water sheet from the -x wall to the glass, 2 cm inside each
    f.box("pool_water", "water", cx + 8.0, cy, 74.0, 80.0, w - 28.0, d - 44.0)
    # wet-edge band and waterline tiles round the inside
    for s in (-1.0, 1.0):
        f.box("pool_wet_edge", "wet_edge", cx, cy + s * (hy - 21.0), 80.0, 82.0, w - 44.0, 2.0)
        f.box("pool_tile_band", "stone_dark", cx, cy + s * (hy - 21.0), 82.0, 86.0, w - 44.0, 2.0)
    f.box("pool_wet_edge", "wet_edge", cx - hx + 21.0, cy, 80.0, 82.0, 2.0, d - 44.0)
    f.box("pool_tile_band", "stone_dark", cx - hx + 21.0, cy, 82.0, 86.0, 2.0, d - 44.0)
    # submerged steps at the -x end and a bench ledge along -y
    for k in range(4):
        f.box("pool_step", "pool_floor", cx - hx + 55.0 + k * 50.0, cy, 8.0, 24.0 + k * 15.0,
              50.0, d - 120.0)
    f.box("pool_bench", "pool_floor", cx + 95.0, cy - hy + 80.0, 8.0, 34.0, w - 290.0, 60.0)
    # piano-key mosaic on the floor (music): black keys on the pale floor
    for k in range(9):
        f.box("pool_key", "stone_dark", cx - 20.0 + k * 34.0, cy + 30.0, 8.0, 8.6, 18.0, 46.0)
    # underwater lights on the -x wall
    for k in range(3):
        f.ell("pool_light", "glow_cool", cx - hx + 23.0, cy - 100.0 + k * 100.0, 46.0, 3.0, 8.0, 8.0)
    # coping ring (white stone), outside the walls
    f.box("pool_coping", "white", cx, cy + hy - 5.0, 86.0, 94.0, w + 40.0, 30.0)
    f.box("pool_coping", "white", cx, cy - hy + 5.0, 86.0, 94.0, w + 40.0, 30.0)
    f.box("pool_coping", "white", cx - hx + 5.0, cy, 86.0, 94.0, 30.0, d - 40.0)
    # ladder standing in the water at the -y side
    for s in (-18.0, 18.0):
        f.rod("ladder_rail", "steel", cx - 120.0 + s, cy - hy + 30.0, 55.0, 100.0, 2.2)
    for k in range(4):
        f.rod("ladder_rung", "steel", cx - 120.0, cy - hy + 30.0, 20.0 + k * 20.0, 36.0, 1.8, pitch=90)
    bump("pools")


def dance_floor(f, cx, cy, w, d):
    """A dark glass dance floor with a brass grid and a lit edge, a step proud of the deck."""
    f.box("dance_base", "black", cx, cy, 0.0, 3.0, w, d)
    f.box("dance_glass", "glass", cx, cy, 3.0, 4.0, w - 20.0, d - 20.0)
    nx = int(w / 90.0)
    for k in range(nx + 1):
        f.box("dance_grid", "brass", cx - w / 2.0 + k * w / nx, cy, 4.0, 5.0, 2.0, d - 10.0)
    f.box("dance_grid", "brass", cx, cy, 5.0, 6.0, w - 10.0, 2.0)
    for s in (-1.0, 1.0):
        f.box("dance_glow", "neon_cyan", cx, cy + s * (d / 2.0 - 4.0), 3.0, 4.0, w - 30.0, 6.0)
        f.box("dance_glow", "neon_pink", cx + s * (w / 2.0 - 4.0), cy, 3.0, 4.0, 6.0, d - 30.0)
    bump("dance floors")


def drum_kit(f, lx, ly, z0):
    """A drum kit on a riser: kick with a head, snare, two rack toms, a floor tom, hi-hat and two cymbals on stands."""
    df = f.sub(lx, ly, 0.0, z0)
    df.rod("drum_kick", "paint_white", 0.0, 0.0, 30.0, 44.0, 30.0, roll=90)
    df.rod("drum_kick_head", "paint_red", 0.0, -23.0, 30.0, 2.0, 27.0, roll=90)
    df.cyl("drum_snare", "paint_white", -56.0, 40.0, 50.0, 62.0, 15.0)
    df.cyl("drum_snare_head", "paint_white", -56.0, 40.0, 62.0, 63.0, 14.0)
    for k in range(2):
        df.cyl("drum_tom", "paint_white", -20.0 + k * 40.0, 30.0, 58.0 + k * 6.0, 70.0 + k * 6.0, 11.0)
        df.cyl("drum_tom_head", "paint_white", -20.0 + k * 40.0, 30.0, 70.0 + k * 6.0, 71.0 + k * 6.0, 10.0)
    df.cyl("drum_floor", "paint_white", -20.0, 92.0, 0.0, 44.0, 18.0)
    for (cx, cy, r, z) in ((-80.0, -30.0, 20.0, 78.0), (60.0, 10.0, 24.0, 88.0)):
        df.cyl("cymbal", "brass", cx, cy, z, z + 0.8, r)
        df.cyl("cymbal_stand", "steel", cx, cy, 0.0, z, 1.2)
    df.cyl("hihat", "brass", -80.0, 60.0, 54.0, 55.0, 13.0)
    df.cyl("hihat", "brass", -80.0, 60.0, 58.0, 59.0, 13.0)
    df.cyl("hihat_stand", "steel", -80.0, 60.0, 0.0, 54.0, 1.2)
    df.cyl("drum_throne", "cushion", 60.0, 70.0, 36.0, 44.0, 13.0)
    df.cyl("throne_stem", "steel", 60.0, 70.0, 0.0, 36.0, 1.8)
    bump("drum kits")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A grand piano: three legs, a black body with a rounded tail, a propped lid, a keyboard with black
    keys, a music desk and a bench. Faces local +x (the keyboard side)."""
    pf = f.sub(lx, ly, yaw, z0)
    for (dx, dy) in ((-40.0, -54.0), (-40.0, 54.0), (78.0, 0.0)):
        pf.cyl("piano_leg", "black", dx, dy, 0.0, 60.0, 4.5)
    pf.box("piano_body", "black", 0.0, 0.0, 60.0, 78.0, 190.0, 118.0)
    pf.ell("piano_tail", "black", -68.0, 0.0, 69.0, 62.0, 58.0, 9.0)
    pf.boxc("piano_lid", "black", -10.0, 0.0, 98.0, 200.0, 128.0, 4.0, pitch=-10.0)
    pf.cyl("piano_prop", "brass", 66.0, 36.0, 78.0, 138.0, 1.4)
    pf.box("piano_keys", "white", 104.0, 0.0, 64.0, 70.0, 18.0, 96.0)
    for k in range(7):
        pf.box("piano_black_key", "black", 106.0, -36.0 + k * 12.0, 70.0, 73.0, 8.0, 6.0)
    pf.boxc("piano_music_desk", "black", 58.0, 0.0, 84.0, 2.0, 70.0, 26.0, pitch=-22.0)
    pf.box("piano_bench", "cushion", 118.0, 0.0, 44.0, 54.0, 58.0, 38.0)
    for dy in (-18.0, 18.0):
        pf.box("piano_bench_leg", "black", 118.0, dy, 0.0, 44.0, 4.0, 4.0)
    bump("pianos")


def amp_stack(f, lx, ly, z0, yaw=0.0):
    """A guitar amp half stack: a speaker cabinet with a cloth grille, a head with a face plate and knobs."""
    af = f.sub(lx, ly, yaw, z0)
    af.box("amp_cab", "speaker", 0.0, 0.0, 0.0, 104.0, 74.0, 62.0)
    af.box("amp_grille", "grille", 38.0, 0.0, 8.0, 100.0, 2.0, 58.0)
    af.box("amp_head", "stage", 0.0, 0.0, 104.0, 136.0, 72.0, 56.0)
    af.box("amp_face", "steel", 37.5, 0.0, 108.0, 132.0, 1.5, 52.0)
    for k in range(5):
        af.cyl("amp_knob", "black", 38.0, -20.0 + k * 10.0, 117.5, 119.0, 1.8)
    af.box("amp_logo", "brass", 38.5, 0.0, 128.0, 131.0, 1.0, 18.0)
    bump("amps")


def mic_stand(f, lx, ly, z0):
    """A mic on a boom stand: tripod foot, pole, boom, clip and mic."""
    mf = f.sub(lx, ly, 0.0, z0)
    mf.cyl("mic_base", "black", 0.0, 0.0, 0.0, 2.0, 13.0)
    mf.cyl("mic_pole", "steel", 0.0, 0.0, 2.0, 140.0, 1.6)
    mf.rod("mic_boom", "steel", 0.0, 22.0, 142.0, 66.0, 1.4, roll=90)
    mf.ell("mic_body", "black", 0.0, 52.0, 138.0, 3.0, 3.0, 9.0)
    mf.ell("mic_head", "steel", 0.0, 52.0, 147.0, 3.4, 3.4, 4.0)
    bump("mic stands")


def stage_deck(f, name):
    """The stage: a lit platform with steps, a slatted acoustic back wall, a full backline (drum riser and
    kit, grand piano, two amp stacks, mic stands, monitor wedges) and a lighting truss with par cans.
    Built in a frame whose +x is the stage width and -y the audience side."""
    w, d = 500.0, 280.0
    f.box("stage_base", "black", 0.0, 0.0, 0.0, 38.0, w, d)
    f.box("stage_top", "stage_top", 0.0, 0.0, 38.0, 44.0, w - 10.0, d - 10.0)
    f.box("stage_lip_glow", "neon_amber", 0.0, -d / 2.0 - 1.5, 38.0, 42.0, w - 60.0, 3.0)
    for k in range(3):
        f.box("stage_step", "stone_light", 0.0, -d / 2.0 - 20.0 - k * 40.0, 0.0, 38.0 - k * 13.0,
              200.0, 40.0)
    # back wall with vertical acoustic slats and a brass cap
    f.box("stage_wall", "black", 0.0, d / 2.0 + 15.0, 0.0, 340.0, w, 30.0)
    n = int(w / 30.0)
    for i in range(n):
        f.box("stage_slat", "brass", -w / 2.0 + 15.0 + i * 30.0, d / 2.0 - 2.0, 40.0, 300.0, 6.0, 4.0)
    f.box("stage_wall_glow", "glow", 0.0, d / 2.0 - 4.0, 300.0, 306.0, w - 20.0, 3.0)
    f.text("stage_name", name, 0.0, d / 2.0 - 6.0, 250.0, 34.0, (255, 214, 150), yaw=270.0)
    # drum riser and kit
    f.box("riser", "stage_top", 150.0, 20.0, 44.0, 74.0, 170.0, 120.0)
    drum_kit(f, 140.0, 20.0, 74.0)
    # grand piano at the far side, keyboard toward the audience
    grand_piano(f, -160.0, 6.0, 44.0, yaw=-90.0)
    # amps
    amp_stack(f, 0.0, 60.0, 44.0, yaw=-90.0)
    amp_stack(f, 30.0, -90.0, 44.0, yaw=-90.0)
    # mic stands and monitors
    for mx in (-50.0, -5.0, 40.0):
        mic_stand(f, mx, 0.0, 44.0)
    for mx in (-50.0, 130.0):
        f.box("monitor", "speaker", mx, -110.0, 44.0, 72.0, 60.0, 42.0)
        f.box("monitor_face", "grille", mx, -132.0, 46.0, 70.0, 60.0, 2.0)
    # truss over the stage with six par cans
    for sx in (-1.0, 1.0):
        f.cyl("truss_post", "steel", sx * (w / 2.0 - 20.0), -d / 2.0 + 20.0, 44.0, 400.0, 5.0)
    for dy in (-12.0, 12.0):
        f.rod("truss_chord", "steel", 0.0, -d / 2.0 + 20.0 + dy, 396.0, w - 40.0, 2.2, pitch=90)
    f.rod("truss_chord", "steel", 0.0, -d / 2.0 + 20.0, 420.0, w - 40.0, 2.2, pitch=90)
    step = (w - 80.0) / 7.0
    for i in range(8):
        tx = -w / 2.0 + 40.0 + i * step
        f.rod("truss_brace", "steel", tx, -d / 2.0 + 20.0, 408.0, 32.0, 1.2, roll=40.0 if i % 2 else -40.0)
    for i in range(6):
        px = -w / 2.0 + 60.0 + (w - 120.0) * i / 5.0
        f.cyl("par_body", "black", px, -d / 2.0 + 20.0, 374.0, 396.0, 9.0)
        f.cyl("par_lens", "neon_amber" if i % 2 else "neon_pink", px, -d / 2.0 + 20.0, 372.0, 374.0, 8.0)
    # side speakers on stands
    for sx, sy in ((-w / 2.0 - 40.0, 40.0), (w / 2.0 + 40.0, 40.0)):
        f.cyl("spk_pole", "black", sx, sy, 0.0, 150.0, 2.5)
        f.box("spk_box", "speaker", sx, sy, 150.0, 240.0, 50.0, 60.0)
        f.box("spk_face", "grille", sx, sy - 30.75, 156.0, 234.0, 48.0, 1.5)
    bump("stages")


def bar(f, name):
    """A poolside bar: a stone-topped counter with a brass foot rail, three stools, a lit back-bar with
    shelves of bottles and a mirror, glasses on the counter and an ice bucket."""
    f.box("bar_body", "black", 0.0, 0.0, 0.0, 100.0, 90.0, 300.0)
    f.box("bar_glow", "glow", -46.0, 0.0, 8.0, 96.0, 2.0, 280.0)
    f.box("bar_top", "table_top", 0.0, 0.0, 100.0, 108.0, 110.0, 320.0)
    f.rod("bar_rail", "brass", -52.0, 0.0, 24.0, 280.0, 1.8, roll=90)
    for k in range(3):
        sy = -100.0 + k * 100.0
        f.cyl("stool_seat", "cushion", -110.0, sy, 70.0, 78.0, 20.0)
        f.cyl("stool_stem", "black", -110.0, sy, 8.0, 70.0, 2.5)
        f.cyl("stool_foot", "brass", -110.0, sy, 8.0, 12.0, 17.0)
    # back-bar against +x: panel, glass shelves, bottles, glow
    f.box("back_panel", "backbar", 80.0, 0.0, 0.0, 240.0, 20.0, 300.0)
    f.box("back_top_glow", "glow", 80.0, 0.0, 240.0, 246.0, 22.0, 300.0)
    for z in (90.0, 170.0):
        f.box("back_shelf", "glass", 64.0, 0.0, z, z + 3.0, 12.0, 270.0)
        for i in range(11):
            sy = -125.0 + i * 25.0
            h = 20.0 + ((i * 37) % 14)
            f.cyl("back_bottle", "bottle" if i % 3 else "amber", 64.0, sy, z + 3.0, z + 3.0 + h, 3.6)
    for k in range(4):
        f.cyl("counter_glass", "glass", -20.0, -100.0 + k * 60.0, 108.0, 122.0, 3.0)
    f.cyl("bar_bucket", "steel", 0.0, 130.0, 108.0, 128.0, 12.0)
    f.cyl("bar_bottle", "bottle", 0.0, 130.0, 128.0, 156.0, 4.0)
    f.text("bar_name", name, 68.0, 0.0, 210.0, 22.0, (255, 226, 184), yaw=180.0)
    bump("bars")


def daybed(f, lx, ly, z0, yaw=0.0, canopy=True):
    """A cabana daybed: a low platform with a mattress and pillows, a canopy on four posts with a valance
    and tied-back curtains, and a side shelf."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("daybed_base", "white", 0.0, 0.0, 0.0, 30.0, 200.0, 150.0)
    df.box("daybed_mattress", "cushion", 0.0, 0.0, 30.0, 52.0, 190.0, 140.0)
    for k in range(3):
        df.ell("daybed_pillow", "cream", -70.0, -50.0 + k * 50.0, 70.0, 10.0, 22.0, 18.0)
    if canopy:
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                df.box("cabana_post", "white", sx * 95.0, sy * 72.0, 52.0, 300.0, 8.0, 8.0)
        df.box("cabana_roof", "cushion", 0.0, 0.0, 300.0, 308.0, 210.0, 165.0)
        for sy in (-1.0, 1.0):
            df.box("cabana_valance", "cushion", 0.0, sy * 79.0, 280.0, 300.0, 200.0, 2.0)
        df.box("cabana_curtain", "cream", -96.0, 0.0, 52.0, 280.0, 2.0, 130.0)
        df.box("cabana_glow", "glow", 0.0, 0.0, 298.0, 299.5, 180.0, 140.0)
    bump("daybeds")


def fire_bowl(f, lx, ly, z0):
    """A low round fire bowl with glass embers and a warm glow, and two chairs turned to it."""
    ff = f.sub(lx, ly, 0.0, z0)
    ff.cyl("fire_bowl", "stone", 0.0, 0.0, 0.0, 30.0, 50.0)
    ff.cyl("fire_ember", "glow", 0.0, 0.0, 30.0, 36.0, 40.0)
    ring_seg(ff, "fire_glass", "glass", 0.0, 0.0, 44.0, 12, 36.0, 66.0, 3.0)
    for k in range(2):
        a = 90.0 + k * 180.0
        armchair(ff, *rel(0.0, 0.0, a, 110.0, 0.0), 0.0, yaw=a + 180.0)
    bump("fire bowls")


def towel_station(f, lx, ly, z0):
    """A small steel shelf with rolled white towels and a rattan basket beside it."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("towel_shelf", "steel", 0.0, 0.0, 0.0, 40.0, 40.0, 80.0)
    for i in range(3):
        tf.rod("towel", "white", 0.0, -30.0 + i * 30.0, 49.0, 30.0, 9.0, roll=90)
    tf.box("towel_basket", "black_metal", 0.0, 65.0, 0.0, 30.0, 40.0, 32.0)
    bump("towel stations")


def build_pool_venue(f, rng, name, stage_name, bar_name):
    """The rooftop pool venue on a loft roof: deck, infinity pool, stage deck, dance floor, bar, lounge,
    loungers, cabana, palms, festoon, lanterns and the entry name blade. f is at the deck base."""
    W, D = 1040.0, 1700.0
    pave_deck(f, W, D, mk="pavers", edge="granite")
    f = f.sub(0.0, 0.0, 0.0, z=14.0)
    # pool, with its long glass edge toward +x (the street view)
    pool(f, -110.0, -380.0, 640.0, 320.0)
    f.box("pool_plaque", "brass", -110.0, -535.0, 94.0, 96.0, 120.0, 18.0)
    for k in range(6):                       # deck uplights along the +x walk
        f.cyl("deck_uplight", "glow", 480.0, -700.0 + k * 220.0, 0.0, 1.2, 9.0)
    # stage at the +y end, facing -y (the pool)
    stage_deck(f.sub(-120.0, 630.0), stage_name)
    # dance floor between stage and pool
    dance_floor(f, -120.0, 250.0, 420.0, 220.0)
    # bar on the +x side, by the stage
    bar(f.sub(355.0, 585.0), bar_name)
    # lounge at the -y end
    rug(f, 0.0, -690.0, 500.0, 250.0)
    sofa(f, 0.0, -800.0, 0.0, yaw=90.0, width=240.0)
    coffee_table(f, 0.0, -690.0, 0.0)
    armchair(f, -230.0, -640.0, 0.0, yaw=270.0)
    armchair(f, 230.0, -640.0, 0.0, yaw=270.0)
    side_table(f, -330.0, -570.0, 1.5)
    f.ell("table_lamp", "glow", -330.0, -570.0, 65.5, 8.0, 8.0, 10.0)
    # sun loungers and umbrellas along the +x walk
    for k in range(3):
        lounger(f, 380.0, -430.0 + k * 170.0, 0.0, yaw=180.0)
    umbrella(f, 400.0, -515.0, 0.0)
    umbrella(f, 400.0, -345.0, 0.0)
    # cabana daybed at the -x end of the lounge
    daybed(f, -385.0, -700.0, 0.0, yaw=0.0)
    # fire bowl and a towel station
    fire_bowl(f, 360.0, -700.0, 0.0)
    towel_station(f, 460.0, 30.0, 0.0)
    # planting
    palm(f, rng, -410.0, 270.0, 0.0, s=0.5)
    palm(f, rng, -410.0, -40.0, 0.0, s=0.47)
    topiary(f, 430.0, 300.0, 0.0, kind=1, size=1.0)
    # festoon strings across the deck
    festoon(f, -480.0, 130.0, 480.0, 130.0, 0.0)
    festoon(f, -480.0, -160.0, 480.0, -160.0, 0.0)
    # lanterns at the corners
    lantern_post(f, -460.0, -520.0, 0.0)
    lantern_post(f, 460.0, 780.0, 0.0)
    # entry blade on the -x side (toward the loft's crown)
    name_blade(f, name, -480.0, -350.0, 0.0, facing=0.0)
    # warm light over the pool, the stage, the bar and the lounge (no shadows)
    f.light("pool_light", -110.0, -380.0, 220.0, 800.0, 1100.0)
    f.light("stage_light", -120.0, 630.0, 460.0, 700.0, 1000.0, (255, 190, 150))
    f.light("bar_light", 355.0, 585.0, 260.0, 500.0, 800.0)
    f.light("lounge_light", 0.0, -720.0, 220.0, 500.0, 900.0)
    bump("pool venues")


# ------------------------------------------------------------------ 2. the hot tub terrace
def hot_tub(f, cx, cy):
    """A round stone hot tub: a butted wall ring round an open basin, visible water, a bench ring, entry
    steps, jets, a coping ring and a steel handrail."""
    n = 16
    for k in range(n):
        a = 360.0 * k / n
        bx, by = rel(cx, cy, a, 130.0, 0.0)
        f.box("tub_wall", "stone", bx, by, 0.0, 78.0, 52.0, 22.0, yaw=a + 90.0)
    f.cyl("tub_floor", "pool_floor", cx, cy, 0.0, 8.0, 119.0)
    f.cyl("tub_water", "water", cx, cy, 60.0, 66.0, 116.0)
    for k in range(12):
        a = 30.0 * k
        if abs(((a + 180.0) % 360.0) - 180.0) < 50.0:
            continue                       # leave the step gap open
        bx, by = rel(cx, cy, a, 88.0, 0.0)
        f.box("tub_bench", "pool_floor", bx, by, 8.0, 36.0, 44.0, 30.0, yaw=a + 90.0)
    f.box("tub_step_in", "pool_floor", cx + 78.0, cy, 8.0, 40.0, 46.0, 86.0)
    f.box("tub_step_out", "pool_floor", cx + 185.0, cy, 0.0, 28.0, 80.0, 86.0)
    for k in range(6):
        a = 30.0 + k * 60.0
        bx, by = rel(cx, cy, a, 114.0, 0.0)
        f.ell("tub_jet", "brass", bx, by, 36.0, 4.0, 4.0, 3.0)
        f.ell("tub_jet_water", "jet", bx, by, 36.0, 2.5, 2.5, 2.0)
    ring_seg(f, "tub_coping", "white", cx, cy, 150.0, 12, 78.0, 88.0, 30.0)
    for s in (-1.0, 1.0):
        f.cyl("tub_grab_post", "steel", cx - 170.0, cy + s * 42.0, 0.0, 112.0, 3.0)
    f.rod("tub_grab_bar", "steel", cx - 170.0, cy, 112.0, 90.0, 3.0, roll=90)
    bump("hot tubs")


def view_marker(f, lx, ly, hall_name, dist):
    """A brass view marker: a pedestal with a compass disc and the hall's name and distance."""
    vf = f.sub(lx, ly, 0.0)
    vf.cyl("marker_base", "stone_dark", 0.0, 0.0, 0.0, 20.0, 22.0)
    vf.cyl("marker_post", "brass", 0.0, 0.0, 20.0, 110.0, 3.0)
    vf.cyl("marker_disc", "brass", 0.0, 0.0, 110.0, 116.0, 18.0)
    vf.box("marker_arrow", "white", 0.0, 8.0, 116.0, 117.5, 26.0, 5.0)
    vf.cone("marker_tip", "white", 0.0, 22.0, 116.0, 117.5, 5.0)
    vf.box("marker_plate", "black", 2.0, 0.0, 118.0, 162.0, 3.0, 56.0)
    vf.text("marker_name", hall_name.upper(), 0.0, 0.0, 150.0, 13.0, (255, 234, 200), yaw=180.0)
    vf.text("marker_dist", f"{int(dist / 100.0)} M", 0.0, 0.0, 128.0, 11.0, (235, 226, 210), yaw=180.0)
    bump("view markers")


def build_tub_terrace(f, rng, name, hall_name, dist):
    """The hot tub terrace: deck, privacy screen, round hot tub, two tub chairs, a daybed, a champagne
    table, a planter, a lantern, a glass rail on the view edge and a brass view marker for the hall.
    The frame's +x faces the concert hall."""
    W, D = 800.0, 480.0
    pave_deck(f, W, D, mk="pavers", edge="granite")
    f = f.sub(0.0, 0.0, 0.0, z=14.0)
    sf = f.sub(-360.0, 0.0)
    for k in range(11):
        sf.box("screen_slat", "dark_metal", 0.0, -200.0 + k * 40.0, 0.0, 210.0, 8.0, 10.0)
    for sy in (-215.0, 215.0):
        sf.box("screen_post", "steel", 0.0, sy, 0.0, 222.0, 12.0, 12.0)
    sf.box("screen_cap", "brass", 0.0, 0.0, 222.0, 228.0, 14.0, 440.0)
    hot_tub(f, -100.0, -20.0)
    armchair(f, -270.0, 180.0, 0.0, yaw=0.0)
    armchair(f, -270.0, -180.0, 0.0, yaw=0.0)
    daybed(f, 200.0, 100.0, 0.0, yaw=-90.0, canopy=False)
    champagne_table(f, 225.0, -150.0, 0.0)
    planter_bed(f, rng, 60.0, 150.0, 0.0, 110.0, 80.0)
    lantern_post(f, 360.0, 180.0, 0.0)
    glass_rail(f.b, *f.world(385.0, -240.0), *f.world(385.0, -60.0), f.oz)
    glass_rail(f.b, *f.world(385.0, 60.0), *f.world(385.0, 240.0), f.oz)
    view_marker(f, 330.0, -10.0, hall_name, dist)
    name_blade(f, name, -330.0, -120.0, 0.0, facing=0.0)
    f.light("tub_light", -100.0, -20.0, 240.0, 650.0, 850.0, (255, 206, 160))
    f.light("tub_view_light", 300.0, 0.0, 200.0, 350.0, 550.0, (220, 230, 255))
    bump("tub terraces")


# ------------------------------------------------------------------ run-time discovery (nothing guessed)
def actor_label(a):
    try:
        return a.get_actor_label()
    except Exception:  # noqa: BLE001
        return ""


def ism_instances(a):
    """(mesh name, instance transform) for every instance of every instanced mesh on an actor."""
    out = []
    try:
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:  # noqa: BLE001
        return out
    for c in comps:
        try:
            sm = c.static_mesh
            mesh = sm.get_name() if sm is not None else ""
            n = c.get_instance_count()
        except Exception:  # noqa: BLE001
            continue
        for i in range(n):
            try:
                out.append((mesh, c.get_instance_transform(i, True)))
            except Exception:  # noqa: BLE001
                continue
    return out


def scan_music():
    """Read r3_music's Music Row from the level: the loft block's footprint and the concert hall's centre.
    Nothing is guessed from the plan: the theme deal happens at run time."""
    lofts, hall_pts, hall_name = [], [], None
    for a in ea.get_all_level_actors():
        lab = actor_label(a)
        if not lab.startswith("musx_"):
            continue
        if "hall_name" in lab:
            try:
                tr = a.text_render
            except Exception:  # noqa: BLE001
                tr = None
            if tr is not None:
                try:
                    t = tr.get_editor_property("text")
                except Exception:  # noqa: BLE001
                    t = getattr(tr, "text", None)
                if t:
                    hall_name = str(t)
        for mesh, t in ism_instances(a):
            if "Cube" not in mesh:
                continue
            x, y, z = t.translation.x, t.translation.y, t.translation.z
            sz = t.scale3d.z * 100.0
            if "loft_body" in lab:
                lofts.append({"x": x, "y": y, "base": z - sz / 2.0, "top": z + sz / 2.0,
                              "hx": t.scale3d.x * 50.0, "hy": t.scale3d.y * 50.0,
                              "yaw": t.rotation.rotator().yaw, "label": lab})
            elif "hall_body" in lab or "hall_tower" in lab:
                hall_pts.append((x, y, z + sz / 2.0))
    hall = None
    if hall_pts:
        hall = {"x": sum(p[0] for p in hall_pts) / len(hall_pts),
                "y": sum(p[1] for p in hall_pts) / len(hall_pts),
                "z_top": max(p[2] for p in hall_pts),
                "name": hall_name or "THE CONCERT HALL"}
    # one entry per building (the body ISM has one instance, but never trust that)
    uniq = []
    for lf in lofts:
        if not any(math.hypot(lf["x"] - o["x"], lf["y"] - o["y"]) < 100.0 for o in uniq):
            uniq.append(lf)
    return uniq, hall


def district_rect():
    """The Music Row district's blocks in world cm (my job's area: nothing is built outside it)."""
    blocks = DP.theme_blocks("music")
    xs0 = min(OP.block(b)[0] for b in blocks)
    xs1 = max(OP.block(b)[1] for b in blocks)
    ys0 = min(OP.block(b)[2] for b in blocks)
    ys1 = max(OP.block(b)[3] for b in blocks)
    return xs0, xs1, ys0, ys1


# ------------------------------------------------------------------ roof finding (the city_rooftops way)
_IGN = []
FLAT_TOL = 25.0
FLAT_R = 250.0
ROOF_STEP = 400.0
MIN_ROOF = 1500.0          # the rooftop-pool rule: a flat free roof at least 15 m x 15 m


def editor_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def hidden_actors():
    """Actors the roof traces look through: every mesh they own is hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(world, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and
    hidden actors, the way city_rooftops.roof_at does it. Own pieces are all destroyed before the scan."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor_label(actor)
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor_label(actor) if actor is not None else "")
    return None, ""


def is_loft_roof(who):
    """A roof surface of my target building: job 196's own loft roof slab or its roof terrace (matched on
    the part name, not the material name, so a vent's 'roof_metal' is not a roof)."""
    return who.startswith("musx_loft_roof_") or who.startswith("musx_loft_terrace_")


def loft_world(loft, lx, ly):
    return rel(loft["x"], loft["y"], loft["yaw"], lx, ly)


def roof_local(world, loft, lx, ly):
    wx, wy = loft_world(loft, lx, ly)
    return roof_at(world, wx, wy)


def agree(world, loft, z, lx, ly):
    zz, who = roof_local(world, loft, lx, ly)
    return zz is not None and abs(zz - z) <= FLAT_TOL and is_loft_roof(who)


def scan_roof(world, loft):
    """The flat free roof on the loft: a lattice of downward traces, each point kept when it is on the
    loft's own roof slab/terrace and flat around (6 of 8 neighbours at the same height). Returns
    {"bbox", "z", "n"} in loft-local cm, or None. The bbox is what the 15 m x 15 m rule is checked on."""
    pts = []
    lx = -loft["hx"] + 100.0
    while lx <= loft["hx"] - 100.0:
        ly = -loft["hy"] + 100.0
        while ly <= loft["hy"] - 100.0:
            z, who = roof_local(world, loft, lx, ly)
            if z is not None and z >= loft["base"] + 1500.0 and is_loft_roof(who):
                good = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    if agree(world, loft, z, lx + FLAT_R * math.cos(a), ly + FLAT_R * math.sin(a)):
                        good += 1
                if good >= 6:
                    pts.append((z, lx, ly))
            ly += ROOF_STEP
        lx += ROOF_STEP
    if not pts:
        return None
    xs = [p[1] for p in pts]
    ys = [p[2] for p in pts]
    zs = sorted(p[0] for p in pts)
    return {"bbox": (min(xs), max(xs), min(ys), max(ys)), "z": zs[len(zs) // 2], "n": len(pts)}


def roof_rect(loft, keep=140.0):
    """The loft's roof area for module candidates: its body footprint less a margin (the parapet is a
    further 60 in from the body edge, so every module stays clear of it). Real obstacles (the penthouse
    crown, vents, other jobs' pieces) are rejected by city_clear on the full module footprint."""
    return (-loft["hx"] + keep, loft["hx"] - keep, -loft["hy"] + keep, loft["hy"] - keep)


# ------------------------------------------------------------------ placement
PLANT_WORDS = ("vent", "hvac", "cooling", "plant", "hatch", "crane", "heli", "antenna", "mast",
               "rtopx", "tank", "stack", "chimney", "exhaust", "genset", "chiller")
ALLOW_NEAR = ("parapet", "coping", "rail", "glass", "cornice", "band", "balc", "spandrel")


def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, hatch, crane or helipad piece within 4 m of the module box (low rails and
    parapets are allowed closer). Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z + 1.0, z + h)
    for i in clear._hits(q, 400.0):
        lb = clear.boxes[i][1]
        low = lb.lower()
        if lb.startswith(P) or any(k in low for k in ALLOW_NEAR):
            continue
        if any(k in low for k in PLANT_WORDS):
            return lb
    return None


def fits(clear, loft, cx, cy, yaw, w, d, h, what=""):
    """z the module can stand on at loft-local (cx, cy), or None: the box must be clear of everything
    already there, no plant within 4 m, and the roof under its whole footprint flat loft roof."""
    wx, wy = loft_world(loft, cx, cy)
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, loft["yaw"] + yaw)
    # the clearance check first (cheap, and it rejects the penthouse crown and vents by their real boxes)
    zref = loft["top"]
    if clear.blocked_by(x0, x1, y0, y1, zref + 1.0, zref + h, margin=40.0) is not None:
        return None
    zs = []
    for ix in (-1.0, 0.0, 1.0):
        for iy in (-1.0, 0.0, 1.0):
            lx, ly = rel(cx, cy, yaw, ix * (w / 2.0 - 80.0), iy * (d / 2.0 - 80.0))
            z, who = roof_local(clear.world, loft, lx, ly)
            if z is None or not is_loft_roof(who):
                return None
            zs.append(z)
    if max(zs) - min(zs) > 40.0:
        return None
    z = max(zs) + 1.0
    if not clear.is_clear(x0, x1, y0, y1, z, z + h, margin=40.0, what=what):
        return None
    if plant_blocked(clear, x0, x1, y0, y1, z, h) is not None:
        return None
    return z


def module_candidates(loft, rects, w, d, yaw, key):
    """Every 1 m position a w x d module can take inside each rect, in the order key gives."""
    aw, ad = (w, d) if int(round(yaw / 90.0)) % 2 == 0 else (d, w)
    out = []
    for ri, (rz, r) in enumerate(rects):
        cx = r[0] + aw / 2.0
        while cx <= r[1] - aw / 2.0 + 1.0:
            cy = r[2] + ad / 2.0
            while cy <= r[3] - ad / 2.0 + 1.0:
                out.append((ri, cx, cy))
                cy += 100.0
            cx += 100.0
    return sorted(out, key=key)


def place(world, clear, loft, rects, w, d, h, yaw, key, builder, what, total):
    """First-fit a module inside the discovered roof fields and build it into total. Returns its centre."""
    cands = module_candidates(loft, rects, w, d, yaw, key)
    if not cands:
        log(f"skip {what}: no roof field holds a {w:.0f} x {d:.0f} cm module")
        SKIPPED.append(what)
        return None
    first = cands[0]
    for ri, cx, cy in cands:
        z = fits(clear, loft, cx, cy, yaw, w, d, h)
        if z is None:
            continue
        local = Batch()
        try:
            f = Frame(local, *loft_world(loft, cx, cy), z, loft["yaw"] + yaw)
            builder(f)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {what}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(what + " (error)")
            return None
        total.merge(local)
        wx, wy = loft_world(loft, cx, cy)
        x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, loft["yaw"] + yaw)
        clear.claim(x0, x1, y0, y1, z, z + h)
        log(f"placed {what} at loft-local ({cx:.0f},{cy:.0f}), world ({wx:.0f},{wy:.0f}), "
            f"deck z {z:.0f}")
        return (cx, cy)
    _ri, _cx, _cy = first
    z0 = rects[_ri][0]
    wx, wy = loft_world(loft, _cx, _cy)
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, loft["yaw"] + yaw)
    why = clear.blocked_by(x0, x1, y0, y1, z0 + 1.0, z0 + h)
    log(f"skip {what}: no clear flat spot in the loft roof fields ({why or 'roof not flat'})")
    SKIPPED.append(what)
    return None


def hall_dir_local(loft, hall):
    """Direction from the loft to the concert hall, in the loft frame, and the distance (cm)."""
    dx, dy = hall["x"] - loft["x"], hall["y"] - loft["y"]
    r = math.radians(loft["yaw"])
    lx = dx * math.cos(r) + dy * math.sin(r)
    ly = -dx * math.sin(r) + dy * math.cos(r)
    dist = math.hypot(lx, ly) or 1.0
    return lx / dist, ly / dist, dist


def snap90(dx, dy):
    """The nearest 90-degree yaw to a direction (0 faces +x, 90 +y, 180 -x, 270 -y)."""
    return (math.floor(math.degrees(math.atan2(dy, dx)) / 90.0 + 0.5) * 90.0) % 360.0


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops with the old build intact
    gone = [a for a in ea.get_all_level_actors() if actor_label(a).startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    lofts, hall = scan_music()
    log(f"scan: {len(lofts)} music loft buildings, concert hall "
        + (f"at ({hall['x']:.0f},{hall['y']:.0f}) '{hall['name']}'" if hall else "not found"))
    if not lofts:
        log("no Music Row lofts in the level (r3_music may not have run yet): nothing built")
        return

    world = editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    drect = district_rect()

    total = Batch()
    for loft in lofts[:2]:
        if not (drect[0] <= loft["x"] <= drect[1] and drect[2] <= loft["y"] <= drect[3]):
            log(f"loft at ({loft['x']:.0f},{loft['y']:.0f}) is outside Music Row {drect}: skipped")
            SKIPPED.append("loft outside the district")
            continue
        roof = scan_roof(world, loft)
        if roof is None:
            log(f"no flat free roof found on the loft at ({loft['x']:.0f},{loft['y']:.0f}): skipped")
            SKIPPED.append("loft roof")
            continue
        ux0, ux1, uy0, uy1 = roof["bbox"]
        if ux1 - ux0 < MIN_ROOF or uy1 - uy0 < MIN_ROOF:
            log(f"loft roof spans {ux1 - ux0:.0f} x {uy1 - uy0:.0f} cm, under the 15 m x 15 m rule: skipped")
            SKIPPED.append("loft roof under 15 m x 15 m")
            continue
        log(f"loft roof meets the 15 m x 15 m rule: {roof['n']} flat points spanning {ux1 - ux0:.0f} x "
            f"{uy1 - uy0:.0f} cm at z {roof['z']:.0f} (round the crown and vents)")
        rects = [(roof["z"], roof_rect(loft))]
        if hall is not None:
            hx, hy, hdist = hall_dir_local(loft, hall)
        else:
            hx, hy, hdist = 1.0, 0.0, 0.0
        view_yaw = snap90(hx, hy)
        log(f"concert hall direction in the loft frame: ({hx:.2f},{hy:.2f}), {hdist:.0f} cm; "
            f"hot tub terrace faces yaw {view_yaw:.0f}")

        # the pool venue first: it is the long one, so it takes the street-front strip (+x), centred
        def pool_key(c):
            _ri, cx, cy = c
            return (-cx, abs(cy))

        place(world, clear, loft, rects, 1040.0, 1700.0, 620.0, 0.0, pool_key,
              lambda f: build_pool_venue(f, random.Random(36302), POOL_NAME, STAGE_NAME, BAR_NAME),
              "rooftop pool venue", total)
        # the hot tub terrace: the spot left nearest the concert hall, turned to face it
        def tub_key(c, _hx=hx, _hy=hy):
            _ri, cx, cy = c
            return math.hypot(_hx * 10000.0 - cx, _hy * 10000.0 - cy)

        place(world, clear, loft, rects, 800.0, 480.0, 460.0, view_yaw, tub_key,
              lambda f: build_tub_terrace(f, random.Random(36301), TUB_NAME,
                                         hall["name"] if hall else "THE CONCERT HALL", hdist),
              "hot tub terrace", total)

    total.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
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
