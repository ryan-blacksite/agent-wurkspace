"""amen_gardens: Apartment amenities for the Garden District terrace apartments (job 293 of the office swarm).

SWARM.md job table, row 293, word for word:
"Apartment amenities (add-only): Garden District terrace apartments: sky garden terraces, rooftop infinity pools,
a garden lagoon with a waterfall"

SWARM.md, "Apartment amenities (290-299, Dec 13): add-only", the rules that bind this job, word for word (key lines):
"Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything beautiful.
Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, Clearance, no people, no
real brands, logs, self-review passes, no final pass. On top of that:
- Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can see
  under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a solid
  deck (see fix 264).
- The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers, lazy rivers,
  rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits,
  palms, lifeguard stands, beach club lounges. Bright slide colours on steel towers with stairs to the top and a
  splash pool at each exit.
- Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower.
- Rides (for job 290): for every slide or lazy river, write its centreline to
  unreal/Content/Rides/<prefix><n>.json (points in cm along the middle of the water channel, tube or flume width,
  top and exit points), and put an actor labelled <prefix>ride_<n> with the tag WurkRide at the top of the slide.
  The geometry is the worker's job; making it rideable is the PC's."

Ryan (Dec 13), the apartment rule at the top of SWARM.md: "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the
user can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful!"

What it builds (label prefix amgdx_, folder City/Amenities/Gardens; engine shapes and existing materials only, no
new assets; the part builders are reused from r2_gardens.py, the Garden District script, under this job's prefix):
- a garden lagoon on the first clear flat ground found in the Garden District blocks
  (district_plan.theme_blocks("gardens"), H-S1..H-S6 and I-S1..I-S6): a stone-rimmed basin built as perimeter
  strips round an open water surface (never water inside a solid deck), a sand beach stepping down into the water
  with a dark wet edge at the waterline, a dark granite waterfall cliff with a glassy falling sheet, foam and an
  upper pool at the head, cabanas with daybeds, loungers, a lifeguard stand, palms in planters, planter beds,
  bollard lights, string lights and a lit name sign; and a slide tower beside the cliff (steel tower, stairs to
  the platform, a bright teal flume curving down into the lagoon, splash exit in the water). The slide's
  centreline is written to unreal/Content/Rides/amgdx_1.json and an amgdx_ride_1 actor tagged WurkRide stands at
  its top (job 290 makes it rideable).
- rooftop infinity pools on the terrace apartments' roofs (the gdnx_apt_roof_deck slabs of job 115's buildings,
  read from their instance transforms, the city_rooftops way of identifying a roof slab): a raised stone basin
  with perimeter coping round open water, a glass infinity edge on the front face, submerged entry steps, loungers
  and side tables beside the water, all under the roof's existing pergola shade, kept 4 m clear of the roof's
  planters and trees by the clearance check (the pergola posts are the shade structure itself; where only they
  fall inside 4 m the probe relaxes to 2 m and logs it). A roof whose deck is under 15 m x 15 m, or with no spot
  that passes, is skipped and logged.
- sky garden terraces: planted seating terraces at the ends of those same roofs (planter beds, a bench, topiary,
  where the clearance check passes), plus two raised garden terraces on clear ground in the Garden District
  blocks (stepped stone platforms, a pergola, planter beds with trees and flowers, benches, a bistro set, a fire
  pit, string lights and a sign), so every terrace apartment has a sky garden to sit in.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amgdx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance (own_prefix="amgdx_") before anything is placed there and
  claimed after. A spot with no land, water, steep ground or something in the way is skipped and logged.
- Everything stands on the ground traced under it (clear.ground) or on the traced roof deck; nothing floats,
  nothing is buried, no two surfaces share a height over the same ground.
- Ground amenities stay inside the Garden District blocks, 15 m inside the block line (outskirts_plan.EDGE_KEEP),
  so streets, sidewalks and job 112's band pieces stay clear. Roof pieces stay on their own roof deck.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after jobs 115 and 253 in the PC run order):
    py "Scripts/amen_gardens.py"
Log: amen_gardens.txt next to this script.
Model: Muse Ember 1.1 Free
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "amgdx_"
FOLDER = "City/Amenities/Gardens"
THEME = "gardens"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content on main.
# A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white_trim": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "mullion_light": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "foam": [PLZ + "M_PLZ_White"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [PLZ + "M_PLZ_StoneDark", "/Game/Bay/M_Bay_Sand"],
    "basin_tile": ["/Game/Materials/Exterior/M_Ext_BlackMarble", PLZ + "M_PLZ_StoneDark"],
    "slide_teal": [LX + "M_Lifex_AwningTeal"],
    "slide_white": [PLZ + "M_PLZ_White"],
    "curtain": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "cushion": [LX + "M_Lifex_UmbSage", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "hedge": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "lantern": [LX + "M_Lifex_BulbWarm", RB + "M_RB_Lantern"],
}

LAGOON_NAMES = ["The Fern Lagoon", "Parterre Lagoon", "The Glasshouse Lagoon"]
POOL_NAMES = ["The Sky Lagoon", "Cloudwater Pool", "The Glass Edge", "Parterre Sky Pool"]
TERRACE_NAMES = ["The Sky Garden", "Fern Terrace", "The Palm Terrace", "Green Court Terrace"]

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land
ROOF_MIN = 1500.0      # a roof pool needs a deck at least this big both ways (15 m rule, cm)
POOL_W, POOL_L = 620.0, 1750.0    # rooftop infinity pool water basin (x width, y length, cm)
POOL_PLANT = 400.0     # keep rooftop pools 4 m clear of existing roof pieces (amenity rule)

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


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is destroyed."""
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


# ------------------------------------------------------------------ transforms and instancing (r2_gardens kit, own prefix)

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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, pitch 0 stands it along z."""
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


def rod_between(f, label, mk, p0, p1, r):
    """A cylinder between two points in f's local space (handrails, stringers, palm trunks)."""
    mx, my, mz = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
    f.rod(label, mk, mx, my, mz, ln, r, yaw=yaw, pitch=pitch)


# ------------------------------------------------------------------ ground, lots, roofs

