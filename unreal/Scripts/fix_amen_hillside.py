"""amen_hillside: apartment amenities for the Hillside villas (job 294 of the office swarm).

SWARM.md job table, row 294, word for word:
"Apartment amenities (add-only): Hillside villas: cliff-edge infinity pools, a grotto pool under a waterfall, a slide down the slope into a splash pool"

SWARM.md, "Apartment amenities (290-299, Dec 13)", word for word (the parts that bind this job):
"Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything beautiful.
Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, `Clearance`, no people, no
real brands, logs, self-review passes, no final pass. On top of that:
- **Water that reads as water:** the city's water material, tiled or stone pool edges, steps and ledges you can see
  under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a solid deck
  (see fix 264).
- **The amenities of the richest places in the world:** lagoons and wave pools with beaches, slide towers, lazy rivers,
  rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits,
  palms, lifeguard stands, beach club lounges. Bright slide colours on steel towers with stairs to the top and a splash
  pool at each exit.
- **Rides (for job 290):** for every slide or lazy river, write its centreline to `unreal/Content/Rides/<prefix><n>.json`
  (points in cm along the middle of the water channel, tube or flume width, `top` and `exit` points), and put an actor
  labelled `<prefix>ride_<n>` with the tag `WurkRide` at the top of the slide. The geometry is the worker's job; making
  it rideable is the PC's."

Ryan's apartment rule (top of SWARM.md, word for word): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the
user can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful! LFG"

What it builds (label prefix amhlx_, folder City/Amenities/Hillside; engine shapes and existing materials only, no
new assets). The Hillside blocks (district_plan.theme_blocks("hillside"), E-I x N6-N7, ten blocks) already carry the
villas, hotel, lookout, vineyard and park of job 117 (hilx_), so every amenity is sited by search: candidate spots
across each block's inner area are checked with city_clear.Clearance (ground sampled under the whole footprint,
variation over 2x SLOPE_BUILD skipped, the whole box checked clear) and claimed, largest deck first with smaller
fallbacks, so pieces land only on verified-clear ground beside or below the villas and never through them:

  cliff-edge infinity pools (one per block where a spot clears, up to ten): a stone terrace plinth from under the
      lowest ground, built as four strips round an open basin shaft so the water shows (never a solid deck over the
      water): tiled basin floor and walls, pale limestone coping on three sides, a frameless glass edge on the
      downhill side with a steel shoe and clamp bar and the water held just below it, a dark wet band at the waterline
      inside the basin walls, submerged entry steps and a steel ladder, loungers facing the view, an umbrella, a
      planter bed with shrubs behind them, glass rails on the side edges, festoon string lights, bollards, an olive
      in a stone planter and a lit invented name sign. Nothing floats: deck tops sit 20 cm over the highest sampled
      ground, so the uphill edge is walkable from the slope.
  a grotto pool under a waterfall (one, on the steepest block with a clear spot): the same open-shaft basin in front
      of a boulder cliff of overlapping stone ellipsoids with a dark cave mouth offset to one side, a warm lantern
      inside the mouth, a stone lip and a two-layer falling sheet (translucent jet material, width 5.6 m) with bright
      streaks, foam ellipsoids and mist puffs where it lands, a submerged stone bench ledge under the falls, planting
      and an olive on a stone slab on top of the cliff, loungers and an umbrella on the side deck, a glass rail along
      the front deck edge, bollards and a lit name sign.
  a slide down the slope into a splash pool (one, on the strongest downhill run that clears): a steel tower on a
      stone pad (posts, cross rails, platform with guard rails), reached by a straight stair flight with stringers,
      support posts and a handrail where the site is wide enough, otherwise a steel ship's ladder on the tower face;
      a bright blue segmented flume (floor, two side walls and a thin water stream per segment, steel supports down
      to the traced ground) curving gently away from the stair as it drops with the slope into a stone-edged splash
      pool with submerged steps, loungers and an umbrella. The tower end of every candidate run must stand at least
      200 cm above the splash end (the ground drop is logged); only if no such run clears anywhere does it fall back
      to the best run whose tower end is merely level or higher, tower height making up the drop. Ride handover for
      job 290: the flume centreline (world cm: tower platform, every flume joint, splash-pool centre), flume width,
      `top` and `exit` points are written at run time to unreal/Content/Rides/amhlx_1.json, and a trigger actor
      labelled amhlx_ride_1 carrying the tag WurkRide is spawned at the tower platform.

Photoreal pass (pass_amen_hillside, job 487, Dec 13): same script, prefix, folder, blocks and siting; nothing
moved between blocks. Fixes, each at its line: basin wet bands sat exactly flush with the basin walls' inner
faces (now 1 cm proud of them); the infinity shoe and clamp bars sat flush with the glass edge's inner face
(now 1 cm proud of it); the waterfall bright streaks floated 2 cm off the sheet face and the core 7 cm behind
it (now embedded 1 cm); the pool entry's top step poked 2 cm above the deck (treads respread so the top step
sits 16 cm under the deck and 8 cm over the water); the flume floor floated 1 cm over the tower platform and
its water strip 0.5 cm over the floor (now embedded); the grotto lantern floated with nothing holding it (now
a steel arm back into the cliff and a drop rod). Moves (same blocks, same decks): grotto front glass rail
w-200 to w-60 and infinity side rails d-80 to d-40 so the rail corners close. Look: basin shells are pale
plaster (M_PLZ_White) instead of dark glass, so the water reads over a bright high-end interior. No actor
hidden, nothing destroyed but amhlx_*, no people, bark and planter soil the only browns.

Invented names only, no real brands, no people. Whites, pale stone, dark stone, glass, brushed and black metal,
warm light; green planting; no browns on anything built (bark trunks and planter soil only).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amhlx_, and nothing else. It never
  moves, hides or deletes anything it did not make; it hides nothing.
- Every footprint (plinth rim included) is checked with city_clear.Clearance before anything is placed and claimed
  after. A spot with no ground, too steep, or blocked is skipped and logged with the reason.
- Every deck stays inside its block's EDGE_KEEP inner line. Repeated parts are instanced (one
  InstancedStaticMeshComponent actor per part, mesh and material). Point lights cast no shadows.
- Units are centimetres, z up. Slope comes from traced ground only, never a guessed height.

Run in the live editor (PC session only, after jobs 117 and 251 in PC order):
    py "Scripts/amen_hillside.py"
Log: amen_hillside.txt next to this script. Ride data: Content/Rides/amhlx_1.json (written by the run, next to the level).
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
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

P = "amhlx_"
FOLDER = "City/Amenities/Hillside"
THEME = "hillside"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). All paths below were checked against unreal/Content on this branch.
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/City/RealBuildings/M_RBT_Limestone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Concrete"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "rock": ["/Game/Bay/MI_Bay_Rock", "/Game/City/RealBuildings/M_RB_DarkStone"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/RealBuildings/M_RB_DarkStone"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "basin": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_Glass"],
    "black_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/Storefronts/M_SF_Black", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/Plazas/M_PLZ_Steel"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet", "/Game/City/Plazas/M_PLZ_Water"],
    "foam": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "slide": ["/Game/City/Traffic/M_Traf_Paint_blue", "/Game/City/StreetLife/M_Lifex_AwningTeal",
              "/Game/Bay/MI_Bay_GlassTeal"],
    "sand": ["/Game/Bay/M_Bay_Sand", "/Game/City/Storefronts/M_SF_Sand"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf", "/Game/City/Plazas/M_PLZ_Shrub"],
    "leaf_b": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark", "/Game/City/StreetLife/M_Lifex_WoodDark"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone", "/Game/City/Plazas/M_PLZ_Stone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "sign_glow": ["/Game/City/RealBuildings/M_RBT_PavilionGlow", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream", "/Game/City/Plazas/M_PLZ_White"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy", "/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal", "/Game/City/StreetLife/M_Lifex_UmbSage"],
    "sage": ["/Game/City/StreetLife/M_Lifex_UmbSage", "/Game/City/StreetLife/M_Lifex_UmbCream"],
    "wire": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
}

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its deck on every side (cm)
Z_STEP = 20.0          # a deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
HILL_SLOPE = 1200.0    # 2x OP.SLOPE_BUILD: terraced with plinths rather than skipped (the Hillside rule)

POOL_NAMES = ["Edgewater Plunge", "Cliffline Pool", "Miralto Plunge", "Serena Edge Pool", "Belvedere Plunge",
              "Lumen Cliff Pool", "Terralta Plunge", "Olivar Edge Pool", "Cielo Plunge", "Prado Cliff Pool"]
GROTTO_NAME = "Grotta Serena"
SLIDE_NAME = "Cascade Slide"
FABRICS = ("cream", "navy", "teal", "sage")

# Candidate deck sizes (cm), largest first; the search takes the first that clears at any candidate spot.
INFINITY_SIZES = [(3400.0, 1800.0), (3000.0, 1400.0), (2600.0, 1150.0), (2200.0, 1000.0)]
GROTTO_SIZES = [(3300.0, 2300.0), (2800.0, 1900.0), (2400.0, 1600.0)]
SLIDE_SIZES_STAIRS = [(4800.0, 2400.0), (4400.0, 2200.0)]
SLIDE_SIZES_LADDER = [(4200.0, 1800.0), (3800.0, 1600.0), (3400.0, 1400.0)]
# Candidate centres inside a block's inner area (rel to block centre), tried in this order.
OFFSETS = [(0.0, 0.0), (0.0, -2300.0), (0.0, 2300.0), (-1600.0, -2300.0), (1600.0, -2300.0),
           (-1600.0, 2300.0), (1600.0, 2300.0), (-1900.0, 0.0), (1900.0, 0.0), (-1500.0, 0.0),
           (1500.0, 0.0), (0.0, -1500.0), (0.0, 1500.0)]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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


NO_SHADOW = ("glow", "water", "bulb", "sign", "jet", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs, lights and ride triggers that
    go with them. flush() makes one ISM actor per queue. A feature builds into its own Batch, merged only if it
    succeeds, so a failure mid-feature leaves nothing in the level (claims made are kept: conservative)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.rides = []          # (label, (x, y, z), ride dict for the json)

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

    def ride(self, label, pos, data):
        self.rides.append((label, pos, data))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.rides += other.rides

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
        for label, pos, data in self.rides:
            ride_now(label, pos, data)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} lights; {len(self.rides)} ride triggers")
        self.q, self.texts, self.lights, self.rides = {}, [], [], []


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


def ride_now(label, pos, data):
    """The job-290 ride handover: an empty trigger actor at the slide top, tagged WurkRide, and the centreline
    json next to the project Content folder. The trigger carries no mesh (an invisible block would read as a
    solid box up close); job 290 walks the player down the json centreline from it."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(*pos), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
    except Exception as e:  # noqa: BLE001
        log(f"  ride trigger tag not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    rides_dir = os.path.join(os.path.dirname(HERE), "Content", "Rides")
    os.makedirs(rides_dir, exist_ok=True)
    path = os.path.join(rides_dir, data["file"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data["json"], fh, indent=2)
        fh.write("\n")
    log(f"ride {label}: trigger at {pos}; centreline written to {path} "
        f"({len(data['json']['points'])} points, width {data['json']['width_cm']:.0f} cm)")
    bump("ride triggers")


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


# ------------------------------------------------------------------ ground, site search, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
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


def avg_ground(clear, cx, cy, yaw, points):
    """Mean traced ground at local points [(lx, ly), ...] on a frame at (cx, cy, yaw), or None if any misses."""
    zs = []
    for lx, ly in points:
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            return None
        zs.append(z)
    return sum(zs) / len(zs)


def find_site(clear, bcx, bcy, sizes, h, yaw_list, what, slope=HILL_SLOPE):
    """The first clear site for a deck of one of sizes [(w, d), ...] (largest first) at a candidate offset inside
    a block centred (bcx, bcy): ground under the plinth footprint (deck + rim) varies by no more than slope, the
    whole box is clear up to h over the base, and the footprint stays inside the block's EDGE_KEEP inner line.
    None (with the tally of reasons logged) if nothing clears."""
    reasons = {}
    inner = 4500.0 - OP.EDGE_KEEP          # half the inner width of a 90 m block, from its centre
    for (w, d) in sizes:
        fw, fd = w + 2 * RIM, d + 2 * RIM
        for yaw in yaw_list:
            for (ox, oy) in OFFSETS:
                cx, cy = bcx + ox, bcy + oy
                x0, x1, y0, y1 = rect_bounds(cx, cy, fw, fd, yaw)
                if x0 < bcx - inner or x1 > bcx + inner or y0 < bcy - inner or y1 > bcy + inner:
                    continue               # footprint would cross the inner line (sidewalk zone): not a candidate
                gz0 = clear.ground(cx, cy)
                if gz0 is None:
                    reasons["no ground at centre"] = reasons.get("no ground at centre", 0) + 1
                    continue
                why = clear.blocked_by(x0, x1, y0, y1, gz0 - 1800.0, gz0 + h + 1200.0)
                if why is not None:
                    reasons[f"blocked by {why}"] = reasons.get(f"blocked by {why}", 0) + 1
                    continue
                gs = sample_ground(clear, cx, cy, fw, fd, yaw)
                if gs is None:
                    reasons["no ground under footprint"] = reasons.get("no ground under footprint", 0) + 1
                    continue
                if gs[1] - gs[0] > slope:
                    key = f"ground varies {gs[1] - gs[0]:.0f} cm"
                    reasons[key] = reasons.get(key, 0) + 1
                    continue
                mn, mx = gs
                base = mx + Z_STEP
                why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
                if why is not None:
                    reasons[f"blocked by {why}"] = reasons.get(f"blocked by {why}", 0) + 1
                    continue
                return {"cx": cx, "cy": cy, "w": w, "d": d, "h": h, "yaw": yaw,
                        "mn": mn, "mx": mx, "base": base}
    detail = "; ".join(f"{k} ({v})" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:6]) or "no candidate inside the inner line"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def find_slide_site(clear, bcx, bcy, sizes, access, what):
    """A clear run for the slide on one block: footprint clear, ground varying by no more than HILL_SLOPE, tower end
    standing over the splash end. Returns (site, drop) for the first run with drop >= 200 cm, else the best run
    with drop >= 0 found (logged as a tower slide), else None."""
    inner = 4500.0 - OP.EDGE_KEEP
    best = None
    reasons = {}
    for (length, width) in sizes:
        fw, fd = length + 2 * RIM, width + 2 * RIM
        tw = 980.0                          # tower pad across
        for yaw in (0.0, 90.0, 180.0, 270.0):
            for (ox, oy) in OFFSETS:
                cx, cy = bcx + ox, bcy + oy
                x0, x1, y0, y1 = rect_bounds(cx, cy, fw, fd, yaw)
                if x0 < bcx - inner or x1 > bcx + inner or y0 < bcy - inner or y1 > bcy + inner:
                    continue
                gz0 = clear.ground(cx, cy)
                if gz0 is None:
                    continue
                if clear.blocked_by(x0, x1, y0, y1, gz0 - 1800.0, gz0 + 2600.0) is not None:
                    continue
                gs = sample_ground(clear, cx, cy, fw, fd, yaw)
                if gs is None or gs[1] - gs[0] > HILL_SLOPE:
                    continue
                twc = length / 2.0 - 560.0                     # tower centre, local lx
                spc = -length / 2.0 + 980.0                    # splash pool centre, local lx
                gt = avg_ground(clear, cx, cy, yaw, [(twc, -300.0), (twc, 0.0), (twc, 300.0)])
                gspl = avg_ground(clear, cx, cy, yaw, [(spc, -300.0), (spc, 0.0), (spc, 300.0)])
                if gt is None or gspl is None:
                    continue
                mn, mx = gs
                base = mx + Z_STEP
                why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 2600.0)
                if why is not None:
                    reasons[why] = reasons.get(why, 0) + 1
                    continue
                drop = gt - gspl
                site = {"cx": cx, "cy": cy, "w": length, "d": width, "h": 2600.0, "yaw": yaw,
                        "mn": mn, "mx": mx, "base": base, "gt": gt, "gspl": gspl, "access": access,
                        "tw": tw}
                if drop >= 200.0:
                    return site, drop
                if drop >= 0.0 and (best is None or drop > best[1]):
                    best = (site, drop)
    if best is not None:
        log(f"{what}: no run drops 200 cm or more; using the best level run (tower-end ground "
            f"{best[1]:.0f} cm over the splash end), tower height makes up the drop")
        return best
    log(f"skip {what}: no clear run ({'; '.join(f'{k} ({v})' for k, v in sorted(reasons.items())) or 'footprints blocked or off the inner line'})")
    return None


