"""amen_campus: Apartment amenities for The Campus, ring 3 north (job 360 of the office swarm).

SWARM.md job table, row 360, word for word:
"| 360 | `amen_campus` | Apartment amenities (add-only): Campus dorms: a rooftop pool deck with daybeds on the
dorm blocks, a campus lagoon with a sand beach and a slide tower by the quad | `amcpx_` |
`City/Amenities/Campus` | 192 (PC order) | open |"

Ryan (Dec 13, apartments, word for word): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water
parks (that the user can actually go on). all the ridiculous amenities of the top societies in the
world. And everything beautiful! LFG"

Governing rules (SWARM.md "Apartment amenities (290-299, 360-368, Dec 13): add-only" plus the hangout-layer
rules they inherit): additions only, destroy only the own prefix first, `city_clear.Clearance` before every
piece, no people, no real brands, invented names, logs, self-review passes, no final pass. Water that reads
as water (the city water material, stone edges, steps under the surface, sand sloping into the water, never
water hidden inside a solid deck). For every slide, its centreline goes to
`unreal/Content/Rides/<prefix><n>.json` and an actor labelled `<prefix>ride_<n>` with the tag `WurkRide`
stands at the top.

What it builds (label prefix amcpx_, folder City/Amenities/Campus; engine shapes plus the project's
existing kit meshes and materials only, no new assets; the part builders are reused from r3_campus.py,
amen_gardens.py and amen_lakeside.py under this job's prefix):
1. The campus lagoon, on the quad's green (the quad block is the one nearest the Campus centre, found at run
   time from job 192's cmpx_ quad pieces, never guessed). A stone-rimmed lagoon built as perimeter strips
   round an open water surface (never water inside a solid deck), a sand beach stepping down into the water
   with a dark wet edge at the waterline, tiled basin walls and a basin floor you can see under the surface,
   deck coping, a slide tower with stairs, a bright teal flume curving down into the lagoon and a splash
   exit, cabanas with daybeds, loungers, a lifeguard stand, palms in planters, planter beds, bollards,
   festoon string lights and a lit name sign. The slide's centreline is written to
   unreal/Content/Rides/amcpx_1.json and an amcpx_ride_1 actor tagged WurkRide stands at its top (job 290
   makes it rideable). If the quad's lawns have no clear spot, the other Campus blocks are searched.
2. A rooftop pool deck with daybeds on the dorm block job 192 built (its cmpx_ dorm wings, read from their
   instance transforms). The dorm wings are 11 m wide, so the deck is a 15 m x 20 m free deck: 11 m over
   the wing roof and 4 m cantilevered over the courtyard on steel columns (checked one by one), which is the
   15 m x 15 m flat free roof the amenity rule needs. On it: a raised infinity pool with a glass edge,
   perimeter coping, submerged entry steps, a tiled basin floor, daybeds, side tables, palm planters,
   festoon lights, a glass perimeter rail and a lit name sign. 4 m clear of rooftop plant; a wing roof that
   cannot take it is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amcpx_, and nothing else. It
  never moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance (own_prefix="amcpx_") before anything is placed
  there and claimed after. A spot with no land, water, steep ground or something in the way is skipped
  and logged.
- Everything stands on the ground traced under it (clear.ground) or on the traced dorm roof; nothing
  floats, nothing is buried, no two surfaces share a height over the same ground.
- Ground amenities stay inside the Campus blocks (district_plan.theme_blocks("campus"), E-G x N8-N9),
  15 m inside the block line (outskirts_plan.EDGE_KEEP) or on the quad's own green. Roof pieces stay on
  their own deck.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

PHOTOREAL PASS 434 (Dec 13) note, kept at the top of the script: same prefix amcpx_, same folder, same
footprints, and no rng draw added or removed, so every seeded piece keeps its spot (the old frond
jitter draws are still made when the real palm mesh is used). What the pass fixed and raised:
- Datum bugs: the slide's splash exit landed over the submerged beach bank (moved into the open
  basin, logged below); the beach strips were thin shelves hanging in the basin (now one solid bank
  down to the basin floor); the water sheet ran under the beach (trimmed to the beach entry); the
  flume supports stopped short of the flume (they now reach its underside over base plates); the
  stair flight floated above the ground with unsupported treads (solid treads and risers on two
  stringers); the dorm deck dressing (daybeds, side tables, planters, festoon posts, sign) hung off
  the deck when a dorm wing is shorter than 20 m (pulled in to fit); the pool rim had pieces sharing
  corner planes (rebuilt as a clean rim with a weir and a catch trough); the bench back frame ran
  through its back slats; the cabana curtains ran through the corner posts; the tree's limbs pitched
  down away from the crown (now up into it) and its grate sat at z 0 under a lifted planter frame.
- Real meshes instead of engine cubes, where the project kit has one: palms are SM_ext_palm (the
  box-frond crown is the fallback), bench slats are SM_ParkX_SlatSeat/SlatBack on cast end frames
  (the box bench is the fallback), and the lamp posts are the bay's SM_LampX_* parts (tapered pole,
  base plate, foot, collar) under a framed glass lantern with a warm core (the box lantern is the
  fallback). Every mesh is loaded before anything is destroyed and falls back to the old piece.
- Real thickness and detail: a solid lagoon bank with a dark wet edge and a waterline band, a
  light tiled basin you can see under the water, coping with a drip edge, a stainless pool ladder,
  plinth panel joints and a shadow reveal, a cabana beam and drip fascia, hollow planters with a
  lip and visible soil, a sign totem with a stone head, festoon end posts, a pool tile band, glass
  edge clamps, and a slide flume built as a real channel (floor, two walls, white lips).
- No browns, no people: bench slats are pale stone (not wood), nothing here is a person.

Run in the live editor (PC session only, after job 192 r3_campus):
    py "Scripts/amen_campus.py"
Log: amen_campus.txt next to this script. Safe to re-run (destroys only amcpx_* first).
Model: SubQ Savant 1.4 Free (job 360 author); photoreal pass 434 by the same family (SubQ),
flagged in the hand-in: SWARM.md asks for a different family, the runner assigned it here.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "amcpx_"
FOLDER = "City/Amenities/Campus"
THEME = "campus"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
RO = "/Game/City/Rooftops/"
EX = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content on main.
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": [EX + "M_Ext_BlackMarble", SF + "MI_SF_BlackMetal"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackMetal"],
    "concrete": [PLZ + "M_PLZ_Concrete", RO + "M_Roof_Concrete"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [PLZ + "M_PLZ_StoneDark", "/Game/Bay/M_Bay_Sand"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "curtain": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "lantern": [RB + "M_RB_Lantern", "/Game/Bay/LampsDetail/M_LampX_Lens"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "slide_teal": [LX + "M_Lifex_AwningTeal", PLZ + "M_PLZ_White"],
    "slide_white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "foam": [PLZ + "M_PLZ_White"],
    "tile": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "tile_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackMetal"],
    "lamp_pole": ["/Game/Bay/M_Bay_LampPole", LX + "M_Lifex_Black"],
}

# Real meshes from the project kit, when they load (each has its built fallback). Every path was
# checked under unreal/Content on this branch. Sizes are the ones their builders document:
# SM_ext_palm is 470 cm tall at scale 1; the ParkX slats are 180 cm long; the LampX pole is 800 tall.
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "bench_seat": PD + "SM_ParkX_SlatSeat",
    "bench_back": PD + "SM_ParkX_SlatBack",
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",
    "lamp_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",
}
PALM_H = 470.0         # SM_ext_palm is this tall at scale 1 (street_life.py)

# Invented names only (never a real business or school).
LAGOON_NAMES = ["The Quad Lagoon", "Kestrel Lagoon", "The Longwater"]
SLIDE_NAME = "THE QUAD PLUNGE"
POOL_NAMES = ["The Sky Deck", "Hawk's Nest Pool", "The Alder Pool", "Merrow Sky Pool"]

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land
Z_STEP = 20.0          # a deck top sits this far above the highest ground under it
STEP = 600.0           # ground scan lattice for a lagoon spot (6 m)
POOL_W, POOL_L = 500.0, 1200.0      # rooftop pool water basin (x width, y length, cm)
POOL_PLANT = 400.0     # keep rooftop pools 4 m clear of existing roof pieces (amenity rule)
DECK_W, DECK_D = 1500.0, 2000.0     # the dorm roof deck: 15 m x 20 m (11 m roof + 4 m cantilever)

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
MS = {}           # mesh key -> loaded existing static mesh (load_meshes), empty when it didn't load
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
    """Real project meshes when they exist (each has a built fallback). Loaded before anything is destroyed, so
    a missing mesh only loses its upgrade, never the old build."""
    for key, path in MESH.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, the built fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, the built fallback is used")
            continue
        MS[key] = sm
    log(f"meshes: {len(MS)} of {len(MESH)} real kit meshes loaded ({', '.join(sorted(MS)) or 'none'})")


# ------------------------------------------------------------------ transforms and instancing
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
    for m_ in comp.get_materials():                                  # Map Check: ISM use flagged on each base material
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


NO_SHADOW = ("glow", "water", "jet", "bulb", "lantern", "wire", "glass", "foam")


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


def unrel(ox, oy, yaw, wx, wy):
    """The inverse of rel: world (wx, wy) as local (lx, ly) in a frame at (ox, oy) turned yaw."""
    dx, dy = wx - ox, wy - oy
    r = math.radians(yaw)
    return dx * math.cos(r) + dy * math.sin(r), -dx * math.sin(r) + dy * math.cos(r)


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


# ------------------------------------------------------------------ ground, spots, claims
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 3 land is not all checked)."""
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


