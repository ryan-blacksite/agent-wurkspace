"""amen_wellness: Apartment amenities for the Wellness District residences (job 368 of the office swarm).

SWARM.md job table, row 368, word for word:
"Apartment amenities (add-only): Wellness District residences: terraced thermal pools, a hot-spring grotto,
cliff-edge infinity pools, cabanas"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13): add-only", the rules that bind this job:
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
This job builds no slides and no lazy rivers, so no ride file and no WurkRide marker.

Ryan (Dec 13), the apartment rule at the top of SWARM.md: "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the
user can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful!"

What it builds (label prefix amspx_, folder City/Amenities/Wellness; engine shapes, existing project kit meshes
and existing materials only, no new assets; the part builders are reused from r2_wellness.py and amen_gardens.py
under this job's prefix):
- terraced thermal pools on the first clear flat spot in the Wellness District blocks
  (district_plan.theme_blocks("wellness"), cols A-D x rows N6-N7): three stone basins stepping down a slope on
  terraced decks, each an open basin (floor and inner walls, never water inside a solid deck) with stone coping,
  submerged entry steps, a submerged bench, steam wisps over the water, loungers, curtained cabanas, planter beds,
  lamp posts, bollards, a fire-pit lounge, string lights and a lit name sign.
- a hot-spring grotto on the next clear spot: an open stone basin ringed by dark rock masses and a stepped rock
  cliff at its head, a glassy falling sheet with foam where it lands, steam wisps, lantern posts, benches, a bistro
  set and a lit name sign.
- up to two cliff-edge infinity pools on clear spots: a raised stone podium with a rock face, an open pool with a
  glass infinity edge facing downhill, submerged entry steps and bench, glass rails on the other podium edges,
  loungers, a cabana, a bistro set, steps up, bollards and a lit name sign.
- rooftop cabana decks on the spa hotels' roofs (job 118's wlnx_ hotel roof slabs, read from their instance
  transforms the city_rooftops way): a curtained cabana, loungers and planting on the free middle strip, probed
  1.5 m clear (no pool on these decks); roofs whose decks are built up or too small are skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amspx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance (own_prefix="amspx_") before anything is placed there and
  claimed after. A spot with no land, water, steep ground or something in the way is skipped and logged.
- Everything stands on the ground traced under it (clear.ground) or on the traced hotel roof deck; nothing floats,
  nothing is buried, no two surfaces share a height over the same ground.
- Ground amenities stay inside the Wellness District blocks, 15 m inside the block line (outskirts_plan.EDGE_KEEP),
  so streets, sidewalks and job 112's band pieces stay clear. Roof pieces stay on their own roof deck.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 118 in the PC run order):
    py "Scripts/amen_wellness.py"
Log: amen_wellness.txt next to this script. Safe to re-run (destroys only amspx_* first).
Model: Muse Spark 1.3 (job 368 author); photoreal pass 498 by Muse Spark 1.3

PHOTOREAL PASS 498 (Dec 13) note, kept at the top of the script: same prefix amspx_, same folder, same
footprints and pool placements, and no rng draw added or removed, so every seeded piece keeps its spot.
What the pass fixed and raised:
- Datum bugs: the thermal and grotto basin water stopped 5 cm short of the walls all round (now
  tucked 12 cm under them) and the infinity pool water stopped 12 cm short of its side walls (now flush
  under them); the pool and infinity coping corners overlapped with coplanar tops (now butt-jointed); the tree limbs pitched
  down away from the crown (now up into it); the string-light wires ignored their frame's turn (now built
  with rod_between, so strings on a turned (west-facing) terrace run the right way); the flower-bed shrubs
  floated 3 cm over their soil (now seated in it); the cabana side curtains ran outside the corner posts
  (now hung inside them, logged below).
- Real meshes instead of engine shapes, where the project kit has one (each loaded before anything is
  destroyed, with the old built piece as fallback): palms are SM_ext_palm scaled from its own bounds,
  bench slats are SM_ParkX_SlatSeat/SlatBack on a cast frame (seat and back get their own batch keys),
  lamp posts are the bay's SM_LampX base, foot, pole and collar under a framed lit-glass lantern, and
  tree crowns, shrubs, hedge tops, pergola vines and topiary balls are SM_ParkX_LeafA/B leaf-card clusters
  scaled to the sizes the ellipsoids had.
- Real thickness and detail: hollow planters, beds and pots with coping lips and visible soil; a framed
  cafe chair and a cone umbrella with ribs (was four overlapping slabs); loungers with rails, a pillow,
  a towel and wheels; cabana post pads, butt-jointed drip fascia on all four sides, beams, a bed base and
  a throw; sign totems with a stone foot and head; pergola post foot plates; framed lamp lanterns with a
  warm core and brass finial; a tiled waterline band in every basin over the light tiled floor; a ladder
  and glass clamps on the infinity edge; a rim on the fire bowl.
- No browns, no people: the bench slat material is the pale ParkX composite (the old bench_wood key
  pointed at brushed steel under a misleading name; it is gone), and nothing here is a person.
- Moves (placements kept unless noted): the cabana back curtain from x 138 to x 120 and the side curtains
  from y +-117 to y +-104 (inside the corner posts); planter and pot soil levels changed with the hollow
  planters, so the trees and palms in them were reseated on the new soil; flower-bed shrubs and blooms
  lowered onto the new soil.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "amspx_"
FOLDER = "City/Amenities/Wellness"
THEME = "wellness"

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
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_PathGranite"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "foam": [PLZ + "M_PLZ_White"],
    # light basin tile: the floor and submerged steps read through the water (pass 498; was black marble)
    "basin_tile": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "tile_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "curtain": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "cushion": [LX + "M_Lifex_UmbSage", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "hedge": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "slat": [PD + "M_ParkX_BenchSlat", SF + "MI_SF_PaleStone"],   # pale composite bench slats, no wood (pass 498)
    "lamp_pole": ["/Game/Bay/M_Bay_LampPole", LX + "M_Lifex_Black"],
    "table_top": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "lantern": [LX + "M_Lifex_BulbWarm", RB + "M_RB_Lantern"],
}

# Real meshes from the project kit, when they load (each has its built fallback). Every path was
# checked under unreal/Content on this branch. Palm and leaf-cluster sizes are read from their own
# bounds in load_meshes, never guessed; the slats are 180 cm long along y, centred (out_park.py),
# and the LampX pole is 800 tall over a base/foot/collar stack (bay_lamps_detail.py).
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "bench_seat": PD + "SM_ParkX_SlatSeat",
    "bench_back": PD + "SM_ParkX_SlatBack",
    "leaf_a": PD + "SM_ParkX_LeafA",
    "leaf_b": PD + "SM_ParkX_LeafB",
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",
    "lamp_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",
}

THERMAL_NAME = "The Terraced Thermal Pools"
GROTTO_NAME = "The Hot-Spring Grotto"
INFINITY_NAMES = ["The Cliff-Edge Pool", "The Skyline Edge Pool"]
ROOF_NAMES = ["The Cloud Cabana", "The Steam Roof Retreat"]

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land
ROOF_CLEAR = 150.0      # rooftop cabana decks (no pool) probe 1.5 m clear of roof plant

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
MS = {}           # mesh key -> loaded existing static mesh (load_meshes), empty when it didn't load
MB = {}           # mesh key -> (bounds size, bounds centre, bounds min) at scale 1, for palm/leaf scaling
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


def load_meshes():
    """Real project meshes when they exist (each has a built fallback). Loaded before anything is destroyed,
    so a missing mesh only loses its upgrade, never the old build. Bounds are read here so the palm and the
    leaf clusters scale from the mesh as built, not from a remembered number (other scripts disagree on
    the palm's height: 470 in street_life.py, about 950 elsewhere)."""
    for key, path in MESH.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, the built fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, the built fallback is used")
            continue
        MS[key] = sm
        try:
            bb = sm.get_bounding_box()
            size = (bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z)
            centre = ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0, (bb.max.z + bb.min.z) / 2.0)
            MB[key] = (size, centre, (bb.min.x, bb.min.y, bb.min.z))
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: bounds not read ({e}); it is placed unscaled-aware pieces only")
    log(f"meshes: {len(MS)} of {len(MESH)} real kit meshes loaded ({', '.join(sorted(MS)) or 'none'})")


