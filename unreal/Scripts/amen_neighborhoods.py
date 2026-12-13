"""amen_neighborhoods: apartment amenities in the neighborhoods, southwest district (job 292 of the office swarm).

SWARM.md job table, row 292, word for word:
"Apartment amenities (add-only): Neighborhoods resort apartments: a wave pool with a beach, a lazy river, a water
park slide tower, cabanas; townhome roof decks with hot tubs"
Label prefix amnbx_, folder City/Amenities/Neighborhoods. Needs: 39 out_southwest, 248 cl_sw_blocks (PC order).

SWARM.md, "Apartment amenities (290-299, Dec 13): add-only", word for word (the parts that bind this job):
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
- Rides (for job 290): for every slide or lazy river, write its centreline to unreal/Content/Rides/<prefix><n>.json
  (points in cm along the middle of the water channel, tube or flume width, top and exit points), and put an actor
  labelled <prefix>ride_<n> with the tag WurkRide at the top of the slide."

What it builds (label prefix amnbx_, folder City/Amenities/Neighborhoods; engine shapes and existing materials only,
no new assets, nothing hidden, nothing removed but its own amnbx_ actors). All on the southwest district blocks
(district_plan.theme_blocks("neighborhoods"): outskirts_plan "southwest", columns E-G, rows S4-S6, nine 90 m blocks).
Every place is found at run time: candidate spots inside a block are generated on a lattice that keeps each footprint
and its plinth rim at least 12 m inside the block line (so job 34's sidewalks and the 3 m walking width stay clear),
each spot is checked with city_clear.Clearance (ground traced, slope limited, footprint and full height clear) and
claimed before anything stands there. In order:
  1. a wave pool (the largest clear ground, tried at three sizes down to 30 x 24 m): a stone deck ring built as
     perimeter strips round an open rectangular basin (basin floor, walls and coping, never a solid slab under the
     water), a sand beach sloping into the water at one end, visible submerged steps, a swim-up bar with stools
     standing in the water, four curtained cabanas with day beds, loungers under umbrellas, palms with uplights,
     a fire-pit lounge, a lifeguard stand, string lights over the water, and a lit name totem at the entrance.
  2. a lazy river (the next clear ground, tried at two sizes): a ring channel with stone edges, water, a planted
     island with palms in the middle, a footbridge over one straight, entry steps, loungers and a name sign.
  3. a slide tower (tried at two footprints): a steel tower with stairs to a railed top platform, three bright slides
     (red, gold, teal) curving down into an open splash pool with submerged steps, a lifeguard stand, and a name sign.
  4. a cabana grove: six curtained cabanas round a fire-pit lounge with string lights, palms and a name sign.
  5. up to five townhome roof decks with hot tubs: low flat roofs (townhome height band) found with downward traces
     the city_rooftops.py way, each checked with a margin at roof level and claimed there, so nothing below is touched:
     a paver deck ring proud of the slab, a round stone hot tub with visible water, a privacy screen, a planter, a
     lantern and a glass rail with one access gap.
A place whose spot cannot be found is logged and skipped; a district with no room ends cleanly.

Rides (for job 290): each slide and the lazy river writes unreal/Content/Rides/amnbx_ride_<n>.json at run time
(created next to Content, the one data file this section asks for) shaped like:
  {"job": "amen_neighborhoods", "ride": "amnbx_ride_0", "kind": "slide" | "lazy_river",
   "width": <flume/channel width cm>, "points": [[x, y, z], ...], "top": [x, y, z], "exit": [x, y, z]}
points run along the middle of the water surface in ride order (top to splash for a slide; a full loop starting and
ending at the entry steps for the lazy river). An actor labelled amnbx_ride_<n> with the tag WurkRide is spawned at
the top of every slide and at the lazy river entry.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amnbx_, and nothing else. It never
  moves, rotates, rescales, re-materials, hides, deletes or edits any actor it did not make. Its "Removes" is nothing
  and it hides nothing.
- Every footprint passes Clearance.is_clear(...) before placement (footprint, plinth rim and full height, at the
  place's real yaw) and is claimed after. Ground comes from Clearance.ground(). A spot with no ground, ground that
  varies more than the place's slope limit, or anything in the way is skipped and logged.
- Every ground place sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest (pool basins and the splash pool are built as perimeter strips with an open shaft over the basin, so the
  basin floor, walls and water show; see fix 264), so nothing floats or sinks; everything inside a plinth stands on it.
  Roof decks sit 0.5 cm above the roof slab they touch; no two new surfaces share a height over the same ground.
- Every piece stays inside its block, at least 12 m inside the block line, so streets, sidewalks, crossings, doors
  and the tram line are never touched. Roof tubs only land on district (oswx_) roofs.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast no
  shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black metal, brass trim;
  colour only in fabric, cushions, bottles, flowers, the pool water, and the bright slides.
- A place whose builder fails is logged with its traceback and its queued pieces are dropped; other places build.

Run in the live editor (PC session only, after jobs 39 and 248 in the PC order):
    py "Scripts/amen_neighborhoods.py"
Log: amen_neighborhoods.txt next to this script.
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

P = "amnbx_"
FOLDER = "City/Amenities/Neighborhoods"
THEME = "neighborhoods"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/). A key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "basin_wall": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_floor": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "coping": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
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
    "slide_red": [LX + "M_Lifex_AwningRed", "/Game/City/Traffic/M_Traf_Paint_red"],
    "slide_gold": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "slide_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "tub_water": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Plazas/M_PLZ_Water"],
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
    "wave": ["Sandhaven Wave Club", "The Break Pool Club", "Coral Wash Lagoon"],
    "river": ["Driftwater Loop", "The Slow Current", "Mangrove Drift"],
    "tower": ["Surge Tower", "The Flume Stack", "Crestfall Slides"],
    "grove": ["Palmshade Cabanas", "The Dune Rest", "Siesta Grove"],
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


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


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at the top of a slide (or the lazy river entry): found by label too."""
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


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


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
    block edge. Sorted most interior first, with a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("amen_neighborhoods-" + kind))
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
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random()))
                cy += step
            cx += step
    spots.sort(key=lambda s: (-int(s[4] // 1200.0), s[5]))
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
        f.text("totem_text", name, lx + sgn * 39.0, ly, z0 + 180.0, 90.0 if sgn > 0 else 270.0, 34.0, (255, 238, 205))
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
    """A swim-up bar in the water: a stone counter island with a timber-free pale top, stools standing in the water
    on the serving side, a back shelf with bottles, pendant globes and the name on the counter face. z0 is the deck
    top; the water surface is 100 cm below it."""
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
    sand faces share a height."""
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
            f.box("beach_sand", "sand", (x0 + x1) / 2.0, bcy, min(ztop, zbot) - 14.0, max(ztop, zbot),
                  x1 - x0 + 4.0, 2 * hy - 56.0)
    bump("basins")


def coping(f, bcx, bcy, hx, hy, over=45.0):
    """A pale stone coping rim round a basin: four strips, 0.5 cm proud of the deck, never over the water."""
    f.box("coping_n", "coping", bcx, bcy + hy + over / 2.0 - 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_s", "coping", bcx, bcy - hy - over / 2.0 + 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_w", "coping", bcx - hx - over / 2.0 + 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    f.box("coping_e", "coping", bcx + hx + over / 2.0 - 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    bump("copings")


# ------------------------------------------------------------------ the wave pool
def build_wave(b, clear, s, rng, name, tag):
    """A wave pool with a sand beach on its plinth: open basin, beach wedge, swim-up bar, cabanas, loungers, palms,
    fire pit, lifeguard stand, string lights over the water and an entrance totem."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    hx, hy = w / 2.0 - 700.0, d / 2.0 - 550.0
    depth = 190.0
    basin_plinth(f, s, 0.0, 0.0, hx + 10.0, hy + 10.0)
    basin(f, 0.0, 0.0, hx, hy, depth, beach=900.0)
    coping(f, 0.0, 0.0, hx, hy)
    # swim-up bar across the far (-x) end, standing in the water
    swim_up_bar(f, rng, -hx + 320.0, 0.0, 0.0, 0.0, min(1400.0, 2 * hy - 700.0), name)
    # deck dressing: cabanas along the north edge, loungers with umbrellas along the south, palms at the corners
    for k in range(4):
        cabana(f, rng, -hx / 2.0 + (k // 2) * (hx + 200.0), -hy - 330.0, 0.5, 180.0)
    for k in range(4):
        u = -hx / 2.0 + k * (hx / 1.5)
        lounger(f, u, hy + 330.0, 0.5, 180.0, rng.choice(SOFA))
        if k % 2 == 0:
            umbrella(f, u + 130.0, hy + 330.0, 0.5, rng.choice(("umbrella", "awning_navy", "awning_teal")))
    for (px, py) in ((-hx - 330.0, -hy - 330.0), (hx + 330.0, -hy - 330.0),
                     (-hx - 330.0, hy + 330.0), (hx + 330.0, hy + 330.0)):
        palm(f, rng, px, py, 0.5, 720.0, uplight=True, light=(px < 0))
    fire_pit(f, rng, hx + 330.0, -hy - 330.0, 0.5)
    lifeguard(f, -hx - 330.0, hy + 200.0, 0.5, 90.0)
    for sy in (-1.0, 1.0):
        bench(f, hx + 60.0, sy * (hy - 260.0), 0.5, 90.0)
        planter_bed(f.sub(hx - 200.0, sy * (hy + 200.0), yaw=90.0), rng, 0.0, 0.0, 0.5, 700.0, 90.0,
                    flowers=rng.choice(("flower_red", "flower_gold", "flower_white")))
    # string lights over the water on two tall posts on the deck at the beach end
    for sy in (-1.0, 1.0):
        f.cyl("string_post", "black", hx + 200.0, sy * (hy - 120.0), 0.5, 560.0, 5.0)
    string_lights(f, (hx + 200.0, -(hy - 120.0), 560.0), (hx + 200.0, hy - 120.0, 560.0))
    string_lights(f, (hx + 200.0, -(hy - 120.0), 560.0), (-hx + 200.0, 0.0, 420.0))
    string_lights(f, (hx + 200.0, hy - 120.0, 560.0), (-hx + 200.0, 0.0, 420.0))
    f.light("pool_light", 0.0, 0.0, 420.0, 500.0, 1400.0)
    totem(f, name, w / 2.0 - 260.0, -d / 2.0 + 420.0, 0.5, tag)
    bistro_set(f, rng, w / 2.0 - 700.0, d / 2.0 - 420.0, 0.5, umbrella_mk="umbrella", chairs=2)
    bistro_set(f, rng, -w / 2.0 + 700.0, -d / 2.0 + 420.0, 0.5, umbrella_mk=None, chairs=3)
    steps_down(f, clear, s, -1.0, 400.0, lx=w / 2.0 - 600.0, what="wave pool steps")
    bump("wave pools")
    log(f"  wave pool '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ the lazy river
def river_loop(w, d):
    """Ordered centreline points (lx, ly) of the lazy river's rounded-rectangle loop, starting just past the entry
    on the west straight and running east-straight first round the whole ring back to the entry. Arc points meet
    straight ends exactly, so consecutive pairs (closing over the end) are the build segments."""
    hw, hd = w / 2.0 - 500.0, d / 2.0 - 500.0
    r = min(hw, hd) * 0.45

    def arc(c, a0):
        return [(c[0] + r * math.cos(math.radians(a0 + k * 22.5)),
                 c[1] + r * math.sin(math.radians(a0 + k * 22.5))) for k in range(5)]

    def straight(a, b):
        return [a, b]

    west_head = [(-hw, hd - r), (-hw, (hd - r) / 3.0)]
    west_tail = [(-hw, -(hd - r) / 3.0), (-hw, -(hd - r))]
    sw = arc((-(hw - r), -(hd - r)), 180.0)
    south = straight((-(hw - r), -hd), (hw - r, -hd))
    se = arc((hw - r, -(hd - r)), 270.0)
    east = straight((hw, -(hd - r)), (hw, hd - r))
    ne = arc((hw - r, hd - r), 0.0)
    north = straight((hw - r, hd), (-(hw - r), hd))
    nw = arc((-(hw - r), hd - r), 90.0)
    seq = [west_tail, sw, south, se, east, ne, north, nw, west_head]
    flat = []
    for pl in seq:
        flat += pl if not flat else pl[1:]      # joints shared: arc starts are straight ends
    return flat


def build_river(b, clear, s, rng, name, tag, ride_n):
    """A lazy river ring on a solid stone plinth: a raised stone channel with water, a planted island with palms in
    the middle, a footbridge over the east straight, entry stairs over the west wall, loungers and a name totem.
    Records its centreline for job 290."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    WH = 90.0                                    # channel wall height above the deck
    wl = 63.0                                    # water surface below the wall tops
    chan, wall = 400.0, 60.0
    pts = river_loop(w, d)
    nseg = len(pts)
    # channel floor, water and edging walls follow the centreline in short yawed segments; the closing segment
    # (over the entry stairs) keeps its floor and water but no outer wall or coping
    for i in range(nseg):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        closing = (i == nseg - 1)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        seg = math.hypot(bx - ax, by - ay) + 40.0
        f.boxc("river_floor", "basin_floor", mx, my, 6.0, seg, chan + 2 * wall, 12.0, yaw=yaw)
        f.boxc("river_water", "pool_water", mx, my, wl - 3.0, seg, chan, 6.0, yaw=yaw)
        nx, ny = -(by - ay), (bx - ax)
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl, ny / nl
        for sgn in (-1.0, 1.0):
            if closing and sgn < 0:
                continue                        # the entry stairs cross the outer wall here
            f.boxc("river_edge", "basin_wall", mx + nx * sgn * (chan / 2.0 + wall / 2.0),
                   my + ny * sgn * (chan / 2.0 + wall / 2.0), WH / 2.0, seg, wall, WH, yaw=yaw)
            f.boxc("river_coping", "coping", mx + nx * sgn * (chan / 2.0 + wall + 22.0),
                   my + ny * sgn * (chan / 2.0 + wall + 22.0), WH + 3.0, seg, 90.0, 6.0, yaw=yaw)
    # island: sand and grass on the cap with palms, a fire pit and benches
    iw, id_ = w / 2.0 - 1500.0, d / 2.0 - 1500.0
    f.box("island_sand", "sand", 0.0, 0.0, 0.5, 7.0, iw, id_)
    grass_ok = (id_ - 100.0) >= 60.0
    if grass_ok:
        f.box("island_grass", "leaf", 0.0, 0.0, 7.0, 11.0, iw - 300.0, id_ - 100.0)
    gz = 11.0 if grass_ok else 7.0
    for k in range(3):
        palm(f, rng, -iw / 4.0 + k * iw / 4.0, -id_ / 4.0 + (k % 2) * id_ / 2.0, gz, 680.0, uplight=True)
    fire_pit(f, rng, iw / 4.0, id_ / 4.0, gz)
    # footbridge over the east straight: posts from the deck, a pale deck across the channel, glass rails,
    # steps up at both ends
    bex = w / 2.0 - 500.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("bridge_post", "stone_cream", bex + sx * (chan / 2.0 + 250.0), sy * 120.0, 0.5, WH + 6.0, 30.0, 30.0)
    f.box("bridge_deck", "table_top", bex, 0.0, WH + 6.0, WH + 18.0, chan + 500.0, 260.0)
    glass_rail(f, bex - (chan / 2.0 + 250.0), bex + (chan / 2.0 + 250.0), -130.0, -130.0, WH + 18.0)
    glass_rail(f, bex - (chan / 2.0 + 250.0), bex + (chan / 2.0 + 250.0), 130.0, 130.0, WH + 18.0)
    for sx in (-1.0, 1.0):
        for k in range(3):
            f.box("bridge_step", "plinth_cap", bex + sx * (chan / 2.0 + 250.0 + 60.0 + k * 44.0), 0.0,
                  0.5, 36.0 + k * 30.0, 44.0, 220.0)
    # entry stairs over the west wall at y=0: three steps up from the deck, two down into the water
    enx = -(w / 2.0 - 500.0)
    for k in range(3):
        f.box("river_step_up", "plinth_cap", enx - 332.0 + k * 44.0, 0.0, 0.5, 28.0 + k * 30.0, 44.0, 300.0)
    for k in range(2):
        f.box("river_step_dn", "basin_floor", enx - 134.0 + k * 44.0, 0.0, 12.0, 78.0 - k * 16.0, 44.0, 300.0)
    for k in range(3):
        lounger(f, enx + 700.0 + k * 260.0, d / 2.0 - 900.0, 0.5, 0.0, rng.choice(SOFA))
    totem(f, name, -w / 2.0 + 420.0, d / 2.0 - 420.0, 0.5, tag)
    steps_down(f, clear, s, 1.0, 400.0, lx=-w / 2.0 + 600.0, what="lazy river steps")
    f.light("river_light", 0.0, 0.0, 380.0, 450.0, 1300.0)
    # ride centreline for job 290: the loop in ride order, starting and ending at the entry steps
    world = [f.world(px, py) + (f.oz + wl,) for (px, py) in pts]
    entry = f.world(enx, 0.0) + (f.oz + wl,)
    loop = [entry] + world + [entry]
    RIDES.append((f"ride_{ride_n}", {"job": "amen_neighborhoods", "ride": f"{P}ride_{ride_n}",
                                    "kind": "lazy_river", "width": chan,
                                    "points": [[round(v, 1) for v in p] for p in loop],
                                    "top": [round(v, 1) for v in entry],
                                    "exit": [round(v, 1) for v in entry]}))
    ride_mark(f"ride_{ride_n}", entry[0], entry[1], entry[2] + 120.0)
    bump("lazy rivers")
    log(f"  lazy river '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ the slide tower
TOWER_H = 1150.0       # platform top above the deck
FLUME_W = 150.0        # flume width (ride json width)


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


def build_flume(f, b, pts, mk, tag):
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
            if top - f.oz > 120.0:
                b.cyl("flume_post", "steel", px, py, (top + f.oz) / 2.0, top - f.oz, 9.0)
                b.cyl("flume_foot", "black", px, py, f.oz, f.oz + 6.0, 20.0)
    ex, ey, ez, _ey = pts[-1]
    wx, wy = f.world(ex, ey)
    line.append((wx, wy, f.oz + ez + 1.0))
    bump("flume segments", len(pts) - 1)
    return line


def build_slide_tower(b, clear, s, rng, name, tag, ride_n):
    """A water-park slide tower on its plinth: a steel tower with stairs to a railed top platform, three bright
    slides curving down into an open splash pool, a lifeguard stand and a name sign. Records all three slides."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    # splash pool in front (+x) of the tower: the shaft stays open over the basin
    phx, phy = 1100.0, 750.0
    pcx = 600.0
    basin_plinth(f, s, pcx, 0.0, phx + 10.0, phy + 10.0)
    basin(f, pcx, 0.0, phx, phy, 170.0)
    coping(f, pcx, 0.0, phx, phy)
    lifeguard(f, pcx, -phy - 420.0, 0.5, 0.0)
    # tower legs, braces and top platform
    tx, ty = -w / 2.0 + 1100.0, 0.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("tower_leg", "steel", tx + sx * 220.0, ty + sy * 220.0, 0.5, TOWER_H, 34.0, 34.0)
    for lvl in (300.0, 650.0, 950.0):
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", tx, ty + sy * 220.0, lvl, 474.0, 12.0, 12.0, yaw=0.0)
            f.boxc("tower_brace", "steel", tx + 0.0, ty + sy * 0.0, lvl, 12.0, 452.0, 12.0, yaw=90.0)
    f.box("tower_platform", "deck", tx, ty, TOWER_H, TOWER_H + 14.0, 560.0, 560.0)
    glass_rail(f, tx - 280.0, tx + 280.0, ty - 280.0, ty - 280.0, TOWER_H + 14.0)
    # the south rail leaves a gap where the stair walkway lands; the east rail leaves the three slide mouths open
    glass_rail(f, tx - 280.0, tx + 280.0, ty + 280.0, ty + 280.0, TOWER_H + 14.0, gap=(120.0, 440.0))
    glass_rail(f, tx + 280.0, tx + 280.0, ty - 280.0, ty - 225.0, TOWER_H + 14.0)
    glass_rail(f, tx + 280.0, tx + 280.0, ty + 225.0, ty + 280.0, TOWER_H + 14.0)
    # stairs up the south side: 22 risers in a straight flight with sloped rails, then a walkway to the platform
    nst = 22
    rise, run = TOWER_H / nst, 78.0
    for k in range(nst):
        top = rise * (k + 1) if k < nst - 1 else rise * (k + 1) - 2.0   # the last tread sits 2 cm under the walkway
        f.box("tower_stair", "steel", tx, ty + 950.0 - run * (k + 0.5), rise * k, top, 200.0, run + 6.0)
    rail_roll = -math.degrees(math.atan2(4.0 * rise, 4.0 * run))
    for sy in (-1.0, 1.0):
        for k in range(0, nst, 4):
            f.box("tower_stair_rail", "steel", tx + sy * 110.0, ty + 950.0 - run * (k + 2.0),
                  rise * (k + 2.0) + 150.0 - 4.0, rise * (k + 2.0) + 150.0 + 4.0, 8.0, 395.0,
                  roll=rail_roll)
        for k in range(0, nst + 1, 4):
            f.box("tower_rail_post", "steel", tx + sy * 110.0, ty + 950.0 - run * k, rise * k, rise * k + 150.0,
                  6.0, 6.0)
    f.box("tower_walkway", "steel", tx, ty - 503.5, TOWER_H - 13.0, TOWER_H, 280.0, 467.0)
    for sx in (-1.0, 1.0):
        f.box("tower_walkway_post", "steel", tx + sx * 130.0, ty - 500.0, 0.5, TOWER_H - 13.0, 10.0, 10.0)
        for wy in (ty - 300.0, ty - 450.0, ty - 600.0, ty - 710.0):
            f.box("tower_walk_rail_post", "steel", tx + sx * 134.0, wy, TOWER_H, TOWER_H + 100.0, 6.0, 6.0)
        f.box("tower_walk_rail", "steel", tx + sx * 134.0, ty - 505.0, TOWER_H + 100.0, TOWER_H + 106.0, 6.0, 440.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("tower_canopy_post", "steel", tx + sx * 250.0, ty + sy * 250.0, TOWER_H + 14.0, TOWER_H + 320.0,
                  10.0, 10.0)
    f.box("tower_canopy", "awning_teal", tx, ty, TOWER_H + 320.0, TOWER_H + 332.0, 640.0, 640.0)
    # the name board hangs between the two back canopy posts, facing the slides and the pool
    name_sign(f, "tower_sign", name, tx - 250.0, 0.0, TOWER_H + 150.0, TOWER_H + 240.0, 480.0, size=52.0,
              facing_yaw=180.0, posts=False)
    f.light("tower_light", tx, ty, TOWER_H + 280.0, 400.0, 1000.0)
    # three slides off the platform: left and right spirals and a straight swoop into the splash pool
    top_z = TOWER_H - 40.0
    defs = [("slide_red", 30.0, "Crimson"), ("slide_gold", -30.0, "Golden"), ("slide_teal", 5.0, "Teal")]
    for j, (mk, curve, _cname) in enumerate(defs):
        yaw0 = 0.0
        pts = slide_path(tx + 280.0, ty + (j - 1) * 150.0, top_z, yaw0, curve, top_z + 20.0)
        line = build_flume(f, b, pts, mk, tag)
        top = (line[0][0], line[0][1], line[0][2] + 110.0)
        exit_ = (line[-1][0], line[-1][1], f.oz - 80.0)
        ride = f"ride_{ride_n + j}"
        RIDES.append((ride, {"job": "amen_neighborhoods", "ride": f"{P}{ride}", "kind": "slide",
                             "width": FLUME_W, "points": [[round(v, 1) for v in p] for p in line + [exit_]],
                             "top": [round(v, 1) for v in top], "exit": [round(v, 1) for v in exit_]}))
        ride_mark(ride, top[0], top[1], top[2])
    # pool-side dressing: loungers, umbrellas, bollards, totem
    for k in range(3):
        lounger(f, pcx - phx - 500.0, -400.0 + k * 400.0, 0.5, 90.0, rng.choice(SOFA))
    umbrella(f, pcx - phx - 500.0, 700.0, 0.5, "awning_teal")
    for sy in (-1.0, 1.0):
        bollard(f, pcx + phx + 260.0, sy * (phy + 260.0), 0.5)
    totem(f, name, -w / 2.0 + 420.0, -d / 2.0 + 420.0, 0.5, tag)
    steps_down(f, clear, s, -1.0, 400.0, lx=-w / 2.0 + 600.0, what="slide tower steps")
    bump("slide towers")
    log(f"  slide tower '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ the cabana grove
def build_grove(b, clear, s, rng, name, tag):
    """Six curtained cabanas round a fire-pit lounge with string lights, palms, planters and a name totem."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    fire_pit(f, rng, 0.0, 0.0, 0.5)
    for k in range(6):
        a = k * 60.0 + 15.0
        cx, cy = rel(0.0, 0.0, a, 780.0, 0.0)
        cabana(f, rng, cx, cy, 0.5, a + 270.0)
    for k in range(4):
        a = k * 90.0 + 60.0
        px, py = rel(0.0, 0.0, a, 1250.0, 0.0)
        f.cyl("string_post", "black", px, py, 0.5, 300.0, 5.0)
    for k in range(4):
        a0, a1 = k * 90.0 + 60.0, (k + 1) * 90.0 + 60.0
        p0 = rel(0.0, 0.0, a0, 1250.0, 0.0) + (300.5,)
        p1 = rel(0.0, 0.0, a1, 1250.0, 0.0) + (300.5,)
        string_lights(f, p0, p1)
    for (px, py) in ((-w / 2.0 + 500.0, -d / 2.0 + 500.0), (w / 2.0 - 500.0, -d / 2.0 + 500.0),
                     (-w / 2.0 + 500.0, d / 2.0 - 500.0), (w / 2.0 - 500.0, d / 2.0 - 500.0)):
        palm(f, rng, px, py, 0.5, 660.0, uplight=True)
    planter_bed(f.sub(-w / 2.0 + 700.0, d / 2.0 - 500.0, yaw=0.0), rng, 0.0, 0.0, 0.5, 800.0, 90.0,
                flowers=rng.choice(("flower_red", "flower_gold", "flower_white")))
    totem(f, name, w / 2.0 - 420.0, -d / 2.0 + 420.0, 0.5, tag)
    steps_down(f, clear, s, -1.0, 400.0, lx=w / 2.0 - 600.0, what="cabana grove steps")
    f.light("grove_light", 0.0, 0.0, 320.0, 350.0, 1100.0)
    bump("cabana groves")
    log(f"  cabana grove '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ townhome roof hot tubs
def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins, the way
    city_rooftops.py does it. This job's own pieces are all destroyed at the start and only spawned at the end."""
    ignore = []
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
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
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def build_tub(f, rng, tag):
    """A roof deck with a round hot tub: paver deck proud of the slab, stone tub with visible water and coping,
    a privacy screen, a planter, a lantern and a glass rail with one access gap."""
    f.box("tub_deck", "deck", 0.0, 0.0, 0.5, 8.0, 700.0, 600.0)
    f.cyl("tub_wall", "stone_cream", -60.0, 0.0, 8.0, 100.0, 150.0)
    f.cyl("tub_water", "tub_water", -60.0, 0.0, 78.0, 84.0, 132.0)
    for k in range(12):                           # coping ring of 12 closed segments, no shared faces
        a = k * 30.0
        cx, cy = rel(-60.0, 0.0, a, 141.0, 0.0)
        f.boxc("tub_coping", "coping", cx, cy, 102.0, 76.0, 30.0, 8.0, yaw=a + 90.0)
    f.box("tub_step", "deck", 140.0, 0.0, 8.0, 52.0, 120.0, 200.0)
    f.box("tub_screen", "white_panel", -60.0, -270.0, 8.0, 210.0, 420.0, 14.0)
    f.box("tub_screen_cap", "coping", -60.0, -270.0, 210.0, 218.0, 430.0, 22.0)
    planter_bed(f.sub(180.0, 190.0, yaw=90.0), rng, 0.0, 0.0, 8.0, 300.0, 80.0)
    topiary(f, 240.0, -190.0, 8.0, kind=2, size=0.9)
    f.cyl("tub_lantern_post", "black", 260.0, 220.0, 8.0, 190.0, 4.0)
    f.ell("tub_lantern", "lantern", 260.0, 220.0, 200.0, 11.0, 11.0, 13.0)
    glass_rail(f, -350.0, 350.0, -300.0, -300.0, 8.0)
    glass_rail(f, -350.0, -350.0, -300.0, 300.0, 8.0)
    glass_rail(f, 350.0, 350.0, -300.0, 300.0, 8.0)
    glass_rail(f, -350.0, 350.0, 300.0, 300.0, 8.0, gap=(270.0, 430.0))
    bump("roof hot tubs")
    log(f"  roof hot tub ({tag})")


def place_tubs(b, clear, blocks):
    """Up to five hot-tub decks on low flat district roofs: a 10 m lattice over each block, downward traces, flat
    within 15 cm over 8 neighbours at 4 m, in the townhome height band (7-18 m over the block's lowest ground) and on
    a district (oswx_) roof. The 700 x 600 deck box is checked with a 1 m margin at roof level and claimed there, so
    nothing below is touched. At most five, on different blocks when there is room, at least 40 m apart."""
    rng = random.Random(OP.seed("amen_neighborhoods-tubs"))
    per_block_gmin = {}
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        zs = []
        for fx in (0.15, 0.5, 0.85):
            for (px, py) in ((x0 + 400.0, y0 + (y1 - y0) * fx), (x1 - 400.0, y0 + (y1 - y0) * fx),
                             (x0 + (x1 - x0) * fx, y0 + 400.0), (x0 + (x1 - x0) * fx, y1 - 400.0)):
                z = clear.ground(px, py)
                if z is not None:
                    zs.append(z)
        if zs:
            per_block_gmin[block] = min(zs)
    cand = []
    for block in blocks:
        if block not in per_block_gmin:
            log(f"tubs on {block}: no ground round the block, skipped")
            continue
        gmin = per_block_gmin[block]
        x0, x1, y0, y1 = OP.block(block)
        y = y0 + 1500.0
        while y <= y1 - 1500.0:
            x = x0 + 1500.0
            while x <= x1 - 1500.0:
                z, who = roof_at(clear, x, y)
                if (z is not None and who.startswith("oswx_") and gmin + 700.0 <= z <= gmin + 1800.0):
                    good = 0
                    for kk in range(8):
                        a = math.radians(kk * 45.0)
                        zn, whon = roof_at(clear, x + 400.0 * math.cos(a), y + 400.0 * math.sin(a))
                        if zn is not None and abs(zn - z) <= 15.0 and whon.startswith("oswx_"):
                            good += 1
                    if good == 8:
                        cand.append((z, x, y, block, rng.random()))
                x += 1000.0
            y += 1000.0
    cand.sort(key=lambda c: (c[4],))
    log(f"roof tub candidates: {len(cand)} flat district roofs in the townhome height band")
    placed = []
    for (z, x, y, block, _r) in cand:
        if len(placed) >= 5:
            break
        if any(pb == block or math.hypot(x - px, y - py) < 4000.0 for (pb, px, py) in placed):
            continue
        yaw = 0.0
        x0, x1, y0, y1 = rect_bounds(x, y, 700.0, 600.0, yaw)
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 320.0, margin=100.0,
                              what=f"roof tub on {block} at ({x:.0f},{y:.0f},{z:.0f})"):
            continue
        flat = True
        for (ox, oy) in ((0.0, 0.0), (-270.0, -220.0), (270.0, -220.0), (-270.0, 220.0), (270.0, 220.0)):
            zn, whon = roof_at(clear, x + ox, y + oy)
            if zn is None or abs(zn - z) > 15.0 or not whon.startswith("oswx_"):
                flat = False
                break
        if not flat:
            log(f"  roof tub on {block} at ({x:.0f},{y:.0f}): roof not flat under the whole deck, skipped")
            continue
        local = Batch()
        try:
            build_tub(Frame(local, x, y, z, yaw), random.Random(OP.seed(f"tub-{block}-{x:.0f}-{y:.0f}")),
                      f"{block} at ({x:.0f},{y:.0f},{z:.0f})")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED roof tub on {block}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"roof tub {block} (error)")
            continue
        b.merge(local)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + 320.0)
        placed.append((block, x, y))
    if not placed:
        log("roof tubs: no flat free district roof in the townhome height band found, none built")
    return len(placed)


# ------------------------------------------------------------------ run
def build_place(kind, b, clear, blocks, names, ride_n):
    """Find and build one place of the given kind into batch b (its own Batch first, merged on success).
    Returns (built, rides used). Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = {"wave": [(4200.0, 3200.0, 950.0, 300.0), (3600.0, 2800.0, 950.0, 300.0), (3000.0, 2400.0, 950.0, 300.0)],
             "river": [(4600.0, 3600.0, 800.0, 300.0), (4200.0, 3200.0, 800.0, 300.0)],
             "tower": [(4400.0, 3200.0, 1600.0, 300.0), (3800.0, 2800.0, 1600.0, 300.0)],
             "grove": [(2400.0, 2000.0, 800.0, 300.0), (2000.0, 1700.0, 800.0, 300.0)]}[kind]
    max_tries = 260 if kind in ("wave", "tower") else 170
    for (w, d, h, slope) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, h, f"{kind} {w / 100:.0f} x {d / 100:.0f} m", slope, max_tries)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"amen-{kind}-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else {"wave": "Sandhaven Wave Club", "river": "Driftwater Loop",
                                        "tower": "Surge Tower", "grove": "Palmshade Cabanas"}[kind]
        used = 0
        try:
            if kind == "wave":
                build_wave(local, clear, s, rng, nm, s["block"])
                claim_site(clear, s)
            elif kind == "river":
                build_river(local, clear, s, rng, nm, s["block"], ride_n)
                claim_site(clear, s)
                used = 1
            elif kind == "tower":
                build_slide_tower(local, clear, s, rng, nm, s["block"], ride_n)
                claim_site(clear, s)
                used = 3
            else:
                build_grove(local, clear, s, rng, nm, s["block"])
                claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {nm} (error)")
            if used:
                del RIDES[len(RIDES) - used:]
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False, 0
        b.merge(local)
        return True, used
    SKIPPED.append(f"{kind} (no clear spot)")
    return False, 0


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
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed("amen-names-" + k)).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    # the wave pool first (the largest footprint is the hardest to fit), then the river, the tower and the grove
    plan = ["wave", "river", "tower", "grove"]
    ride_n = 0
    for kind in plan:
        try:
            ok, used = build_place(kind, batch, clear, blocks, names[kind], ride_n)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} (search error)")
            ok, used = False, 0
        if not ok:
            log(f"no {kind} built this round (see skip lines above)")
        ride_n += used
    try:
        place_tubs(batch, clear, blocks)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED roof tub search: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("roof tubs (error)")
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