def find_spot(clear, rect, w, d, h, what, slope=350.0, step=STEP):
    """First clear flat spot for a w x d footprint (axis aligned) inside rect (x0, x1, y0, y1). Cheap plan check
    first, then a 5x5 ground sample, then the full is_clear check on the winner. None (logged) if none."""
    x0, x1, y0, y1 = rect
    hw, hd = w / 2.0 + RIM, d / 2.0 + RIM
    ax0, ax1, ay0, ay1 = x0 + hw, x1 - hw, y0 + hd, y1 - hd
    if ax1 < ax0 or ay1 < ay0:
        log(f"skip {what}: {w:.0f} x {d:.0f} does not fit the free area")
        return None
    nx, ny = max(1, int((ax1 - ax0) / step) + 1), max(1, int((ay1 - ay0) / step) + 1)
    tries = 0
    for i in range(nx):
        cx = ax0 + (i + 0.5) * (ax1 - ax0) / nx
        for j in range(ny):
            cy = ay0 + (j + 0.5) * (ay1 - ay0) / ny
            tries += 1
            gz = land(clear, cx, cy)
            if gz is None:
                continue
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, 0.0)
            if clear.blocked_by(bx0, bx1, by0, by1, gz - 400.0, gz + h + 600.0) is not None:
                continue
            gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM)
            if gs is None or gs[1] - gs[0] > slope:
                continue
            if clear.is_clear(bx0, bx1, by0, by1, gs[0] - 200.0, gs[1] + h + 400.0,
                              what=f"{what} footprint"):
                log(f"{what}: spot at ({cx:.0f}, {cy:.0f}), ground {gs[0]:.0f}..{gs[1]:.0f} ({tries} spots tried)")
                return {"cx": cx, "cy": cy, "mn": gs[0], "mx": gs[1], "w": w, "d": d}
    log(f"skip {what}: no clear flat spot ({tries} spots tried)")
    return None