# ------------------------------------------------------------------ transforms and instancing (r2_wellness kit, own prefix)

def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own material slots (real kit meshes carry their own look)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for m_ in comp.get_materials():                                 # Map Check: ISM use flagged on each base material
        base = m_.get_base_material() if m_ is not None and hasattr(m_, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "foam", "steam",
             "lantern", "bulb")


class Batch:
    """Queues instances by (part label, mesh, material key), plus real kit meshes, the text signs and lights."""

    def __init__(self):
        self.q = {}
        self.qm = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None, mk=None):
        """A real kit mesh from MS (no-op when it did not load: the caller builds the fallback then).
        mk None keeps the mesh's own material slots; a material key overrides slot 0."""
        if key not in MS:
            return
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self.qm.setdefault((label, key, mk), []).append(xform(x, y, z, yaw, pitch, roll, s, sy, sz))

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
        for k, ts in other.qm.items():
            self.qm.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values()) + sum(len(ts) for ts in self.qm.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        nm = 0
        for (label, key, mk), ts in sorted(self.qm.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            ism_actor(f"{label}_{key}_{mk}" if mk else f"{label}_{key}", MESH[key], M[mk] if mk else None, ts, True)
            nm += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} engine-shape pieces in {len(self.q)} actors, {nm} real-mesh pieces in "
            f"{len(self.qm)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.qm, self.texts, self.lights = {}, {}, [], []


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


LEAF_MESH = {"leaf": "leaf_a", "leaf2": "leaf_b", "hedge": "leaf_b"}


def leaf_ell(f, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
    """A foliage mass: the real SM_ParkX leaf-card cluster (LeafA/B) scaled to the ellipsoid the old
    f.ell would have made, centred on the same point, when that mesh loaded and its bounds read;
    otherwise the ellipsoid itself. The caller keeps its rng draws exactly as before."""
    key = LEAF_MESH.get(mk)
    if key is not None and key in MS and key in MB:
        size, centre, _mn = MB[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            wx, wy = f.world(lx, ly)
            yt = f.yaw + yaw
            r = math.radians(yt)
            ox, oy = centre[0] * sx, centre[1] * sy
            offx = math.cos(r) * ox - math.sin(r) * oy
            offy = math.sin(r) * ox + math.cos(r) * oy
            f.b.mesh(label, key, wx - offx, wy - offy, f.oz + zc - centre[2] * sz,
                     yaw=yt, s=sx, sy=sy, sz=sz, mk=mk)
            return
    f.ell(label, mk, lx, ly, zc, rx, ry, rz, yaw=yaw)


def hollow_box(f, lx, ly, z0, w, d, h, wall_mk="planter", lip_mk="plinth_cap"):
    """A hollow planter or bed: four walls, a coping lip frame proud of them, and soil visible inside
    the opening (the old solid block sealed its soil inside itself). Local x is w, local y is d."""
    t = 14.0 if min(w, d) < 220.0 else 16.0
    zw = z0 + h - 8.0
    f.box("hollow_wall", wall_mk, lx, ly - (d / 2.0 - t / 2.0), z0, zw, w, t)
    f.box("hollow_wall", wall_mk, lx, ly + (d / 2.0 - t / 2.0), z0, zw, w, t)
    f.box("hollow_wall", wall_mk, lx - (w / 2.0 - t / 2.0), ly, z0, zw, t, d - 2.0 * t)
    f.box("hollow_wall", wall_mk, lx + (w / 2.0 - t / 2.0), ly, z0, zw, t, d - 2.0 * t)
    sw = t + 5.0                       # lip strip width: outer size w+10 by d+10, opening w-2t by d-2t
    f.box("hollow_lip", lip_mk, lx, ly - (d - t + 5.0) / 2.0, zw, z0 + h, w + 10.0, sw)
    f.box("hollow_lip", lip_mk, lx, ly + (d - t + 5.0) / 2.0, zw, z0 + h, w + 10.0, sw)
    f.box("hollow_lip", lip_mk, lx - (w - t + 5.0) / 2.0, ly, zw, z0 + h, sw, d - 2.0 * t)
    f.box("hollow_lip", lip_mk, lx + (w - t + 5.0) / 2.0, ly, zw, z0 + h, sw, d - 2.0 * t)
    f.box("hollow_soil", "soil", lx, ly, z0 + h - 15.0, z0 + h - 8.0, w - 2.0 * t - 2.0, d - 2.0 * t - 2.0)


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
    """First clear flat spot for a w x d footprint (axis aligned) inside the Wellness District blocks, at least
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
    log(f"skip {what}: no clear flat spot in the Wellness District blocks ({tries} spots tried)")
    return None


def claim_rect(clear, cx, cy, w, d, yaw, z0, z1):
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    return clear.claim(x0, x1, y0, y1, z0, z1)


def find_hotel_roofs():
    """The spa hotels' roof decks (job 118's wlnx_ hotel_roof slabs) from their instance transforms: centre, top
    z, size and yaw of each deck. Nothing is guessed."""
    decks = []
    seen = set()
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith("wlnx_") or "hotel_roof" not in lab:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                tr, sc = t.translation, t.scale3d
                w, d = sc.x * 100.0, sc.y * 100.0
                top = tr.z + sc.z * 50.0
                key = (round(tr.x / 100.0), round(tr.y / 100.0), round(top))
                if key in seen:
                    continue
                seen.add(key)
                decks.append({"cx": tr.x, "cy": tr.y, "top": top, "w": w, "d": d, "yaw": t.rotation.yaw})
                log(f"hotel roof deck found at ({tr.x:.0f}, {tr.y:.0f}): {w:.0f} x {d:.0f} cm, top z {top:.0f}")
    decks.sort(key=lambda s: (s["cx"], s["cy"]))
    return decks


# ------------------------------------------------------------------ small wellness parts (from r2_wellness, own prefix)

def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark"):
    """A garden tree: a tapering trunk with a root flare and limbs, and a layered crown of foliage masses
    (the real SM_ParkX leaf-card clusters when they load, scaled to the old ellipsoid sizes)."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.14, r0 * 1.35)   # root flare into the soil
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.12, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.32, z0 + h * 0.55, r0 * 0.68)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        # pass 498: pitch was -55, so the limbs ran down away from the crown; positive pitch climbs into it
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38,
              yaw=a, pitch=55.0 + rng.uniform(-8.0, 8.0))
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        leaf_ell(f, "tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    leaf_ell(f, "tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    bump("trees")


def palm(f, rng, lx, ly, z0, h=470.0, lean=10.0, yaw=0.0):
    """A palm in a planter: the real SM_ext_palm mesh scaled from its own bounds when it loads (the
    ringed-trunk ellipsoid-frond crown is the fallback). The eight frond-jitter draws are made either
    way, in the same order, so every later rng piece keeps its seed (pass 498)."""
    fr = [rng.uniform(-12.0, 12.0) for _ in range(8)]
    if "palm" in MS and "palm" in MB:
        size, _centre, mn = MB["palm"]
        if size[2] > 1.0:
            wx, wy = f.world(lx, ly)
            s = h / size[2] * (1.0 + fr[0] / 300.0)
            sz = s * (1.0 + lean / 300.0)
            f.b.mesh("palm", "palm", wx, wy, f.oz + z0 - mn[2] * sz, yaw=f.yaw + yaw + fr[1],
                     s=s, sy=s, sz=sz)
            bump("palms")
            return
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
        fa = yaw + k * 45.0 + fr[k]
        dx, dy = rel(top_x, top_y, fa, 105.0, 0.0)
        leaf_ell(f, "palm_frond", "leaf" if k % 2 else "leaf2", dx, dy, top_z + 26.0 - (k % 3) * 12.0,
                 125.0, 27.0, 11.0, yaw=fa)
    leaf_ell(f, "palm_crown", "leaf2", top_x, top_y, top_z + 8.0, 42.0, 42.0, 30.0)
    bump("palms")


def hedge_run(f, lx0, lx1, ly, z0, h=70.0, depth=60.0):
    """A clipped hedge between two local x points: a soil rim, a clipped leafy body, and foliage masses
    breaking up its top and sides (no gaps, no rng: every later seeded piece keeps its spot)."""
    mid, ln = (lx0 + lx1) / 2.0, abs(lx1 - lx0) + 30.0
    f.box("hedge_soil", "soil", mid, ly, z0 - 2.0, z0 + 8.0, ln, depth + 20.0)
    f.box("hedge_body", "hedge", mid, ly, z0 + 6.0, z0 + h - 10.0, ln - 20.0, depth - 16.0)
    n = max(2, int(abs(lx1 - lx0) / 60.0) + 1)
    for i in range(n):
        u = min(lx0, lx1) + (abs(lx1 - lx0)) * i / max(1, n - 1)
        leaf_ell(f, "hedge_top", "hedge", u, ly, z0 + h - 10.0, 30.0, depth * 0.30, 15.0)
        for sy in (-1.0, 1.0):
            leaf_ell(f, "hedge_side", "hedge", u, ly + sy * (depth / 2.0 - 14.0), z0 + h * 0.55,
                     26.0, 14.0, h * 0.28)
    bump("hedges")


def flower_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    bf = f.sub(lx, ly, yaw, z0)
    hollow_box(bf, 0.0, 0.0, -5.0, length, width, 45.0, wall_mk="planter")   # soil was sealed in a solid curb
    n = max(3, int(length / 55.0))
    for i in range(n):
        u = -length / 2.0 + 28.0 + (length - 56.0) * i / max(1, n - 1)
        leaf_ell(bf, "bed_shrub", "hedge", u, rng.uniform(-width * 0.2, width * 0.2), 48.0, 24.0, 22.0, 18.0)
        for _ in range(3):
            bf.ell("bed_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                   u + rng.uniform(-16.0, 16.0), rng.uniform(-width * 0.28, width * 0.28),
                   rng.uniform(48.0, 64.0), 9.0, 8.0, 7.0)   # lowered onto the new soil (pass 498)
    bump("flower beds")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter with a clipped topiary: a ball, a cone or a two-ball stack. The pot is hollow
    with a coping lip and visible soil (pass 498; the soil was sealed inside a solid block)."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 10.0, s + 16.0, s + 16.0)
    hollow_box(f, lx, ly, z0 + 10.0, s, s, 72.0 * size)   # soil was sealed inside the solid lip block
    top = z0 + 10.0 + 72.0 * size - 8.0                   # the visible soil surface
    if kind == 0:
        leaf_ell(f, "topiary", "hedge", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "hedge", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        leaf_ell(f, "topiary", "hedge", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        leaf_ell(f, "topiary", "hedge", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    hollow_box(f, lx, ly, z0 - 2.0, length, width, 47.0)   # soil was sealed inside the solid bed wall
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        leaf_ell(f, "bed_shrub", "hedge", x, ly + rng.uniform(-8.0, 8.0), z0 + 69.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 42.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m. The real ParkX slat meshes (chamfered, 180 long along the bench's local y,
    centred at their origin) when they load, pale composite box slats otherwise; seat and back get their
    own batch keys. It faces local -x of its turn, so the back slats stand at local +x on a rail behind
    them, not through them (pass 498)."""
    bf = f.sub(lx, ly, yaw, z0)
    real = all(k in MS for k in ("bench_seat", "bench_back"))
    for k in range(3):
        xx = -18.0 + k * 14.0
        if real:
            bf.b.mesh("bench_seat", "bench_seat", *bf.world(xx, 0.0), bf.oz + 44.0, yaw=bf.yaw, mk="slat")
        else:
            bf.box("bench_seat", "slat", xx, 0.0, 42.0, 46.0, 11.0, 180.0)
    for zz in (63.0, 79.0):
        if real:
            bf.b.mesh("bench_back", "bench_back", *bf.world(28.0, 0.0), bf.oz + zz, yaw=bf.yaw, mk="slat")
        else:
            bf.box("bench_back", "slat", 28.0, 0.0, zz - 5.0, zz + 5.0, 3.0, 180.0)
    bf.box("bench_backrail", "black", 29.0, 0.0, 58.0, 84.0, 4.0, 168.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_leg", "black", -14.0, sy, 0.0, 42.0, 8.0, 8.0)
        bf.box("bench_leg", "black", 34.0, sy, 0.0, 86.0, 8.0, 6.0)
        bf.box("bench_rail", "black", 0.0, sy, 38.0, 44.0, 68.0, 7.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A garden lamp at the old height and centre: the bay's real tapered pole, base plate, foot and collar
    (SM_LampX_*, 800-tall pole scaled to fit) under a framed lit-glass lantern with a warm core and a brass
    finial, when those meshes load; the cylinder pole and box lantern otherwise (pass 498)."""
    top = z0 + h - 46.0
    if all(k in MS for k in ("lamp_base", "lamp_foot", "lamp_pole", "lamp_collar")):
        wx, wy = f.world(lx, ly)
        f.b.mesh("lamp_base", "lamp_base", wx, wy, f.oz + z0 - 2.0, yaw=f.yaw, mk="lamp_pole")
        f.b.mesh("lamp_foot", "lamp_foot", wx, wy, f.oz + z0 + 8.0, yaw=f.yaw, mk="lamp_pole")
        f.b.mesh("lamp_pole", "lamp_pole", wx, wy, f.oz + z0 + 10.0, yaw=f.yaw,
                 sz=max(0.05, (top - z0 - 10.0) / 800.0), mk="lamp_pole")
        f.b.mesh("lamp_collar", "lamp_collar", wx, wy, f.oz + top - 16.0, yaw=f.yaw, mk="lamp_pole")
    else:
        f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
        f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
        f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, top, 6.0)
        f.cyl("lamp_collar", "brass", lx, ly, top - 8.0, top, 8.0)
    lz0, lz1 = z0 + h - 44.0, z0 + h + 16.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 12.0, ly + sy * 12.0, lz0, lz1, 4.0, 4.0)   # corner posts
    for zz in (lz0, lz1 - 4.0):
        f.box("lamp_frame", "black", lx, ly, zz, zz + 4.0, 32.0, 32.0)                          # top/bottom bands
    f.box("lamp_glass", "lantern", lx, ly, lz0 + 4.0, lz1 - 4.0, 24.0, 24.0)                     # lit glass
    f.ell("lamp_bulb", "lantern", lx, ly, (lz0 + lz1) / 2.0, 5.0, 5.0, 9.0)                      # warm core
    f.box("lamp_roof", "black", lx, ly, lz1, lz1 + 5.0, 36.0, 36.0)
    f.cone("lamp_cap", "black", lx, ly, lz1 + 4.0, lz1 + 26.0, 24.0)
    f.ell("lamp_finial", "brass", lx, ly, lz1 + 30.0, 6.0, 6.0, 6.0)
    bump("lamps")


def garden_bollard(f, lx, ly, z0):
    f.cyl("bollard_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "dark_metal", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def bistro_set(f, rng, lx, ly, z0, umbrella=True, chairs=2):
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_rim", "dark_metal", lx, ly, z0 + 69.0, z0 + 72.0, 37.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 69.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table (+x local)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 40.0, 3.0, 3.0)
            cf.box("chair_foot", "black", dx, dy, 0.0, 2.0, 6.0, 6.0)
        cf.box("chair_frame", "chair", 0.0, 0.0, 40.0, 46.0, 44.0, 44.0)
        cf.box("chair_pad", "cushion", 0.0, 0.0, 46.0, 52.0, 42.0, 42.0)
        cf.box("chair_backframe", "chair", -21.0, 0.0, 48.0, 90.0, 3.0, 40.0)
        cf.box("chair_backpad", "cushion", -18.5, 0.0, 54.0, 86.0, 3.0, 36.0)
    if umbrella:
        # one cone canopy with ribs under it (pass 498; was four overlapping pitched slabs)
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 250.0, 2.5)
        f.cone("umb_canopy", "umbrella", lx, ly, z0 + 225.0, z0 + 262.0, 145.0)
        for k in range(8):
            a = k * 45.0
            ex, ey = rel(lx, ly, a, 138.0, 0.0)
            rod_between(f, "umb_rib", "dark_metal", (lx, ly, z0 + 258.0), (ex, ey, z0 + 227.0), 1.2)
        f.cyl("umb_finial", "black", lx, ly, z0 + 260.0, z0 + 274.0, 4.0)
    bump("cafe tables")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A white steel pergola over a terrace: posts on foot plates, paired beams, cross slats, and vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_postfoot", "dark_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, 5.0, 22.0, 22.0)
            pf.box("perg_post", "white_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 5.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "white_metal", x, 0.0, h, h + 8.0, 6.0, d)
    for i in range(7):     # climbing vines
        x = rng.uniform(-w / 2.0, w / 2.0)
        for k in range(4):
            leaf_ell(pf, "perg_vine", "hedge", x + rng.uniform(-6.0, 6.0),
                     rng.uniform(-d / 2.0, d / 2.0), h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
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
        # rod_between, not a bare cyl: it adds the frame's own turn (pass 498; the old wire ignored f.yaw,
        # so strings on a turned (west-facing) terrace ran the wrong way)
        rod_between(f, "string_wire", "black", (ax, ay, az), (bx, by, bz), 0.8)
        if i:
            f.ell("string_bulb", "lantern", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def sign_totem(f, lx, ly, z0, name, yaw=0.0, face_yaw=0.0, panel_w=300.0):
    """A slim dark sign totem on a stone foot with a stone head cap, and a lit name on its broad face
    (pass 498: foot, head, lettering 2 cm proud of the panel). face_yaw is the way the lettering faces."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("sign_foot", "plinth", 0.0, 0.0, 0.0, 24.0, 120.0, panel_w + 80.0)
    for sy in (-panel_w / 2.0 + 18.0, panel_w / 2.0 - 18.0):
        tf.box("sign_post", "dark_metal", 0.0, sy, 24.0, 210.0, 10.0, 10.0)
    tf.box("sign_panel", "black", 0.0, 0.0, 110.0, 200.0, 6.0, panel_w)
    tf.box("sign_head", "plinth_cap", 0.0, 0.0, 200.0, 212.0, 12.0, panel_w + 24.0)
    tf.text("sign_name", name.upper(), 5.0, 0.0, 155.0, 30.0, (255, 205, 150), yaw=face_yaw)
    bump("signs")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: side rails on four legs, a frame and cushion deck, a raised
    backrest at the -x end with a head pillow, a folded towel and a pair of wheels (pass 498)."""
    lf = f.sub(lx, ly, yaw, z0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "dark_metal", dx, dy, 0.0, 20.0, 6.0, 6.0)
    for dy in (-30.0, 30.0):
        lf.box("lounger_rail", "dark_metal", 0.0, dy, 16.0, 22.0, 186.0, 5.0)
    lf.box("lounger_frame", "white_metal", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    lf.box("lounger_pillow", "stone_white", -78.0, 0.0, 36.0, 44.0, 26.0, 46.0)
    lf.box("lounger_towel", "white_trim", 60.0, 0.0, 36.0, 42.0, 44.0, 40.0)
    for dy in (-28.0, 28.0):
        lf.rod("lounger_wheel", "black", -92.0, dy, 8.0, 7.0, 8.0, yaw=90.0, pitch=90.0)
    bump("loungers")


def cabana(f, rng, lx, ly, z0, yaw):
    """A curtained poolside cabana: four posts on stone pads, a flat stone roof with a dark drip fascia on
    all four sides and beams under it, back and side curtains hung inside the posts, and a daybed with a
    base, pads, pillows and a throw facing local -x (the water side when yaw turns it that way). Pass 498:
    the back curtain hung at x 138, straight through the east corner posts at x 135, and the side curtains
    ran outside the posts at y +-117; now all three hang inside them (x 120, y +-104)."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-135.0, 135.0):
        for dy in (-115.0, 115.0):
            cf.box("cabana_pad", "plinth_cap", dx, dy, 0.0, 6.0, 26.0, 26.0)
            cf.cyl("cabana_post", "white_metal", dx, dy, 4.0, 242.0, 6.0)
    cf.box("cabana_roof", "stone_white", 0.0, 0.0, 242.0, 258.0, 340.0, 300.0)
    # fascia corners are butt-jointed (pass 498): the side strips stop at the end strips, so no two tops
    # share a plane over the same ground
    for (fx, fy, sx, sy) in ((0.0, -149.0, 332.0, 6.0), (0.0, 149.0, 332.0, 6.0),
                             (-169.0, 0.0, 6.0, 304.0), (169.0, 0.0, 6.0, 304.0)):
        cf.box("cabana_fascia", "dark_metal", fx, fy, 232.0, 260.0, sx, sy)
    cf.box("cabana_beam", "dark_metal", 0.0, -115.0, 230.0, 242.0, 270.0, 8.0)
    cf.box("cabana_beam", "dark_metal", 0.0, 115.0, 230.0, 242.0, 270.0, 8.0)
    cf.box("cabana_curtain", "curtain", 120.0, 0.0, 118.0, 242.0, 4.0, 220.0)      # back curtain (+x), inside the posts
    cf.box("cabana_curtain", "curtain", -20.0, -104.0, 150.0, 242.0, 150.0, 4.0)   # side curtains, half open
    cf.box("cabana_curtain", "curtain", -20.0, 104.0, 150.0, 242.0, 150.0, 4.0)
    cf.box("cabana_bed_base", "dark_metal", 10.0, 0.0, 6.0, 24.0, 190.0, 130.0)
    cf.box("cabana_bed", "white_trim", 10.0, 0.0, 24.0, 32.0, 210.0, 150.0)
    cf.box("cabana_bed_pad", "cushion", 10.0, 0.0, 32.0, 44.0, 200.0, 140.0)
    cf.box("cabana_pillow", "stone_white", -78.0, -35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_pillow", "stone_white", -78.0, 35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_throw", "cushion", 40.0, 0.0, 44.0, 46.0, 90.0, 138.0)
    bump("cabanas")


def fire_pit(f, lx, ly, z0):
    f.cyl("fire_base", "plinth", lx, ly, z0 - 2.0, z0 + 16.0, 62.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 16.0, z0 + 44.0, 48.0)
    f.cyl("fire_rim", "stone_dark", lx, ly, z0 + 40.0, z0 + 48.0, 52.0)
    f.ell("fire_glow", "glow_warm", lx, ly, z0 + 46.0, 30.0, 30.0, 9.0)
    bump("fire pits")


def steam_wisps(f, rng, lx, ly, z0, n=5, spread=420.0):
    """Soft white wisps drifting over hot water: small unlit ellipsoids, never a solid blob."""
    for _ in range(n):
        f.ell("pool_steam", "foam", lx + rng.uniform(-spread, spread), rng.uniform(-spread, spread),
              z0 + rng.uniform(28.0, 90.0), rng.uniform(55.0, 120.0), rng.uniform(45.0, 90.0),
              rng.uniform(14.0, 26.0), yaw=rng.uniform(0.0, 360.0))
    bump("steam wisps")


# ------------------------------------------------------------------ pool basins (open water, never inside a solid deck)

def pool_basin(f, rng, lx, ly, z0, w, d, coping="plinth_cap"):
    """An open stone basin at deck level z0: floor, inner walls, open water 45 cm below the deck, proud stone
    coping round the edge, a tiled waterline band over the light floor, submerged entry steps and a submerged
    bench. Returns nothing. Pass 498: the water stopped 5 cm short of the walls all round (now tucked 12 cm
    under them) and the coping corners overlapped with coplanar tops (now butt-jointed)."""
    f.box("pool_floor", "basin_tile", lx, ly, z0 - 170.0, z0 - 150.0, w + 60.0, d + 60.0)
    f.box("pool_wall", "stone_dark", lx, ly - d / 2.0 - 10.0, z0 - 150.0, z0 - 18.0, w + 40.0, 20.0)
    f.box("pool_wall", "stone_dark", lx, ly + d / 2.0 + 10.0, z0 - 150.0, z0 - 18.0, w + 40.0, 20.0)
    f.box("pool_wall", "stone_dark", lx - w / 2.0 - 10.0, ly, z0 - 150.0, z0 - 18.0, 20.0, d + 40.0)
    f.box("pool_wall", "stone_dark", lx + w / 2.0 + 10.0, ly, z0 - 150.0, z0 - 18.0, 20.0, d + 40.0)
    # tiled waterline band clad on the inner wall faces at the waterline, 2 cm proud of the stone
    for (bx, by, sx, sy) in ((0.0, -d / 2.0 + 1.0, w, 2.0), (0.0, d / 2.0 - 1.0, w, 2.0),
                             (-w / 2.0 + 1.0, 0.0, 2.0, d), (w / 2.0 - 1.0, 0.0, 2.0, d)):
        f.box("pool_waterline", "tile_dark", lx + bx, ly + by, z0 - 62.0, z0 - 32.0, sx, sy)
    f.box("pool_water", "water", lx, ly, z0 - 48.0, z0 - 45.0, w + 24.0, d + 24.0)
    f.box("pool_coping", coping, lx, ly - d / 2.0 - 28.0, z0, z0 + 12.0, w + 112.0, 56.0)
    f.box("pool_coping", coping, lx, ly + d / 2.0 + 28.0, z0, z0 + 12.0, w + 112.0, 56.0)
    # east/west strips butt between the north/south ones (their old d + 56 length overlapped the corners)
    f.box("pool_coping", coping, lx - w / 2.0 - 28.0, ly, z0, z0 + 12.0, 56.0, d)
    f.box("pool_coping", coping, lx + w / 2.0 + 28.0, ly, z0, z0 + 12.0, 56.0, d)
    # submerged entry steps at the east end, treads dropping into the water (30 cm thick, overlapping)
    for k in range(4):
        f.box("pool_step", "basin_tile", lx + w / 2.0 - 60.0 - k * 34.0, ly, z0 - 40.0 - k * 25.0,
              z0 - 10.0 - k * 25.0, 36.0, 300.0)
    f.box("pool_bench", "basin_tile", lx - w / 2.0 + 130.0, ly, z0 - 150.0, z0 - 100.0, 120.0, d - 500.0)
    steam_wisps(f, rng, lx, ly, z0 - 45.0, n=5, spread=min(w, d) * 0.32)
    bump("thermal pools")


# ------------------------------------------------------------------ the terraced thermal pools

def build_thermal(clear, rng, spot, b):
    """Three stone thermal basins stepping down the slope on terraced decks: open basins with coping, submerged
    steps and benches, steam over the water, cabanas and loungers on the decks, and entry steps up to the top."""
    ow, od = spot["w"], spot["d"]           # outer deck footprint (x length, y width)
    deck_top = spot["mx"] + 180.0           # local z 0; basins and plinths sit below, ground stays buried
    # face the terraces downhill: local +x runs east; turn 180 when the west side is lower
    yaw = 0.0
    try:
        ze = land(clear, spot["cx"] + 2200.0, spot["cy"])
        zw = land(clear, spot["cx"] - 2200.0, spot["cy"])
        if ze is not None and zw is not None and zw < ze - 60.0:
            yaw = 180.0
    except Exception:  # noqa: BLE001
        yaw = 0.0
    f = Frame(b, spot["cx"], spot["cy"], deck_top, yaw)
    log(f"terraced thermal pools face {'west' if yaw else 'east'} (downhill)")
    tw = ow / 3.0                            # terrace width along x
    levels = [0.0, -95.0, -190.0]            # each terrace steps down 95 cm
    base_below = spot["mn"] - 110.0 - deck_top
    bw, bd = 1000.0, od - 1200.0            # basin opening per terrace, scaled so every footprint keeps 600 cm decks
    # retaining walls between the terraces, founded down to the plinth base so no gap shows; 64 cm wide so the
    # deck strips can stop 32 cm short of each boundary (no two top faces share a plane)
    for i in (0, 1):
        xb = -ow / 2.0 + tw * (i + 1)
        f.box("thermal_retain", "plinth", xb, 0.0, base_below, levels[i], 64.0, od)
        f.box("thermal_retain_cap", "plinth_cap", xb, 0.0, levels[i], levels[i] + 8.0, 80.0, od)
    for i in range(3):
        xa = -ow / 2.0 + tw * i
        xb = xa + tw
        xc = (xa + xb) / 2.0
        lv = levels[i]
        # deck strips stop 32 cm short of an interior boundary (the wall fills the gap)
        xl0 = xa + (32.0 if i > 0 else 0.0)
        xl1 = xb - (32.0 if i < 2 else 0.0)
        tf = f.sub(xc, 0.0, 0.0, lv)        # terrace frame at its own deck level
        # deck strips round the basin opening (north/south full width; east/west butt between), plinth below each
        ex1, wx0 = xl1 - xc, xl0 - xc       # basin-relative inner edges of the east/west strips
        strips = [(0.0, (bd / 2.0 + od / 2.0) / 2.0, xl1 - xl0, od / 2.0 - bd / 2.0),
                  (0.0, -(bd / 2.0 + od / 2.0) / 2.0, xl1 - xl0, od / 2.0 - bd / 2.0),
                  ((bw / 2.0 + ex1) / 2.0, 0.0, ex1 - bw / 2.0, bd),
                  ((wx0 - bw / 2.0) / 2.0, 0.0, -wx0 - bw / 2.0, bd)]
        for (sx, sy, sl, sw) in strips:
            if sl <= 0 or sw <= 0:
                continue
            tf.box("thermal_plinth", "plinth", sx, sy, base_below - lv, -18.0, sl, sw)
            tf.box("thermal_deck", "pavers", sx, sy, -18.0, 0.0, sl, sw)
        pool_basin(tf, rng, 0.0, 0.0, 0.0, bw, bd)
        # steps down to the next terrace: five treads on a solid stone stair mass founded on the lower deck
        if i < 2:
            f.box("thermal_stairmass", "plinth", xb + 100.0, 0.0, levels[i + 1], levels[i] - 20.0, 180.0, 600.0)
            for k in range(5):
                top_k = levels[i] - (95.0 / 6.0) * (k + 1)
                f.box("thermal_step", "plinth_cap", xb + 17.0 + k * 34.0, 0.0, top_k - 30.0, top_k, 36.0, 600.0)
    bump("thermal terraces")
    # dressing: cabanas on the top terrace, loungers on the middle, fire-pit lounge at the bottom.
    # All of it stands on the deck strips round the basins (basin half-depth bd/2, coping to bd/2 + 56).
    t0 = f.sub(-ow / 2.0 + tw / 2.0, 0.0, 0.0, levels[0])
    cabana(t0, rng, 0.0, bd / 2.0 + 220.0, 0.0, -90.0)    # daybeds face the pool (north faces -y)
    cabana(t0, rng, 0.0, -(bd / 2.0 + 220.0), 0.0, 90.0)  # south faces +y
    t1 = f.sub(-ow / 2.0 + tw * 1.5, 0.0, 0.0, levels[1])
    for yy in (-(bd / 2.0 + 380.0), -(bd / 2.0 + 250.0), bd / 2.0 + 250.0, bd / 2.0 + 380.0):
        lounger(t1, 0.0, yy, 0.0, 90.0 if yy < 0 else -90.0)   # every lounger faces the pool
    pergola(t1, rng, 0.0, -(bd / 2.0 + 315.0), 0.0, 800.0, 420.0, h=300.0)   # shade over the loungers
    pergola(t1, rng, 0.0, bd / 2.0 + 315.0, 0.0, 800.0, 420.0, h=300.0)
    lamp_post(t1, 500.0, od / 2.0 - 260.0, 0.0)       # on the north/south strips, clear of basin and pergolas
    lamp_post(t1, -500.0, -od / 2.0 + 260.0, 0.0)
    t1lx = 500.0
    string_lights(t1, t1lx, od / 2.0 - 260.0, 400.0, -t1lx, -od / 2.0 + 260.0, 400.0, sag=70.0, bulbs=9)
    t2 = f.sub(-ow / 2.0 + tw * 2.5, 0.0, 0.0, levels[2])
    sc = -(bd / 2.0 + od / 2.0) / 2.0       # centre of the south deck strip in the terrace frame
    fire_pit(t2, -350.0, sc, 0.0)
    bistro_set(t2, 300.0, sc, 0.0, umbrella=True, chairs=2)
    bench(t2, -350.0, sc - 180.0, 0.0, -90.0)   # faces +y, across the fire pit
    flower_bed(t2, rng, 0.0, sc - 190.0, 0.0, 900.0, 170.0)
    if tw >= 1400.0:                          # narrower terraces have no room for a palm pot past the lounge
        hollow_box(t2, -(tw / 2.0 - 170.0), sc + 50.0, 0.0, 240.0, 240.0, 62.0)   # soil was sealed in the pot
        palm(t2, rng, -(tw / 2.0 - 170.0), sc + 50.0, 58.0, h=rng.uniform(440.0, 520.0),
             lean=rng.uniform(6.0, 14.0), yaw=rng.uniform(0.0, 360.0))
    else:
        log("thermal palm pot skipped: middle footprint too narrow")
    for (bx_, by_) in ((ow / 2.0 - 220.0, od / 2.0 - 220.0), (ow / 2.0 - 220.0, -od / 2.0 + 220.0),
                       (-ow / 2.0 + 220.0, od / 2.0 - 220.0), (-ow / 2.0 + 220.0, -od / 2.0 + 220.0)):
        garden_bollard(f, bx_, by_, 0.0 if bx_ < 0 else levels[2])   # west terraces are high, east low
    sign_totem(f, ow / 2.0 - 420.0, -od / 2.0 + 320.0, levels[2], THERMAL_NAME, yaw=0.0, face_yaw=0.0,
               panel_w=560.0)
    f.light("thermal_light", 0.0, 0.0, 320.0, 700.0, 2200.0)
    f.light("thermal_light", -ow / 2.0 + tw * 2.5, 0.0, levels[2] + 300.0, 600.0, 2000.0)
    # entry steps up the high (west) side to the top terrace, sized to the traced ground in front
    gx, gy = f.world(-(ow / 2.0 + RIM + 170.0), 0.0)
    gz = land(clear, gx, gy)
    if gz is not None:
        drop = deck_top - gz
        n = int(max(2, min(12, math.ceil(drop / 17.0))))
        if drop > 30.0:
            for k in range(n):
                zt = deck_top - (drop / float(n)) * (k + 1)
                f.box("thermal_entry", "plinth_cap", -(ow / 2.0 + RIM + 18.0 + k * 34.0), 0.0,
                      zt - 20.0 - deck_top, zt - deck_top, 36.0, 700.0)
            bump("thermal entry steps")
    bump("thermal pieces", b.count())
    return yaw


# ------------------------------------------------------------------ the hot-spring grotto

def build_grotto(clear, rng, spot, b):
    """A hot-spring grotto: an open stone basin ringed by dark rock masses, a stepped rock cliff with a falling
    sheet and foam at its head, steam over the water, lanterns, benches and a bistro set on the deck."""
    ow, od = spot["w"], spot["d"]
    deck_top = spot["mx"] + 180.0
    f = Frame(b, spot["cx"], spot["cy"], deck_top, 0.0)
    base_below = spot["mn"] - 110.0 - deck_top
    bw, bd = 1500.0, 1500.0                 # basin opening
    # deck and plinth as perimeter strips round the open basin (never a solid slab under the water)
    strips = [(0.0, (bd / 2.0 + od / 2.0) / 2.0, ow, od / 2.0 - bd / 2.0),
              (0.0, -(bd / 2.0 + od / 2.0) / 2.0, ow, od / 2.0 - bd / 2.0),
              ((bw / 2.0 + ow / 2.0) / 2.0, 0.0, ow / 2.0 - bw / 2.0, bd),
              (-(bw / 2.0 + ow / 2.0) / 2.0, 0.0, ow / 2.0 - bw / 2.0, bd)]
    for (sx, sy, sl, sw) in strips:
        if sl <= 0 or sw <= 0:
            continue
        f.box("grotto_plinth", "plinth", sx, sy, base_below, -18.0, sl, sw)
        f.box("grotto_deck", "pavers", sx, sy, -18.0, 0.0, sl, sw)
    pool_basin(f, rng, 0.0, 0.0, 0.0, bw, bd)
    # the rock cliff at the west head: stepped dark-stone rows, a cap, an upper pool and a falling sheet
    cliff_w = 1500.0
    for row in range(4):
        z0 = -18.0 + row * 110.0
        f.box("grotto_cliff", "stone_dark" if row % 2 else "plinth", -bw / 2.0 - 260.0, 0.0, z0, z0 + 110.0,
              520.0, cliff_w - row * 120.0)
    f.box("grotto_cliffcap", "plinth_cap", -bw / 2.0 - 260.0, 0.0, 422.0, 440.0, 560.0, cliff_w + 60.0)
    f.box("grotto_upperpool", "water", -bw / 2.0 - 280.0, 0.0, 440.0, 443.0, 300.0, cliff_w - 260.0)
    dx, dz = 250.0, -490.0
    ln = math.hypot(dx, dz)
    pitch = math.degrees(math.atan2(dz, dx))
    lip_x = -bw / 2.0 + 20.0                  # the sheet leaves the cap's east lip and lands in the basin
    f.boxc("grotto_falls", "jet", lip_x + dx / 2.0, 0.0, 440.0 + dz / 2.0, ln + 20.0,
           cliff_w - 420.0, 7.0, pitch=pitch)
    for k in range(5):
        fy = -480.0 + k * 240.0 + rng.uniform(-30.0, 30.0)
        f.ell("grotto_foam", "foam", -bw / 2.0 + 180.0 + rng.uniform(-20.0, 40.0), fy, -34.0,
              rng.uniform(70.0, 110.0), rng.uniform(100.0, 150.0), 20.0)
    # rock masses ringed round the other three sides (clear of the basin: centres 1150+ from the middle)
    for k in range(10):
        a = rng.uniform(-70.0, 250.0)
        if 80.0 < a < 160.0:                # keep the west head open for the cliff and falls
            continue
        rr = rng.uniform(ow / 2.0 - 300.0, ow / 2.0 + RIM - 330.0)   # ringed clear of the basin, on the deck
        rx = rng.uniform(150.0, 220.0)
        f.ell("grotto_rock", "stone_dark" if k % 2 else "plinth", math.cos(math.radians(a)) * rr,
              math.sin(math.radians(a)) * rr, rng.uniform(30.0, 120.0), rx, rx * rng.uniform(0.8, 1.2),
              rng.uniform(120.0, 260.0), yaw=a)
    # deck dressing: lantern posts, benches facing the water, a bistro set, planting, bollards, sign
    lamp_post(f, bw / 2.0 + 420.0, od / 2.0 - 320.0, 0.0)
    lamp_post(f, bw / 2.0 + 420.0, -od / 2.0 + 320.0, 0.0)
    bench(f, bw / 2.0 + 420.0, 180.0, 0.0, 0.0)     # both face -x, toward the water
    bench(f, bw / 2.0 + 420.0, -180.0, 0.0, 0.0)
    bistro_set(f, bw / 2.0 + 420.0, -od / 2.0 + 700.0, 0.0, umbrella=True, chairs=2)
    for (pxx, pyy) in ((-ow / 2.0 + 330.0, od / 2.0 - 330.0), (-ow / 2.0 + 330.0, -od / 2.0 + 330.0),
                       (ow / 2.0 - 330.0, od / 2.0 - 330.0), (ow / 2.0 - 330.0, -od / 2.0 + 330.0)):
        hollow_box(f, pxx, pyy, 0.0, 240.0, 240.0, 62.0)   # pot soil was sealed inside the solid pot
        tree(f, rng, pxx, pyy, 58.0, rng.uniform(380.0, 480.0), leaf=rng.choice(("leaf", "leaf2")))
    planter_bed(f, rng, 0.0, od / 2.0 - 300.0, 0.0, 1100.0, 150.0)
    hedge_run(f, -600.0, 600.0, -(od / 2.0 - 320.0), 0.0)   # clipped hedge along the south deck, clear of the bistro
    for (bx_, by_) in ((ow / 2.0 - 220.0, od / 2.0 - 220.0), (ow / 2.0 - 220.0, -od / 2.0 + 220.0),
                       (-ow / 2.0 + 220.0, od / 2.0 - 220.0), (-ow / 2.0 + 220.0, -od / 2.0 + 220.0)):
        garden_bollard(f, bx_, by_, 0.0)
    sign_totem(f, -ow / 2.0 + 420.0, -od / 2.0 + 320.0, 0.0, GROTTO_NAME, yaw=90.0, face_yaw=0.0, panel_w=560.0)
    f.light("grotto_light", 0.0, 0.0, 300.0, 600.0, 2000.0)
    bump("hot-spring grottos")
    bump("grotto pieces", b.count())


# ------------------------------------------------------------------ cliff-edge infinity pools

def build_infinity(clear, rng, spot, name, b):
    """A cliff-edge infinity pool on a raised stone podium: rock face, open pool with a glass infinity edge
    facing downhill, submerged steps and bench, glass rails, loungers, a cabana and steps up."""
    ow, od = spot["w"], spot["d"]
    deck_top = spot["mx"] + 180.0
    yaw = 0.0
    try:
        ze = land(clear, spot["cx"] + 2200.0, spot["cy"])
        zw = land(clear, spot["cx"] - 2200.0, spot["cy"])
        if ze is not None and zw is not None and zw < ze - 60.0:
            yaw = 180.0
    except Exception:  # noqa: BLE001
        yaw = 0.0
    f = Frame(b, spot["cx"], spot["cy"], deck_top, yaw)
    log(f"infinity pool '{name}' faces {'west' if yaw else 'east'} (downhill)")
    base_below = spot["mn"] - 110.0 - deck_top
    # deck and plinth as full perimeter (no basin in the deck: the pool stands on its podium)
    f.box("inf_plinth", "plinth", 0.0, 0.0, base_below, -18.0, ow + 2 * RIM, od + 2 * RIM)
    f.box("inf_deck", "pavers", 0.0, 0.0, -18.0, 0.0, ow, od)
    # the podium west of centre: rock-faced walls, stone deck, glass rails on three sides
    px, py, pw, pd = -300.0, 0.0, 2400.0, 1800.0
    ph = 260.0
    pf = f.sub(px, py, 0.0, 0.0)
    pf.box("inf_podwall_n", "stone_dark", 0.0, pd / 2.0 - 25.0, base_below, ph - 18.0, pw, 50.0)
    # south wall in two segments, leaving a 700 cm stair gap centred under the stair head
    pf.box("inf_podwall_s", "stone_dark", -925.0, -pd / 2.0 + 25.0, base_below, ph - 18.0, 550.0, 50.0)
    pf.box("inf_podwall_s", "stone_dark", 625.0, -pd / 2.0 + 25.0, base_below, ph - 18.0, 1150.0, 50.0)
    pf.box("inf_podwall_w", "stone_dark", -pw / 2.0 + 25.0, 0.0, base_below, ph - 18.0, 50.0, pd)
    pf.box("inf_podwall_e", "stone_dark", pw / 2.0 - 25.0, 0.0, base_below, ph - 18.0, 50.0, pd)
    for k in range(3):                        # protruding rock ledges on the downhill (east) face, founded on the deck
        pf.box("inf_ledge", "plinth", pw / 2.0 + 30.0, (k - 1) * 480.0, -2.0, 90.0 + k * 60.0,
               120.0, 380.0)
    pf.box("inf_poddeck", "pavers_light", 0.0, 0.0, ph - 18.0, ph, pw, pd)
    # the pool: stone walls on three sides, a glass infinity edge on the east face, open water near the glass top
    qw, qd = 1500.0, 900.0
    qf = pf.sub(-150.0, 0.0, 0.0, ph)
    qf.box("inf_pool_n", "stone_white", 0.0, -qd / 2.0 - 12.0, 0.0, 68.0, qw + 48.0, 24.0)
    qf.box("inf_pool_s", "stone_white", 0.0, qd / 2.0 + 12.0, 0.0, 68.0, qw + 48.0, 24.0)
    qf.box("inf_pool_w", "stone_white", -qw / 2.0 - 12.0, 0.0, 0.0, 68.0, 24.0, qd + 48.0)
    qf.box("inf_pool_floor", "basin_tile", 0.0, 0.0, -60.0, -46.0, qw + 24.0, qd + 24.0)
    # pass 498: the water stopped 12 cm short of the side walls (now tucked 12 cm under them)
    qf.box("inf_pool_water", "water", 0.0, 0.0, 14.0, 17.0, qw + 24.0, qd + 24.0)
    # tiled waterline band clad on the three stone inner faces at the waterline, 2 cm proud of the stone
    for (bx, by, sx, sy) in ((0.0, -qd / 2.0 + 1.0, qw, 2.0), (0.0, qd / 2.0 - 1.0, qw, 2.0),
                             (-qw / 2.0 + 1.0, 0.0, 2.0, qd)):
        qf.box("inf_waterline", "tile_dark", bx, by, 2.0, 30.0, sx, sy)
    qf.box("inf_pool_curb", "stone_white", qw / 2.0 + 9.0, 0.0, 0.0, 18.0, 18.0, qd + 48.0)
    qf.box("inf_pool_glass", "rail_glass", qw / 2.0 + 16.0, 0.0, 0.0, 22.0, 8.0, qd - 20.0)
    for k in range(5):                        # glass clamps on the curb under the infinity glass
        qf.box("inf_clamp", "dark_metal", qw / 2.0 + 9.0, -qd / 2.0 + 60.0 + k * (qd - 120.0) / 4.0,
               18.0, 30.0, 10.0, 14.0)
    # stainless ladder down the north inner face at the west end: two rails and three rungs
    for lxx in (-qw / 2.0 + 120.0, -qw / 2.0 + 160.0):
        qf.cyl("inf_ladder", "steel", lxx, -qd / 2.0 + 10.0, -40.0, 70.0, 3.0)
    for lz in (-20.0, 5.0, 30.0):
        rod_between(qf, "inf_ladder", (-qw / 2.0 + 120.0, -qd / 2.0 + 10.0, lz),
                    (-qw / 2.0 + 160.0, -qd / 2.0 + 10.0, lz), 2.5)
    qf.box("inf_pool_coping", "plinth_cap", 0.0, -qd / 2.0 - 12.0, 68.0, 80.0, qw + 64.0, 40.0)
    qf.box("inf_pool_coping", "plinth_cap", 0.0, qd / 2.0 + 12.0, 68.0, 80.0, qw + 64.0, 40.0)
    # west strip butts between the north/south ones (its old qd + 64 length overlapped the corners)
    qf.box("inf_pool_coping", "plinth_cap", -qw / 2.0 - 12.0, 0.0, 68.0, 80.0, 40.0, qd - 16.0)
    for k in range(3):                        # submerged entry steps at the west end, dropping into the water
        qf.box("inf_pool_step", "basin_tile", -qw / 2.0 + 60.0 + k * 34.0, 0.0, -14.0 - k * 14.0, 6.0 - k * 14.0,
               36.0, 300.0)
    qf.box("inf_pool_bench", "basin_tile", qw / 2.0 - 200.0, 0.0, -46.0, -16.0, 120.0, qd - 300.0)
    steam_wisps(qf, rng, 0.0, 0.0, 17.0, n=4, spread=380.0)
    # glass rails on the podium's north and west edges plus the south rails either side of the stair gap
    pf.box("inf_rail", "rail_glass", 0.0, pd / 2.0 - 30.0, ph, ph + 104.0, pw - 120.0, 6.0)
    pf.box("inf_rail_top", "steel", 0.0, pd / 2.0 - 30.0, ph + 104.0, ph + 112.0, pw - 120.0, 10.0)
    for (rcx, rw) in ((-895.0, 490.0), (595.0, 490.0)):
        pf.box("inf_rail", "rail_glass", rcx, -pd / 2.0 + 30.0, ph, ph + 104.0, rw, 6.0)
        pf.box("inf_rail_top", "steel", rcx, -pd / 2.0 + 30.0, ph + 104.0, ph + 112.0, rw, 10.0)
    pf.box("inf_rail", "rail_glass", -pw / 2.0 + 30.0, 0.0, ph, ph + 104.0, 6.0, pd - 120.0)
    pf.box("inf_rail_top", "steel", -pw / 2.0 + 30.0, 0.0, ph + 104.0, ph + 112.0, 10.0, pd - 120.0)
    # loungers on the podium beside the water, each facing the pool
    lounger(pf, -150.0, 560.0, ph, -90.0)
    lounger(pf, -150.0, -560.0, ph, 90.0)
    # stair up the south side through the wall gap: thirteen overlapping treads, a solid stone mass
    for k in range(13):
        top_k = ph - (ph / 14.0) * (k + 1)
        f.box("inf_stair", "plinth_cap", px - 300.0, -pd / 2.0 - 18.0 - k * 34.0, top_k - 30.0, top_k, 700.0, 36.0)
    cabana(f, rng, 1150.0, -600.0, 0.0, 0.0)   # daybed faces -x, toward the pool
    bistro_set(f, 1150.0, 600.0, 0.0, umbrella=True, chairs=2)
    lamp_post(f, 1150.0, 0.0, 0.0)
    planter_bed(f, rng, 1150.0, 1020.0, 0.0, 700.0, 150.0)
    for (pxx, pyy) in ((-ow / 2.0 + 480.0, od / 2.0 - 330.0), (-ow / 2.0 + 480.0, -od / 2.0 + 330.0)):
        hollow_box(f, pxx, pyy, 0.0, 240.0, 240.0, 62.0)   # pot soil was sealed inside the solid pot
        palm(f, rng, pxx, pyy, 58.0, h=rng.uniform(440.0, 520.0), lean=rng.uniform(6.0, 14.0),
             yaw=rng.uniform(0.0, 360.0))
    for (bx_, by_) in ((ow / 2.0 - 220.0, od / 2.0 - 220.0), (ow / 2.0 - 220.0, -od / 2.0 + 220.0),
                       (-ow / 2.0 + 220.0, od / 2.0 - 220.0), (-ow / 2.0 + 220.0, -od / 2.0 + 220.0)):
        garden_bollard(f, bx_, by_, 0.0)
    sign_totem(f, ow / 2.0 - 420.0, -od / 2.0 + 320.0, 0.0, name, yaw=0.0, face_yaw=0.0, panel_w=460.0)
    f.light("inf_light", px, py, ph + 300.0, 600.0, 1900.0)
    bump("infinity pools")
    bump("infinity pieces", b.count())


# ------------------------------------------------------------------ rooftop cabana decks on the spa hotels

def build_roof_deck(clear, rng, deck, idx, b):
    """A quiet rooftop cabana deck on a spa hotel roof: a curtained cabana, loungers and planting on the free
    middle strip between the west pool and the east planter, probed 1.5 m clear (this deck carries no pool, so
    the amenity rule's 4 m pool probe does not apply). Returns True when built."""
    if min(deck["w"], deck["d"]) < 1400.0 or max(deck["w"], deck["d"]) < 3000.0:
        log(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f}) skipped: deck only "
            f"{deck['w']:.0f} x {deck['d']:.0f} cm")
        SKIPPED.append(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f})")
        return False
    f = Frame(b, deck["cx"], deck["cy"], deck["top"], deck["yaw"])
    name = ROOF_NAMES[idx % len(ROOF_NAMES)]
    # the middle strip between the west pool and the east planter (hotel frame: pool at -W/4, planter at +W/4)
    zx, zy, zw, zd = 20.0, 0.0, 360.0, 1100.0
    wx, wy = f.world(zx, zy)
    x0, x1, y0, y1 = rect_bounds(wx, wy, zw, zd, deck["yaw"])
    why = clear.blocked_by(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 340.0, margin=ROOF_CLEAR)
    if why is not None:
        log(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f}) skipped: "
            f"middle strip not 1.5 m clear ({why})")
        SKIPPED.append(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f})")
        return False
    if not clear.is_clear(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 340.0, margin=50.0,
                           what=f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f})"):
        SKIPPED.append(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f})")
        return False
    zf = f.sub(zx, zy, 0.0, 0.0)
    cabana(zf, rng, 0.0, -260.0, 0.0, 0.0)
    lounger(zf, 0.0, 330.0, 0.0, 0.0)
    lounger(zf, 0.0, 450.0, 0.0, 0.0)
    topiary(zf, 0.0, -60.0, 0.0, kind=2, size=1.0)
    zf.light("roof_light", 0.0, 100.0, 300.0, 450.0, 1400.0)
    clear.claim(x0, x1, y0, y1, deck["top"] - 5.0, deck["top"] + 340.0)
    bump("rooftop cabana decks")
    log(f"rooftop cabana deck '{name}' on the hotel roof at ({deck['cx']:.0f}, {deck['cy']:.0f})")
    bump("roof pieces", b.count())
    return True


