"""amen_campus_r: Campus dorm rooftop pool deck, campus lagoon and slide tower (job 360 of the office swarm).

SWARM.md job table, row 360, word for word:
"Apartment amenities (add-only): Campus dorms: a rooftop pool deck with daybeds on the dorm blocks, a campus
lagoon with a sand beach and a slide tower by the quad"

Label prefix amcpx_, folder City/Amenities/Campus, needs job 192 (r3_campus) in the PC run order. Re-issued Dec 13:
the earlier claim never handed in, and there is no earlier draft on main, so this is written from main.

Ryan (Dec 13), the apartment rule at the top of SWARM.md: "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the
user can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful!
LFG"

Apartment-amenity rules (SWARM.md 290-299), as they apply here: additions only, own prefix, Clearance, no people,
no real brands, water that reads as water (an open basin, never water buried in a solid deck), sand beaches that
slope into the water, rooftop pools only on flat free roofs at least 15 m x 15 m, 4 m from rooftop plant, never on
Ryan's tower. Rides (job 290): every slide writes its centreline to unreal/Content/Rides/amcpx_ride_<n>.json and gets
an amcpx_ride_<n> actor tagged WurkRide at its top; making it rideable is the PC's job.

What it builds (existing materials and engine shapes only, no new assets). It reads the Campus at run time and adds,
in this order:
  1. the lagoon: on campus ground found clear inside the blocks (the quad block tried first), a plinth and an open
     lagoon basin with stone coping, a wide sand beach sloping into the water at one end, a swim-up bar in the water,
     curtained cabanas, loungers and umbrellas, a sand-side beach kiosk with stools, fire pit, lifeguard stand,
     palms, string lights over the water and a lit name totem.
  2. the slide tower: beside the lagoon, a steel tower with stairs to a railed top platform, two bright helical
     slides into an open splash pool, a lifeguard stand, loungers and a lit name sign. Both slides are recorded for
     the ride system.
  3. the dorm rooftop pool deck: on every dorm block found in the level (its cmpx_ dorm wings are read from their
     instanced meshes), a raised roof deck carrying a pool, daybeds, cabanas, a sunset bar, planters, palms, a
     glass roof-access house and glass rails on the open edges. The deck spans the courtyard between two wings,
     so it is a real flat free roof of 16 m x 22 m (a dorm wing roof alone is only 11 m wide, under the 15 m x 15 m
     rooftop-pool rule); it sits on the wings, 1 cm above their roofs.

Nothing is removed but its own amcpx_ actors, nothing is hidden, and no actor of another job is moved, turned,
rescaled, re-materialled or edited. Every footprint is checked with city_clear.Clearance before anything is placed
and claimed after; a spot with no ground, only water, ground too steep or something in the way is skipped and logged
(ring 3's landscape is not checked, so a district with nothing to stand on logs that and ends cleanly).

Run in the live editor (PC session only, after job 192 r3_campus):
    py "Scripts/amen_campus_r.py"
Log: amen_campus_r.txt next to this script.
Model: SubQ Savant 1.4 Free
"""
import json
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

P = "amcpx_"
FOLDER = "City/Amenities/Campus"
THEME = "campus"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on main). A key with no
# loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "basin_wall": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_floor": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "coping": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", LX + "M_Lifex_LeafB"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "sand_wet": [SF + "MI_SF_Sand", "/Game/Bay/M_Bay_Sand"],
    "slide_red": [LX + "M_Lifex_AwningRed", "/Game/City/Traffic/M_Traf_Paint_red"],
    "slide_gold": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
}

SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")
NAMES = {
    "lagoon": ["Stillwater Lagoon", "The Long Water", "Kestrel Lagoon", "Merrow Basin"],
    "tower": ["The Flume Stack", "Surge Tower", "Crestfall Slides", "The Spillway"],
    "deck": ["Alder Sky Pool", "Merrow Roof Club", "Sable Terrace", "The Quenby Deck"],
}

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []          # (ride label, json dict) written at the end of a successful run
M = {}              # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)
MAX_LIGHTS = 22        # shadowless point lights, budget for the whole job
LIGHTS = [0]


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


# ------------------------------------------------------------------ transforms and instancing (the district kit)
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "bulb", "fire", "uplight")  # never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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
            if LIGHTS[0] >= MAX_LIGHTS:
                log(f"  light budget reached: {li[0]} not placed")
                continue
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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    LIGHTS[0] += 1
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


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at the top of a slide: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log(f"  ride mark {P + label} tagged WurkRide at ({x:.0f},{y:.0f},{z:.0f})")
    except Exception as e:  # noqa: BLE001
        log(f"  ride mark {P + label} at ({x:.0f},{y:.0f},{z:.0f}) (tag not set: {e}; find it by label)")
    bump("ride marks")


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


# ------------------------------------------------------------------ ground, lots, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth rim stand on ground
    that varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none of
    the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def basin_plinth(f, s, bcx, bcy, bhx, bhy):
    """A plinth like plinth(), but body and cap are four boxes round a shaft left open over the basin's outer faces
    (centre bcx, bcy; half sizes bhx, bhy, drawn inside the basin walls), so the basin floor, walls and water show
    instead of being buried in stone (see fix 264)."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    zb = s["mn"] - PLINTH_BELOW - s["base"]
    for w2, d2, z0, z1, label, mk in ((w, d, zb, -6.0, "plinth", "plinth"),
                                      (w + 8.0, d + 8.0, -6.0, 0.5, "plinth_cap", "plinth_cap")):
        f.box(label, mk, 0.0, (-d2 / 2.0 + bcy - bhy) / 2.0, z0, z1, w2, (bcy - bhy) - (-d2 / 2.0))
        f.box(label, mk, 0.0, (bcy + bhy + d2 / 2.0) / 2.0, z0, z1, w2, (d2 / 2.0) - (bcy + bhy))
        f.box(label, mk, (-w2 / 2.0 + bcx - bhx) / 2.0, bcy, z0, z1, (bcx - bhx) - (-w2 / 2.0), 2 * bhy)
        f.box(label, mk, (bcx + bhx + w2 / 2.0) / 2.0, bcy, z0, z1, (w2 / 2.0) - (bcx + bhx), 2 * bhy)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm. More than 24 risers: logged and
    skipped (a flight built here could not meet the ground at a walkable pitch)."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights")
    return n


def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a 6 m lattice, keeping
    the footprint and its plinth rim at least INSET inside the block line. The front (+x local) faces the nearest
    block edge. Sorted by the block's given order first (the quad block first), then most interior first, with a
    seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("amen_campus_r-" + kind))
    rank = {bl: i for i, bl in enumerate(blocks)}
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))   # east, north, west, south
                edge_dist, yaw = min(edges)
                r = math.radians(yaw)
                hx = abs(math.cos(r)) * (w + 2 * RIM) / 2.0 + abs(math.sin(r)) * (d + 2 * RIM) / 2.0
                hy = abs(math.sin(r)) * (w + 2 * RIM) / 2.0 + abs(math.cos(r)) * (d + 2 * RIM) / 2.0
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random()))
                cy += step
            cx += step
    spots.sort(key=lambda s: (rank[s[3]], -int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A small street or garden tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for _i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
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
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge. The length runs along local x."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats (their own batch key), cast end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "steel", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, umbrella_mk="umbrella", chairs=2, yaw0=0.0):
    """A round cafe table with bistro chairs facing it and, if umbrella_mk, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = yaw0 + k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella_mk:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella_mk, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def sofa(f, lx, ly, z0, yaw, mk, width=200.0):
    """A low lounge sofa facing local +x of its turn: base, backrest behind (-x), arms, two seat cushions."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", mk, 0.0, 0.0, 0.0, 40.0, 85.0, width)
    sf.box("sofa_back", mk, -36.0, 0.0, 40.0, 82.0, 16.0, width)
    sf.box("sofa_cushion", "linen_chalk", 6.0, -width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    sf.box("sofa_cushion", "linen_chalk", 6.0, width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", mk, 0.0, sy * (width / 2.0 - 9.0), 0.0, 62.0, 85.0, 18.0)
    for dx in (-34.0, 34.0):
        for dy in (-1.0, 1.0):
            sf.box("sofa_leg", "black", dx, dy * (width / 2.0 - 14.0), -8.0, 0.0, 5.0, 5.0)
    bump("sofas")


def bar_stool(f, lx, ly, z0, yaw=0.0):
    """A bar stool: round seat at 78 cm, a slim stem, a disc foot and a foot ring."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("stool_seat", "dark_metal", 0.0, 0.0, 74.0, 82.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 4.0, 74.0, 3.0)
    sf.cyl("stool_foot", "black", 0.0, 0.0, 0.0, 4.0, 19.0)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, 24.0, 27.0, 17.0)
    bump("bar stools")