def downhill_sign(clear, s):
    """+1 when the +ly edge of the site stands lower than the -ly edge (that side is downhill), else -1.
    Edge averages use three traced points along each edge. Defaults +1 (logged) when a trace misses."""
    plus = avg_ground(clear, s["cx"], s["cy"], s["yaw"],
                      [(-s["w"] / 4.0, s["d"] / 2.0), (0.0, s["d"] / 2.0), (s["w"] / 4.0, s["d"] / 2.0)])
    minus = avg_ground(clear, s["cx"], s["cy"], s["yaw"],
                       [(-s["w"] / 4.0, -s["d"] / 2.0), (0.0, -s["d"] / 2.0), (s["w"] / 4.0, -s["d"] / 2.0)])
    if plus is None or minus is None:
        log("  slope side: a ground trace missed an edge, defaulting the downhill edge to +ly")
        return 1
    return 1 if plus <= minus else -1


def open_platform(f, bcx, bcy, w, d, bhx, bhy, z_bot, z_top):
    """A stone deck platform (body + proud granite cap, cap top at z_top + 0.5) built as four strips round a
    shaft left open over a basin centred (bcx, bcy) with half sizes (bhx, bhy), so the basin floor, walls and
    water show instead of being buried in stone. z_bot is below the lowest ground under the deck. The shaft is
    drawn 1 cm inside the basin walls' outer faces, lapping into them so no two faces are coplanar."""
    bhx, bhy = bhx - 1.0, bhy - 1.0
    for (label, mk, w2, d2, z0, z1) in (("plinth", "stone", w + 2 * RIM, d + 2 * RIM, z_bot, z_top - 6.0),
                                        ("plinth_cap", "granite", w + 2 * RIM + 8.0, d + 2 * RIM + 8.0, z_top - 6.0, z_top + 0.5)):
        f.box(label, mk, bcx, (-d2 / 2.0 + bcy - bhy) / 2.0, z0, z1, w2, (bcy - bhy) - (-d2 / 2.0))
        f.box(label, mk, bcx, (bcy + bhy + d2 / 2.0) / 2.0, z0, z1, w2, (d2 / 2.0) - (bcy + bhy))
        f.box(label, mk, (-w2 / 2.0 + bcx - bhx) / 2.0, bcy, z0, z1, (bcx - bhx) - (-w2 / 2.0), 2 * bhy)
        f.box(label, mk, (bcx + bhx + w2 / 2.0) / 2.0, bcy, z0, z1, (w2 / 2.0) - (bcx + bhx), 2 * bhy)


