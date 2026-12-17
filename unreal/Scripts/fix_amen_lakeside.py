"""amen_lakeside: Apartment amenities (add-only) for Lakeside lofts, ring 3 north (job 296).

SWARM.md job table, row 296, word for word:
"| 296 | `amen_lakeside` | Apartment amenities (add-only): Lakeside lofts: floating pool decks on the lake,
a slide off the boathouse into the water, a lakeside beach | `amlkx_` | `City/Amenities/Lakeside` | 191
(PC order) | open |"

Ryan (Dec 13, apartments, word for word): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water
parks (that the user can actually go on). all the ridiculous amenities of the top societies in the
world. And everything beautiful! LFG"

Governing rules (SWARM.md "Apartment amenities (290-299)" plus the hangout-layer rules they inherit):
additions only, destroy only the own prefix first, `city_clear.Clearance` before every piece, no
people, no real brands, invented names, logs, self-review passes, no final pass. Water that reads as
water (the city water material, stone edges, steps under the surface, sand sloping into the water,
never water hidden inside a solid deck). Rooftop-pool rules do not apply (nothing is built on a
roof here). For every slide, its centreline goes to `unreal/Content/Rides/<prefix><n>.json` and an
actor labelled `<prefix>ride_<n>` with the tag `WurkRide` stands at the top.

What it builds (label prefix amlkx_, folder City/Amenities/Lakeside; engine shapes plus the
project's existing kit meshes and materials only, nothing new, nothing hidden, nothing removed
except amlkx_* from a previous run):
on the lakes job 191 (`r3_lakeside.py`, prefix lakx_) actually put in the level, found at run time
by scanning lakx_ water instances (never guessed from the plan):
  1. floating pool decks on the lake: one per lake (up to two lakes). A floating deck platform with
     a pool basin, water, stone coping, underwater lights, glass rails, loungers, umbrellas, a
     cabana corner, pontoon floats under the corners, a buoy line marking the swim edge, a lit name
     board. Off-centre (the lake island is in the middle), clear of the overlooks, jets and trees.
  2. a slide off the boathouse into the water: a steel slide tower with a ladder on the dry side
     of the boathouse harbour, a bright red tube-flume curving over the harbour rim and splashing down
     in the harbour water, support piles, a foam patch at the exit. Its centreline is written to
     unreal/Content/Rides/amlkx_slide_1.json and amlkx_ride_1 (tagged WurkRide) stands at the top.
  3. a lakeside beach on the biggest lake: sand sloping from the promenade down into the water over
     the stone edge, a darker wet-sand band at the waterline, cabanas, loungers, umbrellas, palms,
     a lifeguard stand, a fire pit with seats, festoon lights, a lit name sign.
Every footprint is checked with city_clear.Clearance first (the thin lake water never blocks; the
stone rim and coping do, so the beach sand is the one deliberate overlap: it blankets the rim where
it enters the water, logged). A place that finds no clear water or shore logs why and is skipped.

Run in the live editor (PC session only, after job 191 r3_lakeside):
    py "Scripts/amen_lakeside.py"
Log: amen_lakeside.txt next to this script. Safe to re-run (destroys only amlkx_* first).

PHOTOREAL PASS 488 (Dec 13) note, kept at the top of the script: same prefix amlkx_, same folder,
same footprints and placements; no rng draw added or removed, so every seeded piece keeps its spot
(the old palm jitter draws are still made when the real palm mesh is used). What the pass fixed and
raised:
- Datum bugs: the lifeguard cabin glass sat half-embedded in the cabin wall (moved 1.5 cm out to sit
  on the face, with a real frame; logged below).
- Real meshes instead of engine cubes, where the project kit has one: palms are SM_ext_palm (the
  box-frond crown is the fallback). Every mesh is loaded before anything is destroyed and falls back
  to the old piece.
- Real thickness and detail, all attached to existing pieces: pool tile waterline band, coping drip
  edge, stainless pool ladder, slide flume joint sleeves, entry grab rails, tower cross-braces, post
  base plates, platform toe-boards, canopy fascia, pile base plates, cabana roof beams, drip fascia
  and curtain rails, lounger side rails and pillows, umbrella ribs and runners, framed lantern heads
  with glass and a warm core on the path lights, pole collars and base plates, sign panel frames and
  post caps, buoy caps, fire-pit steel liner.
- No browns, no people: bark is only on living palm trunks; nothing here is a person.
Model: Muse Spark 1.3 (job 296 author); photoreal pass 488 by the same family (Muse), flagged in the
hand-in: SWARM.md asks for a different family, the runner assigned it here.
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

P = "amlkx_"
FOLDER = "City/Amenities/Lakeside"
RIDES_DIR = os.path.join(os.path.dirname(HERE), "Content", "Rides")

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
RO = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"
PB = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed. Every path below was checked to exist under unreal/Content on this branch.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "marble": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "concrete": [PL + "M_PLZ_Concrete", RO + "M_Roof_Concrete"],
    "glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper"],
    "window_dim": [SF + "MI_SF_DimCurtain"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_Lantern"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "cool_glow": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pool_water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "sand_wet": [PL + "M_PLZ_StoneDark", PL + "M_PLZ_Concrete"],
    "jet": [PL + "M_PLZ_Jet"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PB + "MI_ParkX_Leaf_lime", PB + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "roof_dark": [RO + "M_Roof_Black", RO + "M_Roof_Metal"],
    "roof_metal": [RO + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "slide_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_perla"],
    "slide_blue": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_perla"],
    "slide_white": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
}

# Real meshes from the project kit, when they load (each has its built fallback). Every path was
# checked under unreal/Content on this branch. SM_ext_palm is 470 cm tall at scale 1 (street_life.py).
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
}
PALM_H = 470.0         # SM_ext_palm is this tall at scale 1

# Invented names only (never a real business).
DECK_NAMES = ["MERE DECK", "HERON DECK"]
SLIDE_NAME = "THE HERON PLUNGE"
BEACH_NAME = "STILLWATER BEACH"

# The Lakeside district on the ring 3 plan (outskirts_plan DISTRICTS_RING3, columns A-D rows N8-N9):
# x -52330..-7330, y 85500..106500. Discovered lakes outside it are ignored (never built on).
DISTRICT = (-52330.0, -7330.0, 85500.0, 106500.0)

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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for m_ in comp.get_materials():                                  # Map Check: ISM use on each base material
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        nm = 0
        for (label, key, mk), ts in sorted(self.qm.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            ism_actor(f"{label}_{key}_{mk}" if mk else f"{label}_{key}", MESH[key],
                      M[mk] if mk else None, ts, True)
            nm += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {nm} kit-mesh pieces in {len(self.qm)} actors; "
            f"{len(self.texts)} signs; {len(self.lights)} lights")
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def glass_rail(b, x0, y0, x1, y1, z, h=105.0):
    """A frameless glass balustrade with a steel cap and posts between two world points at height z."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 50.0:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ff = Frame(b, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z, yaw - 90.0)   # local y along the run
    ff.box("rail_glass", "glass", 0.0, 0.0, -2.0, h - 8.0, 1.5, ln)
    ff.box("rail_cap", "steel", 0.0, 0.0, h - 8.0, h, 4.0, ln + 2.0)
    n = max(2, int(ln / 120.0) + 1)
    for i in range(n):
        u = -ln / 2.0 + ln * i / (n - 1)
        ff.cyl("rail_post", "steel", 0.0, u, -2.0, h - 8.0, 2.5)