# ------------------------------------------------------------------ run

def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # real kit meshes: a missing one only loses its upgrade, never the old build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    rng = random.Random(36807)
    blocks = DP.theme_blocks(THEME)
    log(f"Wellness District blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()

    # 1. the terraced thermal pools (largest footprint first, then smaller if no spot fits)
    for (lw, ld) in ((4600.0, 3000.0), (4000.0, 2600.0), (3600.0, 2400.0)):
        spot = find_spot(clear, blocks, lw, ld, 900.0, "terraced thermal pools", slope=450.0)
        if spot is None:
            continue
        spot["w"], spot["d"] = lw, ld
        claim_rect(clear, spot["cx"], spot["cy"], lw + 2 * RIM, ld + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 1000.0)
        local = Batch()
        try:
            build_thermal(clear, rng, spot, local)
            batch.merge(local)
            log(f"terraced thermal pools '{THERMAL_NAME}' built on {spot['block']} at ({spot['cx']:.0f}, "
                f"{spot['cy']:.0f}), {lw:.0f} x {ld:.0f} cm")
            break
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building the terraced thermal pools: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("terraced thermal pools (error)")
            continue
    else:
        log("terraced thermal pools skipped: no clear flat spot found in the Wellness District blocks")
        SKIPPED.append("terraced thermal pools (no spot)")

    # 2. the hot-spring grotto
    for (lw, ld) in ((3400.0, 3000.0), (3000.0, 2600.0)):
        spot = find_spot(clear, blocks, lw, ld, 800.0, "hot-spring grotto", slope=450.0)
        if spot is None:
            continue
        spot["w"], spot["d"] = lw, ld
        claim_rect(clear, spot["cx"], spot["cy"], lw + 2 * RIM, ld + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 900.0)
        local = Batch()
        try:
            build_grotto(clear, rng, spot, local)
            batch.merge(local)
            log(f"hot-spring grotto '{GROTTO_NAME}' built on {spot['block']} at ({spot['cx']:.0f}, {spot['cy']:.0f}), "
                f"{lw:.0f} x {ld:.0f} cm")
            break
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building the hot-spring grotto: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("hot-spring grotto (error)")
            continue
    else:
        log("hot-spring grotto skipped: no clear flat spot found in the Wellness District blocks")
        SKIPPED.append("hot-spring grotto (no spot)")

    # 3. up to two cliff-edge infinity pools
    made = 0
    for i in range(2):
        spot = find_spot(clear, blocks, 3400.0, 2800.0, 800.0, "cliff-edge infinity pool", slope=450.0)
        if spot is None:
            break
        spot["w"], spot["d"] = 3400.0, 2800.0
        claim_rect(clear, spot["cx"], spot["cy"], 3400.0 + 2 * RIM, 2800.0 + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 900.0)
        local = Batch()
        try:
            build_infinity(clear, rng, spot, INFINITY_NAMES[i % len(INFINITY_NAMES)], local)
            batch.merge(local)
            made += 1
            log(f"cliff-edge infinity pool '{INFINITY_NAMES[i % len(INFINITY_NAMES)]}' built on {spot['block']} "
                f"at ({spot['cx']:.0f}, {spot['cy']:.0f})")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building a cliff-edge infinity pool: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("cliff-edge infinity pool (error)")
            break
    if not made:
        log("cliff-edge infinity pools skipped: no clear flat spot found in the Wellness District blocks")
        SKIPPED.append("cliff-edge infinity pools (no spot)")

    # 4. rooftop cabana decks on the spa hotel roofs
    decks = find_hotel_roofs()
    if not decks:
        log("no spa-hotel roof decks found (job 118 not run yet?): rooftop cabana decks skipped, logged, not guessed")
        SKIPPED.append("rooftop cabana decks (no decks found)")
    for idx, deck in enumerate(decks):
        local = Batch()
        try:
            ok = build_roof_deck(clear, rng, deck, idx, local)
            batch.merge(local)
            log(f"roof at ({deck['cx']:.0f}, {deck['cy']:.0f}): cabana deck {'built' if ok else 'not built (see above)'}")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the roof at ({deck['cx']:.0f}, {deck['cy']:.0f}): {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"rooftop cabana deck at ({deck['cx']:.0f}, {deck['cy']:.0f}) (error)")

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