def build_basin(f, bcx, bcy, bw, bd, s, deck, front="stone", back="coping", ladder=True, ledge=True):
    """A readable pool basin centred (bcx, bcy), water bw x bd, deck surface at deck (cm, frame z): tiled floor
    and walls, water 24 cm below deck, a dark wet band at the waterline inside the walls, pale coping butted
    edge to edge round the sides named, submerged entry steps at the -lx end and a steel ladder at the +lx end.
    s is the downhill sign (+1: downhill is +ly). front='glass' builds the infinity glass edge on the downhill
    side instead of coping; back='rock' leaves the uphill side to the grotto cliff (no back coping)."""
    # floor and walls (tile), water, wet band just over the waterline on the inside faces
    f.box("basin_floor", "basin", bcx, bcy, deck - 165.0, deck - 140.0, bw + 28.0, bd + 28.0)
    for sx in (-1.0, 1.0):
        f.box("basin_wall", "basin", bcx + sx * (bw / 2.0 + 7.0), bcy, deck - 165.0, deck, 14.0, bd + 28.0)
        f.box("wet_band", "wetstone", bcx + sx * (bw / 2.0 - 3.0), bcy, deck - 24.0, deck - 8.0, 4.0, bd)
    f.box("basin_wall", "basin", bcx, bcy - s * (bd / 2.0 + 7.0), deck - 165.0, deck, bw + 28.0, 14.0)
    f.box("wet_band", "wetstone", bcx, bcy - s * (bd / 2.0 - 3.0), deck - 24.0, deck - 8.0, bw, 4.0)
    f.box("pool_water", "water", bcx, bcy, deck - 32.0, deck - 24.0, bw, bd)
    # coping on the back and side walls (butted, no corner overlaps), glass or coping on the downhill front
    if back == "coping":
        f.box("coping", "limestone", bcx, bcy - s * (bd / 2.0 + 37.0), deck - 0.5, deck + 7.0, bw + 148.0, 60.0)
    for sx in (-1.0, 1.0):
        f.box("coping", "limestone", bcx + sx * (bw / 2.0 + 37.0), bcy + s * 2.5, deck - 0.5, deck + 7.0,
              60.0, bd + 19.0)
    if front == "glass":
        gy = bcy + s * (bd / 2.0 + 4.0)
        f.box("infinity_glass", "glass", bcx, gy, deck - 165.0, deck - 14.0, bw + 14.0, 8.0)
        f.box("infinity_shoe", "steel", bcx, gy + s * 3.0, deck - 165.0, deck - 128.0, bw + 14.0, 12.0)
        f.box("infinity_clamp", "black_metal", bcx, gy + s * 3.0, deck - 22.0, deck - 14.0, bw + 14.0, 12.0)
    else:
        f.box("coping", "limestone", bcx, bcy + s * (bd / 2.0 + 37.0), deck - 0.5, deck + 7.0, bw + 14.0, 60.0)
    if ledge:                                               # submerged bench ledge along the back wall
        f.box("pool_ledge", "basin", bcx, bcy - s * (bd / 2.0 - 125.0), deck - 120.0, deck - 45.0, bw * 0.62, 250.0)
    # submerged entry steps at the -lx end, tops stepping down into the water
    for k in range(4):
        f.box("pool_step", "limestone", bcx - bw / 2.0 + 17.0 + k * 34.0, bcy - s * (bd / 2.0 - 190.0),
              deck - 152.0 + k * 34.0, deck - 118.0 + k * 34.0, 34.0, 380.0)
    if ladder:
        for ly in (bcy - 170.0, bcy + 170.0):
            f.cyl("ladder_rail", "steel", bcx + bw / 2.0 - 40.0, ly, deck - 140.0, deck + 75.0, 2.6)
            f.rod("ladder_grip", "steel", bcx + bw / 2.0 + 60.0, ly, deck + 72.0, 210.0, 2.6, pitch=90.0)
            f.cyl("ladder_rail", "steel", bcx + bw / 2.0 + 160.0, ly, deck, deck + 75.0, 2.6)
    bump("basins")


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def olive(f, rng, lx, ly, z0, h=420.0):
    """A small olive: short gnarled trunk, wide silvery crown."""
    f.cyl("olive_trunk", "bark", lx, ly, z0 - 10.0, z0 + h * 0.4, 16.0)
    for _ in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 120.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(70.0, 120.0)
        f.ell("olive_crown", "leaf_b", lx + dx, ly + dy, z0 + h * rng.uniform(0.55, 0.8), sc, sc * 0.9, sc * 0.6, yaw=a)
    bump("olives")