def bottles(f, rng, lx, ly, z0, width, n=7):
    """A row of back-bar bottles on a shelf along ly: small cylinders in amber, green and clear glass, steel necks."""
    mats = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n + rng.uniform(-4.0, 4.0)
        f.cyl("bottle", mats[i % 3], lx, ly + u, z0, z0 + 26.0, 4.2)
        f.cyl("bottle_neck", "steel", lx, ly + u, z0 + 26.0, z0 + 33.0, 1.6)
    bump("bottles", n)


def string_lights(f, p0, p1, sag=55.0):
    """A festoon string between two points (lx, ly, z) in frame f: short wire segments on a sagging curve and a
    warm globe bulb every other joint."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(4, int(dist / 45.0))
    yaw = math.degrees(math.atan2(dy, dx))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(n):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2.0, (pts[i][1] + pts[i + 1][1]) / 2.0
        mz = (pts[i][2] + pts[i + 1][2]) / 2.0
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2])
        f.boxc("string_wire", "black", mx, my, mz, seg + 4.0, 1.8, 1.8, yaw=yaw)
        if i % 2 == 0:
            f.ell("string_bulb", "bulb", pts[i][0], pts[i][1], pts[i][2] - 9.0, 5.5, 5.5, 7.0)
    bump("string lights")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit with a warm glow and four low sofas round it, backs outward, facing the fire."""
    f.cyl("firepit", "stone_white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 44.0, 48.0)
    f.light("fire_light", lx, ly, z0 + 95.0, 260.0, 520.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 215.0, 0.0)
        sofa(f, sx, sy, z0, a + 180.0, rng.choice(SOFA), width=190.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low white frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_panel", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk):
    """A round beach umbrella: a steel pole in a weighted base and an eight-panel canopy."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 250.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, curtains tied back at the front
    (+x local) corners and drawn at the back, a cushioned day bed, a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("linen_chalk", "awning_cream"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white_panel", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "linen_chalk", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                           # tied back at the front
        cf.box("cabana_curtain", "linen_chalk", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white_panel", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "linen_chalk", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", rng.choice(SOFA), -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    cf.light("cabana_light", 0.0, 0.0, 220.0, 120.0, 450.0, (255, 214, 170))
    bump("cabanas")


def glass_rail(f, lx0, lx1, ly0, ly1, z0, gap=None):
    """A glass panel rail with a steel top rail along one straight edge from (lx0, ly0) to (lx1, ly1) at deck z0.
    gap, if given, is (lo, hi) along the edge's length to leave open (an entrance or roof access)."""
    length = math.hypot(lx1 - lx0, ly1 - ly0)
    if length < 1.0:
        return
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    segs = []
    if gap is None:
        segs = [(0.0, length)]
    else:
        if gap[0] > 30.0:
            segs.append((0.0, gap[0]))
        if length - gap[1] > 30.0:
            segs.append((gap[1], length))
    for (a, b) in segs:
        seg_len = b - a
        mid = (a + b) / 2.0
        mx, my = lx0 + (lx1 - lx0) * mid / length, ly0 + (ly1 - ly0) * mid / length
        f.boxc("rail_glass", "glass", mx, my, z0 + 57.0, seg_len, 3.0, 104.0, yaw=yaw)
        f.boxc("rail_top", "steel", mx, my, z0 + 112.0, seg_len, 7.0, 6.0, yaw=yaw)
        np_ = max(2, int(seg_len // 450.0) + 1)
        for i in range(np_):
            t = a + seg_len * i / (np_ - 1.0)
            px, py = lx0 + (lx1 - lx0) * t / length, ly0 + (ly1 - ly0) * t / length
            f.cyl("rail_post", "steel", px, py, z0, z0 + 112.0, 3.5)
    bump("glass rail runs")


def name_sign(f, label, name, lx, ly, z0, z1, width, size=44.0, board_mk="dark_metal", facing_yaw=0.0,
              posts=True):
    """A lit name board on a fascia facing local +x (turned facing_yaw more): a dark board with a brass edge and
    light lettering. lx, ly is the face it mounts on; z0..z1 are frame-local heights (the sub-frame keeps z 0).
    With posts, two stone posts carry a freestanding board from the deck; without, the board mounts on works behind
    it (a canopy, a wall)."""
    sf = f.sub(lx, ly, yaw=facing_yaw)
    if posts:
        for sgn in (-1.0, 1.0):
            sf.box(label + "_post", "stone_white", -30.0, sgn * (width / 2.0 - 15.0), -0.5, z0, 16.0, 16.0)
    sf.box(label + "_board", board_mk, 6.0, 0.0, z0, z1, 6.0, width)
    sf.box(label + "_edge", "brass", 10.0, 0.0, z1 - 2.0, z1, 3.0, width)
    sf.text(label + "_text", name, 12.0, 0.0, (z0 + z1) / 2.0, size, (255, 238, 205))
    bump("name signs")


def totem(f, name, lx, ly, z0, tag):
    """A freestanding entrance totem: a stone pier, a glowing name panel on both faces, a cap and an uplight."""
    f.box("totem_pier", "stone_white", lx, ly, z0, z0 + 260.0, 60.0, 220.0)
    for sgn in (-1.0, 1.0):
        f.box("totem_panel", "dark_metal", lx + sgn * 33.0, ly, z0 + 130.0, z0 + 230.0, 6.0, 200.0)
        f.text("totem_text", name, lx + sgn * 39.0, ly, z0 + 180.0, 34.0, (255, 238, 205),
               yaw=0.0 if sgn > 0 else 180.0)
    f.box("totem_cap", "stone_cream", lx, ly, z0 + 260.0, z0 + 272.0, 80.0, 240.0)
    f.cyl("totem_uplight", "uplight", lx, ly, z0, z0 + 5.0, 16.0)
    bump("totems")


def lifeguard(f, lx, ly, z0, yaw):
    """A lifeguard stand: four splayed legs, a high cab with a shaded seat, a footboard and a red rescue board."""
    gf = f.sub(lx, ly, yaw, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_leg", "white_panel", sx * 70.0, sy * 55.0, 0.0, 260.0, 12.0, 12.0)
    gf.box("guard_floor", "white_panel", 0.0, 0.0, 260.0, 272.0, 220.0, 170.0)
    gf.box("guard_back", "white_panel", -104.0, 0.0, 272.0, 420.0, 12.0, 170.0)
    gf.box("guard_seat", "awning_navy", -60.0, 0.0, 300.0, 316.0, 60.0, 120.0)
    gf.box("guard_roof", "awning_cream", 0.0, 0.0, 420.0, 432.0, 260.0, 210.0)
    for sx in (-1.0, 1.0):
        gf.box("guard_roof_post", "steel", sx * 115.0, 80.0, 272.0, 420.0, 8.0, 8.0)
    gf.box("guard_board", "slide_red", 60.0, -40.0, 120.0, 240.0, 8.0, 46.0)   # rescue board on the side
    bump("lifeguard stands")


def swim_up_bar(f, rng, lx, ly, z0, yaw, width, name):
    """A swim-up bar in the water: a stone counter island with a pale top, stools standing in the water on the
    serving side, a back shelf with bottles, pendant globes and the name on the counter face. z0 is the deck top;
    the water surface is 100 cm below it."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("swim_counter", "stone_cream", 0.0, 0.0, -190.0, -40.0, 90.0, width)
    bf.box("swim_top", "table_top", 0.0, 0.0, -40.0, -32.0, 120.0, width + 20.0)
    bf.box("swim_shelf", "dark_metal", -70.0, 0.0, -120.0, -60.0, 30.0, width - 60.0)
    bottles(bf, rng, -70.0, 0.0, -60.0, width - 80.0, n=7)
    bf.text("swim_name", name, 48.0, 0.0, -100.0, 26.0, (255, 238, 205))
    for i in range(max(2, int(width // 130.0))):
        u = -width / 2.0 + width * (i + 0.5) / max(2, int(width // 130.0))
        bf.cyl("swim_stool_seat", "dark_metal", 130.0, u, -96.0, -74.0, 22.0)   # stools stand in the water
        bf.cyl("swim_stool_stem", "steel", 130.0, u, -190.0, -74.0, 3.0)
    for sgn in (-1.0, 1.0):                           # two posts in the water carry the pendant beam
        bf.box("swim_post", "dark_metal", 0.0, sgn * (width / 2.0 - 20.0), -190.0, 250.0, 14.0, 14.0)
    bf.box("swim_beam", "dark_metal", 0.0, 0.0, 250.0, 262.0, 14.0, width - 20.0)
    for i in range(3):
        u = -width / 3.0 + i * width / 3.0
        bf.cyl("swim_pendant_rod", "black", 0.0, u, 130.0, 250.0, 2.0)
        bf.ell("swim_pendant", "bulb", 0.0, u, 118.0, 10.0, 10.0, 12.0)
    bf.light("swim_light", 0.0, 0.0, 100.0, 350.0, 800.0)
    bump("swim-up bars")


# ------------------------------------------------------------------ water basins (open shafts, never solid slabs)
def basin(f, bcx, bcy, hx, hy, depth, beach=None):
    """An open rectangular pool basin: floor, four walls (coping laid by the caller), water with submerged steps.
    hx, hy are half sizes to the water faces; floor top is depth below the frame. beach, if given, is the half width
    (local x) of a sand wedge sloping from the deck into the water at the +x end, built as closed steps so no two
    sand faces share a height; the steps below the waterline are the wet sand."""
    f.box("basin_floor", "basin_floor", bcx, bcy, -depth - 12.0, -depth, 2 * hx, 2 * hy)
    f.box("basin_wall_n", "basin_wall", bcx, bcy + hy - 15.0, -depth - 12.0, 0.5, 2 * hx, 30.0)
    f.box("basin_wall_s", "basin_wall", bcx, bcy - hy + 15.0, -depth - 12.0, 0.5, 2 * hx, 30.0)
    f.box("basin_wall_w", "basin_wall", bcx - hx + 15.0, bcy, -depth - 12.0, 0.5, 30.0, 2 * hy)
    f.box("basin_wall_e", "basin_wall", bcx + hx - 15.0, bcy, -depth - 12.0, 0.5, 30.0, 2 * hy)
    wl = -100.0                                   # water surface: 100 cm below the deck top
    f.box("basin_water", "pool_water", bcx, bcy, wl - 6.0, wl, 2 * hx - 56.0, 2 * hy - 56.0)
    # submerged steps down the west wall: four treads a swimmer can see under the surface
    for k in range(4):
        top = wl - 70.0 + k * 20.0
        f.box("basin_step", "basin_floor", bcx - hx + 60.0 + k * 34.0, bcy, top - 8.0, top, 34.0, 300.0)
    if beach is not None:
        bw = beach
        n = 6
        for k in range(n):                        # sand wedge: deck height down to the basin floor, closed steps
            t0, t1 = k / float(n), (k + 1) / float(n)
            x0 = bcx + hx - bw + bw * t0
            x1 = bcx + hx - bw + bw * t1
            ztop = 0.5 - (depth + 0.5) * (t1 ** 1.15)
            zbot = 0.5 - (depth + 0.5) * (t0 ** 1.15) if k else 0.5
            mk = "sand_wet" if ztop < wl + 12.0 else "sand"
            f.box("beach_sand", mk, (x0 + x1) / 2.0, bcy, min(ztop, zbot) - 14.0, max(ztop, zbot),
                  x1 - x0 + 4.0, 2 * hy - 56.0)
    bump("basins")


def coping(f, bcx, bcy, hx, hy, over=45.0):
    """A pale stone coping rim round a basin: four strips, 0.5 cm proud of the deck, never over the water."""
    f.box("coping_n", "coping", bcx, bcy + hy + over / 2.0 - 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_s", "coping", bcx, bcy - hy - over / 2.0 + 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_w", "coping", bcx - hx - over / 2.0 + 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    f.box("coping_e", "coping", bcx + hx + over / 2.0 - 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    bump("copings")


# ------------------------------------------------------------------ lagoon dressing
def daybed(f, lx, ly, z0, yaw, mk):
    """A pool daybed: a low white frame on short legs, a thick mattress, a raised back and a pillow; the back is on
    the -x side, so it faces local +x of its turn."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("daybed_base", "white_panel", 0.0, 0.0, 10.0, 28.0, 200.0, 110.0)
    for dx in (-85.0, 85.0):
        for dy in (-45.0, 45.0):
            df.box("daybed_leg", "steel", dx, dy, 0.0, 10.0, 5.0, 5.0)
    df.box("daybed_mattress", mk, 4.0, 0.0, 28.0, 44.0, 192.0, 102.0)
    df.boxc("daybed_back", mk, -94.0, 0.0, 60.0, 10.0, 100.0, 36.0, pitch=-16.0)
    df.ell("daybed_pillow", "linen_chalk", -72.0, 0.0, 50.0, 16.0, 30.0, 9.0)
    bump("daybeds")


def towel_stack(f, lx, ly, z0):
    """A folded towel stack on a slatted low table."""
    f.box("towel_table", "table_top", lx, ly, z0, z0 + 22.0, 90.0, 60.0)
    for k, mk in enumerate(("linen_chalk", "linen_teal", "linen_chalk")):
        f.box("towel", mk, lx, ly, z0 + 22.0 + k * 5.0, z0 + 26.0 + k * 5.0, 74.0, 46.0)
    bump("towels")


def outdoor_shower(f, lx, ly, z0):
    """A pool shower: a pale stone base, a slim steel riser, a head and a fine falling water column."""
    f.box("shower_base", "coping", lx, ly, z0, z0 + 6.0, 120.0, 120.0)
    f.cyl("shower_riser", "steel", lx - 40.0, ly, z0 + 6.0, z0 + 245.0, 3.0)
    f.rod("shower_arm", "steel", lx - 15.0, ly, z0 + 245.0, 54.0, 2.5, pitch=90.0)
    f.cyl("shower_head", "steel", lx + 12.0, ly, z0 + 238.0, z0 + 244.0, 13.0)
    f.cyl("shower_water", "pool_water", lx + 12.0, ly, z0 + 6.0, z0 + 236.0, 2.5)
    bump("showers")


def beach_kiosk(f, rng, lx, ly, z0, name):
    """A little beach bar: four timber posts under a thatch cone, a stone counter with a pale top, shelves of
    bottles, three stools in the sand and a lit name on the counter face."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("kiosk_post", "table_top", lx + sx * 180.0, ly + sy * 220.0, z0, z0 + 250.0, 8.0, 8.0)
    f.cone("kiosk_thatch", "sand", lx, ly, z0 + 250.0, z0 + 340.0, 280.0)
    f.cyl("kiosk_counter", "stone_cream", lx, ly, z0, z0 + 100.0, 190.0)
    f.cyl("kiosk_top", "table_top", lx, ly, z0 + 100.0, z0 + 108.0, 205.0)
    f.box("kiosk_back", "dark_metal", lx - 120.0, ly, z0 + 108.0, z0 + 240.0, 20.0, 380.0)
    for k in range(2):
        f.box("kiosk_shelf", "steel", lx - 100.0, ly, z0 + 150.0 + k * 44.0, z0 + 154.0 + k * 44.0, 40.0, 340.0)
        bottles(f, rng, lx - 100.0, ly, z0 + 154.0 + k * 44.0, 320.0, n=6)
    f.text("kiosk_name", name, lx - 190.0, ly, z0 + 70.0, 16.0, (255, 238, 205), yaw=180.0)
    for k in range(3):
        bar_stool(f, lx + 260.0, ly - 160.0 + k * 160.0, z0, yaw=90.0)
    bump("beach kiosks")


def sandcastle(f, lx, ly, z0):
    """A sandcastle: a ring of little towers, a keep and a cone roof."""
    f.cyl("castle_keep", "sand", lx, ly, z0, z0 + 46.0, 34.0)
    f.cone("castle_roof", "sand", lx, ly, z0 + 46.0, z0 + 78.0, 30.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 45.0, 0.0)
        f.cyl("castle_tower", "sand", x, y, z0, z0 + 30.0, 12.0)
        f.cone("castle_turret", "sand", x, y, z0 + 30.0, z0 + 48.0, 10.0)
    f.box("castle_wall", "sand", lx, ly, z0, z0 + 16.0, 96.0, 96.0)
    bump("sandcastles")


def beach_ball(f, lx, ly, z0, mk="slide_red"):
    f.ell("beach_ball", mk, lx, ly, z0 + 16.0, 16.0, 16.0, 16.0)
    f.ell("beach_ball_band", "linen_chalk", lx, ly, z0 + 16.0, 16.2, 6.0, 16.2, yaw=30.0)
    bump("beach balls")


# ------------------------------------------------------------------ the lagoon
def build_lagoon(b, clear, s, rng, name, tag):
    """A lagoon pool on its plinth: an open basin with a sand beach, a swim-up bar, cabanas, loungers, umbrellas,
    a beach kiosk, fire pit, lifeguard stand, palms, string lights over the water and an entrance totem."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    hx, hy = w / 2.0 - 800.0, d / 2.0 - 650.0
    depth = 175.0
    basin_plinth(f, s, 0.0, 0.0, hx + 10.0, hy + 10.0)
    basin(f, 0.0, 0.0, hx, hy, depth, beach=900.0)
    coping(f, 0.0, 0.0, hx, hy)
    # the sand apron runs on from the beach onto the deck, a hand's width below the coping
    f.box("beach_apron", "sand", hx + 230.0, 0.0, 0.5, 4.0, 400.0, 2 * hy - 60.0)
    f.box("beach_apron_edge", "sand_wet", hx + 445.0, 0.0, 0.5, 3.0, 30.0, 2 * hy - 60.0)
    # swim-up bar across the far (-x) end, standing in the water
    swim_up_bar(f, rng, -hx + 320.0, 0.0, 0.0, 0.0, min(1400.0, 2 * hy - 700.0), name)
    # cabanas along the south edge, loungers with umbrellas along the north
    for k in range(3):
        cabana(f, rng, -hx / 2.0 + k * (hx / 1.6), -hy - 330.0, 0.5, 90.0)
    for k in range(4):
        u = -hx / 2.0 + k * (hx / 1.5)
        lounger(f, u, hy + 330.0, 0.5, -90.0, rng.choice(SOFA))
        if k % 2 == 0:
            umbrella(f, u + 130.0, hy + 330.0, 0.5, rng.choice(("umbrella", "awning_navy", "awning_teal")))
    for (px, py) in ((-hx - 330.0, -hy - 330.0), (-hx - 330.0, hy + 330.0), (hx + 330.0, hy + 330.0)):
        palm(f, rng, px, py, 0.5, 720.0, uplight=True, light=(px < 0))
    tree(f, rng, -hx - 520.0, 0.0, 20.5, rng.uniform(760.0, 900.0), leaf=rng.choice(("leaf", "leaf2")), grate=False)
    fire_pit(f, rng, hx + 330.0, -hy - 330.0, 0.5)
    lifeguard(f, -hx - 330.0, hy + 200.0, 0.5, 0.0)
    for sy in (-1.0, 1.0):
        bench(f, hx + 180.0, sy * (hy - 260.0), 4.0, 90.0)                 # on the sand apron
        planter_bed(f.sub(hx - 200.0, sy * (hy + 650.0), yaw=90.0), rng, 0.0, 0.0, 0.5, 250.0, 90.0,
                    flowers=rng.choice(("flower_red", "flower_gold", "flower_white")))
    # beach dressing on the sand apron
    beach_kiosk(f, rng, hx + 650.0, -hy + 420.0, 0.5, name)
    sandcastle(f, hx + 330.0, hy - 380.0, 4.0)
    beach_ball(f, hx + 250.0, hy - 900.0, 4.0)
    beach_ball(f, hx + 420.0, hy - 1250.0, 4.0, mk="slide_gold")
    f.box("beach_towel", "linen_teal", hx + 380.0, hy - 620.0, 4.0, 7.0, 180.0, 90.0, yaw=20.0)
    # string lights over the water on two tall posts on the deck at the beach end
    for sy in (-1.0, 1.0):
        f.cyl("string_post", "black", hx + 500.0, sy * (hy - 120.0), 0.5, 560.0, 5.0)
    string_lights(f, (hx + 500.0, -(hy - 120.0), 560.0), (hx + 500.0, hy - 120.0, 560.0))
    totem(f, name, hx - 300.0, -hy + 500.0, 0.5, tag)
    steps_down(f, clear, s, -1.0, 500.0, lx=w / 2.0 - 900.0, what="lagoon steps")
    f.light("lagoon_light", 0.0, 0.0, 320.0, 380.0, 1400.0, (255, 224, 180))
    bump("lagoons")
    log(f"  lagoon '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}, "
        f"{2 * hx:.0f} x {2 * hy:.0f} cm water")


# ------------------------------------------------------------------ the slide tower
TOWER_H = 1050.0      # platform top above the deck
FLUME_W = 150.0       # flume width (ride json width)


def slide_path(sx, sy, sz, yaw0, curve, drop, n=12, reach=170.0):
    """Centreline points of one slide: from the tower top, turning curve degrees while descending drop cm.
    Returns [(x, y, z, yaw)] in the site frame, pool-ward. The drop quickens down the flume (about 0.58x mean
    fall on the first segment, 1.5x on the last), so the whole drop is spent reaching the splash pool."""
    pts = []
    yaw = yaw0
    x, y, z = sx, sy, sz
    for i in range(n + 1):
        pts.append((x, y, z, yaw))
        t = (i + 1) / float(n)
        yaw = yaw0 + curve * t
        step = reach * (0.72 + 0.55 * t)
        x += math.cos(math.radians(yaw)) * step
        y += math.sin(math.radians(yaw)) * step
        z -= drop * (0.5 + t) / n
    return pts


def build_flume(f, b, pts, mk, skip=None):
    """A slide flume along path pts (site-frame): bottom, two side walls and a water strip per segment, support
    poles down to the deck every third joint. Returns the water-surface centreline in world coords."""
    line = []
    for i in range(len(pts) - 1):
        ax, ay, az, _yaw = pts[i]
        bx, by, bz, _yaw2 = pts[i + 1]
        mx, my, mz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        run = math.hypot(bx - ax, by - ay)
        seg = math.hypot(run, bz - az)
        pitch = -math.degrees(math.atan2(az - bz, run)) if run > 1.0 else 0.0
        wx, wy = f.world(mx, my)
        wz = f.oz + mz
        b.box("flume_bottom", mk, wx, wy, wz - 8.0, seg + 30.0, FLUME_W, 8.0, f.yaw + yaw, pitch, 0.0)
        for sgn in (-1.0, 1.0):
            ox, oy = rel(0.0, 0.0, yaw, 0.0, sgn * (FLUME_W / 2.0 + 4.0))
            lx, ly = mx + ox, my + oy
            wx2, wy2 = f.world(lx, ly)
            b.box("flume_wall", mk, wx2, wy2, wz + 22.0, seg + 30.0, 8.0, 60.0, f.yaw + yaw, pitch, 0.0)
        b.box("flume_water", "pool_water", wx, wy, wz - 1.5, seg - 10.0, FLUME_W - 40.0, 5.0, f.yaw + yaw, pitch, 0.0)
        line.append((wx, wy, wz + 1.0))
        if i % 3 == 0:
            px, py = f.world(ax, ay)
            top = f.oz + az - 12.0
            in_pool = skip is not None and skip[0] <= ax <= skip[1] and skip[2] <= ay <= skip[3]
            if top - f.oz > 120.0 and not in_pool:
                b.cyl("flume_post", "steel", px, py, (top + f.oz) / 2.0, top - f.oz, 9.0)
                b.cyl("flume_foot", "black", px, py, f.oz + 3.5, 6.0, 20.0)
    ex, ey, ez, _ey = pts[-1]
    wx, wy = f.world(ex, ey)
    line.append((wx, wy, f.oz + ez + 1.0))
    bump("flume segments", len(pts) - 1)
    return line


def build_slide_tower(b, clear, s, rng, name, tag, ride_n):
    """A slide tower on its plinth: a steel tower with stairs to a railed top platform, two bright slides curving
    down into an open splash pool, a lifeguard stand and a name sign. Records both slides."""
    f = site_frame(b, s)
    w = s["w"]
    # splash pool in front (+x) of the tower: the shaft stays open over the basin
    phx, phy = 1000.0, 700.0
    pcx = 620.0
    basin_plinth(f, s, pcx, 0.0, phx + 10.0, phy + 10.0)
    basin(f, pcx, 0.0, phx, phy, 165.0)
    coping(f, pcx, 0.0, phx, phy)
    lifeguard(f, pcx, -phy - 420.0, 0.5, 90.0)
    # tower legs, braces and top platform
    tx, ty = -w / 2.0 + 1050.0, 0.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("tower_leg", "steel", tx + sx * 210.0, ty + sy * 210.0, 0.5, TOWER_H, 32.0, 32.0)
    for lvl in (280.0, 590.0, 860.0):
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", tx, ty + sy * 210.0, lvl, 452.0, 11.0, 11.0, yaw=0.0)
            f.boxc("tower_brace", "steel", tx, ty, lvl, 11.0, 432.0, 11.0, yaw=90.0)
    f.box("tower_platform", "deck", tx, ty, TOWER_H, TOWER_H + 14.0, 540.0, 540.0)
    glass_rail(f, tx - 270.0, tx + 270.0, ty - 270.0, ty - 270.0, TOWER_H + 14.0)
    # the south rail leaves a gap where the stair walkway lands; the east rail leaves the slide mouths open
    glass_rail(f, tx - 270.0, tx + 270.0, ty + 270.0, ty + 270.0, TOWER_H + 14.0, gap=(120.0, 430.0))
    glass_rail(f, tx + 270.0, tx + 270.0, ty - 270.0, ty - 210.0, TOWER_H + 14.0)
    glass_rail(f, tx + 270.0, tx + 270.0, ty + 210.0, ty + 270.0, TOWER_H + 14.0)
    # stairs up the south side: a straight flight with sloped rails, then a walkway to the platform
    nst = 21
    rise, run = TOWER_H / nst, 76.0
    for k in range(nst):
        top = rise * (k + 1) if k < nst - 1 else rise * (k + 1) - 2.0   # the last tread sits 2 cm under the walkway
        f.box("tower_stair", "steel", tx, ty + 920.0 - run * (k + 0.5), rise * k, top, 190.0, run + 6.0)
    rail_roll = -math.degrees(math.atan2(4.0 * rise, 4.0 * run))
    for sy in (-1.0, 1.0):
        for k in range(0, nst, 4):
            f.box("tower_stair_rail", "steel", tx + sy * 105.0, ty + 920.0 - run * (k + 2.0),
                  rise * (k + 2.0) + 146.0 - 4.0, rise * (k + 2.0) + 146.0 + 4.0, 8.0, 385.0, roll=rail_roll)
        for k in range(0, nst + 1, 4):
            f.box("tower_rail_post", "steel", tx + sy * 105.0, ty + 920.0 - run * k, rise * k, rise * k + 146.0,
                  6.0, 6.0)
    f.box("tower_walkway", "steel", tx, ty - 490.0, TOWER_H - 13.0, TOWER_H, 270.0, 455.0)
    for sx in (-1.0, 1.0):
        f.box("tower_walkway_post", "steel", tx + sx * 125.0, ty - 487.0, 0.5, TOWER_H - 13.0, 10.0, 10.0)
        for wy in (ty - 290.0, ty - 440.0, ty - 580.0, ty - 690.0):
            f.box("tower_walk_rail_post", "steel", tx + sx * 129.0, wy, TOWER_H, TOWER_H + 96.0, 6.0, 6.0)
        f.box("tower_walk_rail", "steel", tx + sx * 129.0, ty - 490.0, TOWER_H + 96.0, TOWER_H + 102.0, 6.0, 430.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("tower_canopy_post", "steel", tx + sx * 240.0, ty + sy * 240.0, TOWER_H + 14.0, TOWER_H + 300.0,
                  10.0, 10.0)
    f.box("tower_canopy", "awning_teal", tx, ty, TOWER_H + 300.0, TOWER_H + 312.0, 620.0, 620.0)
    # the name board hangs between the two back canopy posts, facing the slides and the pool
    name_sign(f, "tower_sign", name, tx - 240.0, 0.0, TOWER_H + 140.0, TOWER_H + 226.0, 460.0, size=50.0,
              facing_yaw=180.0, posts=False)
    f.light("tower_light", tx, ty, TOWER_H + 260.0, 400.0, 1000.0)
    # two slides off the platform: a left spiral and a right swoop into the splash pool
    top_z = TOWER_H - 40.0
    for j, (mk, curve) in enumerate((("slide_red", 34.0), ("slide_gold", -30.0))):
        pts = slide_path(tx + 270.0, ty + (j - 0.5) * 150.0, top_z, 0.0, curve, top_z - 40.0)
        line = build_flume(f, b, pts, mk, skip=(pcx - phx - 60.0, pcx + phx + 60.0,
                                                  -phy - 60.0, phy + 60.0))
        top = (line[0][0], line[0][1], line[0][2] + 110.0)
        exit_ = (line[-1][0], line[-1][1], f.oz - 80.0)
        ride = f"ride_{ride_n + j}"
        RIDES.append((ride, {"job": "amen_campus_r", "ride": f"{P}{ride}", "kind": "slide",
                             "width": FLUME_W, "points": [[round(v, 1) for v in p] for p in line + [exit_]],
                             "top": [round(v, 1) for v in top], "exit": [round(v, 1) for v in exit_]}))
        ride_mark(ride, top[0], top[1], top[2])
    # pool-side dressing: loungers, an umbrella, bollards, totem
    for k in range(3):
        lounger(f, pcx - 300.0 + k * 500.0, phy + 420.0, 0.5, -90.0, rng.choice(SOFA))
    umbrella(f, pcx + 500.0, phy + 720.0, 0.5, "awning_teal")
    for sy in (-1.0, 1.0):
        bollard(f, pcx + phx + 260.0, sy * (phy + 260.0), 0.5)
    totem(f, name, -w / 2.0 + 420.0, -s["d"] / 2.0 + 420.0, 0.5, tag)
    steps_down(f, clear, s, -1.0, 400.0, lx=-w / 2.0 + 600.0, what="slide tower steps")
    bump("slide towers")
    log(f"  slide tower '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ the dorm rooftop pool deck
def inst_boxes(prefixes):
    """World bounding boxes of every instance of every static-mesh instance component on actors whose label starts
    with one of prefixes (the way city_clear reads instanced meshes: one box per instance)."""
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not any(lab.startswith(pf) for pf in prefixes):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                pts = [t.transform_location(p) for p in corners]
                out.append((min(p.x for p in pts), max(p.x for p in pts),
                            min(p.y for p in pts), max(p.y for p in pts),
                            min(p.z for p in pts), max(p.z for p in pts)))
    return out


def _gap(a, b):
    return max(a[0] - b[1], b[0] - a[1], a[2] - b[3], b[2] - a[3], a[4] - b[5], b[4] - a[5], 0.0)


def wing_groups(boxes):
    """Dorm wings grouped into blocks: wings of one block touch each other, blocks stand far apart."""
    groups = []
    for bx in boxes:
        hit = [g for g in groups if any(_gap(bx, o) < 30.0 for o in g)]
        rest = [g for g in groups if g not in hit]
        merged = [bx]
        for g in hit:
            merged.extend(g)
        groups = rest + [merged]
    return groups


def wing_under(group, x, y, z):
    """True when a wing of the group is under (x, y) at roof height z (the deck edge rests on it)."""
    for b in group:
        if b[0] - 2.0 <= x <= b[1] + 2.0 and b[2] - 2.0 <= y <= b[3] + 2.0 and abs(b[5] - z) < 60.0:
            return True
    return False


def roof_z(clear, x, y):
    """The z of the top face under (x, y): a downward complex trace past HLOD stand-ins, the way
    city_rooftops.py finds roofs. None when there is no hit."""
    ignore = []
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z
    return None


def deck_site(clear, group):
    """A pool-deck rectangle on a dorm block: 16 x 22 m, tucked into one corner of the U so two of its edges lie
    on two wing roofs (support checked) and the other two look into the courtyard. Returns the first clear
    candidate (clearance checked 1 m above the roofs up to the tallest piece, 4 m from any rooftop plant)."""
    x0 = min(b[0] for b in group)
    x1 = max(b[1] for b in group)
    y0 = min(b[2] for b in group)
    y1 = max(b[3] for b in group)
    h = max(b[5] for b in group)
    w, d = 1600.0, 2200.0
    for sx, sy, yaw in ((-1.0, -1.0, 0.0), (1.0, -1.0, 90.0), (1.0, 1.0, 180.0), (-1.0, 1.0, 270.0)):
        corner = (x1 if sx > 0 else x0, y1 if sy > 0 else y0)
        r = math.radians(yaw)
        cx = corner[0] + math.cos(r) * w / 2.0 - math.sin(r) * d / 2.0
        cy = corner[1] + math.sin(r) * w / 2.0 + math.cos(r) * d / 2.0
        f = Frame(None, cx, cy, h, yaw)
        sup = []
        for edge in (0, 1):
            n = 30
            got = 0
            for i in range(n + 1):
                if edge == 0:
                    x, y = f.world(-w / 2.0, -d / 2.0 + d * i / n)
                else:
                    x, y = f.world(-w / 2.0 + w * i / n, -d / 2.0)
                if wing_under(group, x, y, h):
                    got += 1
            sup.append(got / float(n + 1))
        if min(sup) < 0.7:
            log(f"  dorm deck: corner ({sx:+.0f},{sy:+.0f}) not carried by the wings ({sup[0]:.0%}, {sup[1]:.0%})")
            continue
        bx0, bx1, by0, by1 = rect_bounds(cx, cy, w, d, yaw)
        why = clear.blocked_by(bx0, bx1, by0, by1, h + 1.0, h + 800.0, margin=400.0)
        if why is not None:
            log(f"  dorm deck: corner ({sx:+.0f},{sy:+.0f}) blocked by {why}")
            continue
        # the roof really is at h along the two supported edges (a downward trace, city_rooftops.py's way)
        bad = 0
        for edge in (0, 1):
            for i in range(6):
                if edge == 0:
                    x, y = f.world(-w / 2.0 + 40.0, -d / 2.0 + d * i / 5.0)
                else:
                    x, y = f.world(-w / 2.0 + w * i / 5.0, -d / 2.0 + 40.0)
                zr = roof_z(clear, x, y)
                if zr is None or abs(zr - h) > 30.0:
                    bad += 1
        if bad:
            log(f"  dorm deck: corner ({sx:+.0f},{sy:+.0f}): {bad}/12 roof traces not at the wing roof, skipped")
            continue
        return {"cx": cx, "cy": cy, "top": h + 35.0, "roof": h, "w": w, "d": d, "yaw": yaw,
                "x0": bx0, "x1": bx1, "y0": by0, "y1": by1}
    return None


def deck_bar(f, rng, lx, ly, width, name):
    """The deck's sunset bar: a dark counter with a stone top, a lit back shelf of bottles, stools facing it,
    pendant globes and the name on the counter face. It faces local +y."""
    bf = f.sub(lx, ly, yaw=90.0, z=0.0)          # sub-frame: +x local is the bar's front (+y of the deck)
    bf.box("bar_front", "dark_metal", 0.0, 0.0, 0.0, 96.0, 34.0, width)
    bf.box("bar_glow", "soffit_glow", -19.0, 0.0, 20.0, 90.0, 3.0, width - 20.0)
    bf.box("bar_top", "table_top", 4.0, 0.0, 96.0, 104.0, 82.0, width + 20.0)
    bf.box("bar_shelf_back", "dark_metal", -96.0, 0.0, 0.0, 190.0, 14.0, width)
    for k in range(2):
        bf.box("bar_shelf", "steel", -88.0, 0.0, 120.0 + k * 36.0, 124.0 + k * 36.0, 34.0, width - 30.0)
        bottles(bf, rng, -82.0, 0.0, 124.0 + k * 36.0, width - 60.0, n=8)
    bf.box("bar_beam", "black", 20.0, 0.0, 250.0, 256.0, 12.0, width)
    for sy in (-1.0, 1.0):
        bf.box("bar_beam_post", "black", 20.0, sy * (width / 2.0 - 8.0), 104.0, 250.0, 8.0, 8.0)
    for i in range(4):
        u = -width / 2.0 + width * (i + 0.5) / 4.0
        bf.cyl("bar_pendant_rod", "black", 20.0, u, 150.0, 250.0, 2.0)
        bf.ell("bar_pendant", "bulb", 20.0, u, 138.0, 10.0, 10.0, 12.0)
        bar_stool(bf, 74.0, u, 0.0, yaw=-90.0)
    bf.text("bar_name", name, 20.0, 0.0, 70.0, 26.0, (255, 238, 205))
    bf.light("bar_light", 0.0, 0.0, 180.0, 260.0, 700.0)
    bump("deck bars")


def build_dorm_deck(b, clear, s, rng, name):
    """The dorm rooftop pool deck: on the 16 x 22 m free roof over the courtyard, a paver deck with a raised pool,
    daybeds, two cabanas, a sunset bar, planters with palms and flowers, a roof-access house, glass rails on the
    open edges, string lights and warm lights."""
    f = Frame(b, s["cx"], s["cy"], s["top"], s["yaw"])
    w, d = s["w"], s["d"]
    # deck: a concrete slab 34 cm over the wings, topped with pavers
    f.box("deck_slab", "basin_floor", 0.0, 0.0, -34.0, -4.0, w, d)
    f.box("deck_field", "pavers", 0.0, 0.0, -4.0, 0.0, w, d)
    # glass rails on the two open edges
    glass_rail(f, -w / 2.0, w / 2.0, d / 2.0, d / 2.0, 0.0)
    glass_rail(f, w / 2.0, w / 2.0, -d / 2.0, d / 2.0, 0.0)
    # the raised pool near the open +x edge
    px, py = w / 2.0 - 450.0, 0.0
    raised_pool(f, px, py, 240.0, 480.0)
    # daybeds: a row facing the pool
    for k in range(6):
        daybed(f, -w / 2.0 + 650.0, -900.0 + k * 350.0, 0.0, 0.0, rng.choice(SOFA))
    # two cabanas on the supported side
    cabana(f, rng, -w / 2.0 + 260.0, -150.0, 0.0, 0.0)
    cabana(f, rng, -w / 2.0 + 260.0, 400.0, 0.0, 0.0)
    # the sunset bar along the open +y edge, east of the daybeds
    deck_bar(f, rng, 350.0, d / 2.0 - 260.0, 500.0, name)
    # roof-access house at the supported corner
    hf = f.sub(-w / 2.0 + 300.0, -d / 2.0 + 250.0)
    hf.box("access_base", "plinth", 0.0, 0.0, 0.0, 8.0, 400.0, 340.0)
    for sx in (-1.0, 1.0):
        hf.box("access_glass", "glass", sx * 190.0, 0.0, 8.0, 280.0, 3.0, 320.0)
    hf.box("access_glass", "glass", 0.0, -160.0, 8.0, 280.0, 380.0, 3.0)
    hf.box("access_door", "glass", 0.0, 160.0, 8.0, 240.0, 160.0, 3.0)
    for sy in (-1.0, 1.0):
        hf.box("access_frame", "steel", 0.0, sy * 162.0, 8.0, 280.0, 410.0, 6.0)
    hf.box("access_roof", "steel", 0.0, 0.0, 280.0, 296.0, 440.0, 380.0)
    hf.box("access_glow", "soffit_glow", 0.0, 156.0, 240.0, 244.0, 150.0, 8.0)
    hf.text("access_sign", name, 0.0, 170.0, 262.0, 14.0, (245, 238, 220))
    # planters, palms and flowers
    for (lx, ly) in ((w / 2.0 - 320.0, -d / 2.0 + 420.0), (200.0, -1000.0)):
        f.box("deck_planter", "planter", lx, ly, 0.0, 56.0, 160.0, 160.0)
        f.box("deck_planter_soil", "soil", lx, ly, 52.0, 56.0, 140.0, 140.0)
        palm(f.sub(lx, ly), rng, 0.0, 0.0, 52.0, 560.0, uplight=True, light=False)
    for (lx, ly) in ((-w / 2.0 + 120.0, 900.0), (w / 2.0 - 120.0, 600.0)):
        planter_bed(f.sub(lx, ly, yaw=90.0), rng, 0.0, 0.0, 0.0, 400.0 if lx < 0 else 500.0, 90.0,
                    flowers=rng.choice(("flower_white", "flower_red", "flower_gold")))
    for (lx, ly) in ((w / 2.0 - 80.0, -300.0), (w / 2.0 - 80.0, 300.0)):
        topiary(f, lx, ly, 0.0, kind=1, size=0.9)
    # amenities beside the pool
    outdoor_shower(f, w / 2.0 - 120.0, -750.0, 0.0)
    towel_stack(f, px - 420.0, -700.0, 0.0)
    bistro_set(f, rng, 300.0, -800.0, 0.0, umbrella_mk="awning_cream", chairs=2)
    # string lights from the access house to two pool-side posts
    for k in range(2):
        f.cyl("deck_string_post", "black", -w / 2.0 + 900.0 + k * 500.0, -d / 2.0 + 120.0, 0.0, 380.0, 4.5)
    string_lights(f, (-268.0, -d / 2.0 + 250.0, 305.0), (-w / 2.0 + 900.0, -d / 2.0 + 120.0, 386.0))
    string_lights(f, (-w / 2.0 + 900.0, -d / 2.0 + 120.0, 386.0), (-w / 2.0 + 1400.0, -d / 2.0 + 120.0, 380.0))
    # warm lights
    f.light("deck_light", px, py, 260.0, 380.0, 900.0, (255, 222, 178))
    f.light("deck_light", -w / 2.0 + 500.0, 0.0, 300.0, 320.0, 800.0, (255, 222, 178))
    bump("dorm decks")
    log(f"  dorm deck '{name}' on a {w / 100:.0f} x {d / 100:.0f} m roof at ({s['cx']:.0f},{s['cy']:.0f}) "
        f"yaw {s['yaw']:.0f}, roof {s['roof']:.0f}")


def raised_pool(f, pcx, pcy, hx, hy):
    """A raised pool on a deck: an open stone ring with tiled inner faces, a floor, water, a wide coping, a
    submerged bench, entry steps and a steel ladder. Never water inside a solid block: the ring is four walls."""
    t = 32.0
    f.box("pool_floor", "basin_floor", pcx, pcy, 0.5, 5.0, 2 * hx - 2 * t, 2 * hy - 2 * t)
    for s_ in (-1.0, 1.0):
        f.box("pool_wall", "basin_wall", pcx, pcy + s_ * (hy - t / 2.0), 0.5, 45.0, 2 * hx, t)
        f.box("pool_wall", "basin_wall", pcx + s_ * (hx - t / 2.0), pcy, 0.5, 45.0, t, 2 * hy - 2 * t)
        f.box("pool_tile", "linen_teal", pcx, pcy + s_ * (hy - t - 1.0), 5.0, 34.0, 2 * hx - 2 * t - 4.0, 2.0)
        f.box("pool_tile", "linen_teal", pcx + s_ * (hx - t - 1.0), pcy, 5.0, 34.0, 2.0, 2 * hy - 2 * t - 4.0)
    f.box("pool_water", "pool_water", pcx, pcy, 6.0, 36.0, 2 * hx - 2 * t - 8.0, 2 * hy - 2 * t - 8.0)
    # coping: four strips 14 cm proud, at 45..52
    f.box("pool_coping", "coping", pcx, pcy + hy + 6.0, 45.0, 52.0, 2 * hx + 28.0, 16.0)
    f.box("pool_coping", "coping", pcx, pcy - hy - 6.0, 45.0, 52.0, 2 * hx + 28.0, 16.0)
    f.box("pool_coping", "coping", pcx + hx + 6.0, pcy, 45.0, 52.0, 16.0, 2 * hy - 16.0)
    f.box("pool_coping", "coping", pcx - hx - 6.0, pcy, 45.0, 52.0, 16.0, 2 * hy - 16.0)
    # a submerged bench down the -x side and two entry steps on the +y side
    f.box("pool_bench", "basin_floor", pcx - hx + t + 45.0, pcy, 5.0, 26.0, 60.0, 2 * hy - 2 * t - 120.0)
    for k in range(2):
        f.box("pool_step", "coping", pcx, pcy + hy + 18.0 + k * 30.0, 0.5, 45.0 - k * 14.0, 140.0, 30.0)
    # steel ladder at the +y side
    for s_ in (-1.0, 1.0):
        f.cyl("pool_ladder", "steel", pcx + s_ * 24.0, pcy + hy - 60.0, 10.0, 100.0, 3.0)
    for k in range(3):
        f.rod("pool_ladder_rung", "steel", pcx, pcy + hy - 60.0, 30.0 + k * 22.0, 48.0, 2.5, pitch=90.0)
    bump("raised pools")


# ------------------------------------------------------------------ run
def block_order(blocks):
    """The campus blocks with the quad block first, then the rest by distance to the quad: 'by the quad' means
    next to it when there is room, and the whole district when there is not."""
    if not blocks:
        return []
    centre = DP.DISTRICTS[THEME]["centre"]
    def mid(bl):
        x0, x1, y0, y1 = OP.block(bl)
        return (x0 + x1) / 2.0, (y0 + y1) / 2.0
    quad = min(blocks, key=lambda bl: math.hypot(mid(bl)[0] - centre[0], mid(bl)[1] - centre[1]))
    return [quad] + sorted((b for b in blocks if b != quad),
                           key=lambda bl: math.hypot(mid(bl)[0] - mid(quad)[0], mid(bl)[1] - mid(quad)[1]))


def build_place(kind, b, clear, blocks, names, ride_n, near=None):
    """Find and build one place of the given kind into batch b (its own Batch first, merged on success).
    Returns (rides used, site). Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = {"lagoon": [(4000.0, 3000.0, 1000.0, 500.0), (3400.0, 2600.0, 1000.0, 500.0)],
             "tower": [(4200.0, 3000.0, 1700.0, 400.0), (3600.0, 2600.0, 1700.0, 400.0)]}[kind]
    for (w, d, h, slope) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        if near is not None:
            spots.sort(key=lambda sp: math.hypot(sp[0] - near[0], sp[1] - near[1]))
        s = find_site(clear, spots, w, d, h, f"{kind} {w / 100:.0f} x {d / 100:.0f} m", slope, 220)
        if s is None:
            continue
        local = Batch()
        n_rides = len(RIDES)
        rng = random.Random(OP.seed(f"amen-campus-{kind}-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else {"lagoon": "Stillwater Lagoon", "tower": "The Flume Stack"}[kind]
        used = 0
        try:
            if kind == "lagoon":
                build_lagoon(local, clear, s, rng, nm, s["block"])
                claim_site(clear, s)
            else:
                build_slide_tower(local, clear, s, rng, nm, s["block"], ride_n)
                claim_site(clear, s)
                used = 2
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {nm} (error)")
            del RIDES[n_rides:]
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return 0, None
        b.merge(local)
        return used, s
    SKIPPED.append(f"{kind} (no clear spot)")
    return 0, None


def place_dorm_decks(b, clear, names):
    """A pool deck on every dorm block found: its cmpx_ dorm wings are read from their instanced meshes, grouped
    into blocks, and the first corner deck that is carried by two wings and clear at roof level is built."""
    wings = inst_boxes(("cmpx_dorm_body_",))
    if not wings:
        log("dorm decks: no cmpx_ dorm wings in the level; nothing to deck")
        SKIPPED.append("dorm decks (no dorm blocks)")
        return
    groups = wing_groups(wings)
    log(f"dorm decks: {len(wings)} dorm wing bodies in {len(groups)} dorm block(s)")
    built = 0
    for gi, group in enumerate(groups):
        if built >= 3:
            log("dorm decks: 3 built, the rest skipped")
            break
        try:
            s = deck_site(clear, group)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED dorm deck search on block {gi}: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"dorm deck {gi} (search error)")
            continue
        if s is None:
            log(f"  dorm block {gi}: no clear 16 x 22 m corner deck carried by two wings; skipped")
            SKIPPED.append(f"dorm deck {gi} (no clear roof)")
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"amen-campus-deck-{gi}"))
        nm = names.pop() if names else "Alder Sky Pool"
        try:
            build_dorm_deck(local, clear, s, rng, nm)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED dorm deck on block {gi}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"dorm deck {gi} (error)")
            continue
        b.merge(local)
        clear.claim(s["x0"], s["x1"], s["y0"], s["y1"], s["roof"] + 1.0, s["roof"] + 800.0)
        built += 1
    if not built:
        log("dorm decks: none built")


def write_rides():
    """Write the ride centrelines for job 290 (the one data file this section asks for)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log(f"ride json: {path} ({js['kind']}, {len(js['points'])} points, width {js['width']})")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    blocks = block_order(DP.theme_blocks(THEME))
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log(f"blocks, quad first: {', '.join(blocks)}")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed("amen-campus-names-" + k)).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    lagoon_at = [None]
    ride_n = 0
    # the lagoon first (the largest footprint is the hardest to fit), then the tower beside it, then the dorm decks
    for kind in ("lagoon", "tower"):
        try:
            used, s = build_place(kind, batch, clear, blocks, names[kind], ride_n, near=lagoon_at[0])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for the {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} (search error)")
            used, s = 0, None
        if kind == "lagoon" and s is not None:
            lagoon_at[0] = (s["cx"], s["cy"])
        ride_n += used
        if s is None:
            log(f"no {kind} built this round (see skip lines above)")
    try:
        place_dorm_decks(batch, clear, names["deck"])
    except Exception as e:  # noqa: BLE001
        log(f"FAILED dorm deck search: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("dorm decks (error)")
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED writing ride json: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("ride json (error)")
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