def claim_rect(clear, cx, cy, w, d, yaw, z0, z1):
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    return clear.claim(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ small parts (r3_campus / amen_gardens kit, own prefix)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a,
              pitch=55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
        for k2 in (1, 2, 3):     # satellites from the same draws (no new rng): the crown reads as layered foliage
            ox2, oy2 = rel(0.0, 0.0, a + 120.0 * k2, s * 0.62, 0.0)
            f.ell("tree_crown", leaf, lx + dx + ox2, ly + dy + oy2, zc - s * (0.10 + 0.06 * k2),
                  s * 0.52, s * 0.48, s * 0.40, yaw=a + 40.0 * k2)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, z0 - 1.0, z0 + 1.5, 150.0, 150.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h=470.0, lean=10.0, yaw=0.0):
    """A palm in a planter: the real SM_ext_palm mesh when it loads (the ringed-trunk box-frond crown is the
    fallback). The eight frond-jitter draws are made either way, so every later rng piece keeps its seed."""
    fr = [rng.uniform(-12.0, 12.0) for _ in range(8)]
    if "palm" in MS:
        wx, wy = f.world(lx, ly)
        s = h / PALM_H * (1.0 + fr[0] / 300.0)
        f.b.mesh("palm", "palm", wx, wy, f.oz + z0 - 3.0, f.yaw + yaw + fr[1], s=s, sy=s, sz=s * (1.0 + lean / 300.0))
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
        f.ell("palm_frond", "leaf" if k % 2 else "leaf2", dx, dy, top_z + 26.0 - (k % 3) * 12.0,
              125.0, 27.0, 11.0, yaw=fa)
    f.ell("palm_crown", "leaf2", top_x, top_y, top_z + 8.0, 42.0, 42.0, 30.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="leaf2"):
    """A long low stone planter with a coping lip, clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 40.0, length, width)
    f.box("bed_lip", "plinth_cap", lx, ly, z0 + 40.0, z0 + 46.0, length + 8.0, width + 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 38.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def stone_planter(f, x, y, z0, w, d, h, mk="planter"):
    """A hollow stone planter: four walls, a coping lip proud of them and soil inside (never a solid block)."""
    t = max(16.0, w * 0.1)
    for (dx, dy, sx, sy) in ((0.0, -(d - t) / 2.0, w, t), (0.0, (d - t) / 2.0, w, t),
                            (-(w - t) / 2.0, 0.0, t, d - 2.0 * t), ((w - t) / 2.0, 0.0, t, d - 2.0 * t)):
        f.box("planter_wall", mk, x + dx, y + dy, z0, z0 + h - 8.0, sx, sy)
    f.box("planter_lip", "plinth_cap", x, y, z0 + h - 8.0, z0 + h, w + 10.0, d + 10.0)
    f.box("planter_soil", "soil", x, y, z0 + h - 16.0, z0 + h - 9.0, w - 2.0 * t - 2.0, d - 2.0 * t - 2.0)
    bump("planters")


def chair(f, lx, ly, z0, yaw):
    """A low outdoor armchair facing local +x: cushioned seat and back, slim arms, four legs."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-22.0, 22.0):
        for dy in (-24.0, 24.0):
            cf.box("chair_leg", "dark_metal", dx, dy, 0.0, 20.0, 5.0, 5.0)
    cf.box("chair_seat", "white_metal", 0.0, 0.0, 18.0, 26.0, 52.0, 54.0)
    cf.box("chair_pad", "cushion", 2.0, 0.0, 26.0, 36.0, 46.0, 48.0)
    cf.boxc("chair_back", "cushion", -25.0, 0.0, 46.0, 42.0, 48.0, 8.0, pitch=-12.0)
    for dy in (-27.0, 27.0):
        cf.box("chair_arm", "white_metal", 0.0, dy, 36.0, 42.0, 46.0, 5.0)
        cf.box("chair_armpost", "white_metal", 20.0, dy, 20.0, 38.0, 4.0, 4.0)
    bump("chairs")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. The real ParkX slat meshes
    (chamfered, 180 long along y) when they load, box slats otherwise. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    real = all(k in MS for k in ("bench_seat", "bench_back"))
    for k in range(3):
        xx = -18.0 + k * 14.0
        if real:
            bf.b.mesh("bench_seat", "bench_seat", *bf.world(xx, 0.0), bf.oz + 44.0, mk="pavers_light")
        else:
            bf.box("bench_slat", "table_top", xx, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        xx = 22.0 + k * 6.0
        if real:
            bf.b.mesh("bench_back", "bench_back", *bf.world(xx, 0.0), bf.oz + 63.0 + k * 16.0, mk="pavers_light")
        else:
            bf.box("bench_slat", "table_top", xx, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_leg", "black", -4.0, sy, 0.0, 42.0, 8.0, 8.0)
        bf.box("bench_leg", "black", 34.0, sy, 0.0, 88.0, 8.0, 8.0)
        bf.box("bench_rail", "black", 8.0, sy, 38.0, 44.0, 68.0, 7.0)
        bf.box("bench_bracket", "black", 30.0, sy, 58.0, 84.0, 8.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A park lamp: the bay's real tapered pole, base plate, foot and collar (SM_LampX_*) under a framed
    glass lantern with a warm core, a hipped cap and a finial. The box lantern is the fallback."""
    top = z0 + h - 46.0
    if "lamp_pole" in MS:
        f.b.mesh("lamp_base", "lamp_base", *f.world(lx, ly), z0 - 2.0, mk="lamp_pole")
        f.b.mesh("lamp_foot", "lamp_foot", *f.world(lx, ly), z0 + 8.0, mk="lamp_pole")
        f.b.mesh("lamp_pole", "lamp_pole", *f.world(lx, ly), z0 + 10.0,
                 sz=max(0.05, (top - z0 - 10.0) / 800.0), mk="lamp_pole")
        f.b.mesh("lamp_collar", "lamp_collar", *f.world(lx, ly), top - 16.0, mk="lamp_pole")
    else:
        f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
        f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
        f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, top, 6.0)
        f.cyl("lamp_collar", "brass", lx, ly, top - 8.0, top, 8.0)
    lz0, lz1 = z0 + h - 44.0, z0 + h + 16.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 12.0, ly + sy * 12.0, lz0, lz1, 4.0, 4.0)
    for zz in (lz0, lz1 - 4.0):
        f.box("lamp_frame", "black", lx, ly, zz, zz + 4.0, 32.0, 32.0)
    f.box("lamp_glass", "lantern", lx, ly, lz0 + 4.0, lz1 - 4.0, 24.0, 24.0)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, (lz0 + lz1) / 2.0, 5.0, 5.0, 9.0)
    f.box("lamp_roof", "black", lx, ly, lz1, lz1 + 5.0, 36.0, 36.0)
    f.cone("lamp_cap", "black", lx, ly, lz1 + 4.0, lz1 + 26.0, 24.0)
    f.ell("lamp_finial", "brass", lx, ly, lz1 + 30.0, 6.0, 6.0, 6.0)
    bump("lamps")


def bollard(f, lx, ly, z0):
    f.cyl("bollard_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "dark_metal", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: a low frame, a cushion deck, a raised backrest and a head pillow,
    on four legs with a pair of wheels at the head end."""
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
    lf.box("lounger_towel", "slide_white", 60.0, 0.0, 36.0, 42.0, 44.0, 40.0)
    for dy in (-28.0, 28.0):
        lf.rod("lounger_wheel", "black", -92.0, dy, 8.0, 7.0, 8.0, yaw=90.0, pitch=90.0)
    bump("loungers")


def daybed(f, lx, ly, z0, yaw):
    """A poolside daybed facing local +x: a skirted platform, a thick cushion, a tilted backrest, two
    bolsters and a folded throw."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("daybed_skirt", "white_metal", 0.0, 0.0, 0.0, 18.0, 196.0, 120.0)
    df.box("daybed_frame", "white_metal", 0.0, 0.0, 18.0, 24.0, 204.0, 128.0)
    df.box("daybed_cushion", "cushion", 4.0, 0.0, 24.0, 44.0, 192.0, 116.0)
    df.boxc("daybed_back", "cushion", -88.0, 0.0, 64.0, 26.0, 112.0, 44.0, pitch=30.0)
    for dy in (-32.0, 32.0):
        df.box("daybed_bolster", "stone_white", -66.0, dy, 44.0, 58.0, 26.0, 34.0)
    df.box("daybed_throw", "slide_teal", 56.0, 0.0, 44.0, 47.0, 70.0, 112.0)
    bump("daybeds")


def side_table(f, lx, ly, z0):
    f.cyl("side_table_foot", "black", lx, ly, z0 - 1.0, z0 + 3.0, 20.0)
    f.cyl("side_table_stem", "black", lx, ly, z0, z0 + 38.0, 4.0)
    f.cyl("side_table_top", "stone_white", lx, ly, z0 + 38.0, z0 + 44.0, 26.0)
    bump("side tables")


def cabana(f, rng, lx, ly, z0, yaw):
    """A curtained poolside cabana: four posts on stone pads, a flat stone roof with a dark drip fascia and
    beams, back and side curtains, and a daybed inside facing local -x (the water side when yaw turns it)."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-135.0, 135.0):
        for dy in (-115.0, 115.0):
            cf.box("cabana_pad", "plinth_cap", dx, dy, 0.0, 6.0, 26.0, 26.0)
            cf.cyl("cabana_post", "white_metal", dx, dy, 4.0, 242.0, 6.0)
    cf.box("cabana_roof", "stone_white", 0.0, 0.0, 242.0, 258.0, 340.0, 296.0)
    for (fx, fy, sx, sy) in ((0.0, -148.0, 344.0, 6.0), (0.0, 148.0, 344.0, 6.0),
                            (-170.0, 0.0, 6.0, 296.0), (170.0, 0.0, 6.0, 296.0)):
        cf.box("cabana_fascia", "dark_metal", fx, fy, 232.0, 256.0, sx, sy)
    cf.box("cabana_beam", "dark_metal", 0.0, -115.0, 230.0, 242.0, 270.0, 8.0)
    cf.box("cabana_beam", "dark_metal", 0.0, 115.0, 230.0, 242.0, 270.0, 8.0)
    cf.box("cabana_curtain", "curtain", 120.0, 0.0, 118.0, 242.0, 4.0, 220.0)        # back curtain (+x)
    cf.box("cabana_curtain", "curtain", -20.0, -104.0, 150.0, 242.0, 150.0, 4.0)     # side curtains, half open
    cf.box("cabana_curtain", "curtain", -20.0, 104.0, 150.0, 242.0, 150.0, 4.0)
    cf.box("cabana_bed_base", "dark_metal", 10.0, 0.0, 4.0, 24.0, 190.0, 130.0)
    cf.box("cabana_bed", "white_metal", 10.0, 0.0, 24.0, 32.0, 210.0, 150.0)
    cf.box("cabana_bed_pad", "cushion", 10.0, 0.0, 32.0, 44.0, 200.0, 140.0)
    cf.box("cabana_pillow", "stone_white", -78.0, -35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_pillow", "stone_white", -78.0, 35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_throw", "slide_teal", 40.0, 0.0, 44.0, 46.0, 90.0, 138.0)
    bump("cabanas")


def lifeguard(f, lx, ly, z0, yaw):
    """A lifeguard stand: four legs, a platform with a seat and umbrella, steps up the back (-x side)."""
    lf = f.sub(lx, ly, yaw, z0)
    for dx in (-48.0, 48.0):
        for dy in (-42.0, 42.0):
            lf.cyl("guard_leg", "white_metal", dx, dy, 0.0, 188.0, 5.0)
    lf.box("guard_deck", "stone_white", 0.0, 0.0, 188.0, 200.0, 140.0, 125.0)
    lf.box("guard_seat", "cushion", -18.0, 0.0, 200.0, 228.0, 55.0, 100.0)
    lf.box("guard_back", "stone_white", -46.0, 0.0, 228.0, 268.0, 8.0, 100.0)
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


def sign_totem(f, lx, ly, z0, name, yaw=0.0, face_yaw=0.0, panel_w=300.0):
    """A slim dark sign totem on a stone base, with a stone head cap and a lit name on its broad face.
    face_yaw is the way the lettering faces."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("sign_foot", "plinth", 0.0, 0.0, 0.0, 24.0, 120.0, panel_w + 80.0)
    for sy in (-panel_w / 2.0 + 18.0, panel_w / 2.0 - 18.0):
        tf.box("sign_post", "dark_metal", 0.0, sy, 20.0, 210.0, 10.0, 10.0)
    tf.box("sign_panel", "black_marble", 0.0, 0.0, 110.0, 200.0, 6.0, panel_w)
    tf.box("sign_head", "plinth_cap", 0.0, 0.0, 200.0, 212.0, 12.0, panel_w + 24.0)
    tf.text("sign_name", name.upper(), 10.0, 0.0, 155.0, 30.0, (255, 205, 150), yaw=face_yaw)
    bump("signs")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (hangs above head height; no clearance needed)."""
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
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def rail_run(f, ax, ay, bx, by, z0, h=110.0, seen=None):
    """A glass guard rail from (ax, ay) to (bx, by): steel posts every ~2.5 m and glass panels between them.
    seen (a set shared by a ring) keeps one post at each shared corner instead of two at the same spot."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 50.0:
        return
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(ln / 250.0)))
    for i in range(n + 1):
        t = i / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        key = (round(px), round(py))
        if seen is not None:
            if key in seen:
                continue
            seen.add(key)
        f.cyl("rail_post", "white_metal", px, py, z0, z0 + h - 2.0, 3.0)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        mx, my = ax + (bx - ax) * (t0 + t1) / 2.0, ay + (by - ay) * (t0 + t1) / 2.0
        f.box("rail_glass", "rail_glass", mx, my, z0 + 8.0, z0 + h - 6.0, ln / n - 14.0, 1.6, yaw=yaw)
    f.box("rail_top", "white_metal", (ax + bx) / 2.0, (ay + by) / 2.0, z0 + h - 6.0, z0 + h, ln, 5.0, yaw=yaw)
    bump("rail runs")


def rail_ring(f, x0, x1, y0, y1, z0, h=110.0):
    """A glass rail round a rectangle (one post at each shared corner)."""
    seen = set()
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                              ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        rail_run(f, ax, ay, bx, by, z0, h, seen)


def string_lights(f, x0, y0, z0, x1, y1, z1, sag=60.0, bulbs=7):
    """A sagging string of small warm bulbs between two points (in the frame's local space)."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.box("string_wire", "wire", wx, wy, f.oz + (az + bz) / 2.0, ln, 1.0, 1.0, yaw, pitch)
        if i:
            f.ell("string_bulb", "lantern", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


# ================================================================== the campus lagoon
def build_slide(f, rng, tx, ty, exit_x, exit_y):
    """The lagoon slide: a steel tower on the south deck with X bracing, stairs up its east side, and a
    bright teal flume (a real channel: floor, two walls, white lips) curving north into the water.
    exit_x, exit_y is the splash point in the basin (f's local space).
    Returns the ride centreline points in f's local space."""
    top = 380.0
    for dx in (-150.0, 150.0):
        for dy in (-150.0, 150.0):
            f.box("slide_column", "steel", tx + dx, ty + dy, -18.0, top - 18.0, 18.0, 18.0)
            f.box("slide_colbase", "concrete", tx + dx, ty + dy, -18.0, 8.0, 42.0, 42.0)
            f.box("slide_colcap", "dark_metal", tx + dx, ty + dy, top - 21.0, top - 15.5, 24.0, 24.0)
    for zz in (120.0, 250.0):              # side rails tying the tower together
        f.box("slide_rail", "dark_metal", tx, ty - 150.0, zz, zz + 10.0, 318.0, 8.0)
        f.box("slide_rail", "dark_metal", tx, ty + 150.0, zz, zz + 10.0, 318.0, 8.0)
        f.box("slide_rail", "dark_metal", tx - 150.0, ty, zz, zz + 10.0, 8.0, 318.0)
        f.box("slide_rail", "dark_metal", tx + 150.0, ty, zz, zz + 10.0, 8.0, 318.0)
    for z0_, z1_ in ((20.0, 115.0), (130.0, 245.0)):     # X bracing on the -x and -y faces
        rod_between(f, "slide_brace", "dark_metal", (tx - 150.0, ty - 150.0, z0_),
                    (tx - 150.0, ty + 150.0, z1_), 4.5)
        rod_between(f, "slide_brace", "dark_metal", (tx - 150.0, ty + 150.0, z0_),
                    (tx - 150.0, ty - 150.0, z1_), 4.5)
        rod_between(f, "slide_brace", "dark_metal", (tx - 150.0, ty - 150.0, z0_),
                    (tx + 150.0, ty - 150.0, z1_), 4.5)
        rod_between(f, "slide_brace", "dark_metal", (tx + 150.0, ty - 150.0, z0_),
                    (tx - 150.0, ty - 150.0, z1_), 4.5)
    f.box("slide_platform", "stone_white", tx, ty, top - 16.0, top, 390.0, 390.0)
    f.box("slide_top", "pavers_light", tx, ty, top, top + 4.0, 360.0, 360.0)
    f.box("slide_fascia", "dark_metal", tx, ty - 197.0, top - 18.0, top + 2.0, 394.0, 8.0)
    # glass rails round the platform (the +y side leaves a gap for the flume start)
    f.box("slide_glass", "rail_glass", tx - 192.0, ty, top + 4.0, top + 104.0, 6.0, 384.0)
    f.box("slide_glass", "rail_glass", tx, ty - 192.0, top + 4.0, top + 104.0, 384.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("slide_glass", "rail_glass", tx + sx * 132.0, ty + 192.0, top + 4.0, top + 104.0, 125.0, 6.0)
    for (gx, gy) in ((tx - 192.0, ty), (tx, ty - 192.0)):
        f.cyl("slide_glasspost", "steel", gx, gy, top + 4.0, top + 108.0, 4.0)
    # stairs up the +x side, from the deck to the platform: treads, risers and two stringers
    n = 20
    rise = top / float(n)
    x0_ = 195.0
    for k in range(n):
        zt = top - rise * (k + 1)
        if zt <= 0.5:                    # the last tread would sit at the deck: the deck is the last step
            continue
        f.box("slide_step", "stone_white", tx + x0_ + 16.0 + k * 32.0, ty, zt - 12.0, zt, 34.0, 130.0)
        f.box("slide_riser", "stone_white", tx + x0_ + k * 32.0, ty, zt, zt + rise - 0.5, 4.0, 130.0)
    for sy in (-66.0, 66.0):
        rod_between(f, "slide_stringer", "steel", (tx + x0_, ty + sy, top - 31.0),
                    (tx + x0_ + n * 32.0, ty + sy, -12.0), 7.0)
        rod_between(f, "slide_hand", "steel", (tx + x0_, ty + sy, top + 92.0),
                    (tx + x0_ + n * 32.0, ty + sy, 92.0), 4.0)
        for k in range(5):
            xx = tx + x0_ + k * (n * 32.0) / 4.0
            zz = top + 92.0 - k * top / 4.0
            f.cyl("slide_railpost", "steel", xx, ty + sy, zz - 92.0, zz, 3.0)
    # the flume: a teal channel with white lips, curving from the platform into the water
    p0 = (tx + 20.0, ty + 40.0, top - 6.0)
    p6 = (exit_x, exit_y, -42.0)
    path = [p0]
    for i in range(1, 7):
        t = i / 6.0
        path.append((p0[0] + (p6[0] - p0[0]) * t + 190.0 * math.sin(math.pi * t),
                     p0[1] + (p6[1] - p0[1]) * t,
                     p0[2] + (p6[2] - p0[2]) * t))
    ride = []
    for i in range(len(path) - 1):
        (x0, y0, z0), (x1, y1, z1) = path[i], path[i + 1]
        mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        ln = math.sqrt(dx * dx + dy * dy)
        seg = math.sqrt(ln * ln + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, ln))
        pr, qr = math.radians(yaw), math.radians(pitch)
        px, py = -math.sin(pr), math.cos(pr)                       # horizontal perpendicular
        nx, ny, nz = -math.sin(qr) * math.cos(pr), -math.sin(qr) * math.sin(pr), math.cos(qr)   # channel up
        f.boxc("slide_flume", "slide_teal", mx, my, mz, seg + 24.0, 96.0, 10.0, yaw=yaw, pitch=pitch)
        for sgn in (-1.0, 1.0):
            wx, wy, wz = mx + px * sgn * 44.0 + nx * 18.0, my + py * sgn * 44.0 + ny * 18.0, mz + nz * 18.0
            f.boxc("slide_wall", "slide_teal", wx, wy, wz, seg + 24.0, 8.0, 26.0, yaw=yaw, pitch=pitch)
            f.boxc("slide_lip", "slide_white", wx + nx * 15.5, wy + ny * 15.5, wz + nz * 15.5,
                   seg + 24.0, 12.0, 5.0, yaw=yaw, pitch=pitch)
        if i in (1, 3, 5):                                          # supports down into the water/deck
            f.cyl("slide_support", "dark_metal", x0, y0, -160.0, z0 - 4.0, 9.0)
            f.cyl("slide_foot", "dark_metal", x0, y0, -170.0, -148.0, 24.0)
    # start gate at the flume mouth
    for sy in (-50.0, 50.0):
        f.box("slide_gate", "steel", p0[0] - 30.0, p0[1] + sy, p0[2] - 4.0, p0[2] + 60.0, 8.0, 8.0)
    f.box("slide_gate", "steel", p0[0] - 30.0, p0[1], p0[2] + 54.0, p0[2] + 62.0, 8.0, 108.0)
    f.box("slide_gate", "glow_warm", p0[0] - 26.0, p0[1], p0[2] + 40.0, p0[2] + 48.0, 3.0, 30.0)
    for (x, y, z) in path:
        ride.append((x, y, z + 10.0))
    f.box("slide_nameplate", "black_marble", tx, ty - 206.0, top + 38.0, top + 70.0, 250.0, 6.0)
    f.text("slide_name", SLIDE_NAME, tx, ty - 212.0, top + 54.0, 22.0, (255, 205, 150), yaw=-90.0)
    # splash foam where the flume meets the water
    f.ell("slide_foam", "foam", exit_x, exit_y, -44.0, 170.0, 110.0, 12.0)
    for k in range(4):
        dx, dy = rel(exit_x, exit_y, k * 90.0 + 20.0, 120.0, 0.0)
        f.ell("slide_foam", "foam", dx, dy, -44.0, 60.0, 45.0, 8.0)
    bump("slide towers")
    return ride


def build_lagoon(clear, rng, spot, name, b):
    """The campus lagoon: basin and deck as perimeter strips round open water, a sand beach stepping into the
    water, cabanas/loungers/a lifeguard stand on the deck, and the slide tower. Returns the slide's local points."""
    ow, od = spot["w"], spot["d"]           # outer deck footprint (x length, y width)
    deck_top = spot["mx"] + Z_STEP + 160.0  # local z 0; basin floor and water sit below, ground stays buried
    f = Frame(b, spot["cx"], spot["cy"], deck_top, 0.0)
    # plinth perimeter (never a solid slab under the basin: fix 264's lesson)
    px0, px1 = -ow / 2.0 - RIM, ow / 2.0 + RIM
    py0, py1 = -od / 2.0 - RIM, od / 2.0 + RIM
    base_below = spot["mn"] - 110.0 - deck_top
    side = 550.0 if ow >= 2400.0 else 350.0  # deck width all round; the basin is what is left
    bw, bd = ow - 2.0 * side, od - 2.0 * side   # basin opening
    bcx = 0.0                               # basin centred; east and west decks stay equal
    # perimeter plinth strips: south and north run the full length; east/west fill between them, butt-jointed
    strips = [(0.0, (py0 - bd / 2.0) / 2.0, ow + 2 * RIM, (-bd / 2.0) - py0),
              (0.0, (bd / 2.0 + py1) / 2.0, ow + 2 * RIM, py1 - (bd / 2.0)),
              ((px0 + bcx - bw / 2.0) / 2.0, 0.0, (bcx - bw / 2.0) - px0, bd),
              ((bcx + bw / 2.0 + px1) / 2.0, 0.0, px1 - (bcx + bw / 2.0), bd)]
    for (sx_c, sy_c, sx_l, sy_l) in strips:
        if sx_l <= 0 or sy_l <= 0:
            continue
        f.box("lagoon_plinth", "plinth", sx_c, sy_c, base_below, -18.0, sx_l, sy_l)
        f.box("lagoon_deck", "pavers", sx_c, sy_c, -18.0, 0.0, sx_l, sy_l)
    # basin floor and inner walls (the water sits in an open basin, never inside a solid deck)
    f.box("lagoon_floor", "tile", bcx, 0.0, -170.0, -150.0, bw + 60.0, bd + 60.0)
    f.box("lagoon_basinwall", "stone_dark", bcx, -bd / 2.0 - 10.0, -150.0, -17.0, bw + 40.0, 20.0)
    f.box("lagoon_basinwall", "stone_dark", bcx, bd / 2.0 + 10.0, -150.0, -17.0, bw + 40.0, 20.0)
    f.box("lagoon_basinwall", "stone_dark", bcx - bw / 2.0 - 10.0, 0.0, -150.0, -17.0, 20.0, bd + 40.0)
    f.box("lagoon_basinwall", "stone_dark", bcx + bw / 2.0 + 10.0, 0.0, -150.0, -17.0, 20.0, bd + 40.0)
    # tiled step ledges under the surface on the west side, so the depth reads
    for k in range(3):
        f.box("lagoon_ledge", "tile", bcx - bw / 2.0 + 90.0 + k * 70.0, 0.0, -150.0, -110.0 + k * 22.0,
              140.0, bd - 130.0)
    # the sand beach on the north side: one solid bank from the basin floor up, 62 cm strips stepping
    # 15 cm at a time down through the waterline (the strip at the waterline is the dark wet sand),
    # never thin floating shelves
    beach_n = 9 if bd >= 800.0 else 6
    for k in range(beach_n):
        top_k = -18.0 - k * 14.5
        cy_k = bd / 2.0 - 31.0 - k * 62.0
        mk = "sand_wet" if k == 2 else "sand"
        f.box("lagoon_beach", mk, bcx, cy_k, -150.0, top_k, bw - 10.0, 62.0)
    # water: a sheet in the open basin only, its north edge butting the beach entry (top -18) so it never runs
    # under the sand, its sides and south edge butting the basin walls
    wy0, wy1 = -bd / 2.0, bd / 2.0 - 124.0
    f.box("lagoon_water", "water", bcx, (wy0 + wy1) / 2.0, -48.0, -45.0, bw, wy1 - wy0)
    # a tile waterline band just under the water surface, round the three walled sides
    f.box("lagoon_waterline", "tile_dark", bcx, -bd / 2.0 + 0.5, -52.0, -40.0, bw - 4.0, 2.0)
    f.box("lagoon_waterline", "tile_dark", -bw / 2.0 + 0.5, (wy0 + wy1) / 2.0, -52.0, -40.0, 2.0, wy1 - wy0 - 4.0)
    f.box("lagoon_waterline", "tile_dark", bw / 2.0 - 0.5, (wy0 + wy1) / 2.0, -52.0, -40.0, 2.0, wy1 - wy0 - 4.0)
    # proud stone coping round the water edge on the south, east and west sides (the north side is the beach
    # entry), overhanging the basin by 3 cm so its drip edge reads
    f.box("lagoon_coping", "plinth_cap", bcx, -bd / 2.0 - 27.0, 0.0, 12.0, bw + 114.0, 60.0)
    f.box("lagoon_coping", "plinth_cap", bcx - bw / 2.0 - 27.0, 1.5, 0.0, 12.0, 60.0, bd - 3.0)
    f.box("lagoon_coping", "plinth_cap", bcx + bw / 2.0 + 27.0, 1.5, 0.0, 12.0, 60.0, bd - 3.0)
    # outer edge: a dark shadow reveal line round the plinth just under the deck slab
    for (bx_, by_, sx_, sy_) in ((0.0, py0 - 1.5, ow + 2 * RIM + 6.0, 4.0), (0.0, py1 + 1.5, ow + 2 * RIM + 6.0, 4.0),
                                 (px0 - 1.5, 0.0, 4.0, od + 2 * RIM - 6.0), (px1 + 1.5, 0.0, 4.0, od + 2 * RIM - 6.0)):
        f.box("lagoon_deckedging", "dark_metal", bx_, by_, -14.0, -4.0, sx_, sy_)
    # plinth faces: vertical panel joints, so the tall base reads as a clad wall, not a solid block
    jz0 = max(base_below + 20.0, -1700.0)
    nxj = int((ow + 2 * RIM) / 300.0)
    for i in range(nxj + 1):
        xx = px0 + 2.0 + i * (ow + 2 * RIM - 4.0) / nxj
        for yy in (py0 - 1.0, py1 + 1.0):
            f.box("lagoon_joint", "stone_dark", xx, yy, jz0, -20.0, 4.0, 3.0)
    nyj = int((od + 2 * RIM) / 300.0)
    for i in range(nyj + 1):
        yy = py0 + 2.0 + i * (od + 2 * RIM - 4.0) / nyj
        for xx in (px0 - 1.0, px1 + 1.0):
            f.box("lagoon_joint", "stone_dark", xx, yy, jz0, -20.0, 3.0, 4.0)
    # underwater uplights on the basin walls (the beach side is sand), just below the water line
    for k in range(-2, 3):
        f.box("lagoon_uplight", "glow_warm", k * bw / 5.0, -bd / 2.0 + 0.5, -64.0, -52.0, 14.0, 2.0)
        f.box("lagoon_uplight", "glow_warm", -bw / 2.0 + 0.5, k * (bd - 124.0) / 5.0, -64.0, -52.0, 2.0, 14.0)
        f.box("lagoon_uplight", "glow_warm", bw / 2.0 - 0.5, k * (bd - 124.0) / 5.0, -64.0, -52.0, 2.0, 14.0)
    # deck dressing: cabanas on the east deck, loungers on the north deck, a lifeguard stand at the beach,
    # palms in planters at the corners, a planter bed, a tree and a bench, string lights, the sign and a fire pit
    east_x = (bw / 2.0 + ow / 2.0 + RIM) / 2.0   # middle of the east deck
    mid = od / 2.0 - side / 2.0                  # middle of the north/south deck strips
    cab_y = min(900.0, od / 2.0 - 620.0)
    for yy in ((0.0,) if od < 2600.0 else (-cab_y, 0.0, cab_y)):
        cabana(f, rng, east_x, yy, 0.0, 0.0)
        side_table(f, east_x + 195.0, yy + 170.0, 0.0)
    for lx_ in (-1000.0, -400.0, 200.0):
        if lx_ < ow / 2.0 - 1050.0:
            lounger(f, lx_, mid, 0.0, -90.0)
    lifeguard(f, ow / 2.0 - 700.0, mid, 0.0, -90.0)
    for (pxx, pyy) in ((ow / 2.0 - 330.0, mid), (ow / 2.0 - 330.0, -mid)):
        stone_planter(f, pxx, pyy, 0.0, 240.0, 240.0, 62.0)
        palm(f, rng, pxx, pyy, 54.0, h=rng.uniform(440.0, 520.0), lean=rng.uniform(6.0, 14.0),
             yaw=rng.uniform(0.0, 360.0))
    if ow >= 2900.0:                                          # the west deck is wide enough for a long bed
        pf = f.sub(-1470.0, 0.0, 90.0)
        planter_bed(pf, rng, 0.0, 0.0, 0.0, 900.0, 140.0)
    tree_x = max(-1250.0, -ow / 2.0 + 100.0)
    stone_planter(f, tree_x, 0.0, 0.0, 240.0, 240.0, 70.0)
    tree(f, rng, tree_x, 0.0, 62.0, rng.uniform(520.0, 620.0), leaf="leaf2", grate=False)
    bench(f, tree_x, 350.0, 0.0, 180.0)                        # faces the water (+x from the west deck)
    lamp_post(f, -(ow / 2.0 - 130.0), mid, 0.0)
    lamp_post(f, ow / 2.0 - 130.0, -mid, 0.0)
    for (bx_, by_) in ((100.0, -od / 2.0 + 160.0), (700.0, -od / 2.0 + 160.0)):
        bollard(f, bx_, by_, 0.0)
    for sy in (-cab_y, cab_y):                                 # the festoon string's end posts
        f.cyl("string_post", "black", east_x - 260.0, sy, 0.0, 258.0, 5.0)
        f.ell("string_post_cap", "bulb_warm", east_x - 260.0, sy, 262.0, 5.0, 5.0, 6.0)
    string_lights(f, east_x - 260.0, -cab_y, 256.0, east_x - 260.0, cab_y, 256.0, sag=70.0, bulbs=9)
    sign_totem(f, 400.0, -mid, 0.0, name, yaw=0.0, face_yaw=0.0, panel_w=360.0)
    fire_pit(f, -ow / 2.0 + 250.0, mid, 0.0)
    for k in range(3):
        sx, sy = rel(-ow / 2.0 + 250.0, mid, 90.0 + k * 120.0, 150.0, 0.0)
        chair(f, sx, sy, 0.0, 90.0 + k * 120.0 + 180.0)
    f.light("lagoon_light_east", east_x, 0.0, 320.0, 700.0, 2100.0)
    f.light("lagoon_light_basin", bcx, 0.0, 300.0, 600.0, 2000.0)
    bump("campus lagoons")
    entry_steps(f, clear, od)
    # the slide tower on the south-west deck, flume curving into the open water south of the beach
    ty = -od / 2.0 + (300.0 if od >= 2000.0 else 140.0)
    exit_y = -bd / 2.0 + 280.0
    log(f"  slide splash exit at y {exit_y:.0f} (was y 220, over the submerged beach bank): moved into the open basin")
    ride_local = build_slide(f, rng, -ow / 2.0 + 480.0, ty, bcx + 350.0, exit_y)
    bump("lagoon pieces", b.count())
    return ride_local


def entry_steps(f, clear, od, width=500.0):
    """A short flight from the lagoon deck down to the ground on the -y side: solid treads from the ground up
    (never floating slabs), each checked (skipped when the ground is too far below or something is in the way)."""
    gx, gy = f.world(0.0, -od / 2.0 - RIM - 220.0)
    gz = land(clear, gx, gy)
    if gz is None:
        return
    drop = f.oz - gz
    if drop < 30.0 or drop > 240.0:
        log(f"  lagoon steps skipped: ground {drop:.0f} cm below the deck")
        return
    n = int(max(2, math.ceil(drop / 17.0)))
    run = 34.0 * n
    x0, x1, y0, y1 = rect_bounds(*f.world(0.0, -od / 2.0 - RIM - run / 2.0), width, run, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 20.0, f.oz, margin=0.0, what="lagoon steps"):
        return
    for k in range(n - 1):                    # the last riser (one step height) lands on the ground
        zt = f.oz - drop * (k + 1) / n
        f.box("lagoon_step", "plinth_cap", 0.0, -od / 2.0 - RIM - 34.0 * (k + 0.5), gz - f.oz - 30.0,
              zt - f.oz, width, 34.0)
    clear.claim(x0, x1, y0, y1, gz - 20.0, f.oz)
    bump("step flights")


# ================================================================== the dorm roof pool deck
def dorm_wings():
    """The dorm wings job 192 built (cmpx_ dorm bodies), read from their instance transforms: centre, yaw, size,
    roof top. Never guessed from the plan."""
    wings = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not (lab.startswith("cmpx_") and "dorm_body" in lab):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                tr, sc = t.translation, t.scale3d
                wings.append({"cx": tr.x, "cy": tr.y, "yaw": t.rotation.yaw,
                              "w": sc.x * 100.0, "d": sc.y * 100.0,
                              "top": tr.z + sc.z * 50.0})
    wings.sort(key=lambda w: -max(w["w"], w["d"]))
    for w in wings:
        log(f"dorm wing at ({w['cx']:.0f}, {w['cy']:.0f}): {w['w']:.0f} x {w['d']:.0f} cm, roof z {w['top']:.0f}, "
            f"yaw {w['yaw']:.0f}")
    return wings


def build_dorm_deck(clear, rng, wings, name, b):
    """A 15 m x 20 m rooftop pool deck on the first dorm wing that takes it: 11 m over the wing roof and 4 m
    cantilevered over the courtyard on checked steel columns. Returns True when the pool deck was built."""
    if not wings:
        log("no dorm wings found (job 192 not run yet?): rooftop pool deck skipped, logged, not guessed")
        SKIPPED.append("dorm rooftop pool deck (no dorm wings)")
        return False
    ccx = sum(w["cx"] for w in wings) / len(wings)
    ccy = sum(w["cy"] for w in wings) / len(wings)
    for wing in wings:
        # turn the frame so the courtyard is local +x (the deck cantilevers that way)
        lx, ly = unrel(wing["cx"], wing["cy"], wing["yaw"], ccx, ccy)
        if abs(lx) >= abs(ly):
            turn = 0.0 if lx > 0 else 180.0
        else:
            turn = 90.0 if ly > 0 else -90.0
        f = Frame(b, wing["cx"], wing["cy"], wing["top"], wing["yaw"] + turn)
        wing_len = wing["d"] if turn in (0.0, 180.0) else wing["w"]
        dl = min(DECK_D, wing_len - 400.0)
        if dl < POOL_L + 300.0:          # the pool (12 m) plus a walk round it must fit inside the deck rail
            log(f"dorm wing at ({wing['cx']:.0f}, {wing['cy']:.0f}): only {wing_len:.0f} cm long, no deck")
            continue
        x0, x1 = -550.0, DECK_W - 550.0
        y0, y1 = -dl / 2.0, dl / 2.0
        dcx, dcy = f.world((x0 + x1) / 2.0, 0.0)
        wx0, wx1, wy0, wy1 = rect_bounds(dcx, dcy, x1 - x0, y1 - y0, f.yaw)
        # (a) the pool zone first, 4 m clear of anything on the roof (the amenity rule)
        pxc = 400.0 + POOL_W / 2.0
        pbx0, pbx1, pby0, pby1 = rect_bounds(*f.world(pxc, 0.0), POOL_W + 48.0, POOL_L + 48.0, f.yaw)
        why = clear.blocked_by(pbx0, pbx1, pby0, pby1, f.oz + 0.5, f.oz + 220.0, margin=POOL_PLANT)
        if why is not None:
            log(f"dorm wing at ({wing['cx']:.0f}, {wing['cy']:.0f}): pool zone blocked by {why} within 4 m")
            continue
        if not clear.is_clear(pbx0, pbx1, pby0, pby1, f.oz + 0.5, f.oz + 220.0, margin=POOL_PLANT,
                              what=f"rooftop pool zone at ({wing['cx']:.0f}, {wing['cy']:.0f})"):
            continue
        # (b) the full deck
        if not clear.is_clear(wx0, wx1, wy0, wy1, f.oz + 0.5, f.oz + 330.0,
                              what=f"dorm roof deck at ({wing['cx']:.0f}, {wing['cy']:.0f})"):
            continue
        # (c) the columns under the cantilever, each checked from the courtyard ground up
        cols = []
        for cy in (-dl / 2.0 + 250.0, 0.0, dl / 2.0 - 250.0):
            for dx in (0.0, -60.0, 60.0, -120.0):
                cx, cyy = f.world(900.0 + dx, cy)
                gz = land(clear, cx, cyy)
                if gz is None:
                    continue
                if clear.is_clear(cx - 20.0, cx + 20.0, cyy - 20.0, cyy + 20.0, gz - 10.0, f.oz - 1.0,
                                  margin=10.0, what=f"deck column at ({cx:.0f}, {cyy:.0f})"):
                    cols.append((900.0 + dx, cy, gz))
                    break
        if len(cols) < 2:
            log(f"dorm wing at ({wing['cx']:.0f}, {wing['cy']:.0f}): only {len(cols)} column spots clear, no deck")
            continue
        clear.claim(wx0, wx1, wy0, wy1, f.oz + 0.5, f.oz + 330.0)
        # ---- build: deck slab, fascias, pavers, columns
        f.box("deck_slab", "concrete", (x0 + x1) / 2.0, 0.0, 0.5, 27.0, x1 - x0, y1 - y0)
        f.box("deck_fascia", "dark_metal", x1 - 10.0, 0.0, 0.5, 33.0, 20.0, y1 - y0)
        f.box("deck_fascia", "dark_metal", (x0 + x1) / 2.0, y1 - 10.0, 0.5, 33.0, x1 - x0 - 20.0, 20.0)
        f.box("deck_fascia", "dark_metal", (x0 + x1) / 2.0, y0 + 10.0, 0.5, 33.0, x1 - x0 - 20.0, 20.0)
        f.box("deck_pavers", "pavers_light", (x0 + x1) / 2.0 - 5.0, 0.0, 27.0, 33.0, x1 - x0 - 30.0, y1 - y0 - 40.0)
        for (lx, ly, gz) in cols:
            wx, wy = f.world(lx, ly)
            f.cyl("deck_column", "steel", lx, ly, gz - f.oz - 10.0, 0.5, 14.0)
            f.cyl("deck_column_foot", "concrete", lx, ly, gz - f.oz - 10.0, gz - f.oz + 8.0, 26.0)
            f.cyl("deck_column_cap", "dark_metal", lx, ly, -6.0, 0.5, 20.0)
            clear.claim(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz - 10.0, f.oz)
        # ---- the raised infinity pool at the deck edge
        pf = f.sub(pxc, 0.0, 0.0, 0.0)
        hx, hy = POOL_W / 2.0, POOL_L / 2.0
        pf.box("pool_floor", "tile", -8.0, 0.0, 33.0, 37.0, POOL_W + 8.0, POOL_L + 48.0)
        pf.box("pool_wall", "stone_white", -hx - 12.0, 0.0, 37.0, 100.0, 24.0, POOL_L + 48.0)
        for sy in (-1.0, 1.0):
            pf.box("pool_wall", "stone_white", -2.0, sy * (hy + 12.0), 37.0, 100.0, POOL_W - 4.0, 24.0)
            pf.box("pool_coping", "plinth_cap", -20.0, sy * (hy + 12.0), 100.0, 108.0, POOL_W + 40.0, 40.0)
        pf.box("pool_coping", "plinth_cap", -hx - 20.0, 0.0, 100.0, 108.0, 40.0, POOL_L + 8.0)
        # the infinity edge: a weir lip, the catch trough behind it and the glass balustrade on the trough
        pf.box("pool_weir", "stone_white", hx - 4.0, 0.0, 37.0, 90.0, 8.0, POOL_L)
        pf.box("pool_trough", "tile_dark", hx + 8.0, 0.0, 33.0, 37.0, 24.0, POOL_L + 48.0)
        pf.box("pool_infinity_glass", "rail_glass", hx + 14.0, 0.0, 37.0, 96.0, 8.0, POOL_L - 40.0)
        for k in range(-2, 3):                               # glass clamps
            pf.box("pool_glass_clamp", "steel", hx + 14.0, k * 240.0, 37.0, 45.0, 14.0, 12.0)
        pf.box("pool_water", "water", 0.0, 0.0, 90.0, 94.0, POOL_W - 20.0, POOL_L - 16.0)
        pf.box("pool_waterline", "tile_dark", -hx + 0.5, 0.0, 92.0, 96.0, 2.0, POOL_L)
        for sy in (-1.0, 1.0):
            pf.box("pool_waterline", "tile_dark", -2.0, sy * (hy - 0.5), 92.0, 96.0, POOL_W - 4.0, 2.0)
        for k in range(3):                                  # submerged entry steps at the south end
            pf.box("pool_entrystep", "tile", 0.0, -hy + 150.0 + k * 120.0, 37.0, 37.0 + (3 - k) * 16.0,
                   POOL_W - 80.0, 120.0)
        pf.box("pool_bench", "tile", -hx + 80.0, 340.0, 37.0, 66.0, 90.0, 480.0)
        for sy in (-30.0, 30.0):                             # stainless ladder over the west coping
            pf.cyl("pool_ladder", "steel", -hx - 20.0, sy, 40.0, 116.0, 2.6)
            pf.box("pool_ladder_grip", "steel", -hx - 6.0, sy, 104.0, 112.0, 34.0, 8.0)
        for k in range(3):
            pf.box("pool_ladder_rung", "steel", -hx - 20.0, 0.0, 52.0 + k * 18.0, 56.0 + k * 18.0, 60.0, 5.0)
        # ---- daybeds, side tables, planters and palms on the free deck (pulled in on a short wing)
        sc = min(1.0, max(0.2, (dl / 2.0 - 180.0) / 820.0))
        if sc < 0.999:
            log(f"dorm wing at ({wing['cx']:.0f}, {wing['cy']:.0f}): deck {dl:.0f} cm long, dressing pulled in "
                f"to {sc:.2f} of its full-size spacing so nothing hangs off")
        for by in (-680.0, -240.0, 240.0, 680.0):
            daybed(f, -300.0, by * sc, 33.0, 0.0)
        for by in (-460.0, 0.0, 460.0):
            side_table(f, -300.0, by * sc, 33.0)
        for (tx, ty) in ((-425.0, -850.0), (-425.0, 850.0)):
            stone_planter(f, tx, ty * sc, 33.0, 200.0, 200.0, 62.0)
            palm(f, rng, tx, ty * sc, 87.0, h=rng.uniform(360.0, 430.0), lean=rng.uniform(4.0, 10.0),
                 yaw=rng.uniform(0.0, 360.0))
        # ---- perimeter glass rail
        rail_ring(f, x0 + 12.0, x1 - 12.0, y0 + 12.0, y1 - 12.0, 33.0, h=108.0)
        # ---- festoon lights between four posts over the lounge side
        tops = {}
        for k, (px, py) in enumerate(((-150.0, -900.0), (-150.0, 900.0), (250.0, 900.0), (250.0, -900.0))):
            f.cyl("deck_post", "black", px, py * sc, 33.0, 300.0, 5.0)
            f.ell("deck_post_cap", "bulb_warm", px, py * sc, 304.0, 5.0, 5.0, 6.0)
            tops[k] = (px, py * sc, 292.0)
        for k in range(4):
            a0, a1 = tops[k], tops[(k + 1) % 4]
            festoon(f.b, *f.world(a0[0], a0[1]), f.oz + a0[2], *f.world(a1[0], a1[1]), f.oz + a1[2],
                    sag=45.0, step=220.0)
        # ---- sign and light
        sign_totem(f, 100.0, -800.0 * sc, 33.0, name, yaw=0.0, face_yaw=0.0, panel_w=320.0)
        f.light("deck_light", 0.0, 0.0, 240.0, 500.0, 1500.0)
        bump("dorm rooftop pools")
        log(f"dorm rooftop pool deck '{name}' on the wing at ({wing['cx']:.0f}, {wing['cy']:.0f}): "
            f"{DECK_W:.0f} x {dl:.0f} cm deck, {len(cols)} columns, pool {POOL_W:.0f} x {POOL_L:.0f} cm")
        return True
    log("no dorm wing took the rooftop pool deck")
    SKIPPED.append("dorm rooftop pool deck (no clear wing)")
    return False


# ================================================================== rides (job 290)
def write_ride(points_world, top, exit_pt, width=92.0, n=1):
    """Write the slide centreline for job 290's ride system and drop the WurkRide marker at the slide top."""
    data = {
        "prefix": P,
        "ride": n,
        "width": width,
        "points": [[round(x, 1), round(y, 1), round(z, 1)] for (x, y, z) in points_world],
        "top": [round(v, 1) for v in top],
        "exit": [round(v, 1) for v in exit_pt],
    }
    rides_dir = os.path.join(os.path.dirname(HERE), "Content", "Rides")
    path = os.path.join(rides_dir, f"amcpx_{n}.json")
    try:
        os.makedirs(rides_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
        log(f"wrote ride centreline: {path} ({len(points_world)} points)")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED to write ride file {path}: {e}")
        SKIPPED.append(f"ride file {path}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
    a.set_actor_label(P + f"ride_{n}")
    a.set_folder_path(FOLDER)
    try:
        a.set_editor_property("tags", [unreal.Name("WurkRide")])
    except Exception as e:  # noqa: BLE001
        log(f"  note: WurkRide tag not set on {P}ride_{n}: {e}")
    bump("ride markers")


# ================================================================== the quad
def find_quad():
    """The quad's centre and yaw from job 192's cmpx_ quad disc (nearest the Campus centre if a park has one too).
    Falls back to the block nearest the district centre, logged, if no disc was built."""
    centre = DP.DISTRICTS[THEME]["centre"]
    discs = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not (lab.startswith("cmpx_") and "quad_disc" in lab):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                discs.append({"ox": t.translation.x, "oy": t.translation.y, "yaw": t.rotation.yaw})
    if discs:
        q = min(discs, key=lambda d: math.hypot(d["ox"] - centre[0], d["oy"] - centre[1]))
        log(f"quad found at ({q['ox']:.0f}, {q['oy']:.0f}), yaw {q['yaw']:.0f}")
        return q
    blocks = DP.theme_blocks(THEME)
    bl = min(blocks, key=lambda bl: math.hypot((OP.block(bl)[0] + OP.block(bl)[1]) / 2.0 - centre[0],
                                              (OP.block(bl)[2] + OP.block(bl)[3]) / 2.0 - centre[1]))
    x0, x1, y0, y1 = OP.block(bl)
    log(f"no quad disc found; using the block nearest the Campus centre, {bl}")
    return {"ox": (x0 + x1) / 2.0, "oy": (y0 + y1) / 2.0, "yaw": 0.0}


def quad_spot(clear, quad, w, d, h, what):
    """A clear flat spot for a w x d footprint inside one of the quad's four lawns (never over its paths or the
    fountain), scanned quadrant by quadrant."""
    walk_in = 4145.0
    for (sx, sy) in ((1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)):
        lx0, lx1 = sorted((sx * 400.0, sx * (walk_in - 100.0)))
        ly0, ly1 = sorted((sy * 400.0, sy * (walk_in - 100.0)))
        # the lawn quadrant's world AABB (the quad is axis aligned: its yaw is a multiple of 90)
        cx0, cy0 = rel(quad["ox"], quad["oy"], quad["yaw"], lx0, ly0)
        cx1, cy1 = rel(quad["ox"], quad["oy"], quad["yaw"], lx1, ly1)
        rect = (min(cx0, cx1), max(cx0, cx1), min(cy0, cy1), max(cy0, cy1))
        spot = find_spot(clear, rect, w, d, h, f"{what} (quad lawn {int(sx)},{int(sy)})", slope=200.0)
        if spot is not None:
            return spot
    return None


def build_lagoon_amenity(clear, rng, blocks, quad, b):
    """Find the first clear lagoon spot (the quad's lawns first, then the other Campus blocks) and build it."""
    ride_world = None
    sizes = [(3000.0, 2200.0), (2600.0, 2000.0), (2000.0, 1800.0)]
    for (lw, ld) in sizes:
        spot = quad_spot(clear, quad, lw, ld, 900.0, "campus lagoon")
        if spot is None:
            rects = []
            for bl in blocks:
                x0, x1, y0, y1 = OP.block(bl)
                keep = OP.EDGE_KEEP + 200.0
                rects.append((math.hypot((x0 + x1) / 2.0 - quad["ox"], (y0 + y1) / 2.0 - quad["oy"]),
                              (x0 + keep, x1 - keep, y0 + keep, y1 - keep), bl))
            for _, rect, bl in sorted(rects):
                spot = find_spot(clear, rect, lw, ld, 900.0, f"campus lagoon ({bl})", slope=250.0)
                if spot is not None:
                    break
        if spot is None:
            continue
        spot["w"], spot["d"] = lw, ld
        claim_rect(clear, spot["cx"], spot["cy"], lw + 2 * RIM, ld + 2 * RIM, 0.0,
                   spot["mn"] - 200.0, spot["mx"] + 1300.0)
        local = Batch()
        try:
            ride_local = build_lagoon(clear, rng, spot, LAGOON_NAMES[0], local)
            b.merge(local)
            deck_top = spot["mx"] + Z_STEP + 160.0
            ride_world = [(spot["cx"] + x, spot["cy"] + y, deck_top + z) for (x, y, z) in ride_local]
            log(f"campus lagoon '{LAGOON_NAMES[0]}' at ({spot['cx']:.0f}, {spot['cy']:.0f}), "
                f"{lw:.0f} x {ld:.0f} cm")
            break
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building the campus lagoon: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append("campus lagoon (error)")
    if ride_world is not None:
        write_ride(ride_world, ride_world[0], ride_world[-1])
    else:
        log("campus lagoon skipped: no clear flat spot near the quad or in the Campus blocks")
        SKIPPED.append("campus lagoon (no spot)")


# ================================================================== run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # same, for the real kit meshes (a missing one only loses its upgrade)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    rng = random.Random(36007)
    try:
        blocks = DP.theme_blocks(THEME)
    except Exception as e:  # noqa: BLE001
        log(f"no campus blocks in the plan: {e}")
        return
    log(f"Campus blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()

    quad = find_quad()
    # 1. the lagoon with its beach and slide by the quad
    build_lagoon_amenity(clear, rng, blocks, quad, batch)
    # 2. the rooftop pool deck with daybeds on the dorm block
    wings = dorm_wings()
    build_dorm_deck(clear, rng, wings, POOL_NAMES[0], batch)

    batch.flush()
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