def planter_box(f, lx, ly, z0, length, width=70.0, h=55.0):
    f.box("planter", "planter", lx, ly, z0, z0 + h, length, width)
    f.box("planter_soil", "soil", lx, ly, z0 + h - 14.0, z0 + h - 2.0, length - 12.0, width - 12.0)
    bump("planters")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter with clipped shrubs along local x."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 110.0))
    for i in range(n):
        x = lx - length / 2.0 + 55.0 + (length - 110.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 52.0, width * 0.36, 38.0)
    bump("planter beds")


def glass_rail(f, lx, ly, length, z0, h=110.0, yaw=0.0):
    """A frameless-look glass balustrade along local x: glass panel, dark posts every ~1.5 m, a slim top rail."""
    g = f.sub(lx, ly, yaw)
    g.box("rail_glass", "glass", 0.0, 0.0, z0, z0 + h, length, 4.0)
    n = max(2, int(length / 150.0) + 1)
    for k in range(n):
        px = -length / 2.0 + k * (length / (n - 1.0))
        g.box("rail_post", "black_metal", px, 0.0, z0, z0 + h, 6.0, 8.0)
    g.box("rail_top", "black_metal", 0.0, 0.0, z0 + h, z0 + h + 7.0, length + 4.0, 12.0)
    bump("glass rails")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger facing local +x of its turn: low white frame, cushion, raised back at -x (pitch negative
    lowers the +x end, so the -x end of the backrest stands high), and a folded towel."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=-40.0)
    lf.box("lounger_towel", "teal", 55.0, 0.0, 38.0, 41.0, 70.0, 50.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk):
    """A round poolside umbrella: a steel pole in a weighted base and an eight-panel canopy drooping outward
    (pitch negative lowers the outward +x end of each panel)."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 250.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def side_table(f, lx, ly, z0):
    f.cyl("side_table_top", "white", lx, ly, z0 + 42.0, z0 + 46.0, 26.0)
    f.cyl("side_table_stem", "black_metal", lx, ly, z0, z0 + 42.0, 3.0)
    f.cyl("side_table_foot", "black_metal", lx, ly, z0, z0 + 3.0, 17.0)
    bump("side tables")


def bollard(f, lx, ly, z0):
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def string_posts(f, rng, lx0, lx1, ly, z0, h=320.0, bulbs=9):
    """Two dark posts with a sagging wire of warm bulbs between them (local x from lx0 to lx1 at ly)."""
    for lx in (lx0, lx1):
        f.cyl("festoon_pole", "black_metal", lx, ly, z0, z0 + h, 5.0)
    for k in range(bulbs):
        t = (k + 1.0) / (bulbs + 1.0)
        sag = math.sin(t * math.pi) * -45.0
        f.ell("festoon_bulb", "bulb", lx0 + (lx1 - lx0) * t, ly, z0 + h - 12.0 + sag, 7.0, 7.0, 9.0)
    f.rod("festoon_wire", "wire", (lx0 + lx1) / 2.0, ly, z0 + h - 20.0, abs(lx1 - lx0), 1.6, pitch=90.0)
    bump("festoon runs")


def name_sign(f, label, name, lx, ly, z0, yaw_rel, size=46.0):
    """A lit name board facing the uphill approach: dark plate on two posts with warm lettering proud of it.
    yaw_rel turns the sign's facing (+x) in the parent frame."""
    width = len(name) * size * 0.62 + 80.0
    sf = f.sub(lx, ly, yaw_rel, z0)
    for sy in (-1.0, 1.0):
        sf.box("sign_post", "black_metal", 0.0, sy * (width / 2.0 - 40.0), 0.0, 70.0, 12.0, 12.0)
    sf.box("sign_back", "black_metal", 0.0, 0.0, 66.0, 66.0 + size, 8.0, width)
    sf.text(label, name, 8.0, 0.0, 66.0 + size / 2.0, size, (255, 214, 150))
    bump("sign boards")