# ------------------------------------------------------------------ small parts (r3_resort's look)
def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot.
    The real SM_ext_palm mesh is used when it loaded; the built crown is the fallback. The rng draws are made
    in the same order either way, so seeded neighbours keep their spots."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = []
    for k in range(14):                         # drawn up front so the mesh path keeps the same rng stream
        da = rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        rl = rng.uniform(-12.0, 12.0)
        fronds.append((da, ln, p, p2, rl))
    if "palm" in MS:                            # real kit mesh, scaled to the asked height, turned by the draw
        s = max(0.6, h / PALM_H)
        x, y = f.world(lx, ly)
        f.b.mesh("palm_tree", "palm", x, y, f.oz + z0 - 2.0, yaw=(f.yaw + la) % 360.0, s=s)
        if uplight:
            f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
            if light:
                f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
        bump("palms")
        return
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
        a, ln, p, p2, rl = fronds[k][0] + k * 360.0 / n, fronds[k][1], fronds[k][2], fronds[k][3], fronds[k][4]
        l1, l2 = ln * 0.52, ln * 0.52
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


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A market umbrella: a steel pole on a weighted base, a runner, ribs under four sloping fabric panels."""
    f.box("umb_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 10.0, 46.0, 46.0)
    f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 250.0, 2.5)
    f.cyl("umb_runner", "dark_metal", lx, ly, z0 + 196.0, z0 + 210.0, 5.0)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
        rx, ry = rel(lx, ly, a, 66.0, 0.0)      # a rib under each panel, from the runner to the edge
        f.b.cyl("umb_rib", "steel", *f.world(rx, ry), f.oz + z0 + 234.0, 134.0, 1.5,
                f.yaw + a, -14.0, 0.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def lounger(f, lx, ly, z0, yaw, cushion="cushion"):
    """A poolside lounger: a low reclined chaise with a cushioned pad, side rails and a head pillow."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_pad", cushion, 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", cushion, -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    for sy in (-1.0, 1.0):                      # side rails under the pad, feet below them
        lf.box("lounger_rail", "dark_metal", 0.0, sy * 28.0, 32.0, 38.0, 170.0, 4.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "dark_metal", sx, sy, 0.0, 32.0, 5.0, 5.0)
    lf.box("lounger_pillow", cushion, -72.0, 0.0, 46.0, 58.0, 36.0, 44.0)
    bump("loungers")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, tied-back curtains, a cushioned
    daybed and a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("awning_cream", "cushion"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for by in (-100.0, 0.0, 100.0):             # roof beams under the canopy, and a drip fascia round its edge
        cf.box("cabana_beam", "white", 0.0, by, 250.0, 260.0, 296.0, 12.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_fascia", mk, sx * 152.0, 0.0, 258.0, 268.0, 4.0, 304.0)
        cf.box("cabana_fascia", mk, 0.0, sx * 152.0, 258.0, 268.0, 304.0, 4.0)
    for sx in (-1.0, 1.0):                      # curtain rails the tie-backs hang from
        cf.box("cabana_rail", "dark_metal", sx * 146.0, 0.0, 236.0, 240.0, 8.0, 290.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "cushion", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                       # tied back at the front
        cf.box("cabana_curtain", "cushion", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "cushion", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", mk, -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    bump("cabanas")


def lamp_post(f, lx, ly, z0, h=420.0, light=False):
    """A slim modern path light: a dark pole on a base plate with collars, a framed glass lantern with a warm
    core under a cap."""
    f.box("lamp_plate", "black", lx, ly, z0 - 2.0, z0 + 2.0, 46.0, 46.0)
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 14.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 12.0, z0 + h - 40.0, 5.5)
    f.cyl("lamp_collar", "steel", lx, ly, z0 + 14.0, z0 + 26.0, 7.5)
    f.cyl("lamp_collar", "steel", lx, ly, z0 + h - 62.0, z0 + h - 50.0, 7.5)
    f.box("lamp_arm", "black", lx + 18.0, ly, z0 + h - 44.0, z0 + h - 36.0, 46.0, 10.0)
    for sx in (-1.0, 1.0):                      # lantern frame: four corner posts, a glass box, a warm core, a cap
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "dark_metal", lx + 36.0 + sx * 17.0, ly + sy * 8.0,
                  z0 + h - 46.0, z0 + h - 34.0, 3.0, 3.0)
    f.box("lamp_glass", "glass", lx + 36.0, ly, z0 + h - 46.0, z0 + h - 34.0, 31.0, 13.0)
    f.box("lamp_core", "bulb_warm", lx + 36.0, ly, z0 + h - 44.0, z0 + h - 38.0, 24.0, 8.0)
    f.box("lamp_glow", "bulb_warm", lx + 36.0, ly, z0 + h - 47.5, z0 + h - 46.0, 30.0, 12.0)
    f.box("lamp_cap", "dark_metal", lx + 36.0, ly, z0 + h - 34.0, z0 + h - 30.0, 40.0, 22.0)
    if light:
        f.light("path_light", lx, ly, z0 + h - 60.0, 420.0, 700.0, (255, 210, 160))
    bump("lamps")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb_warm", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="cushion"):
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


# ------------------------------------------------------------------ run-time discovery (nothing guessed)
def scan_lakx():
    """One pass over the level: lake water ellipsoids, harbour-size pool water, dock decks, boathouse parts."""
    lakes, pools, docks, bh = [], [], [], []
    for a in ea.get_all_level_actors():
        try:
            lab = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not lab.startswith("lakx_"):
            continue
        if "bh_" in lab:
            try:
                p = a.get_actor_location()
                bh.append((p.x, p.y, p.z))
            except Exception:  # noqa: BLE001
                pass
        try:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                sm = c.static_mesh
                mesh = sm.get_name() if sm is not None else ""
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                    x, y, z = t.translation.x, t.translation.y, t.translation.z
                    sx, sy, sz = t.scale3d.x, t.scale3d.y, t.scale3d.z
                    yaw = t.rotation.rotator().yaw
                except Exception:  # noqa: BLE001
                    continue
                if "lake_water" in lab and "Sphere" in mesh:
                    lakes.append({"x": x, "y": y, "z": z + sz * 50.0, "rx": sx * 50.0, "ry": sy * 50.0,
                                  "label": lab})
                elif "pool_water" in lab and "Cube" in mesh:
                    pools.append({"x": x, "y": y, "z": z, "sx": sx * 100.0, "sy": sy * 100.0,
                                  "yaw": yaw, "label": lab})
                elif "dock_deck" in lab and "Cube" in mesh:
                    docks.append({"x": x, "y": y, "label": lab})
    return lakes, pools, docks, bh


def pick_lakes(lakes):
    """The big oval lakes job 191 builds (rx ~2720 cm), inside the Lakeside district, biggest first."""
    out = []
    for lk in lakes:
        if lk["rx"] < 2000.0 or lk["ry"] < 2000.0:
            continue
        if not (DISTRICT[0] < lk["x"] < DISTRICT[1] and DISTRICT[2] < lk["y"] < DISTRICT[3]):
            log(f"  lake at ({lk['x']:.0f}, {lk['y']:.0f}) is outside the Lakeside district: ignored")
            continue
        out.append(lk)
    seen = []
    for lk in sorted(out, key=lambda l: -l["rx"] * l["ry"]):
        if all(math.hypot(lk["x"] - s["x"], lk["y"] - s["y"]) > 4000.0 for s in seen):
            seen.append(lk)
    return seen


def pick_harbour(pools, docks, bh):
    """The boathouse harbour: the pool_water sheet nearest the boathouse parts, about 2200 x 4200 cm.
    The dock runs along the harbour's +y edge, so the dock side disambiguates the 180-degree yaw flip."""
    if not pools:
        return None
    if bh:
        bx = sum(p[0] for p in bh) / len(bh)
        by = sum(p[1] for p in bh) / len(bh)
        pools = sorted(pools, key=lambda p: math.hypot(p["x"] - bx, p["y"] - by))
    for p in pools:
        a, b = sorted((p["sx"], p["sy"]))
        if 1800.0 < a < 2600.0 and 3600.0 < b < 4800.0:
            hw = p["yaw"] if p["sx"] <= p["sy"] else p["yaw"] + 90.0
            for flip in (0.0, 180.0):
                dx, dy = rel(p["x"], p["y"], hw + flip, 1600.0, 2270.0)
                if any(math.hypot(dx - d["x"], dy - d["y"]) < 900.0 for d in docks):
                    return {"x": p["x"], "y": p["y"], "z": p["z"], "yaw": (hw + flip) % 360.0}
            return {"x": p["x"], "y": p["y"], "z": p["z"], "yaw": hw % 360.0}
    return None


# ------------------------------------------------------------------ 1. floating pool decks
DECK_W, DECK_D = 1800.0, 1100.0
DECK_TOP = 70.0        # deck top above the lake water


def build_float_deck(b, clear, rng, lake, idx, used_angles):
    """A floating pool deck on the lake, off-centre, with a pool, rails, loungers, a cabana and a buoy line."""
    cx, cy, wz = lake["x"], lake["y"], lake["z"]
    for ang in (80.0, 130.0, 180.0, 250.0, 300.0, 350.0, 20.0, 220.0):
        if any(abs((ang - u + 180.0) % 360.0 - 180.0) < 60.0 for u in used_angles):
            continue
        for rad in (1500.0, 1700.0, 1300.0):
            dx, dy = rel(0.0, 0.0, ang, rad, 0.0)
            px, py = cx + dx, cy + dy
            yaw = (ang + 90.0) % 360.0
            x0, x1, y0, y1 = rect_bounds(px, py, DECK_W + 400.0, DECK_D + 400.0, yaw)
            if clear.blocked_by(x0, x1, y0, y1, wz - 120.0, wz + 420.0, margin=30.0):
                continue
            gz = clear.ground(px, py)
            if gz is None or abs(gz - wz) > 60.0:
                continue            # not open water (an island, a deck, or no trace): try the next spot
            f = Frame(b, px, py, wz, yaw)
            # deck platform on four pontoon floats
            f.box("deck_slab", "stone_light", 0.0, 0.0, DECK_TOP - 24.0, DECK_TOP, DECK_W, DECK_D)
            f.box("deck_edge", "steel", 0.0, 0.0, DECK_TOP - 30.0, DECK_TOP - 24.0, DECK_W + 8.0, DECK_D + 8.0)
            for qx in (-1.0, 1.0):
                for qy in (-1.0, 1.0):
                    f.box("deck_float", "black", qx * (DECK_W / 2.0 - 120.0), qy * (DECK_D / 2.0 - 120.0),
                          -80.0, DECK_TOP - 20.0, 200.0, 200.0)
            # pool basin set into the deck: pale floor, water, coping ring with a drip edge,
            # a tile waterline band, underwater lights, a stainless ladder
            pcx = -300.0
            pw, pd = 900.0, 620.0
            f.box("pool_floor", "pool_floor", pcx, 0.0, DECK_TOP - 2.0, DECK_TOP + 2.0, pw, pd)
            f.box("pool_water", "pool_water", pcx, 0.0, DECK_TOP + 2.5, DECK_TOP + 8.0, pw - 12.0, pd - 12.0)
            for s in (-1.0, 1.0):
                f.box("pool_coping", "stone_white", pcx, s * (pd / 2.0 + 15.0), DECK_TOP - 1.0, DECK_TOP + 14.0,
                      pw + 60.0, 30.0)
                f.box("pool_coping", "stone_white", pcx + s * (pw / 2.0 + 15.0), 0.0, DECK_TOP - 1.0,
                      DECK_TOP + 14.0, 30.0, pd)
                f.box("pool_drip", "dark_metal", pcx, s * (pd / 2.0 + 29.0), DECK_TOP - 4.0, DECK_TOP,
                      pw + 64.0, 6.0)
                f.box("pool_drip", "dark_metal", pcx + s * (pw / 2.0 + 29.0), 0.0, DECK_TOP - 4.0, DECK_TOP,
                      6.0, pd + 64.0)
            for s in (-1.0, 1.0):               # tile band on the inner faces, straddling the waterline
                f.box("pool_tile", "pool_floor", pcx, s * (pd / 2.0 - 8.0), DECK_TOP + 4.0, DECK_TOP + 12.0,
                      pw - 12.0, 2.0)
            for s in (-1.0, 1.0):
                f.box("pool_tile", "pool_floor", pcx + s * (pw / 2.0 - 8.0), 0.0, DECK_TOP + 4.0,
                      DECK_TOP + 12.0, 2.0, pd - 12.0)
            for s in (-1.0, 1.0):               # ladder rails and treads at the pool's +x end, inside the basin
                f.cyl("pool_ladder_rail", "steel", pcx + pw / 2.0 - 60.0, s * 110.0,
                      DECK_TOP + 2.0, DECK_TOP + 64.0, 3.0)
            for tz in (14.0, 34.0, 54.0):
                f.rod("pool_ladder_tread", "steel", pcx + pw / 2.0 - 60.0, 0.0, DECK_TOP + tz, 220.0, 2.5,
                      roll=90.0)
            for k in range(3):
                ux = pcx - pw / 2.0 + 150.0 + k * 300.0
                f.cyl("pool_light", "cool_glow", ux, -pd / 2.0 + 10.0, DECK_TOP + 6.0, DECK_TOP + 7.4, 8.0)
                f.cyl("pool_light", "cool_glow", ux, pd / 2.0 - 10.0, DECK_TOP + 6.0, DECK_TOP + 7.4, 8.0)
            # rails round the deck, furniture, planting, light, name board
            x0l, y0l = -DECK_W / 2.0, -DECK_D / 2.0
            x1l, y1l = DECK_W / 2.0, DECK_D / 2.0
            glass_rail(b, *f.world(x0l, y0l), *f.world(x1l, y0l), wz + DECK_TOP)
            glass_rail(b, *f.world(x0l, y1l), *f.world(x1l, y1l), wz + DECK_TOP)
            glass_rail(b, *f.world(x0l, y0l), *f.world(x0l, y1l), wz + DECK_TOP)
            glass_rail(b, *f.world(x1l, y0l), *f.world(x1l, y1l), wz + DECK_TOP)
            lounger(f, 450.0, -300.0, DECK_TOP, 90.0)
            lounger(f, 450.0, -120.0, DECK_TOP, 90.0)
            lounger(f, 450.0, 60.0, DECK_TOP, 90.0)
            umbrella(f, 450.0, -210.0, DECK_TOP)
            umbrella(f, 450.0, -30.0, DECK_TOP)
            cabana(f, rng, 550.0, 300.0, DECK_TOP, 180.0)
            planter_bed(f, rng, 0.0, -480.0, DECK_TOP, 300.0, 70.0)
            planter_bed(f, rng, 0.0, 480.0, DECK_TOP, 300.0, 70.0)
            bollard(f, -DECK_W / 2.0 + 60.0, -DECK_D / 2.0 + 60.0, DECK_TOP)
            bollard(f, DECK_W / 2.0 - 60.0, DECK_D / 2.0 - 60.0, DECK_TOP)
            f.light("deck_light", 0.0, 0.0, DECK_TOP + 300.0, 700.0, 1500.0, (255, 220, 180))
            sf = f.sub(-DECK_W / 2.0 + 120.0, 0.0, 90.0, DECK_TOP)
            sf.box("deck_sign_post", "dark_metal", 0.0, 0.0, 0.0, 150.0, 8.0, 8.0)
            sf.box("deck_sign_cap", "steel", 0.0, 0.0, 150.0, 154.0, 14.0, 14.0)
            sf.box("deck_sign", "marble", 0.0, 0.0, 150.0, 200.0, 4.0, 220.0)
            for s in (-1.0, 1.0):               # panel frame, 2 cm proud of the marble
                sf.box("deck_sign_frame", "dark_metal", 0.0, s * 110.0, 146.0, 204.0, 8.0, 6.0)
            sf.box("deck_sign_frame", "dark_metal", 0.0, 0.0, 144.0, 150.0, 8.0, 226.0)
            sf.box("deck_sign_frame", "dark_metal", 0.0, 0.0, 200.0, 206.0, 8.0, 226.0)
            sf.text("deck_name", DECK_NAMES[idx % len(DECK_NAMES)], 4.0, 0.0, 175.0, 16.0, (240, 244, 248))
            # a buoy line marking the swim edge is added in world space after the merge
            clear.claim(x0, x1, y0, y1, wz - 120.0, wz + 420.0)
            log(f"floating deck '{DECK_NAMES[idx % len(DECK_NAMES)]}' at ({px:.0f}, {py:.0f}), "
                f"water {wz:.0f}, angle {ang:.0f}")
            used_angles.append(ang)
            return True, (px, py, yaw, wz)
    return False, None


def build_buoys(b, clear, lake, deck_spot):
    """A line of small floating buoys between the deck and the shore (world-space ellipsoids on the water)."""
    cx, cy, wz = lake["x"], lake["y"], lake["z"]
    px, py = deck_spot[0], deck_spot[1]
    a = math.degrees(math.atan2(py - cy, px - cx))
    n = 0
    for k in range(7):
        t = -60.0 + k * 20.0
        bx, by = rel(cx, cy, a, lake["rx"] - 500.0, (t / 60.0) * 900.0)
        if clear.blocked_by(bx - 40.0, bx + 40.0, by - 40.0, by + 40.0, wz - 30.0, wz + 60.0, margin=0.0):
            continue
        b.ell("buoy", "slide_red" if k % 2 else "slide_white", bx, by, wz + 8.0, 22.0, 22.0, 22.0)
        b.ell("buoy_cap", "dark_metal", bx, by, wz + 28.0, 8.0, 8.0, 8.0)
        n += 1
    bump("buoys", n)


# ------------------------------------------------------------------ 2. the boathouse slide
def build_slide(b, clear, rng, harbour):
    """A steel slide tower with a ladder beside the boathouse harbour and a bright tube-flume curving over
    the rim into the water. Writes the ride centreline json and tags the top actor WurkRide."""
    hx, hy, hw = harbour["x"], harbour["y"], harbour["yaw"]
    for (txl, tyl) in ((0.0, -2600.0), (900.0, -2600.0), (-900.0, -2600.0), (0.0, -2900.0)):
        tx, ty = rel(hx, hy, hw, txl, tyl)
        feet = [clear.ground(*rel(tx, ty, hw, dx, dy))
                for dx in (-400.0, 400.0) for dy in (-400.0, 400.0)] + [clear.ground(tx, ty)]
        if any(z is None for z in feet) or max(feet) - min(feet) > 150.0:
            continue                        # tower corners must stand on near-flat ground (the site plinth)
        gz = clear.ground(tx, ty)
        x0, x1, y0, y1 = rect_bounds(tx, ty, 1000.0, 1000.0, hw)
        if not clear.is_clear(x0, x1, y0, y1, gz - 60.0, gz + 1000.0, margin=20.0,
                              what=f"slide tower at ({txl:.0f}, {tyl:.0f})"):
            continue
        f = Frame(b, tx, ty, gz, hw)
        top = 640.0
        # tower: four posts on base plates, X-braced, platform with toe-boards, rails, canopy with fascia
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                f.box("slide_plate", "steel", sx * 240.0, sy * 240.0, 0.0, 6.0, 60.0, 60.0)
                f.box("slide_post", "dark_metal", sx * 240.0, sy * 240.0, 0.0, top, 24.0, 24.0)
        for s in (-1.0, 1.0):                   # cross-braces on all four faces, between z 40 and 360
            for r in (33.7, -33.7):
                f.boxc("slide_brace", "dark_metal", s * 240.0, 0.0, 200.0, 10.0, 590.0, 10.0, roll=r)
                f.boxc("slide_brace", "dark_metal", 0.0, s * 240.0, 200.0, 590.0, 10.0, 10.0, pitch=r)
        f.box("slide_platform", "steel", 0.0, 0.0, top, top + 18.0, 560.0, 560.0)
        for s in (-1.0, 1.0):                   # toe-boards round the platform edge
            f.box("slide_toe", "steel", 0.0, s * 276.0, top + 18.0, top + 38.0, 560.0, 8.0)
            f.box("slide_toe", "steel", s * 276.0, 0.0, top + 18.0, top + 38.0, 8.0, 560.0)
        glass_rail(b, *f.world(-280.0, -280.0), *f.world(280.0, -280.0), gz + top + 18.0)
        glass_rail(b, *f.world(-280.0, -280.0), *f.world(-280.0, 280.0), gz + top + 18.0)
        glass_rail(b, *f.world(280.0, -280.0), *f.world(280.0, 280.0), gz + top + 18.0)
        for sx in (-1.0, 1.0):
            f.box("slide_canopy_post", "steel", sx * 240.0, -240.0, top + 18.0, top + 300.0, 10.0, 10.0)
            f.box("slide_canopy_post", "steel", sx * 240.0, 240.0, top + 18.0, top + 300.0, 10.0, 10.0)
        f.box("slide_canopy", "awning_cream", 0.0, 0.0, top + 300.0, top + 312.0, 620.0, 620.0)
        for s in (-1.0, 1.0):                   # canopy drip fascia round the canopy edge
            f.box("slide_fascia", "awning_cream", 0.0, s * 312.0, top + 292.0, top + 312.0, 624.0, 4.0)
            f.box("slide_fascia", "awning_cream", s * 312.0, 0.0, top + 292.0, top + 312.0, 4.0, 624.0)
        for s in (-1.0, 1.0):                   # grab rails where riders step into the flume entry
            f.box("slide_grab", "steel", s * 100.0, 250.0, top + 18.0, top + 120.0, 8.0, 8.0)
        f.box("slide_grab", "steel", 0.0, 250.0, top + 112.0, top + 120.0, 208.0, 8.0)
        for s in (-1.0, 1.0):             # ladder rails and rungs on the -y face, up to the platform edge
            f.box("slide_ladder_rail", "steel", s * 30.0, -292.0, 0.0, top + 18.0, 8.0, 8.0)
        for k in range(9):
            f.box("slide_ladder_rung", "steel", 0.0, -292.0, 60.0 + k * 64.0, 68.0 + k * 64.0, 68.0, 6.0)
        f.text("slide_name", SLIDE_NAME, 0.0, -292.0, top + 240.0, 24.0, (255, 240, 210), yaw=180.0)
        f.light("slide_light", 0.0, 0.0, top + 280.0, 600.0, 1200.0)
        # flume: a smooth S-curve from the platform's +y edge out over the harbour water
        wz = clear.ground(hx, hy)
        if wz is None:
            log("  slide: no water trace at the harbour centre; tower kept, flume skipped")
            clear.claim(x0, x1, y0, y1, gz - 60.0, gz + 1000.0)
            return True
        y_start, y_end = 280.0, -1200.0 - tyl
        z_start, z_end = top + 60.0, (wz - gz) + 130.0
        nseg = 9
        pts = []
        for k in range(nseg + 1):
            t = k / nseg
            pts.append((100.0 * math.sin(t * math.pi),
                        y_start + (y_end - y_start) * t,
                        z_end + (z_start - z_end) * (1.0 - t) ** 1.6))
        mk = "slide_red"
        for k in range(nseg):
            (x0s, y0s, z0s), (x1s, y1s, z1s) = pts[k], pts[k + 1]
            mx, my, mz = (x0s + x1s) / 2.0, (y0s + y1s) / 2.0, (z0s + z1s) / 2.0
            run = math.hypot(x1s - x0s, y1s - y0s)
            seglen = math.hypot(run, z0s - z1s)
            yaw_seg = math.degrees(math.atan2(y1s - y0s, x1s - x0s))
            ang = math.degrees(math.atan2(z0s - z1s, run))
            sf = f.sub(mx, my, yaw_seg - hw, 0.0)
            sf.box("flume_floor", mk, 0.0, 0.0, mz - 8.0, mz + 4.0, seglen + 50.0, 150.0, pitch=-ang)
            for s in (-1.0, 1.0):
                sf.box("flume_wall", mk, 0.0, s * 79.0, mz - 8.0, mz + 62.0, seglen + 50.0, 8.0, pitch=-ang)
            sf.box("flume_lip", "slide_white", 0.0, 0.0, mz + 58.0, mz + 66.0, seglen + 50.0, 166.0, pitch=-ang)
            if k > 0:                           # a sleeve over the joint, 7 cm proud all round, pitched with the flume
                jf = f.sub(pts[k][0], pts[k][1], yaw_seg - hw, 0.0)
                jf.box("flume_rib", "slide_white", 0.0, 0.0, pts[k][2] - 10.0, pts[k][2] + 68.0,
                       30.0, 180.0, pitch=-ang)
            if k % 3 == 0:                        # support piles under every third joint, on base plates
                jx, jy = rel(tx, ty, hw, mx, my)
                gzp = clear.ground(jx, jy)
                if gzp is not None:
                    jxw, jyw = f.world(mx, my)
                    z0p, z1p = gzp - 60.0, gz + mz - 14.0
                    if z1p - z0p > 30.0:
                        b.box("flume_pile_plate", "steel", jxw, jyw, gzp - 3.0, gzp + 3.0, 44.0, 44.0)
                        b.cyl("flume_pile", "dark_metal", jxw, jyw, (z0p + z1p) / 2.0, z1p - z0p, 10.0)
        # splash foam where the flume meets the harbour water
        ex, ey = rel(tx, ty, hw, pts[-1][0], pts[-1][1])
        ex0, ey0 = f.world(pts[-1][0], pts[-1][1])
        b.ell("splash", "slide_white", ex0, ey0, wz + 4.0, 130.0, 90.0, 6.0)
        x0, x1, y0, y1 = rect_bounds(tx, ty, 1400.0, 3800.0, hw)
        clear.claim(x0, x1, y0, y1, gz - 60.0, gz + 1000.0)
        # ride file: the centreline the PC's ride system (job 290) will carry the player along
        top_w = f.world(pts[0][0], pts[0][1])
        ride = {"width": 150.0,
                "top": [top_w[0], top_w[1], gz + pts[0][2]],
                "exit": [ex, ey, wz + 130.0],
                "points": [[f.world(px, py)[0], f.world(px, py)[1], gz + pz] for (px, py, pz) in pts]}
        try:
            os.makedirs(RIDES_DIR, exist_ok=True)
            with open(os.path.join(RIDES_DIR, P.rstrip("_") + "_slide_1.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(ride, fh)
            log("ride file: Content/Rides/%s_slide_1.json (%d points)" % (P.rstrip("_"), len(pts)))
        except Exception as e:  # noqa: BLE001
            log(f"  ride file NOT written: {e}")
            SKIPPED.append("ride json")
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(top_w[0], top_w[1], gz + pts[0][2]))
        a.set_actor_label(P + "ride_1")
        a.set_folder_path(FOLDER)
        try:
            a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        except Exception as e:  # noqa: BLE001
            log(f"  WurkRide tag not set on {P}ride_1: {e}")
        bump("ride actors")
        log(f"slide '{SLIDE_NAME}' at ({tx:.0f}, {ty:.0f}): tower, stairs, {nseg}-piece flume, "
            f"splash at ({ex:.0f}, {ey:.0f})")
        return True
    return False


# ------------------------------------------------------------------ 3. the lakeside beach
def build_beach(b, clear, rng, lake, used_angles):
    """A sand beach sloping from the promenade into the lake: cabanas, loungers, umbrellas, palms,
    a lifeguard stand, a fire pit and festoon lights on the dry apron."""
    cx, cy = lake["x"], lake["y"]
    for ang in (180.0, 250.0, 300.0, 80.0, 130.0, 350.0, 20.0, 220.0):
        if any(abs((ang - u + 180.0) % 360.0 - 180.0) < 60.0 for u in used_angles):
            continue
        r_out = lake["rx"] + 1100.0
        ox, oy = cx + r_out * math.cos(math.radians(ang)), cy + r_out * math.sin(math.radians(ang))
        g0 = clear.ground(ox, oy)
        if g0 is None:
            continue
        wz = clear.ground(cx, cy)
        if wz is None or g0 < wz + 30.0:
            continue                        # apron must be dry land above the water
        x0, x1, y0, y1 = rect_bounds(ox, oy, 3400.0, 2400.0, ang)
        why = clear.blocked_by(x0, x1, y0, y1, wz - 120.0, g0 + 420.0, margin=20.0)
        if why is not None and not any(k in why for k in ("rim", "coping", "bed", "water", "pave")):
            log(f"skip beach at angle {ang:.0f}: blocked by {why}")
            continue
        f = Frame(b, ox, oy, g0, ang)       # local +x points back out to the promenade
        flat = []                             # the apron must be near-flat or furniture floats or sinks
        for (qx, qy) in ((100.0, -700.0), (100.0, 700.0), (1300.0, -700.0), (1300.0, 700.0), (-400.0, 0.0)):
            z = clear.ground(*f.world(qx, qy))
            if z is None:
                flat = []
                break
            flat.append(z)
        if not flat or max(flat) - min(flat) > 80.0:
            continue

        def gz_at(lx, ly):
            """Traced ground at a local spot, relative to the frame base (falls back to the frame base)."""
            z = clear.ground(*f.world(lx, ly))
            return (z - f.oz) if z is not None else 0.0

        yawrel = 180.0                      # slope pieces run along local x either way; keep them axis-aligned
        r_in = -(lake["rx"] + 800.0)        # radii from the lake centre; the slope runs out -> in
        for s in range(6):                  # six pitched slabs from the apron down into the water
            r0 = r_out + (r_in - r_out) * s / 6.0
            r1 = r_out + (r_in - r_out) * (s + 1) / 6.0
            lx0, lx1 = r0 - r_out, r1 - r_out
            z0 = g0 + (wz - 60.0 - g0) * s / 6.0 - f.oz
            z1 = g0 + (wz - 60.0 - g0) * (s + 1) / 6.0 - f.oz
            slope = math.degrees(math.atan2(z0 - z1, lx0 - lx1))
            f.box("beach_sand", "sand", (lx0 + lx1) / 2.0, 0.0, min(z0, z1) - 14.0, max(z0, z1) + 2.0,
                  abs(lx1 - lx0) + 60.0, 1500.0, yawrel, slope)
        t = (g0 - wz) / (g0 - wz + 60.0)    # where the slope crosses the waterline
        wet_r = (r_out + t * (r_in - r_out)) - r_out
        f.box("sand_wet", "sand_wet", wet_r, 0.0, wz - 14.0 - f.oz, wz - 6.0 - f.oz, 260.0, 1500.0)
        for ax in (-700.0, 0.0, 700.0):     # flat sand apron tiles behind the slope head
            az = clear.ground(*f.world(ax + 100.0, 0.0))
            if az is None:
                continue
            f.box("beach_apron", "sand", ax + 100.0, 0.0, az - 10.0 - f.oz, az + 2.0 - f.oz,
                  640.0, 1500.0)
        cabana(f, rng, 500.0, -480.0, gz_at(500.0, -480.0), 180.0)
        cabana(f, rng, 500.0, 480.0, gz_at(500.0, 480.0), 180.0)
        for i, ly in enumerate((-450.0, -250.0, 250.0, 450.0)):
            lounger(f, 950.0, ly, gz_at(950.0, ly), 180.0)
        umbrella(f, 950.0, -350.0, gz_at(950.0, -350.0))
        umbrella(f, 950.0, 350.0, gz_at(950.0, 350.0))
        for px, py in ((200.0, -900.0), (200.0, 900.0), (1100.0, 0.0)):
            palm(f, rng, px, py, gz_at(px, py), rng.uniform(650.0, 900.0), uplight=True, light=False)
        # lifeguard stand: legs, cabin with a glass front, roof
        lf = f.sub(100.0, 620.0, 90.0, gz_at(100.0, 620.0))
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                lf.box("guard_leg", "white", sx * 90.0, sy * 90.0, 0.0, 300.0, 12.0, 12.0)
        lf.box("guard_cabin", "white", 0.0, 0.0, 300.0, 470.0, 220.0, 220.0)
        lf.box("guard_glass", "glass", 111.5, 0.0, 330.0, 440.0, 2.0, 180.0)   # on the face, not inside the wall
        for s in (-1.0, 1.0):                   # glazing bars round the glass
            lf.box("guard_frame", "dark_metal", 111.5, s * 91.0, 328.0, 442.0, 4.0, 4.0)
        lf.box("guard_frame", "dark_metal", 111.5, 0.0, 326.0, 330.0, 4.0, 184.0)
        lf.box("guard_frame", "dark_metal", 111.5, 0.0, 440.0, 444.0, 4.0, 184.0)
        lf.box("guard_roof", "slide_red", 0.0, 0.0, 470.0, 486.0, 280.0, 280.0)
        log("  guard glass moved 1.5 cm out to sit on the cabin face, with glazing bars; "
            "LIFEGUARD sign set onto the cabin face above the glass; "
            "festoon poles moved in to the wire ends so the wire meets both pole tops")
        lf.text("guard_sign", "LIFEGUARD", 114.0, 0.0, 455.0, 14.0, (200, 30, 30), yaw=90.0)
        # fire pit with low stone seats
        fb = gz_at(700.0, 100.0)
        f.box("firepit_floor", "sand_wet", 700.0, 100.0, fb - 12.0, fb - 6.0, 500.0, 500.0)
        for k in range(10):
            a = k * 36.0
            f.box("firepit_ring", "stone", 700.0 + 110.0 * math.cos(math.radians(a)),
                  100.0 + 110.0 * math.sin(math.radians(a)), fb - 6.0, fb + 34.0, 70.0, 70.0, yaw=a)
            f.box("firepit_liner", "dark_metal", 700.0 + 93.0 * math.cos(math.radians(a)),
                  100.0 + 93.0 * math.sin(math.radians(a)), fb + 2.0, fb + 30.0, 40.0, 40.0, yaw=a)
        f.cyl("firepit_coals", "black", 700.0, 100.0, fb - 6.0, fb + 10.0, 80.0)
        f.cyl("firepit_glow", "bulb_warm", 700.0, 100.0, fb + 10.0, fb + 40.0, 45.0)
        f.light("firepit_light", 700.0, 100.0, fb + 120.0, 500.0, 800.0, (255, 170, 90))
        for k in range(3):
            a = 60.0 + k * 120.0
            f.box("firepit_seat", "stone_light", 700.0 + 260.0 * math.cos(math.radians(a)),
                  100.0 + 260.0 * math.sin(math.radians(a)), fb - 6.0, fb + 40.0, 120.0, 60.0, yaw=a + 90.0)
        # festoon lights between two poles over the seats (both poles share the lower base;
        # the higher foot is buried, so the wire meets both pole tops; poles stand at the wire ends)
        pbn, pbs = gz_at(200.0, -600.0), gz_at(200.0, 600.0)
        pb = min(pbn, pbs)
        for s in (-1.0, 1.0):
            f.cyl("festoon_pole", "dark_metal", 200.0, s * 600.0, pb - 100.0, pb + 430.0, 6.0)
        for k in range(5):                       # wire runs pole to pole, meeting both pole tops
            u = -480.0 + k * 240.0
            sag = 60.0 * (1.0 - ((u / 600.0) ** 2))
            f.rod("festoon_wire", "wire", 200.0, u, pb + 430.0 - sag, 240.0, 1.5, roll=90.0)
        for k in range(6):
            u = -600.0 + k * 240.0
            sag = 60.0 * (1.0 - ((u / 600.0) ** 2))
            f.box("festoon_bulb", "bulb_warm", 200.0, u, pb + 430.0 - sag - 14.0, pb + 430.0 - sag - 6.0,
                  8.0, 8.0)
        lamp_post(f, -200.0, -800.0, gz_at(-200.0, -800.0), light=True)
        sf = f.sub(100.0, -950.0, 90.0, gz_at(100.0, -950.0))
        for sy in (-1.0, 1.0):
            sf.box("beach_sign_post", "dark_metal", 0.0, sy * 90.0, 0.0, 260.0, 10.0, 10.0)
            sf.box("beach_sign_cap", "steel", 0.0, sy * 90.0, 260.0, 264.0, 16.0, 16.0)
        sf.box("beach_sign", "marble", 0.0, 0.0, 260.0, 310.0, 6.0, 220.0)
        for s in (-1.0, 1.0):                   # panel frame, 2 cm proud of the marble
            sf.box("beach_sign_frame", "dark_metal", 0.0, s * 110.0, 256.0, 314.0, 10.0, 6.0)
        sf.box("beach_sign_frame", "dark_metal", 0.0, 0.0, 254.0, 260.0, 10.0, 226.0)
        sf.box("beach_sign_frame", "dark_metal", 0.0, 0.0, 310.0, 316.0, 10.0, 226.0)
        sf.text("beach_name", BEACH_NAME, 6.0, 0.0, 285.0, 26.0, (250, 244, 232), yaw=90.0)
        sf.light("beach_sign_light", 30.0, 0.0, 330.0, 300.0, 600.0)
        clear.claim(x0, x1, y0, y1, wz - 120.0, g0 + 420.0)
        log(f"beach '{BEACH_NAME}' on the lake at angle {ang:.0f}: sand into the water, cabanas, "
            f"loungers, lifeguard, fire pit, ground {g0:.0f}, water {wz:.0f}")
        used_angles.append(ang)
        return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # kit meshes fall back to the built pieces, so a missing mesh never stops the run
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    lakes, pools, docks, bh = scan_lakx()
    log(f"scan: {len(lakes)} lake_water sheets, {len(pools)} pool_water sheets, "
        f"{len(docks)} dock decks, {len(bh)} boathouse parts")
    lakes = pick_lakes(lakes)
    log(f"lakes in the district: {len(lakes)}" + (", centres " + ", ".join(
        f"({l['x']:.0f}, {l['y']:.0f})" for l in lakes) if lakes else ""))
    harbour = pick_harbour(pools, docks, bh)
    if harbour is not None:
        log(f"harbour at ({harbour['x']:.0f}, {harbour['y']:.0f}), yaw {harbour['yaw']:.0f}")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    if not lakes:
        SKIPPED.append("no lakes found: r3_lakeside may not have run yet")
    used = []
    for idx, lake in enumerate(lakes[:2]):
        rng = random.Random(4000 + idx)
        local = Batch()
        try:
            ok, spot = build_float_deck(local, clear, rng, lake, idx, used)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED floating deck on lake {idx}, nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"floating deck {idx} (error)")
            continue
        if ok:
            try:
                build_buoys(local, clear, lake, spot)
            except Exception as e:  # noqa: BLE001
                log(f"  buoys skipped on lake {idx}: {e}")
            batch.merge(local)
            bump("floating decks")
        else:
            SKIPPED.append(f"floating deck {idx} (no clear water)")
    if harbour is None:
        SKIPPED.append("slide (no boathouse harbour found)")
    else:
        rng = random.Random(2960)
        local = Batch()
        try:
            if build_slide(local, clear, rng, harbour):
                batch.merge(local)
                bump("slides")
            else:
                SKIPPED.append("slide (no clear tower spot)")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED slide, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append("slide (error)")
    if lakes:
        rng = random.Random(2961)
        local = Batch()
        try:
            if build_beach(local, clear, rng, max(lakes, key=lambda l: l["rx"] * l["ry"]), used):
                batch.merge(local)
                bump("beaches")
            else:
                SKIPPED.append("beach (no clear shore)")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED beach, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append("beach (error)")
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
