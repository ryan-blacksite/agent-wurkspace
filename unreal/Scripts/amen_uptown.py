"""amen_uptown: Uptown luxury tower amenities (job 297), photoreal pass (job 496).

SWARM.md job table row 496, word for word:
"| 496 | `pass_amen_uptown` | Photoreal pass on amen_uptown.py (job 297) by a different AI family from its author
(Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amupx_` |
`City/Amenities/Uptown` |  | open |"

SWARM.md row 297, word for word:
"| 297 | `amen_uptown` | Apartment amenities (add-only): Uptown luxury towers: rooftop infinity pools with glass
edges, sky lounges, a rooftop helipad club | `amupx_` | `City/Amenities/Uptown` | 35, 237 (PC order) | done |"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13)", word for word (the parts that bind this job):
- "Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything
  beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix,
  Clearance, no people, no real brands, logs, self-review passes, no final pass."
- "Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can
  see under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a
  solid deck (see fix 264)."
- "The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers, lazy
  rivers, rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds,
  fire pits, palms, lifeguard stands, beach club lounges."
- "Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."
- "Rides (for job 290): for every slide or lazy river, write its centreline to
  unreal/Content/Rides/<prefix><n>.json ... and put an actor labelled <prefix>ride_<n> with the tag WurkRide at
  the top of the slide."

PHOTOREAL PASS note (job 496): the same prefix amupx_, the same folder, the same venue footprints and modules,
the same roof search and the same placement order, so every venue keeps the roof and the spot job 297 gave it.
What the pass fixed and raised:
- Plainly wrong, fixed in place: the pool's pergola stood with two posts in the water and its sofa group crossed
  the basin edge (pergola moved 80 cm south, seating moved to the north deck); umbrellas overhung the deck edge
  (moved inboard between the lounger pairs); the bar counter was built across its own stools (the body is now
  length-wise like hang_uptown's, stools tucked under the overhang); the helipad "H" was three stacked bars,
  not an H (two uprights and a crossbar now); the spa jets stood 14 cm out of the water (now glow dots on the
  tile); the windsock was a vertical cylinder (now a tapered horizontal sock).
- Plainly wrong in the other modules: the sky lounge's pergola post stood in the sofa group and the fire pit
  touched the back-bar counter (pergola re-spaced, fire pit moved 30 cm); on the helipad the bar top ran into the
  windscreen, its back bar into a pavilion post and the lounge set into the name sign (bar moved 40 cm east, the
  pavilion re-sized round it, lounge re-seated).
- Datum/attachment bugs: the lounger backrest was a 60 cm block (now a thin stepped recline); the planter lip was
  a solid slab with the soil buried inside it (four lip walls, soil visible); the coffee table was a 36 cm solid
  block (top slab on a shelf and legs); the festoon bulbs floated 8 cm over their wire (catenary wire segments,
  drops and bulbs now hang together); the pool coping end strips overlapped the long ones at every corner (butted
  edge to edge); the spa coping did the same; the deck border slab ran across the pool basin (border is now a
  border course that butts the paving field).
- Water that reads as water: the basin is an open structure (perimeter walls, 3 cm tiled inner faces, coping
  round an open centre, submerged entry steps left clear of the water volume, a bench under the surface, a wet
  edge) with the water 8 cm below the coping; the spa is the same open build. Never a solid deck with water
  hidden in it.
- Real thickness and materials: the bar gains a glazed die with a recessed kick, a warm glow strip, brass
  flutes, a bracketed foot rail, glasses and a candle on top; the back bar gains a base cabinet and counter and
  three lit shelves; the deck is a granite border course round a paving field; the glass balustrade gains shoe
  channels, clamps and a proper top rail; the umbrella is eight gores on a hub, not four overlapping squares.
- Real kit meshes where the project kit has one (each loaded before anything is destroyed, the old built piece
  stays as the fallback): bar stools are SM_f9_stool_back, planter pots are the lathe-turned
  SM_Lifex_RoundPlanter, and topiary/leaf clumps are SM_Lifex_LeafA/B card clusters over a matte core.
- No browns, no people: the rattan seat cushions are cream canvas now; no people meshes anywhere.

What it builds (label prefix amupx_, folder City/Amenities/Uptown, existing materials only, nothing created):
- Uptown is job 35's district (outskirts_plan "north": blocks A/B/C/D x N3/N4/N5) plus job 80's infill. Its lux
  tower roofs carry a lit glass crown and mast over nearly the whole slab (out_north.build_tower), so like
  hang_uptown this job finds they hold no 15 m x 15 m free roof and never builds on them. The roofs that do
  qualify are the hidden parking-garage roof slabs (25 m x 25 m, top deck car-free with edge screens and rails)
  and the long street-wall roof strips: a runtime scan over every Uptown block finds flat free roof expanses
  with downward traces that look past HLOD stand-ins and hidden actors, the way city_rooftops.roof_at does.
- On the qualifying roofs, placed largest-first with Clearance checks and claims:
  1. Rooftop infinity pools (one per garage roof): a pale-stone deck, a 12 m x 6 m basin with white submerged
     steps and a bench ledge visible under the city's water material, a dark wet-edge band at the waterline, a
     full glass infinity edge facing the Marina/bay view, a raised spa pool beside it, loungers, umbrellas, a
     pergola with string lights, topiary, lanterns and a lit invented-name sign.
  2. Sky lounges (garage roofs, then street-wall strips): a deck with a pergola bar and back-bar with lit
     bottles, a lounge set, a gas fire pit with armchairs, planters, lanterns, glass rails and a lit name sign.
  3. One rooftop helipad club on the largest free roof: a dark pad with a white ring, touchdown mark and green
     edge lights, a canopy pavilion with a bar and lounge, a windsock, glass windscreens and a lit AERIUM sign.
- No slides or lazy rivers are built (rooftop pools only), so no Rides JSONs and no WurkRide actors are needed.

Rules this script keeps:
- Additions only. Destroys only amupx_* actors at the start; never moves, hides or edits anything else.
- Every footprint is checked with city_clear.Clearance(own_prefix="amupx_") before anything is placed and
  claimed after; blocked or unroofed spots are skipped and logged. Pool modules additionally keep 4 m from
  rooftop plant, cores, ramps, masts and hatches (low edge screens and rails are allowed closer).
- Every module stands on the traced roof height under it and stays inside the discovered roof rectangle (1 m
  inset), inside Uptown's blocks, off job 34's sidewalks and asphalt.
- No people, no real brands, no browns. Invented names only.
- Repeated parts are instanced (one ISM actor per part mesh and material); lights cast no shadows.

Run in the live editor (PC session only, after jobs 35, 80 and 87):
    py "Scripts/amen_uptown.py"
Log: amen_uptown.txt next to this script.
Model: SubQ Savant 1.4
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "amupx_"
FOLDER = "City/Amenities/Uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PK = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "paving": [SF + "MI_SF_Paving", PL + "M_PLZ_Stone"],
    "granite": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_PaleStone"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "pool_tile": [PL + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "pool_floor": [SF + "MI_SF_Stone", PL + "M_PLZ_StoneDark"],
    "water": [PL + "M_PLZ_Water"],
    "waterline": [PL + "M_PLZ_StoneDark", PL + "M_PLZ_Concrete"],
    "jet": [PL + "M_PLZ_Jet"],
    "deck_dark": [PL + "M_PLZ_Black", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PK + "MI_ParkX_Leaf_plane"],
    "shrub": [PL + "M_PLZ_Shrub", LX + "M_Lifex_LeafB"],
    "bark": [PL + "M_PLZ_Trunk", PK + "MI_ParkX_Bark"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowWarm"],
    "pad_green": [SG + "M_SGN_GlowGreen", LX + "M_Lifex_BulbWarm"],
    "blade": [SG + "M_SGN_Black", LX + "M_Lifex_Black"],
    "bottle": [SF + "MI_SF_Bottle", SG + "M_SGN_GlowWarm"],
    "backbar": [SF + "MI_SF_DrumGlow", SF + "MI_SF_Panel_restaurant"],
    "counter": [SF + "MI_SF_Panel_restaurant", PL + "M_PLZ_Black"],
}

# Real kit meshes for this pass (loaded before anything is destroyed; the old built piece is the fallback).
# Every path checked under unreal/Content/ on this branch.
MESH_PATHS = {
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",
    "round_planter": LX + "SM_Lifex_RoundPlanter",
    "leaf_a": LX + "SM_Lifex_LeafA",
    "leaf_b": LX + "SM_Lifex_LeafB",
}
REAL = {}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

POOL_NAMES = ["CIEL", "AZURA", "LUMEN", "SERENE"]
LOUNGE_NAMES = ["NUAGE", "VELOURS", "HALO", "AERIE"]
HELI_NAME = "AERIUM"

POOL_W, POOL_D, POOL_H = 2000.0, 1400.0, 600.0
LOUNGE_W, LOUNGE_D, LOUNGE_H = 1000.0, 800.0, 600.0
HELI_W, HELI_D, HELI_H = 2000.0, 1600.0, 600.0
DECK_T = 8.0             # deck slab thickness
ROOF_STEP = 1000.0       # roof seed lattice (10 m)
INSET = 100.0            # module inset from the discovered roof edge
PLANT_KEEP = 400.0       # keep-out around rooftop plant, cores, ramps, masts, hatches
ALLOW_NEAR = ("gar_rail", "gar_screen", "parapet", "balustrade", "cornice")  # low edge rails, may sit closer
MIN_STREET_UP = 900.0     # a roof must stand this far above its block's street


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_real_meshes():
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded")


# ------------------------------------------------------------------ transforms and instancing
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "jet", "glass", "bottle", "backbar", "pad_green", "wet")


class Batch:
    """Queues instances by (part, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def boxc(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, x, y, zc, sx, sy, sz, yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(lx, ly, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                        r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(lx, ly, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(lx, ly, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, size, rgb, yaw=0.0):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: tuple(str(v) for v in kv[0])):
            shadow = not any(word in (mk or "") for word in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'kit'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk is None else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception:  # noqa: BLE001
        pass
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Boxes take z0..z1 (bottom and top)."""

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
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.rod(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh instance: zc is the mesh pivot's height in the frame (floor for the stools)."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, size, rgb, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ shared part builders (in a Frame at deck top)
def deck(f, w, d):
    """A stone deck: granite border course 40 wide round the rim, paving field inside, butted edge to edge."""
    f.box("deck_border", "granite", 0.0, d / 2.0 - 20.0, 0.0, DECK_T, w, 40.0)
    f.box("deck_border", "granite", 0.0, -d / 2.0 + 20.0, 0.0, DECK_T, w, 40.0)
    f.box("deck_border", "granite", -w / 2.0 + 20.0, 0.0, 0.0, DECK_T, 40.0, d - 80.0)
    f.box("deck_border", "granite", w / 2.0 - 20.0, 0.0, 0.0, DECK_T, 40.0, d - 80.0)
    f.box("deck_field", "paving", 0.0, 0.0, 0.0, DECK_T, w - 80.0, d - 80.0)
    bump("decks")


def leaf_clump(f, label, lx, ly, zc, rx, ry, rz, yaw):
    """A leafy mass about 2*rx wide centred at zc: SM_Lifex_LeafA/B card clusters over a matte core when they
    load, else the leaf ellipsoid. The A/B choice comes from the spot, not an rng."""
    wx, wy = f.world(lx, ly)
    key = "leaf_a" if int(abs(wx * 3.0 + wy * 7.0)) % 2 else "leaf_b"
    if key in REAL:
        f.mesh(label, MESH_PATHS[key], "leaf", lx, ly, zc, yaw=yaw, sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0)
        f.ell(label + "_core", "shrub", lx, ly, zc, rx * 0.7, ry * 0.7, rz * 0.7, yaw=yaw)
    else:
        f.ell(label, "leaf", lx, ly, zc, rx, ry, rz, yaw=yaw)


def stool(sf, z=0.0):
    """A bar stool facing local +x at yaw 0: the real SM_f9_stool_back kit mesh when it loads, else a built one."""
    if "stool" in REAL:   # SM_f9_stool_back: faces +x at yaw 0, pivot at the floor
        sf.mesh("stool_real", MESH_PATHS["stool"], None, 0.0, 0.0, z)
    else:
        sf.cyl("stool_base", "brass", 0.0, 0.0, z, z + 2.0, 21.0)
        sf.cyl("stool_stem", "steel", 0.0, 0.0, z + 2.0, z + 70.0, 2.5)
        sf.cyl("stool_ring", "steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0)
        sf.cyl("stool_seat", "cream", 0.0, 0.0, z + 70.0, z + 77.0, 19.0)
    bump("stools")


def lounge_set(f, lx, ly, yaw):
    """Two cream loveseats facing each other over a stone coffee table (frame at deck top)."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-170.0, 170.0):
        face = -1.0 if sy > 0.0 else 1.0     # back on the outside, seat toward the table
        for dx in (-80.0, 80.0):
            for dy in (-35.0, 35.0):
                sf.box("sofa_leg", "black", dx, sy + dy, 1.2, 9.0, 4.0, 4.0)
        sf.box("sofa_plinth", "black", 0.0, sy, 9.0, 14.0, 178.0, 82.0)
        sf.box("sofa_base", "cream", 0.0, sy, 14.0, 38.0, 200.0, 90.0)
        sf.box("sofa_back", "cream", face * 94.0, sy, 38.0, 98.0, 12.0, 90.0)
        for ex in (-1.0, 1.0):
            sf.box("sofa_arm", "cream", ex * 93.0, sy, 38.0, 64.0, 14.0, 90.0)
        for cx in (-46.0, 46.0):
            sf.box("sofa_cushion", "cream", cx, sy - face * 4.0, 38.0, 52.0, 84.0, 80.0)
        sf.box("sofa_pillow", "cream", face * 80.0, sy - 20.0, 52.0, 72.0, 10.0, 38.0, yaw=face * 10.0)
    sf.box("coffee_top", "table_top", 0.0, 0.0, 32.0, 36.0, 120.0, 60.0)
    sf.box("coffee_shelf", "black", 0.0, 0.0, 12.0, 16.0, 100.0, 44.0)
    for ex in (-48.0, 48.0):
        for ey in (-22.0, 22.0):
            sf.box("coffee_leg", "black", ex, ey, 1.2, 32.0, 4.0, 4.0)
    sf.box("coffee_book", "blade", -20.0, 8.0, 36.0, 39.0, 26.0, 20.0)
    sf.ell("coffee_bowl", "brass", 24.0, -6.0, 38.0, 12.0, 12.0, 4.0)
    bump("lounge sets")


def armchair(f, lx, ly, yaw, z0=0.0):
    cf = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-20.0, -20.0), (-20.0, 20.0), (20.0, 20.0), (20.0, -20.0)):
        cf.box("chair_leg", "black", dx, dy, 0.0, 7.0, 3.0, 3.0)
    cf.box("chair_plinth", "black", 0.0, 0.0, 7.0, 10.0, 50.0, 46.0)
    cf.box("chair_seat", "cream", 0.0, 0.0, 10.0, 38.0, 48.0, 52.0)
    cf.box("chair_cushion", "cream", 2.0, 0.0, 38.0, 48.0, 44.0, 46.0)
    cf.box("chair_back", "cream", -26.0, 0.0, 38.0, 92.0, 8.0, 52.0)
    cf.box("chair_back_cushion", "cream", -21.0, 0.0, 48.0, 86.0, 6.0, 42.0)
    for sy in (-25.0, 25.0):
        cf.box("chair_arm", "black", 0.0, sy, 34.0, 38.0, 56.0, 4.0)
        cf.box("chair_arm_post", "black", 24.0, sy, 7.0, 34.0, 4.0, 4.0)
    bump("armchairs")


def lounger(f, lx, ly, yaw):
    """A pool lounger: black frame and legs, cream pad, stepped reclining back (facing -x at yaw 0),
    a folded towel and a drink well."""
    lf = f.sub(lx, ly, yaw)
    for dx in (-70.0, 70.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 18.0, 5.0, 5.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 18.0, 26.0, 180.0, 62.0)
    lf.box("lounger_pad", "cream", 0.0, 0.0, 26.0, 40.0, 176.0, 58.0)
    for k, (x, z0, z1, sx) in enumerate(((58.0, 40.0, 60.0, 56.0), (66.0, 60.0, 78.0, 44.0),
                                        (74.0, 78.0, 94.0, 32.0))):
        lf.box("lounger_back", "black" if k == 0 else "cream", x, 0.0, z0, z1, 12.0, sx)
    lf.box("lounger_towel", "white", -30.0, 0.0, 40.0, 44.0, 54.0, 40.0)
    lf.cyl("lounger_drink", "glass", 70.0, 22.0, 40.0, 52.0, 3.5)
    bump("loungers")


def side_table(f, lx, ly, bucket=False):
    """A small round drinks table: brass stem and foot, stone top, a glass or an ice bucket with a bottle."""
    tf = f.sub(lx, ly, 0.0)
    tf.cyl("side_table_foot", "brass", 0.0, 0.0, 0.0, 4.0, 14.0)
    tf.cyl("side_table_stem", "brass", 0.0, 0.0, 4.0, 44.0, 2.5)
    tf.cyl("side_table_top", "table_top", 0.0, 0.0, 44.0, 48.0, 22.0)
    if bucket:
        tf.cyl("ice_bucket", "steel", 0.0, 0.0, 48.0, 70.0, 11.0)
        tf.cyl("ice", "white", 0.0, 0.0, 66.0, 70.0, 9.0)
        tf.cyl("ice_bottle", "bottle", 0.0, 0.0, 64.0, 98.0, 4.0)
    else:
        tf.cyl("side_glass", "glass", 7.0, 0.0, 48.0, 60.0, 3.5)
        tf.cyl("side_glass2", "glass", -5.0, 6.0, 48.0, 58.0, 3.2)
    bump("side tables")


def deck_light(f, lx, ly):
    """A recessed deck uplight: a brass ring with a warm glow lens, sitting on the paving."""
    f.cyl("deck_light_ring", "brass", lx, ly, 0.0, 1.6, 7.0)
    f.ell("deck_light", "glow", lx, ly, 1.8, 5.0, 5.0, 1.0)


def umbrella(f, lx, ly):
    """A cream market umbrella: steel pole, hub, eight pitched gores, brass finial."""
    uf = f.sub(lx, ly, 0.0)
    uf.cyl("umb_pole", "steel", 0.0, 0.0, 0.0, 250.0, 2.2)
    uf.cyl("umb_hub", "black", 0.0, 0.0, 228.0, 246.0, 8.0)
    for k in range(8):
        a = k * 45.0 + 22.5
        cx, cy = rel(0.0, 0.0, a, 80.0, 0.0)
        uf.boxc("umb_panel", "cream", cx, cy, 232.0, 150.0, 110.0, 2.0, yaw=a, pitch=-16.0)
    uf.cyl("umb_finial", "brass", 0.0, 0.0, 246.0, 262.0, 4.0)
    bump("umbrellas")


def bar_counter(f, lx, ly, yaw, length):
    """A lit bar counter running along local x: stone top, glazed front die with a warm glow strip and brass
    flutes, bracketed brass foot rail, glasses and a candle on top, stools tucked under the overhang."""
    bf = f.sub(lx, ly, yaw)
    hl = length / 2.0
    bf.box("bar_kick", "black", 0.0, 0.0, 0.0, 12.0, length - 20.0, 50.0)
    bf.box("bar_body", "counter", 0.0, 0.0, 12.0, 100.0, length, 60.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, 100.0, 108.0, length + 20.0, 80.0)
    bf.box("bar_glow", "glow", 0.0, 30.5, 24.0, 88.0, length - 40.0, 1.0)
    nfl = max(3, int(length / 60.0))
    for i in range(nfl):
        fx = -hl + 30.0 + (length - 60.0) * i / max(1, nfl - 1)
        bf.box("bar_flute", "brass", fx, 31.5, 12.0, 96.0, 6.0, 1.0)
    bf.rod("bar_rail", "brass", 0.0, 44.0, 24.0, length - 60.0, 1.8, pitch=90.0)
    nbr = max(2, int(length / 90.0))
    for i in range(nbr):
        bx = -hl + 45.0 + (length - 90.0) * i / max(1, nbr - 1)
        bf.rod("bar_rail_post", "brass", bx, 37.0, 24.0, 14.0, 1.2, roll=90.0)
    n = max(2, int(length / 130.0))
    for i in range(n):
        x = -hl + 65.0 + (length - 130.0) * i / max(1, n - 1)
        stool(bf.sub(x, 68.0, -90.0), 0.0)
    for i in range(3):
        x = -hl + 55.0 + (length - 110.0) * i / 2.0
        bf.cyl("bar_glass", "glass", x, 12.0, 108.0, 120.0, 3.5)
    bf.cyl("bar_bottle", "bottle", 10.0, -14.0, 108.0, 138.0, 4.0)
    bf.ell("bar_candle", "glow", -30.0, 12.0, 111.0, 5.0, 5.0, 3.0)
    bump("bars")


def back_bar(f, lx, ly, yaw, length):
    """A back bar running along local x: base cabinet, stone counter, dark panel, three glass shelves of lit
    bottles with glow strips, a warm glow top."""
    bf = f.sub(lx, ly, yaw)
    bf.box("back_cabinet", "black", 0.0, 0.0, 0.0, 90.0, length, 50.0)
    bf.box("back_counter", "table_top", 0.0, 0.0, 90.0, 96.0, length + 10.0, 56.0)
    bf.box("back_panel", "backbar", 0.0, -14.0, 96.0, 260.0, length, 18.0)
    bf.box("back_top", "glow", 0.0, -14.0, 260.0, 266.0, length, 20.0)
    for z in (130.0, 180.0, 230.0):
        bf.box("back_shelf", "glass", 0.0, -6.0, z, z + 2.5, length - 30.0, 26.0)
        bf.box("back_shelf_glow", "glow", 0.0, 6.5, z - 2.0, z - 0.5, length - 34.0, 1.0)
        n = max(3, int((length - 60.0) / 24.0))
        for i in range(n):
            x = -(n - 1) * 12.0 + i * 24.0
            h = 18.0 + ((i * 37) % 14)
            bf.box("back_bottle", "bottle", x, -6.0, z + 2.5, z + 2.5 + h, 6.0, 6.0)
    bump("back-bars")


def fire_pit(f, lx, ly):
    """A round stone fire bowl with a brass rim, dark coals and a scatter of warm embers, armchairs round it."""
    ff = f.sub(lx, ly, 0.0)
    ff.cyl("fire_bowl", "stone", 0.0, 0.0, 0.0, 44.0, 72.0)
    ff.cyl("fire_rim", "brass", 0.0, 0.0, 44.0, 47.0, 74.0)
    ff.cyl("fire_coals", "black", 0.0, 0.0, 47.0, 49.0, 60.0)
    for k in range(7):
        a = k * 51.0
        ex, ey = 15.0 * math.cos(math.radians(a)), 15.0 * math.sin(math.radians(a))
        ff.ell("fire_ember", "glow", ex * (0.4 + 0.1 * (k % 3)), ey * (0.4 + 0.1 * (k % 3)), 51.0, 5.0, 4.0, 2.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        armchair(ff, 170.0 * math.cos(math.radians(a)), 170.0 * math.sin(math.radians(a)), a + 180.0)
    bump("fire pits")


def planter_topiary(f, lx, ly, kind=0, size=1.0):
    """A carved stone planter (four walls, lip ring, visible soil) with clipped topiary: a leaf ball,
    a stepped cone or a two-ball standard."""
    pf = f.sub(lx, ly, 0.0)
    s = 80.0 * size
    rim = 72.0 * size
    if "round_planter" in REAL:   # SM_Lifex_RoundPlanter: foot z 0, top z 50, r 61 at scale 1
        pf.mesh("tree_pot", MESH_PATHS["round_planter"], None, 0.0, 0.0, 0.0,
                sx=s / 2.0 / 61.0, sy=s / 2.0 / 61.0, sz=rim / 50.0)
        pf.cyl("planter_soil", "soil", 0.0, 0.0, rim - 12.0, rim - 5.0, s / 2.0 - 5.0)
    else:
        pf.box("planter_base", "planter", 0.0, 0.0, 0.0, 10.0, s + 16.0, s + 16.0)
        wt = 7.0
        for sx in (-1.0, 1.0):
            pf.box("planter_wall", "planter", sx * (s / 2.0 - wt / 2.0), 0.0, 10.0, rim, wt, s)
            pf.box("planter_wall", "planter", 0.0, sx * (s / 2.0 - wt / 2.0), 10.0, rim, s - 2 * wt, wt)
        for sx in (-1.0, 1.0):
            pf.box("planter_lip", "planter", sx * (s / 2.0 + 2.0), 0.0, rim, rim + 6.0, 8.0, s + 12.0)
            pf.box("planter_lip", "planter", 0.0, sx * (s / 2.0 + 2.0), rim, rim + 6.0, s - 4.0, 8.0)
        pf.box("planter_soil", "soil", 0.0, 0.0, rim - 12.0, rim - 5.0, s - 2 * wt - 2.0, s - 2 * wt - 2.0)
    top = rim - 5.0
    if kind == 0:
        leaf_clump(pf, "topiary", 0.0, 0.0, top + 40.0 * size, 46.0 * size, 46.0 * size, 42.0 * size, yaw=0.0)
    elif kind == 1:
        for k in range(3):
            leaf_clump(pf, "topiary", 0.0, 0.0, top + (26.0 + k * 32.0) * size, (42.0 - k * 9.0) * size,
                       (42.0 - k * 9.0) * size, (26.0 - k * 4.0) * size, yaw=k * 30.0)
    else:
        pf.cyl("topiary_stem", "bark", 0.0, 0.0, top - 6.0, top + 74.0 * size, 3.0)
        leaf_clump(pf, "topiary", 0.0, 0.0, top + 44.0 * size, 32.0 * size, 32.0 * size, 32.0 * size, yaw=0.0)
        leaf_clump(pf, "topiary", 0.0, 0.0, top + 116.0 * size, 22.0 * size, 22.0 * size, 22.0 * size, yaw=20.0)
    bump("planters")


def lantern_post(f, lx, ly, h=420.0, lit=True):
    """A black lantern post: stepped base, pole, brass collar, glazed lantern with mullions, stacked cap."""
    lf = f.sub(lx, ly, 0.0)
    lf.cyl("lamp_base", "black", 0.0, 0.0, -2.0, 10.0, 18.0)
    lf.cyl("lamp_base2", "black", 0.0, 0.0, 10.0, 40.0, 12.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 38.0, h - 50.0, 5.5)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 52.0, h - 44.0, 8.0)
    lf.box("lamp_glass", "lantern", 0.0, 0.0, h - 44.0, h + 16.0, 26.0, 26.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lf.box("lamp_mullion", "black", sx * 13.0, sy * 13.0, h - 44.0, h + 16.0, 2.0, 2.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 30.0, 40.0, 40.0)
    lf.box("lamp_cap2", "black", 0.0, 0.0, h + 30.0, h + 40.0, 26.0, 26.0)
    lf.cyl("lamp_finial", "brass", 0.0, 0.0, h + 40.0, h + 48.0, 3.0)
    if lit:
        lf.light("lamp", 0.0, 0.0, h - 10.0, 700.0, 800.0)
    bump("lanterns")


def string_lights(pf, x0, x1, y, z, rows=1, sag_max=42.0):
    """Catenary bulb strings: the wire follows the sag as short segments, a drop and a warm bulb at each point."""
    for r in range(rows):
        yy = y - (r - (rows - 1) / 2.0) * 90.0
        n = max(4, int((x1 - x0) / 60.0))

        def zz(t):
            return z - sag_max * 4.0 * t * (1.0 - t)

        for i in range(n + 1):
            t = i / n
            xx = x0 + t * (x1 - x0)
            pf.cyl("fest_drop", "black", xx, yy, zz(t) - 6.0, zz(t), 1.0)
            pf.ell("fest_bulb", "bulb", xx, yy, zz(t) - 8.0, 3.4, 3.4, 4.4)
            bump("festoon bulbs")
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xa, xb = x0 + t0 * (x1 - x0), x0 + t1 * (x1 - x0)
            za, zb = zz(t0), zz(t1)
            pf.boxc("fest_wire", "black", (xa + xb) / 2.0, yy, (za + zb) / 2.0, math.hypot(xb - xa, zb - za) + 2.0,
                    1.0, 1.0, pitch=math.degrees(math.atan2(zb - za, xb - xa)))


def pergola(f, lx, ly, yaw, w, d, lights=True):
    """A black pergola: posts on stone feet, twin beams, side beams, slats and catenary string lights."""
    pf = f.sub(lx, ly, yaw)
    h = 320.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (w / 2.0 - 15.0), sy * (d / 2.0 - 15.0)
            pf.box("perg_foot", "stone", px, py, -2.0, 10.0, 40.0, 40.0)
            pf.box("perg_post", "black", px, py, 10.0, h, 14.0, 14.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "black", 0.0, sy * (d / 2.0 - 15.0), h, h + 16.0, w, 12.0)
    for sx in (-1.0, 1.0):
        pf.box("perg_side", "black", sx * (w / 2.0 - 15.0), 0.0, h, h + 12.0, 10.0, d - 42.0)
    n = max(3, int(w / 90.0))
    for i in range(n):
        x = -w / 2.0 + w * i / (n - 1)
        pf.box("perg_slat", "black", x, 0.0, h + 16.0, h + 21.0, 7.0, d)
    if lights:
        for sy in (-1.0, 1.0):
            string_lights(pf, -w / 2.0 + 15.0, w / 2.0 - 15.0, sy * (d / 2.0 - 15.0), h - 30.0)
        pf.light("pergola", 0.0, 0.0, h - 60.0, 900.0, 1100.0)
    bump("pergolas")


def name_sign(f, name, lx, ly, yaw=0.0):
    """A lit sign: brass posts on feet, black blade with a pale face plate, warm glow cap, invented name in
    warm letters 1 cm off the plate."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-1.0, 1.0):
        sf.cyl("sign_post", "brass", -8.0, sy * 90.0, 0.0, 300.0, 3.5)
        sf.cyl("sign_post_foot", "brass", -8.0, sy * 90.0, 0.0, 8.0, 8.0)
    sf.box("sign_blade", "blade", 0.0, 0.0, 170.0, 290.0, 8.0, 220.0)
    sf.box("sign_face", "white", 4.25, 0.0, 176.0, 284.0, 0.5, 208.0)
    sf.box("sign_cap", "glow", 0.0, 0.0, 290.0, 296.0, 10.0, 224.0)
    key = name.lower().replace(" ", "_")[:24]
    sf.text("sign_" + key, name, 5.5, 0.0, 230.0, 44.0, (255, 214, 170))
    bump("name signs")


def glass_rail(f, cx, cy, w, d, h=110.0):
    """A glass balustrade round a deck rectangle: steel shoe channels, glass panels, steel clamps, top rail,
    corner posts. Every piece stays on the deck."""
    for sy in (-1.0, 1.0):
        f.box("rail_shoe", "steel", cx, cy + sy * (d / 2.0 - 6.0), 0.0, 10.0, w - 12.0, 10.0)
        f.box("rail_glass", "glass", cx, cy + sy * (d / 2.0 - 4.0), 10.0, h, w - 16.0, 3.0)
        f.box("rail_top", "steel", cx, cy + sy * (d / 2.0 - 4.0), h, h + 6.0, w - 8.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box("rail_shoe", "steel", cx + sx * (w / 2.0 - 6.0), cy, 0.0, 10.0, 10.0, d - 12.0)
        f.box("rail_glass", "glass", cx + sx * (w / 2.0 - 4.0), cy, 10.0, h, 3.0, d - 16.0)
        f.box("rail_top", "steel", cx + sx * (w / 2.0 - 4.0), cy, h, h + 6.0, 8.0, d - 8.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("rail_post", "steel", cx + px * (w / 2.0 - 4.0), cy + py * (d / 2.0 - 4.0), 0.0, h + 6.0, 8.0, 8.0)
    nx = max(2, int(w / 120.0))
    for sx in (-1.0, 1.0):
        for i in range(nx):
            u = -w / 2.0 + (i + 0.5) * w / nx
            f.box("rail_clamp", "steel", cx + u, cy + sx * (d / 2.0 - 2.0), h - 32.0, h - 8.0, 5.0, 4.0)
    ny = max(2, int(d / 120.0))
    for sx in (-1.0, 1.0):
        for i in range(ny):
            u = -d / 2.0 + (i + 0.5) * d / ny
            f.box("rail_clamp", "steel", cx + sx * (w / 2.0 - 2.0), cy + u, h - 32.0, h - 8.0, 4.0, 5.0)
    bump("glass rails")


def pool_basin(f, bx, bw, bd):
    """An open infinity basin on the deck: perimeter walls, tiled inner faces, coping that butts at the
    corners, wet edge, a full glass overflow edge on the +x view side, submerged entry steps at the west end
    left clear of the water volume, a bench under the surface. The water is a real volume below the coping,
    never hidden inside a solid deck."""
    t = 26.0
    rim = 52.0
    water_z = 44.0
    f.box("basin_floor", "pool_floor", bx, 0.0, 0.0, 5.0, bw - 2 * t, bd - 2 * t)
    for sy in (-1.0, 1.0):
        f.box("basin_wall", "stone", bx, sy * (bd / 2.0 - t / 2.0), 0.0, rim, bw, t)
    f.box("basin_wall", "stone", bx - bw / 2.0 + t / 2.0, 0.0, 0.0, rim, t, bd - 2 * t)
    # tiled inner faces, 1 cm clear of the coping above and 1 cm off the floor
    for sy in (-1.0, 1.0):
        f.box("basin_tile", "pool_tile", bx, sy * (bd / 2.0 - t - 1.5), 5.0, rim - 1.0, bw - 2 * t, 3.0)
    f.box("basin_tile", "pool_tile", bx - bw / 2.0 + t + 1.5, 0.0, 5.0, rim - 1.0, 3.0, bd - 2 * t)
    # coping: 40 wide, sitting on the walls; the west end strip butts the long ones edge to edge. The +x side
    # is the glass overflow edge, so it has a brass spill lip instead of a coping strip.
    cw = 40.0
    for sy in (-1.0, 1.0):
        f.box("pool_coping", "white", bx, sy * (bd / 2.0 - cw / 2.0 + 2.0), rim, rim + 6.0, bw + 8.0, cw)
    f.box("pool_coping", "white", bx - bw / 2.0 + cw / 2.0 - 2.0, 0.0, rim, rim + 6.0, cw, bd - 2 * cw + 4.0)
    # entry steps at the west end (outside the water volume, so they show)
    for k in range(3):
        f.box("pool_step", "white", bx - bw / 2.0 + 80.0 + k * 90.0, 0.0, 0.0, 46.0 - k * 14.0, 90.0, bd - 120.0)
    # bench along the south wall, under the surface
    f.box("pool_bench", "white", bx, -bd / 2.0 + t + 50.0, 5.0, 26.0, bw - 200.0, 80.0)
    # water volume, from the steps to the glass, below the coping
    wx0 = bx - bw / 2.0 + t + 300.0
    wx1 = bx + bw / 2.0 - 10.0
    f.box("pool_water", "water", (wx0 + wx1) / 2.0, 0.0, 5.0, water_z, wx1 - wx0, bd - 2 * t - 6.0)
    f.box("wet_edge", "waterline", (wx0 + wx1) / 2.0, bd / 2.0 - t - 4.5, water_z, water_z + 1.5, wx1 - wx0, 3.0)
    f.box("wet_edge", "waterline", (wx0 + wx1) / 2.0, -bd / 2.0 + t + 4.5, water_z, water_z + 1.5, wx1 - wx0, 3.0)
    # the sill under the glass overflow edge, then the glass with posts and a brass spill rail
    gx = bx + bw / 2.0 - 5.0
    f.box("basin_sill", "stone", gx - 8.0, 0.0, 0.0, 5.0, 26.0, bd - 2 * t)
    f.box("infinity_glass", "glass", gx, 0.0, 5.0, water_z + 4.0, 3.0, bd - 2 * t)
    for i in range(9):
        y = -bd / 2.0 + t + (bd - 2 * t) * i / 8.0
        f.box("infinity_post", "steel", gx, y, 5.0, water_z + 4.0, 5.0, 5.0)
    f.box("infinity_rail", "brass", gx, 0.0, water_z + 4.0, rim, 8.0, bd - 2 * t + 4.0)
    # grab rail at the steps
    for sy in (-1.0, 1.0):
        f.cyl("pool_ladder", "brass", bx - bw / 2.0 + 40.0, sy * 40.0, 46.0, 74.0, 2.0)
    f.rod("pool_ladder", "brass", bx - bw / 2.0 + 40.0, 0.0, 74.0, 84.0, 2.0, roll=90.0)
    f.ell("pool_light", "glow_white", bx - bw / 2.0 + t + 4.0, 0.0, 28.0, 6.0, 6.0, 3.0)
    bump("pool basins")


def spa_basin(f, sx, sy):
    """A raised spa beside the pool: open basin (walls, tiled inner faces, coping that butts), a bench, a step,
    water below the coping and warm jet dots on the tile above the waterline."""
    t = 22.0
    rim = 58.0
    w, d = 380.0, 280.0
    water_z = 50.0
    f.box("spa_floor", "pool_floor", sx, sy, 0.0, 5.0, w - 2 * t, d - 2 * t)
    for dy in (-1.0, 1.0):
        f.box("spa_wall", "stone", sx, sy + dy * (d / 2.0 - t / 2.0), 0.0, rim, w, t)
    for dx in (-1.0, 1.0):
        f.box("spa_wall", "stone", sx + dx * (w / 2.0 - t / 2.0), sy, 0.0, rim, t, d - 2 * t)
    for dy in (-1.0, 1.0):
        f.box("spa_tile", "pool_tile", sx, sy + dy * (d / 2.0 - t - 1.5), 5.0, rim - 1.0, w - 2 * t, 3.0)
    for dx in (-1.0, 1.0):
        f.box("spa_tile", "pool_tile", sx + dx * (w / 2.0 - t - 1.5), sy, 5.0, rim - 1.0, 3.0, d - 2 * t)
    cw = 34.0
    for dy in (-1.0, 1.0):
        f.box("spa_coping", "white", sx, sy + dy * (d / 2.0 - cw / 2.0 + 2.0), rim, rim + 6.0, w + 8.0, cw)
    for dx in (-1.0, 1.0):
        f.box("spa_coping", "white", sx + dx * (w / 2.0 - cw / 2.0 + 2.0), sy, rim, rim + 6.0, cw, d - 2 * cw + 4.0)
    f.box("spa_bench", "white", sx, sy - d / 2.0 + t + 40.0, 5.0, 30.0, w - 140.0, 70.0)
    f.box("spa_step", "white", sx - w / 2.0 + 60.0, 20.0, 0.0, 24.0, 70.0, 80.0)
    f.box("spa_water", "water", sx, sy, 5.0, water_z, w - 2 * t - 2.0, d - 2 * t - 2.0)
    for i in range(4):
        u = -(w - 2 * t) / 2.0 + 30.0 + (w - 2 * t - 60.0) * i / 3.0
        f.ell("spa_jet", "jet", sx + u, sy + d / 2.0 - t - 3.5, water_z + 5.0, 3.0, 3.0, 2.0)
        f.ell("spa_jet", "jet", sx + u, sy - d / 2.0 + t + 3.5, water_z + 5.0, 3.0, 3.0, 2.0)
    f.box("spa_wet", "waterline", sx, sy + d / 2.0 - t - 3.5, water_z, water_z + 1.5, w - 2 * t, 3.0)
    f.box("spa_wet", "waterline", sx, sy - d / 2.0 + t + 3.5, water_z, water_z + 1.5, w - 2 * t, 3.0)
    f.ell("spa_light", "glow_white", sx + w / 2.0 - t - 6.0, sy, 30.0, 5.0, 5.0, 3.0)
    bump("spa basins")


# ------------------------------------------------------------------ the three modules (f: Frame at deck top)
def build_pool(f, name):
    """A rooftop infinity pool: stone deck, open 12 m x 6 m basin with stepped entry, submerged bench, tiled
    inner faces, wet edge, glass overflow edge on the view side, a raised spa, loungers and umbrellas, a
    pergola lounge corner, topiary, lanterns, a lit name sign and a glass balustrade."""
    deck(f, POOL_W, POOL_D)
    f = f.sub(0.0, 0.0, 0.0, z=DECK_T)
    bx, bw, bd = -300.0, 1200.0, 600.0
    pool_basin(f, bx, bw, bd)
    spa_basin(f, 520.0, -420.0)
    for i, y in enumerate((-420.0, -140.0, 140.0, 420.0)):
        lounger(f, 870.0, y, 180.0)
        if i in (0, 3):
            umbrella(f, 780.0, -280.0 if y < 0.0 else 280.0)
    pergola(f, -550.0, -500.0, 0.0, 560.0, 320.0)
    armchair(f, -640.0, -560.0, 0.0)
    armchair(f, -460.0, -560.0, 180.0)
    side_table(f, -550.0, -560.0)
    side_table(f, 870.0, -280.0, bucket=True)
    side_table(f, 870.0, 280.0)
    for xx in (-760.0, -380.0, 0.0, 380.0, 760.0):
        deck_light(f, xx, 660.0)
        deck_light(f, xx, -660.0)
    lounge_set(f, 250.0, 500.0, 90.0)
    planter_topiary(f, -880.0, 600.0, 1)
    planter_topiary(f, 880.0, 600.0, 0)
    planter_topiary(f, 880.0, -600.0, 2)
    lantern_post(f, -880.0, -620.0, lit=False)
    lantern_post(f, 300.0, -620.0)
    name_sign(f, name, 880.0, 0.0)
    f.light("pool", bx + 100.0, 0.0, 30.0, 400.0, 600.0, (190, 225, 255))
    glass_rail(f, 0.0, 0.0, POOL_W - 40.0, POOL_D - 40.0)
    bump("pools")


def build_lounge(f, name):
    """A sky lounge: pergola bar with back-bar and lit bottles, lounge set, gas fire pit with armchairs,
    planters, a lantern, glass rails and a lit name sign."""
    deck(f, LOUNGE_W, LOUNGE_D)
    f = f.sub(0.0, 0.0, 0.0, z=DECK_T)
    pergola(f, -200.0, 100.0, 0.0, 400.0, 320.0)
    bar_counter(f, -60.0, -100.0, 0.0, 420.0)
    back_bar(f, -60.0, -260.0, 0.0, 420.0)
    lounge_set(f, 250.0, 190.0, -90.0)
    fire_pit(f, 340.0, -150.0)
    planter_topiary(f, -430.0, 320.0, 2)
    planter_topiary(f, -430.0, -320.0, 0)
    lantern_post(f, 440.0, 330.0)
    name_sign(f, name, -430.0, 60.0)
    f.light("lounge", -60.0, 40.0, 280.0, 800.0, 1000.0)
    glass_rail(f, 0.0, 0.0, LOUNGE_W - 40.0, LOUNGE_D - 40.0)
    bump("sky lounges")


def build_helipad(f, name):
    """A rooftop helipad club: dark pad with a white ring, H and green edge lights, a canopy pavilion with a
    bar and lounge, a tapered windsock, glass windscreens, a lit AERIUM sign and a glass balustrade."""
    deck(f, HELI_W, HELI_D)
    f = f.sub(0.0, 0.0, 0.0, z=DECK_T)
    px = -380.0
    f.cyl("pad_disc", "deck_dark", px, 0.0, 0.0, 6.0, 520.0)
    for k in range(32):
        a = k * 11.25
        ex, ey = px + 500.0 * math.cos(math.radians(a)), 500.0 * math.sin(math.radians(a))
        f.boxc("pad_ring", "white", ex, ey, 6.75, 24.0, 94.0, 1.5, yaw=a)
    for sx in (-1.0, 1.0):
        f.box("pad_h", "white", px + sx * 38.0, 0.0, 6.0, 7.5, 18.0, 160.0)
    f.box("pad_h", "white", px, 0.0, 6.0, 7.5, 58.0, 18.0)
    for k in range(12):
        a = k * 30.0 + 15.0
        ex, ey = px + 545.0 * math.cos(math.radians(a)), 545.0 * math.sin(math.radians(a))
        f.cyl("pad_light_base", "black", ex, ey, 0.0, 8.0, 9.0)
        f.cyl("pad_light", "pad_green", ex, ey, 8.0, 20.0, 6.0)
    f.box("screen_glass", "glass", 200.0, 0.0, 0.0, 110.0, 3.0, 900.0)
    f.box("screen_rail", "brass", 200.0, 0.0, 110.0, 116.0, 6.0, 904.0)
    for i in range(7):
        y = -450.0 + i * 150.0
        f.box("screen_post", "steel", 200.0, y, 0.0, 110.0, 5.0, 5.0)
    vx = 620.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("pav_post", "black", vx + sx * 280.0, sy * 210.0, 0.0, 320.0, 14.0, 14.0)
            f.box("pav_post_foot", "stone", vx + sx * 280.0, sy * 210.0, -2.0, 6.0, 30.0, 30.0)
    f.box("pav_canopy", "black", vx, 0.0, 320.0, 342.0, 620.0, 460.0)
    f.box("pav_soffit", "glow", vx, 0.0, 318.0, 320.0, 560.0, 400.0)
    f.box("pav_fascia", "brass", vx, 0.0, 342.0, 346.0, 624.0, 464.0)
    bar_counter(f, vx - 180.0, -80.0, 0.0, 380.0)
    back_bar(f, vx - 180.0, -260.0, 0.0, 380.0)
    lounge_set(f, vx + 30.0, 90.0, -90.0)
    planter_topiary(f, 140.0, 330.0, 0)
    lantern_post(f, 950.0, -300.0)
    f.cyl("sock_pole", "steel", 240.0, -320.0, 0.0, 420.0, 3.5)
    f.cyl("sock_pole_foot", "black", 240.0, -320.0, 0.0, 6.0, 10.0)
    for i, (rr, ln) in enumerate(((10.0, 26.0), (8.0, 26.0), (6.0, 26.0))):
        f.rod("sock", "cream", 240.0, -320.0 - 13.0 - i * 26.0, 400.0, ln, rr, roll=90.0)
        f.rod("sock_ring", "brass", 240.0, -320.0 - i * 26.0, 400.0, 2.0, rr + 0.5, roll=90.0)
    name_sign(f, name, 950.0, 100.0)
    f.light("heli_bar", vx - 180.0, -80.0, 280.0, 800.0, 1000.0)
    f.light("heli_pad", px, 0.0, 120.0, 600.0, 1400.0, (210, 235, 255))
    glass_rail(f, 0.0, 0.0, HELI_W - 40.0, HELI_D - 40.0)
    bump("helipad clubs")


# ------------------------------------------------------------------ roof finding (the way city_rooftops finds roofs)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every mesh they own is hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_class(label):
    """The roof-slab part behind an Uptown actor label, or None. Batch actors are labelled
    <prefix><part>_<material>_<mesh>, so garage slabs read onorx_gar_slab_... and tower slabs tw_roof."""
    for prefix in ("onorx_", "upix_"):
        if label.startswith(prefix):
            rest = label[len(prefix):]
            if rest.startswith("gar_slab"):
                return "slab"
            if rest.startswith("tw_roof") or rest.startswith("club_roof") or rest.startswith("roof_roof"):
                return "roof"
    return None


def trace_top(x, y, world):
    """Highest hit under x, y, looking past HLOD stand-ins, hidden actors and our own pieces."""
    ignore = list(_IGN)
    for _ in range(10):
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
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        cls = actor.get_class().get_name()
        if "HLOD" in label or "HLOD" in cls or label.startswith(P):
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)
            continue
        return t[5].z, label
    return None, ""


def block_rect(name):
    col, row = name.split("-")
    x0, x1 = OP.ALL_COLS[col]
    y0, y1 = OP.ALL_ROWS[row]
    return x0, x1, y0, y1


def street_level(clear, x0, x1, y0, y1):
    """Median traced ground just outside the block line (sidewalks and streets); fallback is grid level.
    Uses the HLOD-skipping trace: clear.ground can sit on the World Partition HLOD proxy at z 0."""
    zs = []
    pts = []
    for i in range(3):
        t = (i + 0.5) / 3.0
        x = x0 + (x1 - x0) * t
        pts += [(x, y0 - 400.0), (x, y1 + 400.0)]
    for i in range(3):
        t = (i + 0.5) / 3.0
        y = y0 + (y1 - y0) * t
        pts += [(x0 - 400.0, y), (x1 + 400.0, y)]
    for x, y in pts:
        z, _lb = trace_top(x, y, clear.world)
        if z is not None:
            zs.append(z)
    if not zs:
        return -3800.0
    zs.sort()
    return zs[len(zs) // 2]


def agree(clear_world, cls, z, x, y):
    zz, lb = trace_top(x, y, clear_world)
    return zz is not None and abs(zz - z) <= 60.0 and roof_class(lb) == cls


def expand_rect(clear_world, cls, z, sx, sy):
    """Grow a roof rectangle from a seed while the traces agree; shrink 1 m off the edge furniture."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(12):
        nx = x1 + 200.0
        if agree(clear_world, cls, z, nx, (y0 + y1) / 2.0):
            x1 = nx
        else:
            break
    for _ in range(12):
        nx = x0 - 200.0
        if agree(clear_world, cls, z, nx, (y0 + y1) / 2.0):
            x0 = nx
        else:
            break
    for _ in range(12):
        ny = y1 + 200.0
        if agree(clear_world, cls, z, (x0 + x1) / 2.0, ny):
            y1 = ny
        else:
            break
    for _ in range(12):
        ny = y0 - 200.0
        if agree(clear_world, cls, z, (x0 + x1) / 2.0, ny):
            y0 = ny
        else:
            break
    good = total = 0
    x = x0 + 250.0
    while x <= x1 - 250.0 + 1.0:
        y = y0 + 250.0
        while y <= y1 - 250.0 + 1.0:
            total += 1
            if agree(clear_world, cls, z, x, y):
                good += 1
            y += 500.0
        x += 500.0
    if total and good / total < 0.66:
        return None
    return (x0 + INSET, x1 - INSET, y0 + INSET, y1 - INSET)


def find_roofs(clear):
    """Every flat free Uptown roof expanse: (class, z, rect, block). Towers self-exclude (their crowns break
    the flatness check); terraces never seed (too small for the lattice to trust)."""
    roofs = []
    blocks = DP.theme_blocks("uptown")
    log(f"{len(blocks)} Uptown blocks: {', '.join(blocks)}")
    for block in blocks:
        x0, x1, y0, y1 = block_rect(block)
        street = street_level(clear, x0, x1, y0, y1)
        y = y0 + 1500.0 + ROOF_STEP / 2.0
        while y < y1 - 1500.0:
            x = x0 + 1500.0 + ROOF_STEP / 2.0
            while x < x1 - 1500.0:
                z, lb = trace_top(x, y, clear.world)
                cls = roof_class(lb) if z is not None else None
                if cls is not None and z >= street + MIN_STREET_UP:
                    rect = expand_rect(clear.world, cls, z, x, y)
                    if rect is not None and rect[1] - rect[0] >= 800.0 and rect[3] - rect[2] >= 800.0:
                        if not any(r[0] == cls and abs(r[1] - z) <= 100.0 and
                                   r[2][0] < rect[1] and rect[0] < r[2][1] and
                                   r[2][2] < rect[3] and rect[2] < r[2][3] for r in roofs):
                            roofs.append((cls, z, rect, block))
                            log(f"roof on {block}: {cls} at z {z:.0f}, "
                                f"{rect[1] - rect[0]:.0f} x {rect[3] - rect[2]:.0f} cm")
                        else:
                            log(f"roof on {block}: {cls} at z {z:.0f} merges with a known roof")
                    elif rect is None:
                        log(f"skip ragged roof seed on {block} ({cls} at {x:.0f},{y:.0f},{z:.0f})")
                x += ROOF_STEP
            y += ROOF_STEP
    roofs.sort(key=lambda r: -(r[2][1] - r[2][0]) * (r[2][3] - r[2][2]))
    return roofs


# ------------------------------------------------------------------ placement
def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, core, ramp, mast or hatch within PLANT_KEEP of the box (low edge screens and rails
    are allowed closer). Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, PLANT_KEEP):
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if any(k in lb for k in ALLOW_NEAR):
            continue
        return lb
    return None


def roof_holds(world, cls, z, cx, cy, w, d):
    """The module footprint stands wholly on one flat roof: rim (inset 60) and interior all agree."""
    pts = []
    for ix in (-1.0, 0.0, 1.0):
        for iy in (-1.0, 0.0, 1.0):
            pts.append((cx + ix * (w / 2.0 - 60.0), cy + iy * (d / 2.0 - 60.0)))
    for lx, ly in pts:
        if not agree(world, cls, z, lx, ly):
            return False
    return True


def try_place(clear, b, world, roof, w, d, h, builder, name):
    """First-fit a module on its side inside the roof rect: flat-roof check, clearance, 4 m plant rule, claim."""
    cls, z, rect, block = roof
    x0, x1, y0, y1 = rect
    best = None
    cy = y0 + d / 2.0 + INSET
    while cy <= y1 - d / 2.0 - INSET + 1.0:
        cx = x0 + w / 2.0 + INSET
        while cx <= x1 - w / 2.0 - INSET + 1.0:
            if roof_holds(world, cls, z, cx, cy, w, d):
                if best is None:
                    best = (cx, cy)
                break
            cx += 200.0
        if best is not None:
            break
        cy += 200.0
    if best is None:
        log(f"skip '{name}': no flat {w:.0f}x{d:.0f} field on the {block} {cls} roof")
        SKIPPED.append(name)
        return False
    cx, cy = best
    bx0, bx1, by0, by1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    if not clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + h, margin=50.0, what=f"{name} on {block}"):
        SKIPPED.append(name)
        return False
    blocker = plant_blocked(clear, bx0, bx1, by0, by1, z, h)
    if blocker is not None:
        log(f"skip '{name}': roof plant within 4 m ({blocker})")
        SKIPPED.append(name)
        return False
    f = Frame(b, cx, cy, z)
    builder(f, name)
    clear.claim(bx0, bx1, by0, by1, z + 1.0, z + h)
    log(f"place '{name}' on the {block} {cls} roof at ({cx:.0f},{cy:.0f},{z:.0f})")
    bump("places")
    return True


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    load_real_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    roofs = find_roofs(clear)
    if not roofs:
        log("no flat Uptown roofs in the level (jobs 35/80 may not be run yet): nothing built")
        return
    slabs = [r for r in roofs if r[0] == "slab"]
    strips = [r for r in roofs if r[0] == "roof"]
    log(f"candidate roofs: {len(slabs)} garage slabs, {len(strips)} roof strips")

    b = Batch()
    pools = 0
    for i, name in enumerate(POOL_NAMES):
        if i >= len(slabs):
            break
        if try_place(clear, b, clear.world, slabs[i], POOL_W, POOL_D, POOL_H, build_pool, name + " Pool"):
            pools += 1
    if not slabs:
        log("no 15 m x 15 m garage roof free: no infinity pools (tower crowns cover the tower slabs)")
        SKIPPED.append("infinity pools (no qualifying roof)")
    lounges = 0
    targets = (slabs + strips) or roofs
    for i, name in enumerate(LOUNGE_NAMES):
        if i >= len(targets):
            break
        if try_place(clear, b, clear.world, targets[i], LOUNGE_W, LOUNGE_D, LOUNGE_H,
                     build_lounge, name + " Lounge"):
            lounges += 1
    heli = False
    for roof in roofs:      # the largest free roof that still holds a 20 m x 16 m pad
        if try_place(clear, b, clear.world, roof, HELI_W, HELI_D, HELI_H,
                     build_helipad, HELI_NAME + " Helipad Club"):
            heli = True
            break
    if not heli:
        SKIPPED.append("helipad club (no roof left with a free 20 m x 16 m field)")

    b.flush()
    log(f"pools: {pools}, sky lounges: {lounges}, helipad clubs: {1 if heli else 0}")
    log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