# ------------------------------------------------------------------ cliff-edge infinity pool
def build_infinity(b, clear, rng, block, name):
    x0, x1, y0, y1 = OP.block(block)
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    s = find_site(clear, bcx, bcy, INFINITY_SIZES, 700.0, (0.0, 90.0), f"infinity pool {name} on {block}")
    if s is None:
        return False
    claim_site(clear, s)
    f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
    sg = downhill_sign(clear, s)
    w, d = s["w"], s["d"]
    deck = 0.5
    bw, bd = w - 900.0, d - 420.0
    bcx_l, bcy_l = 0.0, sg * 140.0
    open_platform(f, bcx_l, bcy_l, w, d, bw / 2.0 + 14.0, bd / 2.0 + 14.0,
                  s["mn"] - PLINTH_BELOW - s["base"], 0.0)
    build_basin(f, bcx_l, bcy_l, bw, bd, sg, deck, front="glass", back="coping")
    # loungers on the back (uphill) deck facing the view over the glass edge, umbrella and side tables between
    back_ly = -sg * (d / 2.0 - 175.0)
    face = 90.0 * sg
    n_loung = 3 if bw >= 1200.0 else 2
    for i in range(n_loung):
        lx = (i - (n_loung - 1) / 2.0) * (bw / 4.0) if n_loung == 3 else (i - 0.5) * (bw / 2.5)
        lounger(f, lx, back_ly, deck, face, rng.choice(FABRICS))
    umbrella(f, -bw / 8.0, back_ly, deck, rng.choice(FABRICS))
    side_table(f, bw / 8.0, back_ly, deck)
    # planter bed along the back edge behind the loungers, an olive at the back-left corner, festoon over the deck
    planter_bed(f, rng, 0.0, -sg * (d / 2.0 - 55.0), deck, bw, 110.0)
    planter_box(f, -(w / 2.0 - 220.0), -sg * (d / 2.0 - 200.0), deck, 300.0, 300.0, 55.0)
    olive(f, rng, -(w / 2.0 - 220.0), -sg * (d / 2.0 - 200.0), deck + 53.0, 380.0)
    string_posts(f, rng, -bw / 2.0, bw / 2.0, -sg * (d / 2.0 - 115.0), deck)
    # glass rails on the two side edges; the downhill edge is the open infinity edge by design
    glass_rail(f, -(w / 2.0 - 25.0), 0.0, d - 40.0, deck, yaw=90.0)
    glass_rail(f, w / 2.0 - 25.0, 0.0, d - 40.0, deck, yaw=90.0)
    for sx in (-1.0, 1.0):
        bollard(f, sx * (w / 2.0 - 120.0), sg * (d / 2.0 - 120.0), deck)
    name_sign(f, f"sign_pool_{block}", name, w / 2.0 - 460.0, -sg * (d / 2.0 - 200.0), deck, -90.0 * sg)
    f.light(f"pool_glow_{block}", 0.0, back_ly - sg * 80.0, 320.0, 130.0, 1800.0)
    bump("infinity pools")
    log(f"block {block}: infinity pool '{name}' {w:.0f} x {d:.0f} cm at ({s['cx']:.0f},{s['cy']:.0f}) "
        f"yaw {s['yaw']:.0f}, glass edge on the {'+ly' if sg > 0 else '-ly'} side")
    return True


# ------------------------------------------------------------------ grotto pool under a waterfall
def build_grotto(b, clear, rng, block):
    x0, x1, y0, y1 = OP.block(block)
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    s = find_site(clear, bcx, bcy, GROTTO_SIZES, 1100.0, (0.0, 90.0), f"grotto pool on {block}")
    if s is None:
        return False
    claim_site(clear, s)
    f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
    sg = downhill_sign(clear, s)
    w, d = s["w"], s["d"]
    deck = 0.5
    bw, bd = w - 900.0, d - 880.0
    bcx_l, bcy_l = 0.0, sg * 120.0
    open_platform(f, bcx_l, bcy_l, w, d, bw / 2.0 + 14.0, bd / 2.0 + 14.0,
                  s["mn"] - PLINTH_BELOW - s["base"], 0.0)
    build_basin(f, bcx_l, bcy_l, bw, bd, sg, deck, front="stone", back="rock", ledge=False)
    # submerged bench ledge along the back wall under the falls (seating in the water, top below the surface)
    f.box("grotto_ledge", "basin", 420.0, bcy_l - sg * (bd / 2.0 - 125.0), deck - 120.0, deck - 45.0, 900.0, 250.0)
    # boulder cliff along the uphill edge: three overlapping rows, cave mouth left of centre, lintel over it
    rock_u = -sg * (d / 2.0 - 260.0)                     # cliff centreline in local ly (uphill strip)
    mouth_cx = -300.0
    rows = [(170.0, 190.0), (400.0, 180.0), (610.0, 170.0)]
    for ri, (zc, rz) in enumerate(rows):
        lx = -w / 2.0 + 260.0
        while lx < w / 2.0 - 180.0:
            if ri < 2 and abs(lx - mouth_cx) < 520.0:
                lx += 340.0                              # the cave mouth opening (rows 0-1 only)
                continue
            rx = rng.uniform(240.0, 360.0)
            ry = rng.uniform(200.0, 280.0)
            mk = rng.choice(("rock", "rock", "darkstone", "stone"))
            f.ell("grotto_rock", mk, lx + rng.uniform(-30.0, 30.0), rock_u + rng.uniform(-50.0, 50.0),
                  zc + rng.uniform(-25.0, 25.0), rx, ry, rz * rng.uniform(0.85, 1.1), yaw=rng.uniform(0.0, 180.0))
            bump("grotto boulders")
            lx += rx * 0.95
    for lx in (mouth_cx - 300.0, mouth_cx, mouth_cx + 300.0):   # lintel boulders bridging the mouth
        f.ell("grotto_lintel", rng.choice(("rock", "darkstone")), lx, rock_u, 520.0, 340.0, 260.0, 180.0,
              yaw=rng.uniform(0.0, 180.0))
        bump("grotto boulders")
    # dark cave interior behind the mouth (wider than the opening), warm lantern hanging just inside it
    f.box("grotto_cave", "wetstone", mouth_cx, rock_u, deck, deck + 430.0, 1100.0, 360.0)
    mouth_ly = sg * (-d / 2.0 + 480.0)
    f.ell("grotto_lantern", "bulb", mouth_cx, mouth_ly, deck + 300.0, 16.0, 16.0, 20.0)
    # steel hanger arm back into the cliff and a drop rod, so the lantern hangs from something, not the air
    arm_ly0 = rock_u - sg * 40.0
    f.boxc("lantern_arm", "black_metal", mouth_cx, (arm_ly0 + mouth_ly) / 2.0, deck + 330.0,
           8.0, abs(mouth_ly - arm_ly0), 8.0)
    f.cyl("lantern_drop", "black_metal", mouth_cx, mouth_ly, deck + 320.0, deck + 334.0, 2.0)
    f.light(f"grotto_mouth_{block}", mouth_cx, mouth_ly, deck + 260.0, 110.0, 1000.0)
    # planting slab on top of the cliff with shrubs and an olive
    top_ly = rock_u - sg * 60.0
    f.box("grotto_topslab", "stone", 0.0, top_ly, deck + 700.0, deck + 740.0, w - 600.0, 340.0)
    n_top = max(3, int(w / 700.0))
    for i in range(n_top):
        lx = -w / 2.0 + 500.0 + i * (w - 1000.0) / max(1, n_top - 1)
        f.ell("grotto_topshrub", "shrub", lx, top_ly + rng.uniform(-60.0, 60.0), deck + 800.0, 110.0, 90.0, 70.0)
    olive(f, rng, -w / 2.0 + 700.0, top_ly, deck + 740.0, 400.0)
    # waterfall: stone lip at the cliff front, then a two-layer sheet curving out and down into the pool.
    # u = sg*ly is the downhill coordinate; the sheet runs downhill (+u) and down.
    lip_u = sg * (rock_u + sg * 260.0)                    # u of the rock front face centre (positive downhill)
    lip_ly = sg * lip_u
    f.box("grotto_lip", "darkstone", 420.0, lip_ly + sg * 60.0, deck + 640.0, deck + 675.0, 640.0, 180.0)
    pts_u = [(lip_u + 100.0, deck + 650.0), (lip_u + 180.0, deck + 560.0),
             (lip_u + 230.0, deck + 320.0), (lip_u + 240.0, deck - 20.0)]
    for (u0, z0), (u1, z1) in zip(pts_u, pts_u[1:]):
        run = u1 - u0
        seg = math.hypot(run, z1 - z0) + 16.0
        pitch = math.degrees(math.atan2(z1 - z0, run))
        uc, zc = (u0 + u1) / 2.0, (z0 + z1) / 2.0
        f.boxc("falls_sheet", "jet", 420.0, sg * uc, zc, seg, 560.0, 8.0, yaw=90.0 * sg, pitch=pitch)
        f.boxc("falls_core", "jet", 420.0, sg * (uc - 5.0), zc, seg, 260.0, 6.0, yaw=90.0 * sg, pitch=pitch)
        for dx in (-170.0, 170.0):                        # bright streaks on the front face
            f.boxc("falls_streak", "foam", 420.0 + dx, sg * (uc + 5.0), zc, seg, 70.0, 4.0,
                   yaw=90.0 * sg, pitch=pitch)
    land_ly = sg * pts_u[-1][0]
    for k in range(6):                                    # foam where the sheet lands
        f.ell("grotto_foam", "foam", 420.0 + rng.uniform(-220.0, 220.0), land_ly + rng.uniform(-70.0, 70.0),
              deck - 18.0, rng.uniform(60.0, 130.0), rng.uniform(40.0, 90.0), 12.0, yaw=rng.uniform(0.0, 180.0))
    for k in range(4):                                    # mist puffs rising off the impact
        f.ell("grotto_mist", "jet", 420.0 + rng.uniform(-200.0, 200.0), land_ly + rng.uniform(-40.0, 120.0),
              deck + rng.uniform(70.0, 170.0), rng.uniform(130.0, 210.0), rng.uniform(100.0, 160.0), 60.0,
              yaw=rng.uniform(0.0, 180.0))
    # loungers and umbrella on the +lx side deck facing the pool, planter and olive on the -lx deck
    lx_side = bw / 2.0 + 225.0
    lounger(f, lx_side, bcy_l - 200.0, deck, 180.0, rng.choice(FABRICS))
    lounger(f, lx_side, bcy_l + 200.0, deck, 180.0, rng.choice(FABRICS))
    umbrella(f, lx_side, bcy_l, deck, rng.choice(FABRICS))
    planter_box(f, -(bw / 2.0 + 225.0), bcy_l, deck, 320.0, 320.0, 55.0)
    olive(f, rng, -(bw / 2.0 + 225.0), bcy_l, deck + 53.0, 380.0)
    # glass rail along the front (downhill) deck edge, bollards, sign, warm light over the falls
    glass_rail(f, 0.0, sg * (d / 2.0 - 25.0), w - 60.0, deck, yaw=0.0)
    for sx in (-1.0, 1.0):
        bollard(f, sx * (w / 2.0 - 120.0), sg * (d / 2.0 - 120.0), deck)
    name_sign(f, f"sign_grotto_{block}", GROTTO_NAME, -(w / 2.0 - 430.0), sg * (d / 2.0 - 170.0), deck, -90.0 * sg)
    f.light(f"grotto_glow_{block}", 420.0, land_ly, deck + 220.0, 120.0, 1500.0)
    bump("grotto pools")
    log(f"block {block}: grotto pool '{GROTTO_NAME}' {w:.0f} x {d:.0f} cm at ({s['cx']:.0f},{s['cy']:.0f}) "
        f"yaw {s['yaw']:.0f}, cliff on the {'-ly' if sg > 0 else '+ly'} side, waterfall into the pool")
    return True