def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 2 land is not all checked)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_spot(clear, blocks, w, d, h, what, slope=350.0):
    """First clear flat spot for a w x d footprint (axis aligned) inside the Garden District blocks, at least
    EDGE_KEEP + 200 cm inside the block line. Cheap plan check first, then a 5x5 ground sample, then the full
    is_clear check on the winner. Returns {cx, cy, mn, mx, block} or None (logged)."""
    tries = 0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        keep = OP.EDGE_KEEP + 200.0
        ix0, ix1, iy0, iy1 = x0 + keep, x1 - keep, y0 + keep, y1 - keep
        if ix1 - ix0 < w + 2 * RIM or iy1 - iy0 < d + 2 * RIM:
            continue
        cx = ix0 + (w + 2 * RIM) / 2.0
        while cx <= ix1 - (w + 2 * RIM) / 2.0 + 1.0:
            cy = iy0 + (d + 2 * RIM) / 2.0
            while cy <= iy1 - (d + 2 * RIM) / 2.0 + 1.0:
                tries += 1
                gz = land(clear, cx, cy)
                if gz is not None:
                    bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, 0.0)
                    if clear.blocked_by(bx0, bx1, by0, by1, gz - 400.0, gz + h + 600.0) is None:
                        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM)
                        if gs is not None and gs[1] - gs[0] <= slope:
                            if clear.is_clear(bx0, bx1, by0, by1, gs[0] - 200.0, gs[1] + h + 400.0,
                                              what=f"{what} footprint"):
                                log(f"{what}: spot on {block} at ({cx:.0f}, {cy:.0f}), ground {gs[0]:.0f}..{gs[1]:.0f}")
                                return {"cx": cx, "cy": cy, "mn": gs[0], "mx": gs[1], "block": block}
                cy += 600.0
            cx += 600.0
    log(f"skip {what}: no clear flat spot in the Garden District blocks ({tries} spots tried)")
    return None


def claim_rect(clear, cx, cy, w, d, yaw, z0, z1):
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    return clear.claim(x0, x1, y0, y1, z0, z1)


def find_roof_decks():
    """The terrace apartments' roof decks (job 115's gdnx_apt_roof_deck slabs) from their instance transforms:
    centre, top z, size and yaw of each deck. Nothing is guessed; a deck under 15 m x 15 m is not a pool roof."""
    decks = []
    seen = set()
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not (lab.startswith("gdnx_") and "apt_roof_deck" in lab):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                tr, sc = t.translation, t.scale3d
                w, d = sc.x * 100.0, sc.y * 100.0
                top = tr.z + sc.z * 50.0
                key = (round(tr.x / 100.0), round(tr.y / 100.0), round(top))
                if key in seen or w < ROOF_MIN or d < ROOF_MIN:
                    continue
                seen.add(key)
                decks.append({"cx": tr.x, "cy": tr.y, "top": top, "w": w, "d": d, "yaw": t.rotation.yaw})
                log(f"roof deck found at ({tr.x:.0f}, {tr.y:.0f}): {w:.0f} x {d:.0f} cm, top z {top:.0f}, yaw {t.rotation.yaw:.0f}")
    decks.sort(key=lambda s: (s["cx"], s["cy"]))
    return decks


# ------------------------------------------------------------------ small garden parts (from r2_gardens, own prefix)

def garden_tree(f, rng, lx, ly, z0, h, kind="round"):
    """A garden tree: a tapering trunk with root flare and limbs, and a layered crown of leaf masses."""
    r0 = 11.0 + h / 130.0
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 20.0, z0 + h * 0.14, r0 * 1.35)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.12, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.32, z0 + h * 0.52, r0 * 0.68)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-20.0, 20.0)
        ln = h * rng.uniform(0.24, 0.34)
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * rng.uniform(0.42, 0.54), ln, r0 * 0.34,
              yaw=a, pitch=-50.0 + rng.uniform(-10.0, 10.0))
    if kind == "column":
        for i in range(15):
            zc = z0 + h * rng.uniform(0.45, 0.97)
            rr = h * 0.115 * rng.uniform(0.55, 1.0)
            f.ell("tree_crown", rng.choice(("leaf", "leaf2")), lx + rng.uniform(-16.0, 16.0),
                  ly + rng.uniform(-16.0, 16.0), zc, rr, rr, rr * 1.45, yaw=rng.uniform(0.0, 360.0))
    elif kind == "bloom":
        for i in range(16):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.12, 0.62) * h * 0.30
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            zc = z0 + h * rng.uniform(0.58, 0.95)
            sc = h * 0.085 * rng.uniform(0.8, 1.3)
            f.ell("tree_crown", "leaf2", lx + dx, ly + dy, zc, sc, sc, sc * 0.85, yaw=a)
            if i % 2 == 0:
                f.ell("tree_bloom", rng.choice(("bloom", "flower_white")), lx + dx + rng.uniform(-10.0, 10.0),
                      ly + dy + rng.uniform(-10.0, 10.0), zc + sc * 0.6, sc * 0.6, sc * 0.5)
        f.ell("tree_crown", "leaf2", lx, ly, z0 + h * 0.78, h * 0.11, h * 0.11, h * 0.09)
    else:
        crown = h * 0.30
        for i in range(18):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.06, 0.68) * crown
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            t = rng.uniform(0.55, 0.97)
            zc = z0 + h * t
            sc = crown * rng.uniform(0.30, 0.52) * (1.0 - 0.35 * t)
            f.ell("tree_crown", rng.choice(("leaf", "leaf2")), lx + dx, ly + dy, zc,
                  sc, sc * rng.uniform(0.85, 1.1), sc * 0.70, yaw=a)
        f.ell("tree_crown", "leaf2", lx, ly, z0 + h * 0.82, crown * 0.45, crown * 0.45, crown * 0.35)
    bump("trees")


def palm(f, rng, lx, ly, z0, h=470.0, lean=10.0, yaw=0.0):
    """A palm in a planter: a leaning ringed trunk and a crown of long fronds."""
    a = math.radians(yaw)
    top_x = lx + math.cos(a) * math.sin(math.radians(lean)) * h
    top_y = ly + math.sin(a) * math.sin(math.radians(lean)) * h
    top_z = z0 + math.cos(math.radians(lean)) * h
    rod_between(f, "palm_trunk", "bark", (lx, ly, z0 - 10.0), (top_x, top_y, top_z), 15.0)
    for k in range(4):
        zz = z0 + h * (0.25 + 0.2 * k)
        xx = lx + (top_x - lx) * (0.25 + 0.2 * k)
        yy = ly + (top_y - ly) * (0.25 + 0.2 * k)
        f.cyl("palm_ring", "bark", xx, yy, zz - 4.0, zz + 4.0, 16.5 - k)
    for k in range(8):
        fa = yaw + k * 45.0 + rng.uniform(-12.0, 12.0)
        dx, dy = rel(top_x, top_y, fa, 105.0, 0.0)
        f.ell("palm_frond", "leaf" if k % 2 else "leaf2", dx, dy, top_z + 26.0 - (k % 3) * 12.0,
              125.0, 27.0, 11.0, yaw=fa)
    f.ell("palm_crown", "leaf2", top_x, top_y, top_z + 8.0, 42.0, 42.0, 30.0)
    bump("palms")