# ------------------------------------------------------------------ slide down the slope into a splash pool
def build_slide(b, clear, rng, block, ride_n):
    x0, x1, y0, y1 = OP.block(block)
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    found = None
    for sizes, access in ((SLIDE_SIZES_STAIRS, "stairs"), (SLIDE_SIZES_LADDER, "ladder")):
        found = find_slide_site(clear, bcx, bcy, sizes, access, f"slide on {block} ({access})")
        if found is not None:
            break
    if found is None:
        return False
    s, drop = found
    claim_site(clear, s)
    f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
    length, width = s["w"], s["d"]
    twc = length / 2.0 - 560.0                            # tower centre, local lx
    spc = -length / 2.0 + 980.0                           # splash pool centre, local lx
    # tower pad from the traced ground at its corners; platform 6.8 m over the pad top
    pad_pts = [(twc + dx, dy) for dx in (-490.0, 490.0) for dy in (-490.0, 490.0)]
    pad_gs = []
    for (lx, ly) in pad_pts:
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            log(f"slide on {block}: no ground at a tower pad corner ({lx:.0f},{ly:.0f}), slide skipped")
            return False
        pad_gs.append(gz - f.oz)
    pad_top = max(pad_gs) + Z_STEP
    pad_bot = min(pad_gs) - PLINTH_BELOW
    f.box("slide_pad", "stone", twc, 0.0, pad_bot, pad_top - 6.0, 980.0, 980.0)
    f.box("slide_pad_cap", "granite", twc, 0.0, pad_top - 6.0, pad_top + 0.5, 988.0, 988.0)
    plat = pad_top + 680.0                                # platform top, local z
    # tower frame: four posts, cross rails at two levels (the flume side rails stay below the platform)
    for dx in (-360.0, 360.0):
        for dy in (-360.0, 360.0):
            f.cyl("tower_post", "black_metal", twc + dx, dy, pad_top - 10.0, plat - 18.0, 11.0)
    for zc in (pad_top + 330.0, pad_top + 550.0):
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "black_metal", twc, sy * 360.0, zc, 720.0, 9.0, 9.0)
        for sx in (-1.0, 1.0):
            f.boxc("tower_brace", "black_metal", twc + sx * 360.0, 0.0, zc, 9.0, 720.0, 9.0)
    f.box("tower_platform", "black_metal", twc, 0.0, plat - 18.0, plat, 940.0, 940.0)
    f.box("tower_deckplate", "steel", twc, 0.0, plat, plat + 4.0, 880.0, 880.0)
    deck_top = plat + 4.0
    # platform guard rails (top + mid), with gaps for the flume (-lx centre) and the access (+ly with stairs,
    # +lx with the ladder)
    rail_posts_seen = set()

    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((108.0, 7.0), (58.0, 5.0)):
            f.boxc("platform_rail", "steel", mx, my, deck_top + dz, ln, th, th, yaw=yawr)
        for (px, py) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            key = (round(px), round(py))
            if key in rail_posts_seen:                      # corner posts are shared between runs: place once
                continue
            rail_posts_seen.add(key)
            f.cyl("platform_rail_post", "steel", px, py, deck_top, deck_top + 110.0, 3.5)

    rail_run(twc - 450.0, -450.0, twc - 450.0, -210.0)                    # flume side: two stubs, 420 gap centre
    rail_run(twc - 450.0, 210.0, twc - 450.0, 450.0)
    rail_run(twc - 450.0, -450.0, twc + 450.0, -450.0)                    # -ly side: full
    if s["access"] == "stairs":
        rail_run(twc + 450.0, -450.0, twc + 450.0, 450.0)                 # back (+lx): full
        rail_run(twc - 450.0, 450.0, twc - 340.0, 450.0)                  # +ly side: stubs clear of the stair landing
        rail_run(twc + 340.0, 450.0, twc + 450.0, 450.0)
    else:
        rail_run(twc + 450.0, -450.0, twc + 450.0, -310.0)                # back (+lx): stubs clear of the ladder gap
        rail_run(twc + 450.0, 310.0, twc + 450.0, 450.0)
        rail_run(twc - 450.0, 450.0, twc + 450.0, 450.0)                  # +ly side: full
        log(f"slide on {block}: ladder access (no stair-wide site cleared)")
    # access: straight stair flight along the +ly side, or a ship's ladder on the +lx face
    stair_ly = width / 2.0 - 445.0
    stair_bot_lx = twc - 1200.0
    if s["access"] == "stairs":
        stair_w = 650.0
        top_lx = twc + 325.0
        bot_wx, bot_wy = f.world(top_lx - 1500.0, stair_ly)
        gz_bot_w = clear.ground(bot_wx, bot_wy)
        if gz_bot_w is None:
            log(f"slide on {block}: no ground traced at the stair foot, flight height taken from the tower pad")
            gz_bot = pad_top
        else:
            gz_bot = gz_bot_w - f.oz
        rise = deck_top - gz_bot
        n = max(8, int(math.ceil(rise / 17.0)))
        tread = 34.0
        each = rise / n
        for i in range(n):
            top_z = deck_top - (i + 1) * each
            f.box("stair_tread", "steel", top_lx - (i + 0.5) * tread, stair_ly, top_z - 12.0, top_z, tread + 2.0, stair_w)
        run_lx = n * tread
        stair_bot_lx = top_lx - run_lx
        mid_lx = top_lx - run_lx / 2.0
        pitch_s = math.degrees(math.atan2(rise, run_lx))
        for sy in (-1.0, 1.0):                                            # stringers under the treads
            f.boxc("stair_stringer", "black_metal", mid_lx, stair_ly + sy * (stair_w / 2.0 - 20.0),
                   (deck_top + gz_bot) / 2.0 - 30.0, math.hypot(run_lx, rise) + 80.0, 14.0, 34.0, pitch=pitch_s)
        for frac in (0.25, 0.55, 0.85):                                   # support posts to the traced ground
            lx_p = top_lx - frac * run_lx
            top_p = deck_top - frac * rise - 20.0
            for sy in (-1.0, 1.0):
                ly_p = stair_ly + sy * (stair_w / 2.0 - 20.0)
                wx, wy = f.world(lx_p, ly_p)
                gz = clear.ground(wx, wy)
                if gz is None:
                    log(f"slide stair support at ({lx_p:.0f},{ly_p:.0f}): no ground, post skipped")
                    continue
                f.cyl("stair_post", "black_metal", lx_p, ly_p, gz - f.oz - 60.0, top_p, 6.0)
        # outer handrail: sloped bar + posts (inner side is open to the tower)
        rail_ly = stair_ly + stair_w / 2.0 - 10.0
        f.boxc("stair_rail", "steel", mid_lx, rail_ly, (deck_top + gz_bot) / 2.0 + 92.0,
               math.hypot(run_lx, rise), 7.0, 7.0, pitch=pitch_s)
        for frac in (0.05, 0.5, 0.95):
            lx_p = top_lx - frac * run_lx
            tz = deck_top - frac * rise
            f.cyl("stair_rail_post", "steel", lx_p, rail_ly, tz - 4.0, tz + 92.0, 3.5)
        bump("stair flights")
    else:
        lad_x = twc + 500.0
        for dy in (-250.0, 250.0):                                        # ladder rails on the +lx face, feet buried past the pad top
            f.cyl("ladder_rail", "steel", lad_x, dy, pad_top - 120.0, deck_top + 105.0, 4.0)
        z = pad_top + 16.0
        while z < deck_top - 10.0:                                        # rungs every 28 cm
            f.boxc("ladder_rung", "steel", lad_x, 0.0, z, 6.0, 500.0, 6.0)
            z += 28.0
        f.box("ladder_landing", "steel", twc + 485.0, 0.0, deck_top - 6.0, deck_top, 70.0, 620.0)
        bump("ladders")
    # splash pool at the low end: open-shaft stone platform, basin, steps (no ladder under the flume exit)
    spl_deck = (s["gspl"] - f.oz) + Z_STEP
    spl_w, spl_d = 1900.0, 1500.0
    spl_bw, spl_bd = 1180.0, 980.0
    spl_bot = (s["mn"] - f.oz) - PLINTH_BELOW
    open_platform(f, spc, 0.0, spl_w, spl_d, spl_bw / 2.0 + 14.0, spl_bd / 2.0 + 14.0, spl_bot, spl_deck - 0.5)
    build_basin(f, spc, 0.0, spl_bw, spl_bd, 1, spl_deck, front="stone", back="coping", ladder=False)
    water_top = spl_deck - 24.0
    # flume centreline: from the platform edge, one gentle bend away from the stair side, easing into the pool
    bend = -200.0 if s["access"] == "stairs" else 200.0
    p0 = (twc - 470.0, 0.0, deck_top + 4.0)
    p_end = (spc + 250.0, 0.0, water_top + 150.0)
    pts = [p0]
    nseg = 9
    for i in range(1, nseg):
        t = i / float(nseg)
        lx = p0[0] + (p_end[0] - p0[0]) * t
        ly = bend * math.sin(math.pi * t)
        ease = t * t * (3.0 - 2.0 * t)                                    # smoothstep: flat at both ends, steep middle
        z = p0[2] + (p_end[2] - p0[2]) * ease
        pts.append((lx, ly, z))
    pts.append(p_end)
    flume_w = 130.0
    for (ax, ay, az), (bx_x, by_y, bz) in zip(pts, pts[1:]):
        mx, my, mz = (ax + bx_x) / 2.0, (ay + by_y) / 2.0, (az + bz) / 2.0
        dlx, dly = bx_x - ax, by_y - ay
        horiz = math.hypot(dlx, dly)
        seg = math.hypot(horiz, bz - az) + 18.0
        heading = math.degrees(math.atan2(dly, dlx))                      # rel to the frame's lx axis
        pitch = math.degrees(math.atan2(bz - az, horiz))                  # +x end rises with positive pitch
        f.boxc("flume_floor", "slide", mx, my, mz, seg, flume_w, 10.0, yaw=heading, pitch=pitch)
        f.boxc("flume_water", "jet", mx, my, mz + 6.0, seg, 78.0, 3.0, yaw=heading, pitch=pitch)
        px, py = -math.sin(math.radians(heading)), math.cos(math.radians(heading))
        for sgn in (-1.0, 1.0):
            f.boxc("flume_wall", "slide", mx + sgn * (flume_w / 2.0 + 6.0) * px, my + sgn * (flume_w / 2.0 + 6.0) * py,
                   mz + 22.0, seg, 12.0, 44.0, yaw=heading, pitch=pitch)
    for idx, (lx, ly, z) in enumerate(pts):                               # ground check at every joint, supports at alternate joints
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            log(f"slide flume joint at ({lx:.0f},{ly:.0f}): no ground traced under it")
            continue
        if gz - f.oz > z - 45.0:
            log(f"WARNING slide flume joint at ({lx:.0f},{ly:.0f}): traced ground is within 45 cm of the flume floor "
                f"and may clip it — check this run in the editor")
        if 0 < idx < len(pts) - 1 and idx % 2 == 1:
            f.cyl("flume_support", "steel", lx, ly, gz - f.oz - 60.0, z - 8.0, 9.0)
            f.boxc("flume_saddle", "black_metal", lx, ly, z - 14.0, 40.0, flume_w + 30.0, 10.0)
    # splash deck furniture: loungers at the far end facing the pool, umbrella, planter, side glass rail
    for ly in (-220.0, 220.0):
        lounger(f, spc - spl_bw / 2.0 - 240.0, ly, spl_deck, 0.0, rng.choice(FABRICS))
    umbrella(f, spc - spl_bw / 2.0 - 240.0, 0.0, spl_deck, rng.choice(FABRICS))
    planter_bed(f, rng, spc, spl_d / 2.0 - 110.0, spl_deck, spl_bw, 120.0)
    glass_rail(f, spc, -(spl_d / 2.0 - 25.0), spl_w - 100.0, spl_deck, yaw=0.0)
    glass_rail(f, spc - (spl_w / 2.0 - 25.0), 0.0, spl_d - 100.0, spl_deck, yaw=90.0)
    # name sign at the stair foot (stairs) or the tower pad edge (ladder), facing the arrival side
    if s["access"] == "stairs":
        sign_lx, sign_ly, sign_yaw = stair_bot_lx - 260.0, stair_ly, 180.0
    else:
        sign_lx, sign_ly, sign_yaw = twc + 700.0, 480.0, 0.0
    sign_gzs = []
    for dly in (-185.0, 0.0, 185.0):                                        # posts stand on the lowest traced spot
        gz_c = clear.ground(*f.world(sign_lx, sign_ly + dly))
        if gz_c is not None:
            sign_gzs.append(gz_c)
    if sign_gzs:
        name_sign(f, f"sign_slide_{block}", SLIDE_NAME, sign_lx, sign_ly, min(sign_gzs) - f.oz + 2.0, sign_yaw)
    else:
        log(f"slide on {block}: no ground at the sign spot, sign skipped")
    f.light(f"slide_glow_{block}", twc, 0.0, deck_top + 280.0, 120.0, 1600.0)
    # ride handover (job 290): trigger at the platform + centreline json, queued in the batch so a discarded
    # feature leaves neither behind. Points are world cm along the middle of the flume, rider height over the floor.
    top_w = f.world(twc - 300.0, 0.0)
    ride_pts = [[round(top_w[0], 1), round(top_w[1], 1), round(f.oz + deck_top + 90.0, 1)]]
    for (lx, ly, z) in pts:
        wx, wy = f.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(f.oz + z + 40.0, 1)])
    exit_w = f.world(spc, 0.0)
    ride_pts.append([round(exit_w[0], 1), round(exit_w[1], 1), round(f.oz + water_top + 40.0, 1)])
    ride_data = {
        "file": f"{P}{ride_n}.json",
        "json": {
            "prefix": P,
            "n": ride_n,
            "type": "slide",
            "block": block,
            "name": SLIDE_NAME,
            "width_cm": flume_w,
            "top": ride_pts[0],
            "exit": ride_pts[-1],
            "points": ride_pts,
        },
    }
    b.ride(f"ride_{ride_n}", (top_w[0], top_w[1], f.oz + deck_top + 60.0), ride_data)
    bump("slides")
    log(f"block {block}: slide '{SLIDE_NAME}' ({s['access']}), run {length:.0f} x {width:.0f} cm at "
        f"({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}; tower-end ground {drop:.0f} cm over the splash end; "
        f"platform {deck_top - ((s['gspl'] - f.oz)):.0f} cm over the splash ground")
    return True