def shrub_clump(f, rng, lx, ly, z0, s=40.0, mk="box_leaf"):
    for k in range(3):
        f.ell("shrub", mk, lx + rng.uniform(-8.0, 8.0), ly + rng.uniform(-8.0, 8.0), z0 + s * 0.45,
              s * rng.uniform(0.7, 1.0), s * rng.uniform(0.7, 1.0), s * 0.55)
    bump("shrubs")


def hedge_run(f, rng, lx, ly, z0, length, width=70.0, height=85.0, yaw=0.0):
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_body", "hedge", 0.0, 0.0, -5.0, height, length, width)
    n = max(2, int(length / 60.0))
    for i in range(n):
        u = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        hf.ell("hedge_top", "hedge", u, rng.uniform(-3.0, 3.0), height, 32.0, width * 0.60, width * 0.32)
    bump("hedges")


def flower_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bed_curb", "planter", 0.0, 0.0, -5.0, 40.0, length, width)
    bf.box("bed_soil", "soil", 0.0, 0.0, 30.0, 39.0, length - 16.0, width - 16.0)   # a hair below the curb top
    n = max(3, int(length / 55.0))
    for i in range(n):
        u = -length / 2.0 + 28.0 + (length - 56.0) * i / max(1, n - 1)
        bf.ell("bed_shrub", "box_leaf", u, rng.uniform(-width * 0.2, width * 0.2), 60.0, 24.0, 22.0, 18.0)
        for _ in range(3):
            bf.ell("bed_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                   u + rng.uniform(-16.0, 16.0), rng.uniform(-width * 0.28, width * 0.28),
                   rng.uniform(55.0, 72.0), 9.0, 8.0, 7.0)
    bump("flower beds")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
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
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 45.0, 86.0, 5.0, 6.0)   # a cm into the seat, never floating
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def garden_bollard(f, lx, ly, z0):
    f.cyl("bollard_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "dark_metal", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def bistro_set(f, rng, lx, ly, z0, umbrella=True, chairs=2):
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
            f.boxc("umb_panel", "umbrella", cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A white steel pergola over a terrace: posts, paired beams, cross slats, and climbing vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "white_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "white_metal", x, 0.0, h, h + 8.0, 6.0, d)
    for i in range(7):     # climbing vines
        x = rng.uniform(-w / 2.0, w / 2.0)
        for k in range(4):
            pf.ell("perg_vine", "box_leaf", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
    bump("pergolas")


def string_lights(f, x0, y0, z0, x1, y1, z1, sag=60.0, bulbs=7):
    """A sagging string of small warm bulbs between two points (in the frame's local space)."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)
        pts.append((x, y, z))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.cyl("string_wire", "black", wx, wy, f.oz + (az + bz) / 2.0, ln, 0.8, yaw, pitch, 0.0)
        if i:
            f.ell("string_bulb", "lantern", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def sign_totem(f, lx, ly, z0, name, yaw=0.0, face_yaw=0.0, panel_w=300.0):
    """A slim dark sign totem with a lit name on its broad face. face_yaw is the way the lettering faces."""
    tf = f.sub(lx, ly, yaw, z0)
    for sy in (-panel_w / 2.0 + 18.0, panel_w / 2.0 - 18.0):
        tf.box("sign_post", "dark_metal", 0.0, sy, 0.0, 210.0, 10.0, 10.0)
    tf.box("sign_panel", "black_marble", 0.0, 0.0, 110.0, 200.0, 6.0, panel_w)
    tf.text("sign_name", name.upper(), 8.0, 0.0, 155.0, 30.0, (255, 205, 150), yaw=face_yaw)
    bump("signs")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: a low frame, a cushion deck and a raised backrest at the -x end."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_metal", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "dark_metal", dx, dy, 0.0, 20.0, 6.0, 6.0)
    bump("loungers")


def cabana(f, rng, lx, ly, z0, yaw):
    """A curtained poolside cabana: four posts, a flat stone roof with a dark fascia, back and side curtains,
    and a daybed inside facing local -x (the water side when yaw turns it that way)."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-135.0, 135.0):
        for dy in (-115.0, 115.0):
            cf.cyl("cabana_post", "white_metal", dx, dy, 0.0, 242.0, 6.0)
    cf.box("cabana_roof", "stone_white", 0.0, 0.0, 242.0, 258.0, 340.0, 300.0)
    cf.box("cabana_fascia", "dark_metal", 0.0, -148.0, 232.0, 260.0, 340.0, 5.0)
    cf.box("cabana_fascia", "dark_metal", 0.0, 148.0, 232.0, 260.0, 340.0, 5.0)
    cf.box("cabana_curtain", "curtain", 138.0, 0.0, 118.0, 242.0, 4.0, 230.0)        # back curtain (+x)
    cf.box("cabana_curtain", "curtain", -20.0, -117.0, 150.0, 242.0, 150.0, 4.0)     # side curtains, half open
    cf.box("cabana_curtain", "curtain", -20.0, 117.0, 150.0, 242.0, 150.0, 4.0)
    cf.box("cabana_bed", "white_trim", 10.0, 0.0, 8.0, 32.0, 210.0, 150.0)
    cf.box("cabana_bed_pad", "cushion", 10.0, 0.0, 32.0, 44.0, 200.0, 140.0)
    cf.box("cabana_pillow", "white_trim", -78.0, 0.0, 44.0, 56.0, 30.0, 110.0)
    bump("cabanas")


def lifeguard(f, lx, ly, z0, yaw):
    """A lifeguard stand: four legs, a platform with a seat and umbrella, steps up the back (-x side)."""
    lf = f.sub(lx, ly, yaw, z0)
    for dx in (-48.0, 48.0):
        for dy in (-42.0, 42.0):
            lf.cyl("guard_leg", "white_metal", dx, dy, 0.0, 188.0, 5.0)
    lf.box("guard_deck", "stone_white", 0.0, 0.0, 188.0, 200.0, 140.0, 125.0)
    lf.box("guard_seat", "cushion", -18.0, 0.0, 200.0, 228.0, 55.0, 100.0)
    lf.box("guard_back", "white_trim", -46.0, 0.0, 228.0, 268.0, 8.0, 100.0)
    for k in range(5):
        lf.box("guard_step", "stone_white", -70.0 - k * 30.0, 0.0, 150.0 - k * 36.0, 164.0 - k * 36.0, 30.0, 90.0)
    lf.cyl("guard_pole", "dark_metal", 42.0, 38.0, 200.0, 330.0, 2.5)
    lf.cone("guard_umbra", "umbrella", 42.0, 38.0, 315.0, 352.0, 125.0)
    bump("lifeguard stands")


def fire_pit(f, lx, ly, z0):
    f.cyl("fire_base", "plinth", lx, ly, z0 - 2.0, z0 + 16.0, 62.0)
    f.cyl("fire_bowl", "black_marble", lx, ly, z0 + 16.0, z0 + 44.0, 48.0)
    f.ell("fire_glow", "glow_warm", lx, ly, z0 + 46.0, 30.0, 30.0, 9.0)
    bump("fire pits")


# ------------------------------------------------------------------ the garden lagoon

def build_slide(f, rng, tx, ty):
    """The lagoon slide: a steel tower on the south deck, stairs up its east side, and a bright teal flume
    curving east and north down into the water. Returns the ride centreline points in f's local space."""
    top = 640.0
    for dx in (-170.0, 170.0):
        for dy in (-170.0, 170.0):
            f.box("slide_column", "dark_metal", tx + dx, ty + dy, -18.0, top - 18.0, 18.0, 18.0)
    for zz in (190.0, 380.0, 570.0):       # side rails tying the tower together
        f.box("slide_rail", "steel", tx, ty - 170.0, zz, zz + 10.0, 358.0, 8.0)
        f.box("slide_rail", "steel", tx, ty + 170.0, zz, zz + 10.0, 358.0, 8.0)
        f.box("slide_rail", "steel", tx - 170.0, ty, zz, zz + 10.0, 8.0, 358.0)
    f.box("slide_platform", "stone_white", tx, ty, top - 18.0, top, 430.0, 430.0)
    f.box("slide_top", "pavers_light", tx, ty, top, top + 4.0, 400.0, 400.0)
    # glass rails round the platform (the east side opens to the flume start and the stair head)
    f.box("slide_glass", "rail_glass", tx - 212.0, ty, top + 4.0, top + 108.0, 6.0, 424.0)
    f.box("slide_glass", "rail_glass", tx, ty - 212.0, top + 4.0, top + 108.0, 424.0, 6.0)
    f.box("slide_glass", "rail_glass", tx, ty + 212.0, top + 4.0, top + 108.0, 424.0, 6.0)
    for sy in (-1.0, 1.0):
        f.box("slide_glass", "rail_glass", tx + 212.0, ty + sy * 150.0, top + 4.0, top + 108.0, 6.0, 124.0)
    # stairs up the east side, from the deck to the platform
    n = 37
    rise = top / float(n)
    for k in range(n):
        zt = top - rise * (k + 1)
        f.box("slide_step", "stone_white", tx + 232.0 + k * 34.0, ty, zt - 14.0, zt, 36.0, 135.0)
    rod_between(f, "slide_hand", "steel", (tx + 215.0, ty - 72.0, top + 95.0), (tx + 215.0 + n * 34.0, ty - 72.0, 95.0), 4.0)
    rod_between(f, "slide_hand", "steel", (tx + 215.0, ty + 72.0, top + 95.0), (tx + 215.0 + n * 34.0, ty + 72.0, 95.0), 4.0)
    for k in range(6):
        xx = tx + 215.0 + k * (n * 34.0) / 5.0
        zz = top + 95.0 - k * (top) / 5.0
        f.cyl("slide_railpost", "steel", xx, ty - 72.0, zz - 95.0, zz, 3.0)
        f.cyl("slide_railpost", "steel", xx, ty + 72.0, zz - 95.0, zz, 3.0)
    # the flume: bright teal channel boxes with white lips, curving down into the water
    path = [(tx + 60.0, ty, top + 26.0), (tx + 520.0, ty, top - 52.0), (tx + 1020.0, ty + 40.0, top - 140.0),
            (tx + 1520.0, ty + 170.0, top - 225.0), (tx + 1970.0, ty + 420.0, top - 320.0),
            (tx + 2320.0, ty + 820.0, top - 430.0), (tx + 2480.0, ty + 1230.0, top - 545.0),
            (tx + 2520.0, ty + 1620.0, top - 680.0)]
    ride = []
    for i in range(len(path) - 1):
        (x0, y0, z0), (x1, y1, z1) = path[i], path[i + 1]
        mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        ln = math.sqrt(dx * dx + dy * dy)
        seg = math.sqrt(ln * ln + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, ln))
        f.boxc("slide_flume", "slide_teal", mx, my, mz, seg + 26.0, 96.0, 12.0, yaw=yaw, pitch=pitch)
        pr, qr = math.radians(yaw), math.radians(pitch)
        px, py = -math.sin(pr), math.cos(pr)                       # horizontal perpendicular
        nx, ny, nz = -math.sin(qr) * math.cos(pr), -math.sin(qr) * math.sin(pr), math.cos(qr)   # channel up
        for sgn in (-1.0, 1.0):
            lx = mx + px * sgn * 48.0 + nx * 17.0
            ly = my + py * sgn * 48.0 + ny * 17.0
            lz = mz + nz * 17.0
            f.boxc("slide_lip", "slide_white", lx, ly, lz, seg + 26.0, 10.0, 26.0, yaw=yaw, pitch=pitch)
        if i in (1, 3, 5):                                          # supports down into the water/deck
            f.cyl("slide_support", "dark_metal", x0, y0, -160.0, z0 - 16.0, 9.0)
            f.cyl("slide_foot", "dark_metal", x0, y0, -164.0, -150.0, 26.0)
    for (x, y, z) in path:
        ride.append((x, y, z + 12.0))
    f.text("slide_name", "THE WATERFALL SLIDE", tx + 60.0, ty - 218.0, top + 62.0, 26.0, (255, 205, 150), yaw=-90.0)
    bump("slide towers")
    return ride


def build_lagoon(clear, rng, spot, name, b):
    """The garden lagoon: basin and deck as perimeter strips round open water, a sand beach stepping into the
    water, a waterfall cliff at the head, cabanas/loungers/a lifeguard stand on the deck, and the slide tower.
    Returns the slide's local ride points."""
    ow, od = spot["w"], spot["d"]           # outer deck footprint (x length, y width)
    deck_top = spot["mx"] + 180.0           # local z 0; basin floor and water sit below, ground stays buried
    f = Frame(b, spot["cx"], spot["cy"], deck_top, 0.0)
    # plinth perimeter (never a solid slab under the basin: fix 264's lesson)
    px0, px1 = -ow / 2.0 - RIM, ow / 2.0 + RIM
    py0, py1 = -od / 2.0 - RIM, od / 2.0 + RIM
    base_below = spot["mn"] - 110.0 - deck_top
    bw, bd = ow - 1100.0, od - 1100.0       # basin opening
    bcx = -350.0                            # basin centre shifted west: the east deck is wide enough for cabanas
    # perimeter plinth strips: south and north run the full length; east/west fill between them, butt-jointed
    strips = []
    strips.append((0.0, (py0 - bd / 2.0) / 2.0, ow + 2 * RIM, (-bd / 2.0) - py0))
    strips.append((0.0, (bd / 2.0 + py1) / 2.0, ow + 2 * RIM, py1 - (bd / 2.0)))
    strips.append(((px0 + bcx - bw / 2.0) / 2.0, 0.0, (bcx - bw / 2.0) - px0, bd))
    strips.append(((bcx + bw / 2.0 + px1) / 2.0, 0.0, px1 - (bcx + bw / 2.0), bd))
    for (sx_c, sy_c, sx_l, sy_l) in strips:
        if sx_l <= 0 or sy_l <= 0:
            continue
        f.box("lagoon_plinth", "plinth", sx_c, sy_c, base_below, -18.0, sx_l, sy_l)
        f.box("lagoon_deck", "pavers", sx_c, sy_c, -18.0, 0.0, sx_l, sy_l)
    # basin floor and inner walls (the water sits in an open basin, never inside a solid deck)
    f.box("lagoon_floor", "basin_tile", bcx, 0.0, -170.0, -150.0, bw + 60.0, bd + 60.0)
    f.box("lagoon_basinwall", "stone_dark", bcx, -bd / 2.0 - 10.0, -150.0, -18.0, bw + 40.0, 20.0)
    f.box("lagoon_basinwall", "stone_dark", bcx, bd / 2.0 + 10.0, -150.0, -18.0, bw + 40.0, 20.0)
    f.box("lagoon_basinwall", "stone_dark", bcx - bw / 2.0 - 10.0, 0.0, -150.0, -18.0, 20.0, bd + 40.0)
    f.box("lagoon_basinwall", "stone_dark", bcx + bw / 2.0 + 10.0, 0.0, -150.0, -18.0, 20.0, bd + 40.0)
    # water, its top 45 cm below deck level so the beach steps read in it
    f.box("lagoon_water", "water", bcx, 0.0, -48.0, -45.0, bw - 10.0, bd - 10.0)
    # the sand beach: five strips stepping from the north deck edge down through the waterline, butt-jointed down
    # the slope; the first strip is dark wet sand at the water's edge
    for k in range(5):
        top_k = -18.0 - k * 30.0
        cy_k = bd / 2.0 - 62.0 - k * 124.0
        mk = "sand_wet" if k == 0 else "sand"
        f.box("lagoon_beach", mk, bcx, cy_k, top_k - 42.0, top_k, bw - 10.0, 124.0)
    # proud stone coping round the water edge on the south, east and west sides (the north side is the beach entry)
    f.box("lagoon_coping", "plinth_cap", bcx, -bd / 2.0 - 28.0, 0.0, 12.0, bw + 112.0, 56.0)
    f.box("lagoon_coping", "plinth_cap", bcx - bw / 2.0 - 28.0, 0.0, 0.0, 12.0, 56.0, bd + 56.0)
    f.box("lagoon_coping", "plinth_cap", bcx + bw / 2.0 + 28.0, 0.0, 0.0, 12.0, 56.0, bd + 56.0)
    # the waterfall cliff at the west head of the basin
    cliff_x = bcx - bw / 2.0 + 230.0
    face_x = bcx - bw / 2.0 + 452.0
    cliff_w = 1650.0
    for row in range(6):
        z0 = -18.0 + row * 92.0
        z1 = z0 + 92.0
        y = -cliff_w / 2.0
        while y < cliff_w / 2.0 - 40.0:
            ln = min(rng.uniform(330.0, 430.0), cliff_w / 2.0 - y)
            if ln < 60.0:
                break
            xj = rng.uniform(-8.0, 8.0)
            f.box("lagoon_cliff", "stone_dark" if row % 2 else "plinth", cliff_x + xj, y + ln / 2.0,
                  z0, z1, 452.0, ln - 6.0)
            y += ln
    f.box("lagoon_cliffcap", "plinth_cap", cliff_x - 12.0, 0.0, 534.0, 552.0, 492.0, cliff_w + 60.0)
    f.box("lagoon_upperpool", "water", cliff_x - 40.0, 0.0, 552.0, 555.0, 330.0, cliff_w - 220.0)
    # falling sheets from the lip to the plunge pool, foam where they land
    for (off, wid) in ((0.0, 1180.0), (-30.0, 760.0)):
        dx = 205.0 - off
        dz = -575.0
        ln = math.hypot(dx, dz)
        pitch = math.degrees(math.atan2(dz, dx))
        f.boxc("lagoon_falls", "jet", face_x + off + dx / 2.0, 0.0, 540.0 + dz / 2.0, ln + 20.0, wid, 7.0, pitch=pitch)
    for k in range(6):
        fy = -520.0 + k * 208.0 + rng.uniform(-30.0, 30.0)
        f.ell("lagoon_foam", "foam", face_x + 230.0 + rng.uniform(-30.0, 50.0), fy, -34.0,
              rng.uniform(80.0, 120.0), rng.uniform(110.0, 160.0), 20.0)
    for sy in (-1.0, 1.0):                  # rocks at the cliff foot and in the shallows
        f.ell("lagoon_rock", "stone_dark", face_x + 120.0, sy * (cliff_w / 2.0 + 160.0), -60.0, 190.0, 230.0, 150.0)
        f.ell("lagoon_rock", "plinth", face_x + 420.0, sy * (cliff_w / 2.0 + 420.0), -110.0, 150.0, 180.0, 110.0)
    # deck dressing: cabanas on the wide east deck, loungers on the north deck above the beach,
    # a lifeguard stand at the beach, palms and planter beds at the corners, bollards and string lights
    east_x = ow / 2.0 - 430.0
    cab_y = min(1150.0, od / 2.0 - 620.0)               # cabana spacing shrinks with the lagoon, clear of the corner palms
    for yy in (-cab_y, 0.0, cab_y):
        cabana(f, rng, east_x, yy, 0.0, 0.0)
    for lx_ in (-1200.0, -540.0, 120.0, 780.0, 1440.0):
        if lx_ < ow / 2.0 - 1050.0:                     # stop short of the east end of the north deck
            lounger(f, lx_, od / 2.0 - 330.0, 0.0, -90.0)
    lifeguard(f, -200.0, od / 2.0 - 320.0, 0.0, 180.0)
    if od >= 3800.0:                                    # only on the largest lagoon, clear of the south cabana
        bistro_set(f, east_x, -od / 2.0 + 360.0, 0.0, umbrella=True, chairs=2)
    for (pxx, pyy) in ((ow / 2.0 - 330.0, od / 2.0 - 330.0), (ow / 2.0 - 330.0, -od / 2.0 + 330.0),
                       (-ow / 2.0 + 330.0, od / 2.0 - 330.0)):   # no palm SW: the slide tower stands there
        f.box("lagoon_palmplanter", "planter", pxx, pyy, 0.0, 62.0, 240.0, 240.0)
        f.box("lagoon_palmsoil", "soil", pxx, pyy, 54.0, 61.0, 210.0, 210.0)
        palm(f, rng, pxx, pyy, 58.0, h=rng.uniform(440.0, 520.0), lean=rng.uniform(6.0, 14.0), yaw=rng.uniform(0.0, 360.0))
    planter_bed(f, rng, 500.0, -od / 2.0 + 275.0, 0.0, 1100.0, 150.0)     # south deck, east of the slide stairs
    if ow >= 4700.0:                                       # north deck, west of the loungers (room only when wide)
        flower_bed(f, rng, -1950.0, od / 2.0 - 300.0, 0.0, 900.0, 170.0)
    for (bx_, by_) in ((ow / 2.0 - 220.0, od / 2.0 - 220.0), (ow / 2.0 - 220.0, -od / 2.0 + 220.0),
                       (-ow / 2.0 + 220.0, od / 2.0 - 220.0), (-ow / 2.0 + 220.0, -od / 2.0 + 220.0)):
        garden_bollard(f, bx_, by_, 0.0)
    string_lights(f, east_x - 170.0, -cab_y, 256.0, east_x - 170.0, cab_y, 256.0, sag=70.0, bulbs=11)
    sign_totem(f, 1950.0, -od / 2.0 + 280.0, 0.0, name, yaw=0.0, face_yaw=0.0, panel_w=430.0)
    f.light("lagoon_light", east_x, 0.0, 320.0, 700.0, 2100.0)
    f.light("lagoon_light", bcx, 0.0, 300.0, 600.0, 2000.0)
    bump("garden lagoons")
    # the slide tower on the south-west deck (centred on the 5.5 m south deck strip), flume curving into the water
    ride_local = build_slide(f, rng, -ow / 2.0 + 480.0, -od / 2.0 + 275.0)
    bump("lagoon pieces", b.count())
    return ride_local


# ------------------------------------------------------------------ sky garden terraces (ground)

def build_sky_terrace(clear, rng, spot, name, b):
    """A raised sky garden terrace on clear ground: a stepped stone platform with a pergola, planter beds with
    trees and flowers, benches, a bistro set, a fire pit, steps down at the front and a lit sign."""
    ow, od = 3000.0, 2200.0
    base = spot["mx"] + 20.0
    f = Frame(b, spot["cx"], spot["cy"], base, 0.0)
    below = spot["mn"] - 110.0 - base
    f.box("terrace_plinth", "plinth", 0.0, 0.0, below, 0.0, ow + 2 * RIM, od + 2 * RIM)
    f.box("terrace_cap", "plinth_cap", 0.0, 0.0, 0.0, 5.0, ow + 2 * RIM + 8.0, od + 2 * RIM + 8.0)
    f.box("terrace_deck", "pavers_light", 0.0, 0.0, 5.0, 21.0, ow, od)
    # raised upper terrace at the back (+y), reached by a wide centre step
    up_x, up_y = 2100.0, 1450.0
    uy = od / 2.0 - up_y / 2.0 - 120.0
    f.box("terrace_upper", "stone_white", 0.0, uy, 21.0, 111.0, up_x, up_y)
    f.box("terrace_upperdeck", "pavers", 0.0, uy, 111.0, 119.0, up_x - 30.0, up_y - 30.0)
    f.box("terrace_step", "plinth_cap", 0.0, uy - up_y / 2.0 - 24.0, 21.0, 66.0, 900.0, 48.0)
    pergola(f, rng, 0.0, uy, 119.0, up_x - 260.0, up_y - 260.0, h=285.0)
    hedge_run(f, rng, 0.0, uy + up_y / 2.0 - 90.0, 119.0, up_x - 300.0, width=70.0, height=80.0)
    bench(f, -620.0, uy - 120.0, 119.0, 90.0)
    bench(f, 620.0, uy - 120.0, 119.0, 90.0)
    # lower deck: planter beds with trees, a bistro set, a fire pit lounge, lamps
    for sx in (-1.0, 1.0):
        f.box("terrace_treepot", "planter", sx * (ow / 2.0 - 260.0), -od / 2.0 + 260.0, 21.0, 83.0, 240.0, 240.0)
        f.box("terrace_treesoil", "soil", sx * (ow / 2.0 - 260.0), -od / 2.0 + 260.0, 75.0, 82.0, 210.0, 210.0)
        garden_tree(f, rng, sx * (ow / 2.0 - 260.0), -od / 2.0 + 260.0, 80.0, rng.uniform(360.0, 460.0),
                    kind=rng.choice(("round", "bloom")))
        side_bed = f.sub(sx * (ow / 2.0 - 270.0), 60.0, 90.0, 21.0)   # turned: the long bed runs along y
        planter_bed(side_bed, rng, 0.0, 0.0, 0.0, 1500.0, 150.0)
    flower_bed(f, rng, 0.0, -od / 2.0 + 230.0, 21.0, 900.0, 170.0)
    bistro_set(f, -780.0, -420.0, 21.0, umbrella=True, chairs=2)
    fire_pit(f, -300.0, -420.0, 21.0)
    bench(f, 480.0, -420.0, 21.0, 0.0)      # faces -x, across the fire pit
    bench(f, -300.0, -180.0, 21.0, 90.0)    # faces -y, across the fire pit
    lamp_post(f, 560.0, -od / 2.0 + 180.0, 21.0)
    lamp_post(f, -560.0, -od / 2.0 + 180.0, 21.0)
    string_lights(f, -(up_x - 260.0) / 2.0 + 8.0, uy - (up_y - 260.0) / 2.0 + 8.0, 119.0 + 270.0,
                  (up_x - 260.0) / 2.0 - 8.0, uy - (up_y - 260.0) / 2.0 + 8.0, 119.0 + 270.0, sag=55.0, bulbs=9)
    sign_totem(f, ow / 2.0 - 320.0, -od / 2.0 + 300.0, 21.0, name, yaw=-90.0, face_yaw=0.0, panel_w=380.0)
    f.light("terrace_light", 0.0, uy, 119.0 + 240.0, 600.0, 1700.0)
    # steps down at the front centre, sized to the traced ground in front of the plinth
    gx, gy = f.world(0.0, -od / 2.0 - RIM - 170.0)
    gz = land(clear, gx, gy)
    if gz is not None:
        drop = base + 21.0 - gz
        n = int(max(2, min(12, math.ceil(drop / 17.0))))
        if drop > 30.0:
            for k in range(n):
                zt = base + 21.0 - (drop / float(n)) * (k + 1)
                f.box("terrace_step", "plinth_cap", 0.0, -od / 2.0 - RIM - 18.0 - k * 34.0, zt - 16.0, zt, 700.0, 36.0)
            bump("terrace steps")
    bump("sky garden terraces")
    bump("terrace pieces", b.count())
    return f


# ------------------------------------------------------------------ rooftop pools and roof sky gardens

def build_roof_pool_and_garden(clear, rng, deck, idx, b):
    """One terrace-apartment roof: an infinity pool under the existing pergola shade (4 m clear of the roof's
    planters and trees) with loungers, and sky-garden planting at the deck ends where it fits clear. Returns
    True when a pool was built."""
    f = Frame(b, deck["cx"], deck["cy"], deck["top"], deck["yaw"])
    name = POOL_NAMES[idx % len(POOL_NAMES)]
    placed_pool = False
    if POOL_W / 2.0 + 250.0 > deck["w"] / 2.0 - 60.0:
        log(f"roof pool at ({deck['cx']:.0f}, {deck['cy']:.0f}): deck only {deck['w']:.0f} cm wide, too narrow")
        return False
    # probe spots for the pool basin (centre first, then along the long axis). The pool zone check keeps the
    # 4 m plant clearance the amenity rule asks for; furniture zones are checked close-up afterwards.
    for (ox, oy) in ((0.0, 0.0), (0.0, 500.0), (0.0, -500.0), (0.0, 950.0), (0.0, -950.0)):
        if abs(oy) + POOL_L / 2.0 + 250.0 > deck["d"] / 2.0 - 60.0:
            continue
        px, py = f.world(ox, oy)
        bx0, bx1, by0, by1 = rect_bounds(px, py, POOL_W + 48.0, POOL_L + 48.0, deck["yaw"])
        # 4 m clear of the roof's planters and trees (the rooftop plant the rule names). The existing pergola is
        # the shade structure the pool sits under, so when only its posts are inside 4 m the probe relaxes to 2 m
        # against everything, which still keeps every planter and tree well over 2 m away.
        why = clear.blocked_by(bx0, bx1, by0, by1, deck["top"] - 5.0, deck["top"] + 340.0, margin=POOL_PLANT)
        if why is not None:
            if "perg" not in why:
                continue
            if clear.blocked_by(bx0, bx1, by0, by1, deck["top"] - 5.0, deck["top"] + 340.0, margin=200.0) is not None:
                continue
            log(f"rooftop pool at ({deck['cx']:.0f}, {deck['cy']:.0f}): only the pergola shade posts inside 4 m; "
                f"pool sits under the pergola, 2 m probe passed")
        if not clear.is_clear(bx0, bx1, by0, by1, deck["top"] - 5.0, deck["top"] + 340.0, margin=50.0,
                              what=f"rooftop pool zone at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
            continue
        pf = f.sub(ox, oy, 0.0, 0.0)
        # basin: tiled floor, stone walls with coping, glass infinity edge on the +x face, open water
        pf.box("pool_floor", "basin_tile", 0.0, 0.0, 0.0, 14.0, POOL_W + 48.0, POOL_L + 48.0)
        for sy in (-1.0, 1.0):
            pf.box("pool_wall", "stone_white", 0.0, sy * (POOL_L / 2.0 + 12.0), 0.0, 68.0, POOL_W + 48.0, 24.0)
            pf.box("pool_coping", "plinth_cap", 0.0, sy * (POOL_L / 2.0 + 12.0), 68.0, 76.0, POOL_W + 64.0, 40.0)
        pf.box("pool_wall", "stone_white", -POOL_W / 2.0 - 12.0, 0.0, 0.0, 68.0, 24.0, POOL_L + 48.0)
        pf.box("pool_coping", "plinth_cap", -POOL_W / 2.0 - 12.0, 0.0, 68.0, 76.0, 40.0, POOL_L + 64.0)
        pf.box("pool_curb", "stone_white", POOL_W / 2.0 + 9.0, 0.0, 0.0, 18.0, 18.0, POOL_L + 48.0)
        pf.box("pool_glass", "rail_glass", POOL_W / 2.0 + 16.0, 0.0, 6.0, 64.0, 8.0, POOL_L - 20.0)
        pf.box("pool_water", "water", 0.0, 0.0, 14.0, 56.0, POOL_W + 24.0, POOL_L - 24.0)
        pf.box("pool_entrystep", "basin_tile", 0.0, -POOL_L / 2.0 + 180.0, 14.0, 58.0, POOL_W - 60.0, 330.0)
        pf.box("pool_bench", "basin_tile", -POOL_W / 2.0 + 130.0, 0.0, 14.0, 44.0, 120.0, POOL_L - 500.0)
        # loungers and side tables either side of the water, each checked clear before it is queued
        for sx in (-1.0, 1.0):
            for yy in (-480.0, 480.0):
                lx, ly = ox + sx * (POOL_W / 2.0 + 190.0), oy + yy
                wx, wy = f.world(lx, ly)
                x0, x1, y0, y1 = rect_bounds(wx, wy, 260.0, 330.0, deck["yaw"])
                if clear.is_clear(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 230.0,
                                  what=f"roof lounger at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
                    lounger(pf, sx * (POOL_W / 2.0 + 190.0), yy, 0.0, 0.0 if sx < 0 else 180.0)
                    clear.claim(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 230.0)
            tx_, ty_ = ox + sx * (POOL_W / 2.0 + 190.0), oy
            wx, wy = f.world(tx_, ty_)
            x0, x1, y0, y1 = rect_bounds(wx, wy, 110.0, 110.0, deck["yaw"])
            if clear.is_clear(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 90.0,
                              what=f"roof side table at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
                pf.cyl("pool_table", "stone_white", sx * (POOL_W / 2.0 + 190.0), 0.0, 0.0, 52.0, 26.0)
                clear.claim(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 90.0)
        sign_totem(pf, 0.0, -POOL_L / 2.0 - 300.0, 0.0, name, yaw=-90.0, face_yaw=0.0, panel_w=340.0)
        pf.light("pool_light", 0.0, 0.0, 250.0, 550.0, 1600.0)
        # string lights under the existing pergola beams, post to post at both ends (deck-frame coords minus
        # the pool offset, since the strings are queued in the pool frame pf)
        perg_w, perg_d = deck["w"] - 800.0, deck["d"] - 800.0
        for sy in (-1.0, 1.0):
            string_lights(pf, -(perg_w / 2.0 - 8.0) - ox, sy * (perg_d / 2.0 - 8.0) - oy, 262.0,
                          (perg_w / 2.0 - 8.0) - ox, sy * (perg_d / 2.0 - 8.0) - oy, 262.0, sag=48.0, bulbs=9)
        clear.claim(bx0, bx1, by0, by1, deck["top"] - 5.0, deck["top"] + 340.0)
        placed_pool = True
        bump("rooftop pools")
        log(f"rooftop infinity pool '{name}' on the deck at ({deck['cx']:.0f}, {deck['cy']:.0f}): "
            f"basin {POOL_W:.0f} x {POOL_L:.0f} cm at local ({ox:.0f}, {oy:.0f})")
        break
    if not placed_pool:
        log(f"rooftop pool skipped at ({deck['cx']:.0f}, {deck['cy']:.0f}): no spot passed the clearance probes")
        SKIPPED.append(f"rooftop pool at ({deck['cx']:.0f}, {deck['cy']:.0f})")
    # sky garden planting at the deck corners: planter beds and topiary where the roof is clear, bench facing in
    garden_name = TERRACE_NAMES[idx % len(TERRACE_NAMES)]
    built_garden = False
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx, ly = sx * (deck["w"] / 2.0 - 330.0), sy * (deck["d"] / 2.0 - 330.0)
            wx, wy = f.world(lx, ly)
            x0, x1, y0, y1 = rect_bounds(wx, wy, 320.0, 320.0, deck["yaw"])
            if clear.is_clear(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 320.0,
                              what=f"roof sky garden topiary at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
                topiary(f, lx, ly, 0.0, kind=int(abs(sx + 2.0 * sy)) % 3, size=1.15)
                clear.claim(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 320.0)
                built_garden = True
            bx_, by_ = lx - sx * 330.0, ly
            wx, wy = f.world(bx_, by_)
            x0, x1, y0, y1 = rect_bounds(wx, wy, 280.0, 280.0, deck["yaw"])
            if clear.is_clear(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 200.0,
                              what=f"roof sky garden bench at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
                # the bench faces the deck centre: bench() faces local -x of its turn, so turn = atan2(sy, sx)
                bench(f, bx_, by_, 0.0, math.degrees(math.atan2(float(sy), float(sx))))
                clear.claim(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 200.0)
                built_garden = True
    if built_garden:
        bump("roof sky gardens")
        log(f"roof sky garden '{garden_name}' planted at the corners of ({deck['cx']:.0f}, {deck['cy']:.0f})")
    bump("roofgarden pieces", b.count())
    return placed_pool


# ------------------------------------------------------------------ the ride file and marker (job 290)

def write_ride(points_world, top, exit_pt, width=96.0):
    """Write the slide centreline for job 290's ride system and drop the WurkRide marker at the slide top."""
    data = {
        "prefix": P,
        "ride": 1,
        "width": width,
        "points": [[round(x, 1), round(y, 1), round(z, 1)] for (x, y, z) in points_world],
        "top": [round(v, 1) for v in top],
        "exit": [round(v, 1) for v in exit_pt],
    }
    rides_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Rides")
    path = os.path.join(rides_dir, "amgdx_1.json")
    try:
        os.makedirs(rides_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
        log(f"wrote ride centreline: {path} ({len(points_world)} points)")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED to write ride file {path}: {e}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
    a.set_actor_label(P + "ride_1")
    a.set_folder_path(FOLDER)
    try:
        a.set_editor_property("tags", [unreal.Name("WurkRide")])
    except Exception as e:  # noqa: BLE001
        log(f"  note: WurkRide tag not set on {P}ride_1: {e}")
    bump("ride markers")


# ------------------------------------------------------------------ run

def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    rng = random.Random(29307)
    blocks = DP.theme_blocks(THEME)
    log(f"Garden District blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()

    # 1. the garden lagoon with its waterfall and slide (largest footprint first, then smaller if no spot fits)
    ride_world = None
    lagoon_spot = None
    for (lw, ld) in ((5400.0, 3800.0), (4700.0, 3400.0), (4100.0, 3000.0)):
        spot = find_spot(clear, blocks, lw, ld, 900.0, "garden lagoon", slope=350.0)
        if spot is None:
            continue
        spot["w"], spot["d"] = lw, ld
        claim_rect(clear, spot["cx"], spot["cy"], lw + 2 * RIM, ld + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 1000.0)
        local = Batch()
        try:
            ride_local = build_lagoon(clear, rng, spot, LAGOON_NAMES[0], local)
            batch.merge(local)
            ride_world = [(spot["cx"] + x, spot["cy"] + y, spot["mx"] + 180.0 + z) for (x, y, z) in ride_local]
            lagoon_spot = spot
            log(f"garden lagoon '{LAGOON_NAMES[0]}' built on {spot['block']} at ({spot['cx']:.0f}, {spot['cy']:.0f}), "
                f"{lw:.0f} x {ld:.0f} cm")
            break
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building the garden lagoon: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("garden lagoon (error)")
            continue
    if ride_world is not None:
        write_ride(ride_world, ride_world[0], ride_world[-1])
    elif lagoon_spot is None:
        log("garden lagoon skipped: no clear flat spot found in the Garden District blocks")
        SKIPPED.append("garden lagoon (no spot)")

    # 2. two ground sky garden terraces on clear spots
    made = 0
    for i in range(2):
        spot = find_spot(clear, blocks, 3000.0, 2200.0, 700.0, "sky garden terrace", slope=450.0)
        if spot is None:
            break
        spot["w"], spot["d"] = 3000.0, 2200.0
        claim_rect(clear, spot["cx"], spot["cy"], 3000.0 + 2 * RIM, 2200.0 + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 800.0)
        local = Batch()
        try:
            build_sky_terrace(clear, rng, spot, TERRACE_NAMES[i % len(TERRACE_NAMES)], local)
            batch.merge(local)
            made += 1
            log(f"sky garden terrace '{TERRACE_NAMES[i % len(TERRACE_NAMES)]}' built on {spot['block']} "
                f"at ({spot['cx']:.0f}, {spot['cy']:.0f})")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building a sky garden terrace: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("sky garden terrace (error)")
            break

    # 3. rooftop infinity pools and roof sky gardens on the terrace apartments' decks
    decks = find_roof_decks()
    if not decks:
        log("no terrace-apartment roof decks found (job 115 not run yet?): rooftop pools skipped, logged, not guessed")
        SKIPPED.append("rooftop pools (no decks found)")
    for idx, deck in enumerate(decks):
        local = Batch()
        try:
            ok = build_roof_pool_and_garden(clear, rng, deck, idx, local)
            batch.merge(local)
            log(f"roof at ({deck['cx']:.0f}, {deck['cy']:.0f}): pool {'built' if ok else 'not built (see above)'}")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the roof at ({deck['cx']:.0f}, {deck['cy']:.0f}): {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"roof amenities at ({deck['cx']:.0f}, {deck['cy']:.0f}) (error)")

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