# ------------------------------------------------------------------ uses, names, run
def run():
    global clear
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    old = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in old:
        ea.destroy_actor(a)
    log(f"removed {len(old)} actors with prefix {P} (idempotent cleanup, own prefix only)")
    blocks = DP.theme_blocks(THEME)
    log(f"district '{THEME}': {len(blocks)} blocks: {', '.join(sorted(blocks))}")
    # survey ground variation per block centre: steepest blocks take the grotto and the slide searches first
    survey = []
    for bname in blocks:
        x0, x1, y0, y1 = OP.block(bname)
        gs = sample_ground(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0 - 2 * OP.EDGE_KEEP,
                           y1 - y0 - 2 * OP.EDGE_KEEP, 0.0, n=3)
        if gs is None:
            survey.append((bname, None))
            log(f"block {bname}: no ground at the block centre survey, features there will be skipped")
        else:
            survey.append((bname, gs[1] - gs[0]))
    ranked = [b for b, _ in sorted(survey, key=lambda t: (-(t[1] if t[1] is not None else -1.0), t[0]))]
    log(f"steepest-first order for grotto/slide: {', '.join(ranked)}")
    whole = Batch()
    counts = {}
    built_grotto = False
    built_slide = False
    ride_n = 1
    # grotto first (one), then the slide (one), then cliff-edge infinity pools in the remaining clear spots
    for bname in ranked:
        if built_grotto:
            break
        rng = random.Random(OP.seed(bname) + 294001)
        b = Batch()
        try:
            ok = build_grotto(b, clear, rng, bname)
        except Exception:  # noqa: BLE001
            log(f"grotto on {bname} failed:\n{traceback.format_exc()}")
            ok = False
        if ok:
            whole.merge(b)
            built_grotto = True
            counts["grotto pool"] = 1
            bump("blocks grotto")
    if not built_grotto:
        log("WARNING: no grotto pool built: no clear spot on any Hillside block")
    for bname in ranked:
        if built_slide:
            break
        rng = random.Random(OP.seed(bname) + 294002)
        b = Batch()
        try:
            ok = build_slide(b, clear, rng, bname, ride_n)
        except Exception:  # noqa: BLE001
            log(f"slide on {bname} failed:\n{traceback.format_exc()}")
            ok = False
        if ok:
            whole.merge(b)
            built_slide = True
            ride_n += 1
            counts["slide"] = 1
            bump("blocks slide")
    if not built_slide:
        log("WARNING: no slide built: no clear downhill run on any Hillside block "
            "(a stale Content/Rides/amhlx_1.json from an earlier run may remain; check before job 290 runs)")
    names = POOL_NAMES[:]
    random.Random(294).shuffle(names)
    for bname in sorted(blocks):
        rng = random.Random(OP.seed(bname) + 294003)
        b = Batch()
        try:
            ok = build_infinity(b, clear, rng, bname, names.pop() if names else f"Cliff Pool {bname}")
        except Exception:  # noqa: BLE001
            log(f"infinity pool on {bname} failed:\n{traceback.format_exc()}")
            ok = False
        if ok:
            whole.merge(b)
            counts["infinity pool"] = counts.get("infinity pool", 0) + 1
            bump("blocks infinity")
        else:
            log(f"block {bname}: no infinity pool sited (logged above)")
    whole.flush()
    log(f"features built: {counts}")
    log(f"counts: {COUNT}")
    log(f"clearance skips: {clear.skipped}")
    return True


clear = None


def write_log():
    path = os.path.splitext(__file__)[0] + ".txt"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception:  # noqa: BLE001
    log(traceback.format_exc())
    raise
finally:
    write_log()


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
