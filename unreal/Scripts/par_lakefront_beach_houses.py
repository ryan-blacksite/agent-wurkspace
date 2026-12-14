"""par_lakefront_beach_houses (SWARM.md job 1105, label prefix plbhx_, folder City/Paradise/BeachHouses):
Lakefront beach houses: Chicago-style beach houses with rooftop decks, volleyball and a grill bar.

SWARM.md job 1105 row, word for word: "Lakefront beach houses: Chicago-style beach houses with
rooftop decks, volleyball and a grill bar | plbhx_ | City/Paradise/BeachHouses |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing rules: additions only (SWARM.md / RULES.md city build-out rules). Destroy only plbhx_*
actors from a previous run of this script. Every footprint is checked with city_clear.Clearance
before anything is built in it and claimed after, heights come from traces (clear.ground crossed
checked against a labelled trace), nothing existing is moved, hidden, re-materialled or deleted.
Existing materials only, first choice first, every path checked under unreal/Content/ on this
branch; a missing one stops the run before anything is destroyed. Invented names, no people, no
real brands, no browns on furniture. Never build on Ryan's tower or inside another job's
footprint: skip and log instead. All repeated parts are instanced (one ISM actor per part +
material, the beach_resort/amen_lakeside Batch pattern); no engine-cube actors are spawned one
by one and no generated meshes are built. No save, delete or shell calls in the script.

What it builds (found at run time, nothing guessed in advance): on each big oval lake job 191
(r3_lakeside.py, prefix lakx_) actually put in the level inside the Lakeside district
(ring 3 north, A-D x N8-N9: x -52330..-7330, y 85500..106500), up to five Chicago-style lakefront
beach houses in a row along one shore, each:
  - two storeys on a stone plinth that follows the traced ground: brick piers and full-height
    glass bays facing the water (some bays warm-lit), white render sides and back with real
    windows, a landward back door with a flat canopy, grey slab bands between floors;
  - a flat roof used as a deck: paver deck, frameless glass balustrade on the water edge under a
    pergola with loungers and an umbrella, a stair bulkhead with its own door, planters with
    shrubs and a festoon along the front rail;
  - a lake terrace on a podium at the water side: paver deck, glass rails, an outdoor grill,
    a round dining table with four chairs, two loungers and an umbrella, planters and lanterns;
  - a sand apron sloping from the terrace toward the water where the traced ground stays dry.
Between the houses, on their own sand beds found by the same shore search:
  - one full beach-volleyball court per lake row (landed boundary tapes, padded posts, a net
    with cords and antennae, spare balls in a crate, team benches, two floodlight poles and a
    lit "BEACH VOLLEYBALL" board);
  - one shared grill-bar pavilion per lake row ("THE BREAKWALL GRILL"): a fluted counter with
    stools and a brass foot rail, a back bar with three lit bottle shelves, a slatted canopy on
    stone posts with hanging lanterns, kegs, an ice chest and festoon lights.
A candidate spot is accepted only when every traced point under it is dry land well above the
lake water (never water, a road, a roof or furniture), level enough for its plinth, and clear
per city_clear at full building height. A shore that finds nothing is logged and skipped; a lake
with no lakx_ water in the level (job 191 not run yet) builds nothing and says so.

Safety: the only actors ever destroyed are plbhx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing is
hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_lakefront_beach_houses.py"
Log: par_lakefront_beach_houses.txt next to this script. Safe to re-run (destroys only plbhx_* first).
Model: Muse Ember 1.1 Free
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

P = "plbhx_"
FOLDER = "City/Paradise/BeachHouses"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
RO = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
PB = "/Game/Bay/ParkDetail/"
BY = "/Game/Bay/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "sand": [BY + "M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_dark": [PL + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "grey": [PL + "M_PLZ_Stone", PL + "M_PLZ_Concrete"],
    "brick": [BY + "MI_Bay_Brick", PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pave_light": [BY + "MI_Bay_PaveLight", PL + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [BY + "MI_Bay_DarkGlass", SF + "MI_SF_Glass"],
    "glass_rail": [SF + "MI_SF_Glass", BY + "MI_Bay_GlassTeal"],
    "glass_teal": [BY + "MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "int_dark": [SF + "MI_SF_IntDark", PL + "M_PLZ_DarkMetal"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "paint_white": [TR + "M_Traf_Paint_white", PL + "M_PLZ_White"],
    "paint_red": [TR + "M_Traf_Paint_red", LX + "M_Lifex_AwningRed"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "roof_grey": [RO + "M_Roof_Grey", PL + "M_PLZ_Concrete"],
    "roof_dark": [RO + "M_Roof_Black", RO + "M_Roof_Metal"],
}

# The Lakeside district on the ring 3 plan (outskirts_plan DISTRICTS_RING3, columns A-D rows
# N8-N9), the same rectangle amen_lakeside.py uses: x -52330..-7330, y 85500..106500.
DISTRICT = (-52330.0, -7330.0, 85500.0, 106500.0)
DISTRICT_PAD = 3000.0     # a house centre may sit this far outside the district edge

BAR_NAME = "THE BREAKWALL GRILL"
COURT_NAME = "BEACH VOLLEYBALL"

LOG = []
COUNT = {}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

_world = [None]
_own_ignore = [None]      # plbhx_ actors to ignore in traces; refreshed after every flush


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
_ism_n = [0]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    _ism_n[0] += 1
    a.set_actor_label(P + f"{label}_{_ism_n[0]}")   # first: a failure below still leaves a plbhx_ actor
    a.set_folder_path(FOLDER)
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
    comp.add_instances(transforms, False, True)
    return a


def refresh_ignore():
    """The plbhx_ actors traces must ignore (our own builds), so a later search never lands on them."""
    _own_ignore[0] = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "tape",
             "antenna", "bottle", "towel", "glass", "int_dark")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. Each structure builds into its own Batch, merged only
    when its spot checks out, so a failed structure leaves nothing behind."""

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
        refresh_ignore()
        return n


_tn = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
    _tn[0] += 1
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"text_{label}_{_tn[0]}")
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    _tn[0] += 1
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
    a.set_actor_label(P + f"light_{label}_{_tn[0]}")
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, braces, legs)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        """yaw 0 faces local +lx, 90 faces local +ly, 180 faces local -lx (the facade normal)."""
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


# ------------------------------------------------------------------ traces and dry-land test
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "dirt", "grass")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)


def trace_down(x, y):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins and our
    own plbhx_ actors; (None, '') on no hit."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_own_ignore[0] or [])
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_actor_label().startswith(P):
            ignore.append(actor)
            continue
        return t[5].z, actor.get_actor_label() if actor is not None else ""
    return None, ""


def dry_z(x, y, wz, min_above):
    """The traced ground z at (x, y) when it is dry land min_above cm over the lake water,
    else None. The label must name a trusted ground surface (never water/road/roof/furniture),
    mirroring par_beach_volleyball's sand-bed test; landscape counts as dry."""
    z, label = trace_down(x, y)
    if z is None or z <= wz + min_above:
        return None
    if label == "landscape":
        return z
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return None
    if not any(w in low for w in GROUND_WORDS):
        return None
    return z


def grid_zs(clear, cx, cy, yaw, lx0, lx1, ly0, ly1, nx, ny, wz, min_above):
    """Dry ground heights on an nx x ny grid over a rotated local rectangle, or None (logged by
    the caller) when any point is wet, unnamed, or disagrees with clear.ground by over 80 cm."""
    zs = []
    for i in range(nx):
        lx = lx0 if nx == 1 else lx0 + (lx1 - lx0) * i / (nx - 1)
        for j in range(ny):
            ly = ly0 if ny == 1 else ly0 + (ly1 - ly0) * j / (ny - 1)
            x, y = rel(cx, cy, yaw, lx, ly)
            z = dry_z(x, y, wz, min_above)
            if z is None:
                return None
            zs.append(z)
    return zs


# ------------------------------------------------------------------ lake discovery (nothing guessed)
def scan_lakes():
    """Lake water ellipsoids job 191 built: lakx_ instances on the Sphere mesh labelled lake_water."""
    lakes = []
    for a in ea.get_all_level_actors():
        try:
            lab = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not lab.startswith("lakx_") or "lake_water" not in lab:
            continue
        try:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                sm = c.static_mesh
                if sm is None or "Sphere" not in sm.get_name():
                    continue
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                except Exception:  # noqa: BLE001
                    continue
                lakes.append({"x": t.translation.x, "y": t.translation.y,
                              "z": t.translation.z + t.scale3d.z * 50.0,
                              "rx": t.scale3d.x * 50.0, "ry": t.scale3d.y * 50.0,
                              "label": lab})
    return lakes


def pick_lakes(lakes):
    """The big oval lakes (rx ~2720 cm) inside the Lakeside district, biggest first, de-duplicated."""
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


def shore_point(lake, ang_deg, backoff):
    """A point backoff cm outside the lake rim at parametric angle ang_deg, plus the yaw facing
    the lake centre ('to_lake') and the shore-tangent yaw ('along')."""
    a = math.radians(ang_deg)
    px = lake["x"] + lake["rx"] * math.cos(a)
    py = lake["y"] + lake["ry"] * math.sin(a)
    dx, dy = px - lake["x"], py - lake["y"]
    n = math.hypot(dx, dy) or 1.0
    x, y = px + dx / n * backoff, py + dy / n * backoff
    to_lake = math.degrees(math.atan2(lake["y"] - y, lake["x"] - x))
    tx, ty = -lake["rx"] * math.sin(a), lake["ry"] * math.cos(a)
    along = math.degrees(math.atan2(ty, tx))
    return x, y, to_lake, along


def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, what):
    """Stone steps from a plinth edge (centre at local edge_lx, edge_ly, running outward along
    out_lx/out_ly, `width` wide across) down to the traced ground, when the plinth stands more
    than 25 cm proud there. Treads 34 cm, risers up to 17 cm. Returns the tread count (or 0)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the plinth, none built")
        return 0
    drop = f.oz - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 24 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for stone steps, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    px, py = -out_ly, out_lx      # across direction in local coords
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top; last riser lands on the ground
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)     # local z of this tread's top (deck top is 0)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):       # cheek walls
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, f.oz)
    bump("step flights")
    return n


# ------------------------------------------------------------------ small furniture
def festoon(f, p0, p1, sag=50.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and warm bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def glass_rail_line(f, lx0, ly0, lx1, ly1, zb, h=100.0):
    """A frameless glass balustrade along a frame line: black base shoe, glass, slim top rail."""
    mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
    ln = math.hypot(lx1 - lx0, ly1 - ly0)
    if ln < 10.0:
        return
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    f.boxc("rail_shoe", "black", mx, my, zb + 4.0, ln, 8.0, 8.0, yaw=yaw)
    f.boxc("rail_glass", "glass_rail", mx, my, zb + 8.0 + (h - 8.0) / 2.0, ln, 2.4, h - 12.0, yaw=yaw)
    f.boxc("rail_top", "dark_metal", mx, my, zb + h - 2.0, ln, 6.0, 4.0, yaw=yaw)
    bump("rail runs")


def lamp_post(f, lx, ly, z0, light=False):
    """A slim modern path light: a dark pole on a base plate, a lit head with a glowing underside."""
    h = 420.0
    f.cyl("lamp_base", "black", lx, ly, z0 - 14.0, z0 + 14.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 12.0, z0 + h - 40.0, 5.5)
    f.box("lamp_arm", "black", lx + 18.0, ly, z0 + h - 44.0, z0 + h - 36.0, 46.0, 10.0)
    f.box("lamp_head", "dark_metal", lx + 36.0, ly, z0 + h - 46.0, z0 + h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "warm_glow", lx + 36.0, ly, z0 + h - 47.4, z0 + h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, z0 + h - 60.0, 400.0, 900.0, (255, 210, 160))
    bump("lamps")


def stool(f, lx, ly, z0, seat_mk="cushion"):
    """A round bar stool: disc foot, steel stem, cushioned seat."""
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 4.0, 26.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 4.0, z0 + 68.0, 3.0)
    f.cyl("stool_seat", seat_mk, lx, ly, z0 + 68.0, z0 + 76.0, 33.0)
    bump("stools")


def lounger(f, lx, ly, z0, facing=0.0, cushion="cushion"):
    """A sun lounger facing `facing` degrees in the frame plane (0 = +lx): steel frame, fabric pad, raised back."""
    g = f.sub(lx, ly, yaw=facing, z=z0)
    for sx in (-28.0, 28.0):
        for sy in (-26.0, 26.0):
            g.box("lounger_leg", "steel", sx, sy, 9.0, 18.0, 4.0, 4.0)
    g.box("lounger_frame", "steel", 0.0, 0.0, 18.0, 21.0, 160.0, 60.0)
    g.box("lounger_pad", cushion, 0.0, 0.0, 21.0, 31.0, 156.0, 56.0)
    g.boxc("lounger_back", cushion, -62.0, 0.0, 48.0, 44.0, 56.0, 10.0, pitch=-24.0)
    g.boxc("lounger_backframe", "steel", -66.0, 0.0, 46.0, 46.0, 58.0, 3.0, pitch=-24.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk="cushion"):
    """A market umbrella: a steel pole, a fabric cone, a rim band and a finial."""
    f.cyl("umb_base", "stone_white", lx, ly, z0, z0 + 10.0, 42.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 235.0, 3.2)
    f.cone("umb_top", mk, lx, ly, z0 + 243.0, z0 + 288.0, 120.0)
    f.cyl("umb_rim", "fabric_navy", lx, ly, z0 + 220.0, z0 + 226.0, 119.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 288.0, z0 + 300.0, 3.0)
    bump("umbrellas")


def dining_chair(f, lx, ly, z0, facing):
    """A simple dining chair facing `facing` degrees in the frame plane (0 = +lx)."""
    g = f.sub(lx, ly, yaw=facing, z=z0)
    g.boxc("chair_seat", "black", 0.0, 0.0, 46.0, 44.0, 44.0, 5.0)
    g.boxc("chair_pad", "cushion", 0.0, 0.0, 50.0, 40.0, 40.0, 3.0)
    g.boxc("chair_back", "black", -20.0, 0.0, 72.0, 5.0, 44.0, 48.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            g.box("chair_leg", "steel", sx, sy, 0.0, 44.0, 4.0, 4.0)
    bump("dining chairs")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter with clipped shrubs (length along local lx)."""
    f.box("bed_wall", "stone", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
    bump("planter beds")


def bench(f, lx, ly, z0, facing):
    """A stone bench 190 long facing `facing` degrees in the frame plane (0 = +lx)."""
    bf = f.sub(lx, ly, yaw=facing, z=z0)
    bf.box("bench_seat", "stone_white", 0.0, 0.0, 42.0, 48.0, 48.0, 190.0)
    bf.box("bench_back", "stone_white", -24.0, 0.0, 48.0, 92.0, 5.0, 190.0)
    for a in (-15.0, 15.0):
        for bb in (-75.0, 75.0):
            bf.box("bench_leg", "dark_metal", a, bb, 0.0, 42.0, 6.0, 6.0)
    bump("benches")


# ------------------------------------------------------------------ the beach house
HW, HD = 650.0, 550.0          # house body half width (ly) / half depth (lx); front is +lx
TERR_D = 420.0                 # terrace depth in front of the body
GF_H = 340.0                   # ground floor height
UF_H = 320.0                   # upper floor height
SLAB_T = 30.0                  # slab band thickness
ROOF_Z = GF_H + SLAB_T + UF_H + SLAB_T    # 720: roof slab top
ROOF_DECK_Z = ROOF_Z + 6.0                # paver deck top on the roof


def _window(f, axis, face, sgn, c, half, z0, z1, lit_p, rng):
    """A punched window: glass 1.5 cm proud of the wall, a black frame round it, a grey sill."""
    rr = rng.random()
    gm = "warm_glow" if rr < lit_p else "glass"
    gk = "win_warm" if rr < lit_p else "win_glass"
    if axis == "x":     # face at ly = face (sgn ±1), centres along lx
        p0, p1 = face + sgn * -3.0, face + sgn * 1.5
        f.box(gk, gm, c, (p0 + p1) / 2.0, z0, z1, 2 * half, abs(p1 - p0))
        f.box("frame", "dark_metal", c, face + sgn * 1.5, z1, z1 + 5.0, 2 * half + 10.0, 5.0)
        f.box("frame", "dark_metal", c, face + sgn * 1.5, z0 - 5.0, z0, 2 * half + 10.0, 5.0)
        f.box("frame", "dark_metal", c - half - 2.5, face + sgn * 1.5, z0, z1, 5.0, 5.0)
        f.box("frame", "dark_metal", c + half + 2.5, face + sgn * 1.5, z0, z1, 5.0, 5.0)
        f.box("sill", "grey", c, face + sgn * 3.0, z0 - 9.0, z0 - 5.0, 2 * half + 20.0, 8.0)
    else:               # face at lx = face, centres along ly
        p0, p1 = face + sgn * -3.0, face + sgn * 1.5
        f.box(gk, gm, (p0 + p1) / 2.0, c, z0, z1, abs(p1 - p0), 2 * half)
        f.box("frame", "dark_metal", face + sgn * 1.5, c, z1, z1 + 5.0, 5.0, 2 * half + 10.0)
        f.box("frame", "dark_metal", face + sgn * 1.5, c, z0 - 5.0, z0, 5.0, 2 * half + 10.0)
        f.box("frame", "dark_metal", face + sgn * 1.5, c - half - 2.5, z0, z1, 5.0, 5.0)
        f.box("frame", "dark_metal", face + sgn * 1.5, c + half + 2.5, z0, z1, 5.0, 5.0)
        f.box("sill", "grey", face + sgn * 3.0, c, z0 - 9.0, z0 - 5.0, 8.0, 2 * half + 20.0)
    bump("windows")


def _glass_front(f, z0, z1, pier_mk, rng):
    """The lake-facing front between z0..z1: brick (or render) piers at the corners and centre,
    dark (some warm-lit) glass bays between black mullions, transom and sill/head rails."""
    face = HD                       # front wall plane, +lx side
    for (a, b) in ((-HW, -HW + 90.0), (-55.0, 55.0), (HW - 90.0, HW)):
        f.box("front_pier", pier_mk, face - 11.0, (a + b) / 2.0, z0, z1, 22.0, b - a)
    for (a, b) in ((-HW + 90.0, -55.0), (55.0, HW - 90.0)):
        mid = (a + b) / 2.0
        rr = rng.random()
        gm = "warm_glow" if rr < 0.30 else "glass"
        gk = "win_warm" if rr < 0.30 else "win_glass"
        f.box(gk, gm, face - 14.0, mid, z0 + 30.0, z1 - 20.0, 6.0, b - a - 12.0)
        f.box("frame", "dark_metal", face - 8.0, mid, z0 + 225.0, z0 + 237.0, 10.0, b - a)
        f.box("frame", "dark_metal", face - 8.0, mid, z0, z0 + 12.0, 10.0, b - a)
        f.box("frame", "dark_metal", face - 8.0, mid, z1 - 12.0, z1, 10.0, b - a)
        for ly in (a + 5.0, mid, b - 5.0):
            f.box("frame", "dark_metal", face - 8.0, ly, z0, z1, 12.0, 10.0)
    bump("glass fronts")


def build_house(clear, spot, lake, rng, tag):
    """One two-storey beach house with rooftop deck and lake terrace, on its own Batch.
    Frame: +lx toward the lake, z 0 = floor (top of plinth). Returns the Batch."""
    b = Batch()
    F, mn = spot["F"], spot["mn"]
    f = Frame(b, spot["x"], spot["y"], F, spot["yaw"])
    zb = mn - 60.0 - F              # plinth bottom in local z (buried under the lowest ground)
    # plinth (body + terrace footprint, centred TERR_D/2 toward the lake) + floor slab band
    f.box("plinth", "stone_dark", TERR_D / 2.0, 0.0, zb, 0.0, 2 * HD + TERR_D + 70.0, 2 * HW + 70.0)
    f.box("slab0", "grey", 0.0, 0.0, 0.0, SLAB_T, 2 * HD + 40.0, 2 * HW + 40.0)
    # ground floor: back + side walls (white render), glass front (brick piers)
    f.box("wall_white", "white", -HD + 11.0, 0.0, 0.0, GF_H, 22.0, 2 * HW)
    for sgn in (-1.0, 1.0):
        f.box("wall_white", "white", 0.0, sgn * (HW - 11.0), 0.0, GF_H, 2 * HD - 22.0, 22.0)
    f.box("int_dark", "int_dark", HD - 80.0, 0.0, 2.0, GF_H - 2.0, 50.0, 2 * HW - 40.0)
    _glass_front(f, 0.0, GF_H, "brick", rng)
    # slab band 1
    f.box("slab", "grey", 0.0, 0.0, GF_H, GF_H + SLAB_T, 2 * HD + 40.0, 2 * HW + 40.0)
    # upper floor: same plan, render piers
    uz0 = GF_H + SLAB_T
    f.box("wall_white", "white", -HD + 11.0, 0.0, uz0, uz0 + UF_H, 22.0, 2 * HW)
    for sgn in (-1.0, 1.0):
        f.box("wall_white", "white", 0.0, sgn * (HW - 11.0), uz0, uz0 + UF_H, 2 * HD - 22.0, 22.0)
    f.box("int_dark", "int_dark", HD - 80.0, 0.0, uz0 + 2.0, uz0 + UF_H - 2.0, 50.0, 2 * HW - 40.0)
    _glass_front(f, uz0, uz0 + UF_H, "white", rng)
    # side + back windows, both floors
    for zz0, zz1 in ((100.0, 270.0), (uz0 + 100.0, uz0 + 270.0)):
        for sgn in (-1.0, 1.0):
            for c in (-330.0, 180.0):
                _window(f, "x", sgn * HW, sgn, c, 55.0, zz0, zz1, 0.22, rng)
        for c in (150.0, 430.0):
            _window(f, "y", HD, 1.0, c, 60.0, zz0, zz1, 0.22, rng)
    # back door with frame, canopy and a warm wall lamp (landward face, -lx)
    dc = -280.0
    f.box("door", "dark_metal", -HD - 2.0, dc, 0.0, 230.0, 5.0, 100.0)
    f.box("frame", "dark_metal", -HD - 3.0, dc, 230.0, 236.0, 7.0, 112.0)
    f.box("win_glass", "glass", -HD - 4.0, dc, 150.0, 205.0, 3.0, 60.0)
    f.box("canopy", "white", -HD - 52.0, dc, 252.0, 264.0, 105.0, 220.0)
    f.box("lamp_glow", "warm_glow", -HD - 4.0, dc + 76.0, 190.0, 220.0, 4.0, 12.0)
    bump("back doors")
    # steps down from the back door to the traced ground behind the house
    step_flight(clear, f, -HD - 35.0, dc, -1.0, 0.0, 160.0, f"house {tag} back steps")
    # roof slab, parapets, glass balustrade on the water edge, paver deck
    f.box("roof_slab", "grey", 0.0, 0.0, ROOF_Z - SLAB_T, ROOF_Z, 2 * HD + 40.0, 2 * HW + 40.0)
    for sgn in (-1.0, 1.0):     # side parapets with steel coping
        f.box("parapet", "white", 0.0, sgn * (HW - 7.0), ROOF_Z, ROOF_Z + 52.0, 2 * HD, 14.0)
        f.box("coping", "steel", 0.0, sgn * (HW - 7.0), ROOF_Z + 52.0, ROOF_Z + 56.0, 2 * HD + 4.0, 18.0)
    f.box("parapet", "white", -HD + 7.0, 0.0, ROOF_Z, ROOF_Z + 52.0, 14.0, 2 * HW)   # back parapet
    f.box("coping", "steel", -HD + 7.0, 0.0, ROOF_Z + 52.0, ROOF_Z + 56.0, 18.0, 2 * HW + 4.0)
    for k in range(4):          # roof paver deck, segmented with joints, inside the parapets
        f.box("roof_pavers", "pavers", -412.5 + 275.0 * k, 0.0, ROOF_Z, ROOF_DECK_Z, 269.0, 2 * HW - 28.0)
    glass_rail_line(f, HD - 14.0, -HW + 14.0, HD - 14.0, HW - 14.0, ROOF_DECK_Z, h=100.0)
    # pergola over two loungers at the back-left of the roof
    pg = f.sub(-330.0, 350.0)
    for px in (-170.0, 170.0):
        for py in (-200.0, 200.0):
            pg.box("pergola_post", "dark_metal", px, py, ROOF_DECK_Z, ROOF_DECK_Z + 230.0, 10.0, 10.0)
    for py in (-200.0, 200.0):
        pg.box("pergola_beam", "dark_metal", 0.0, py, ROOF_DECK_Z + 218.0, ROOF_DECK_Z + 230.0, 360.0, 12.0)
    for k in range(6):
        pg.box("pergola_slat", "dark_metal", -155.0 + 62.0 * k, 0.0, ROOF_DECK_Z + 230.0, ROOF_DECK_Z + 238.0, 12.0, 420.0)
    lounger(pg, -60.0, -100.0, ROOF_DECK_Z, facing=0.0)
    lounger(pg, -60.0, 100.0, ROOF_DECK_Z, facing=0.0, cushion="awning_teal")
    umbrella(f, -80.0, 350.0, ROOF_DECK_Z, mk="awning_cream")
    f.cyl("side_table_top", "stone_white", -80.0, 350.0, ROOF_DECK_Z + 44.0, ROOF_DECK_Z + 47.0, 24.0)
    bump("roof pergolas")
    # stair bulkhead rising from the back-right of the roof, with its own door
    f.box("bulkhead", "white", -HD + 175.0, -450.0, ROOF_DECK_Z, ROOF_DECK_Z + 234.0, 350.0, 300.0)
    f.box("bulkhead_cap", "dark_metal", -HD + 175.0, -450.0, ROOF_DECK_Z + 234.0, ROOF_DECK_Z + 244.0, 370.0, 320.0)
    f.box("bulkhead_door", "dark_metal", -HD + 175.0, -450.0 + 153.0, ROOF_DECK_Z, ROOF_DECK_Z + 210.0, 90.0, 6.0)
    f.box("win_glass", "glass", HD - 30.0, -450.0, ROOF_DECK_Z + 120.0, ROOF_DECK_Z + 190.0, 6.0, 120.0)
    bump("stair bulkheads")
    # roof planter front-right + festoon along the glass rail + one roof light
    planter_bed(f, rng, 380.0, -460.0, ROOF_DECK_Z, 260.0, 110.0)
    for sgn in (-1.0, 1.0):
        f.cyl("festoon_post", "black", HD - 40.0, sgn * (HW - 60.0), ROOF_DECK_Z, ROOF_DECK_Z + 210.0, 4.0)
    festoon(f, (HD - 40.0, -(HW - 60.0), ROOF_DECK_Z + 205.0), (HD - 40.0, HW - 60.0, ROOF_DECK_Z + 205.0), sag=45.0)
    f.light("roof_light", 0.0, 0.0, ROOF_DECK_Z + 260.0, 500.0, 1400.0)
    # lake terrace: podium, paver deck, glass rails, grill, dining, loungers, planters, lanterns
    tz0, tz1 = -30.0, -5.0
    f.box("terrace_podium", "white", HD + TERR_D / 2.0, 0.0, zb, tz0, TERR_D, 2 * HW)
    for k in range(3):
        f.box("terrace_paver", "pavers", HD + 70.0 + 140.0 * k, 0.0, tz0, tz1, 134.0, 2 * HW - 6.0)
    glass_rail_line(f, HD + TERR_D - 16.0, -HW + 16.0, HD + TERR_D - 16.0, HW - 16.0, tz1, h=100.0)
    glass_rail_line(f, HD + 170.0, HW - 16.0, HD + TERR_D - 16.0, HW - 16.0, tz1, h=100.0)
    glass_rail_line(f, HD + TERR_D - 16.0, -HW + 16.0, HD + 170.0, -HW + 16.0, tz1, h=100.0)
    # outdoor grill at the terrace rail
    gx, gy = HD + 250.0, -360.0
    f.cyl("grill_bowl", "black", gx, gy, tz1 + 38.0, tz1 + 62.0, 34.0)
    f.ell("grill_lid", "dark_metal", gx, gy, tz1 + 70.0, 35.0, 35.0, 18.0)
    f.rod("grill_handle", "steel", gx, gy, tz1 + 92.0, 44.0, 3.0, roll=90.0)
    f.cyl("grill_stack", "dark_metal", gx, gy, tz1 + 78.0, tz1 + 104.0, 5.0)
    for a in (30.0, 150.0, 270.0):
        lx, ly = rel(gx, gy, a, 26.0, 0.0)
        f.bar("grill_leg", "steel", gx, gy, tz1 + 40.0, lx, ly, tz1, 3.5)
    f.box("grill_shelf", "steel", gx - 55.0, gy, tz1 + 52.0, tz1 + 56.0, 40.0, 80.0)
    bump("grills")
    # round dining table with four chairs
    dx, dy = HD + 200.0, 160.0
    f.cyl("dining_top", "table_top", dx, dy, tz1 + 68.0, tz1 + 72.0, 58.0)
    f.cyl("dining_stem", "black", dx, dy, tz1 + 3.0, tz1 + 68.0, 5.0)
    f.cyl("dining_foot", "black", dx, dy, tz1, tz1 + 3.0, 34.0)
    for ca in (0.0, 90.0, 180.0, 270.0):
        cx, cy = rel(dx, dy, ca, 92.0, 0.0)
        dining_chair(f, cx, cy, tz1, facing=ca + 180.0)
    bump("dining sets")
    lounger(f, HD + 330.0, 400.0, tz1, facing=0.0)
    lounger(f, HD + 330.0, 540.0, tz1, facing=0.0, cushion="awning_red")
    umbrella(f, HD + 330.0, 470.0, tz1, mk="awning_teal")
    planter_bed(f, rng, HD + 90.0, -HW + 110.0, tz1, 200.0, 110.0)
    planter_bed(f, rng, HD + 90.0, HW - 110.0, tz1, 200.0, 110.0)
    for sgn in (-1.0, 1.0):
        f.cyl("terrace_lant_post", "black", HD + TERR_D - 60.0, sgn * (HW - 70.0), tz1, tz1 + 210.0, 4.0)
        f.ell("terrace_lant", "bulb_warm", HD + TERR_D - 60.0, sgn * (HW - 70.0), tz1 + 222.0, 10.0, 10.0, 14.0)
    f.light("terrace_light", HD + 210.0, 0.0, tz1 + 250.0, 450.0, 1200.0)
    # path lamps at the landward corners, each standing on its own traced ground
    for ly in (-HW + 90.0, HW - 90.0):
        wx, wy = f.world(-HD - 160.0, ly)
        gz2, _lab = trace_down(wx, wy)
        lamp_post(f, -HD - 160.0, ly, (gz2 - F) if gz2 is not None else (mn - F))
    # sand apron stepping from the terrace toward the water where the ground stays dry
    wz = lake["z"]
    for col_ly in (-460.0, 0.0, 460.0):
        for k in range(4):
            clx = HD + TERR_D + 24.0 + 100.0 + 200.0 * k
            wx, wy = f.world(clx, col_ly)
            gz = dry_z(wx, wy, wz, 12.0)
            if gz is None:
                break
            top = gz + 18.0 - F
            f.box("apron_sand", "sand", clx, col_ly, top - 58.0, top, 194.0, 440.0)
            bump("apron sand slabs")
    bump("beach houses")
    return b


# ------------------------------------------------------------------ volleyball court
NET_TOP = 224.0


def _ball(f, lx, ly, zc):
    f.ell("ball", "white", lx, ly, zc, 11.5, 11.5, 11.5)
    for dx, dy, dz in ((11.0, 0.0, 2.0), (-6.0, 9.0, 4.0), (-6.0, -9.0, -3.0)):
        f.ell("ball_patch", "paint_red", lx + dx * 0.92, ly + dy * 0.92, zc + dz, 4.5, 4.5, 4.5)
    bump("volleyballs")


def _floodlight(f, lx, ly, with_light):
    f.cyl("flood_base", "dark_metal", lx, ly, -14.0, 14.0, 20.0)
    f.cyl("flood_pole", "dark_metal", lx, ly, 2.0, 770.0, 6.0)
    ang = math.degrees(math.atan2(-ly, -lx))
    tx, ty = rel(lx, ly, ang, 20.0, 0.0)
    f.bar("flood_neck", "steel", lx, ly, 758.0, tx, ty, 784.0, 6.0)
    f.boxc("flood_head", "dark_metal", tx, ty, 792.0, 26.0, 74.0, 20.0, yaw=ang, pitch=-24.0)
    gx, gy = rel(lx, ly, ang, 30.0, 0.0)
    f.boxc("flood_glow", "warm_glow", gx, gy, 781.0, 20.0, 62.0, 4.0, yaw=ang, pitch=-24.0)
    if with_light:
        f.light("flood_light", gx, gy, 770.0, 700.0, 2400.0, (255, 220, 180))
    bump("floodlights")


def build_court(clear, spot):
    """One beach-volleyball court on its own stone plinth + sand bed. Frame: lx along the shore
    (court length), ly across (sidelines at ±400), z 0 = sand top. Returns the Batch."""
    b = Batch()
    mn = spot["mn"]
    sand_top = spot["mx"] + 16.0
    f = Frame(b, spot["x"], spot["y"], sand_top, spot["yaw"])
    plinth_top = -12.0
    b.box("court_plinth", "stone", spot["x"], spot["y"], (mn - 100.0 + sand_top + plinth_top) / 2.0,
          2800.0, 1700.0, plinth_top - (mn - 100.0 - sand_top), spot["yaw"])
    f.box("sand_bed", "sand", 0.0, 0.0, -12.0, 0.0, 2200.0, 1300.0)
    for k in range(3):          # paver aprons on the plinth at both ends of the bed
        f.box("court_apron_paver", "pavers", -1235.0 + 90.0 * k, 0.0, -12.0, 0.0, 84.0, 1300.0)
        f.box("court_apron_paver", "pavers", 1235.0 - 90.0 * k, 0.0, -12.0, 0.0, 84.0, 1300.0)
    f.box("court_coping", "stone_white", 0.0, -835.0, -12.0, 4.0, 2800.0, 30.0)
    f.box("court_coping", "stone_white", 0.0, 835.0, -12.0, 4.0, 2800.0, 30.0)
    f.box("court_coping", "stone_white", -1385.0, 0.0, -12.0, 4.0, 30.0, 1640.0)
    f.box("court_coping", "stone_white", 1385.0, 0.0, -12.0, 4.0, 30.0, 1640.0)
    # boundary tapes: sidelines full length, end lines butted between their inner edges
    for sgn in (-400.0, 400.0):
        f.box("court_line", "paint_white", 0.0, sgn, 0.4, 1.6, 1612.0, 6.0)
    for sgn in (-800.0, 800.0):
        f.box("court_line", "paint_white", sgn, 0.0, 0.4, 1.6, 6.0, 794.0)
    bump("court line sets")
    # net posts with base plates and pads
    post_h = NET_TOP + 31.0
    for sgn in (-500.0, 500.0):
        py = sgn
        f.cyl("net_post_base", "dark_metal", 0.0, py, 0.0, 4.0, 28.0)
        f.cyl("net_post", "steel", 0.0, py, 0.0, post_h, 6.0)
        f.cyl("net_post_pad", "dark_metal", 0.0, py, 15.0, 155.0, 9.5)
        f.ell("net_post_cap", "dark_metal", 0.0, py, post_h + 3.0, 8.0, 8.0, 7.0)
        bump("net posts")
    # net: top/bottom tapes, side bands, cords, antennae
    mesh_bot = NET_TOP - 100.0
    f.box("net_top_tape", "paint_white", 0.0, 0.0, NET_TOP - 7.0, NET_TOP, 4.0, 960.0)
    f.box("net_bot_tape", "paint_white", 0.0, 0.0, mesh_bot, mesh_bot + 6.0, 4.0, 960.0)
    for sgn in (-478.0, 478.0):
        f.box("net_side_band", "paint_white", 0.0, sgn, mesh_bot, NET_TOP, 5.0, 6.0)
    ly = -470.0
    while ly <= 470.0:
        f.box("net_cord", "wire", 0.0, ly, mesh_bot + 6.0, NET_TOP - 7.0, 1.2, 1.2)
        bump("net cords")
        ly += 12.5
    z = mesh_bot + 18.0
    while z <= NET_TOP - 19.0:
        f.box("net_cord_h", "wire", 0.0, 0.0, z, z + 1.2, 1.0, 950.0)
        bump("net cords")
        z += 12.5
    f.rod("net_top_rope", "wire", 0.0, 0.0, NET_TOP + 1.5, 980.0, 1.2, roll=90.0)
    for sgn in (-1.0, 1.0):
        f.bar("net_tie", "wire", 0.0, sgn * 478.0, NET_TOP - 4.0, 0.0, sgn * 500.0, post_h - 8.0, 1.6)
    for sgn in (-400.0, 400.0):
        for k in range(4):
            mk = "paint_red" if k % 2 == 0 else "paint_white"
            f.cyl("antenna", mk, 0.0, sgn, NET_TOP - 10.0 + 20.0 * k, NET_TOP + 10.0 + 20.0 * k, 1.6)
        bump("antennae")
    bump("nets")
    _ball(f, 150.0, -560.0, 12.0)
    _ball(f, -220.0, 560.0, 12.0)
    f.box("ball_crate", "dark_metal", 1020.0, 0.0, 0.0, 38.0, 80.0, 55.0)
    f.box("ball_crate_rim", "steel", 1020.0, 0.0, 38.0, 42.0, 86.0, 61.0)
    _ball(f, 1005.0, -12.0, 46.0)
    _ball(f, 1035.0, 14.0, 48.0)
    bump("ball crates")
    bench(f, -350.0, -585.0, 0.0, -90.0)
    bench(f, 350.0, -585.0, 0.0, -90.0)
    lamp_post(f, -1250.0, -780.0, -12.0)
    lamp_post(f, 1250.0, -780.0, -12.0)
    _floodlight(f, -1320.0, 760.0, with_light=True)
    _floodlight(f, 1320.0, 760.0, with_light=True)
    # lit board on the landward long edge, facing the court (+ly)
    for lx in (-140.0, 140.0):
        f.box("board_post", "black", lx, -780.0, -12.0, 243.0, 9.0, 9.0)
    f.box("board_panel", "dark_metal", 0.0, -780.0, 178.0, 246.0, 340.0, 8.0)
    f.box("board_led", "warm_glow", 0.0, -773.0, 174.0, 178.0, 316.0, 3.0)
    f.text("board", COURT_NAME, 0.0, -770.0, 212.0, 25.0, (255, 226, 180), yaw=90.0)
    bump("scoreboards")
    step_flight(clear, f, 0.0, -850.0, 0.0, -1.0, 360.0, "court landward steps")
    bump("volleyball courts")
    return b


# ------------------------------------------------------------------ grill bar pavilion
def build_bar(clear, spot, rng, name):
    """The shared grill-bar pavilion: fluted counter with stools, back bar with lit bottles,
    slatted canopy on stone posts, lit name sign, festoon. Frame: +lx toward the lake (front)."""
    b = Batch()
    mn = spot["mn"]
    oz = spot["mx"] + 18.0
    f = Frame(b, spot["x"], spot["y"], oz, spot["yaw"])
    zb = mn - 80.0 - oz
    f.box("bar_plinth", "stone", 0.0, 0.0, zb, -12.0, 1400.0, 1300.0)
    for i in range(3):
        for j in range(3):
            f.box("bar_deck", "pavers", -460.0 + 460.0 * i, -420.0 + 420.0 * j, -12.0, 0.0, 454.0, 414.0)
    # counter: stone base behind a fluted black front, stone top, LED strip, brass foot rail
    f.box("bar_base", "stone", 365.0, 0.0, 10.0, 102.0, 70.0, 900.0)
    f.box("bar_plinth_front", "black", 404.0, 0.0, 0.0, 10.0, 10.0, 890.0)
    f.box("bar_top", "stone_white", 365.0, 0.0, 102.0, 109.0, 116.0, 940.0)
    ly = -430.0
    while ly <= 430.0:
        f.box("bar_fin", "black", 402.0, ly, 14.0, 100.0, 5.0, 9.0)
        bump("bar fins")
        ly += 22.0
    f.box("bar_led", "warm_glow", 408.0, 0.0, 98.0, 101.0, 3.0, 880.0)
    f.rod("bar_rail", "brass", 470.0, 0.0, 28.0, 880.0, 3.0, roll=90.0)
    for ly2 in (-360.0, -120.0, 120.0, 360.0):
        f.bar("bar_rail_bracket", "brass", 400.0, ly2, 26.0, 470.0, ly2, 28.0, 2.2)
    bump("bar counters")
    for ly2 in (-360.0, -180.0, 0.0, 180.0, 360.0):
        stool(f, 520.0, ly2, 0.0, "cushion" if ly2 % 360 == 0 else "awning_teal")
    f.light("bar_light", 380.0, 0.0, 230.0, 500.0, 1400.0)
    # back bar: cabinet, teal glass back, uprights, three shelves with lit bottles
    f.box("backbar_cabinet", "dark_metal", -420.0, 0.0, 0.0, 92.0, 55.0, 900.0)
    f.box("backbar_top", "stone", -420.0, 0.0, 92.0, 98.0, 68.0, 920.0)
    f.box("backbar_glass", "glass_teal", -443.0, 0.0, 108.0, 268.0, 4.0, 900.0)
    for sgn in (-1.0, 1.0):
        f.box("backbar_upright", "black", -428.0, sgn * 435.0, 0.0, 272.0, 10.0, 10.0)
    bottle_mks = ("glass_teal", "brass", "render")
    for si, sz0 in enumerate((150.0, 190.0, 230.0)):
        f.box("backbar_shelf", "steel", -432.0, 0.0, sz0 - 2.0, sz0 + 1.0, 26.0, 880.0)
        ly2 = -410.0
        i = 0
        while ly2 <= 410.0:
            mk = bottle_mks[(i + si) % 3]
            f.cyl("bottle", mk, -432.0, ly2, sz0 + 1.0, sz0 + 27.0, 3.2)
            f.cyl("bottle_neck", mk, -432.0, ly2, sz0 + 27.0, sz0 + 35.0, 1.3)
            bump("bottles")
            ly2 += 52.0
            i += 1
    bump("back bars")
    # canopy: four stone posts, beam ring, slatted roof, hanging lanterns, lit sign
    for lx in (480.0, -480.0):
        for sgn in (-1.0, 1.0):
            f.cyl("canopy_post", "stone_white", lx, sgn * 520.0, 0.0, 268.0, 7.0)
            bump("canopy posts")
    for lx in (480.0, -480.0):
        f.box("canopy_beam", "stone_white", lx, 0.0, 268.0, 282.0, 14.0, 1060.0)
    for sgn in (-1.0, 1.0):
        f.box("canopy_beam", "stone_white", 0.0, sgn * 520.0, 268.0, 282.0, 974.0, 14.0)
    ly2 = -494.0
    while ly2 <= 494.0:
        f.box("canopy_slat", "awning_cream", 0.0, ly2, 282.0, 288.0, 960.0, 52.0)
        bump("canopy slats")
        ly2 += 88.0
    for ly2 in (-320.0, 0.0, 320.0):
        f.cyl("bar_lantern_wire", "wire", 480.0, ly2, 242.0, 268.0, 0.8)
        f.ell("bar_lantern", "bulb_warm", 480.0, ly2, 234.0, 6.0, 6.0, 8.0)
        bump("bar lanterns")
    plen = min(820.0, max(340.0, len(name) * 30.0 * 0.72 + 90.0))
    f.box("bar_sign_panel", "dark_metal", 490.0, 0.0, 232.0, 276.0, 6.0, plen)
    f.box("bar_sign_trim", "warm_glow", 494.0, 0.0, 228.0, 232.0, 4.0, plen - 20.0)
    f.text("bar_sign", name, 496.0, 0.0, 254.0, 30.0, (255, 226, 180))
    bump("bar signs")
    festoon(f, (480.0, -360.0, 262.0), (480.0, 360.0, 262.0), sag=45.0)
    # kegs, ice chest, bin at the back-bar ends
    for ly2 in (-585.0, 585.0):
        f.cyl("keg", "steel", -400.0, ly2, 0.0, 88.0, 30.0)
        f.cyl("keg_rim", "dark_metal", -400.0, ly2, 88.0, 94.0, 24.0)
        bump("kegs")
    f.box("ice_chest", "white", -320.0, 585.0, 0.0, 52.0, 90.0, 60.0)
    f.box("ice_chest_lid", "steel", -320.0, 585.0, 52.0, 57.0, 96.0, 66.0)
    f.cyl("bar_bin", "dark_metal", -260.0, -585.0, 0.0, 62.0, 26.0)
    bump("bar extras")
    # two high tables with stools, an umbrella over the south one
    for ly2, umb in ((-480.0, True), (480.0, False)):
        f.cyl("high_table_top", "table_top", -150.0, ly2, 88.0, 91.0, 48.0)
        f.cyl("high_table_stem", "black", -150.0, ly2, 3.0, 88.0, 3.5)
        f.cyl("high_table_foot", "black", -150.0, ly2, 0.0, 3.0, 30.0)
        stool(f, -70.0, ly2, 0.0, "cushion")
        stool(f, -230.0, ly2, 0.0, "awning_teal")
        if umb:
            umbrella(f, -150.0, ly2, 0.0, mk="awning_teal")
        bump("high tables")
    planter_bed(f, rng, 600.0, -560.0, 0.0, 180.0, 90.0)
    planter_bed(f, rng, 600.0, 560.0, 0.0, 180.0, 90.0)
    lamp_post(f, 640.0, -240.0, 0.0, light=True)
    lamp_post(f, 640.0, 240.0, 0.0)
    step_flight(clear, f, 700.0, 0.0, 1.0, 0.0, 360.0, "grill bar front steps")
    bump("grill bars")
    return b


# ------------------------------------------------------------------ spot searches
HOUSE_BACKOFFS = (1700.0, 2150.0, 2650.0)
HOUSE_MAX = 5
HOUSE_MIN_SEP = 24.0     # degrees of shore arc between house centres
COURT_BACKOFFS = (1500.0, 1950.0, 2450.0)
BAR_BACKOFFS = (2900.0, 3400.0, 3950.0)


def _in_district(x, y, pad):
    return (DISTRICT[0] - pad < x < DISTRICT[1] + pad and DISTRICT[2] - pad < y < DISTRICT[3] + pad)


def find_house_spots(clear, lake):
    """Up to HOUSE_MAX house spots along the shore: dry traced ground, level enough, clear at
    full two-storey height. Returns spot dicts (x, y, yaw facing lake, floor, mn, mx, ang)."""
    spots = []
    wz = lake["z"]
    for ai in range(30):
        ang = ai * 12.0
        if len(spots) >= HOUSE_MAX:
            break
        if any(ang_diff(ang, s["ang"]) < HOUSE_MIN_SEP for s in spots):
            continue
        found = None
        for backoff in HOUSE_BACKOFFS:
            x, y, yaw, _along = shore_point(lake, ang, backoff)
            if not _in_district(x, y, DISTRICT_PAD):
                continue
            zs = grid_zs(clear, x, y, yaw, -HD - 60.0, HD + TERR_D + 60.0, -HW - 60.0, HW + 60.0, 4, 3, wz, 40.0)
            if zs is None:
                continue
            if max(zs) - min(zs) > 280.0:
                continue
            F = max(zs) + 25.0
            # clearance test box grown past the footprint; the claim box is the tight plinth
            # rect (centred TERR_D/2 toward the lake), so the back-door steps can butt its edge
            ccx, ccy = rel(x, y, yaw, TERR_D / 2.0, 0.0)
            x0, x1, y0, y1 = rect_bounds(ccx, ccy, 2 * HD + TERR_D + 240.0, 2 * HW + 240.0, yaw)
            if not clear.is_clear(x0, x1, y0, y1, min(zs) - 120.0, F + 1000.0, margin=50.0,
                                  what=f"beach house at angle {ang:.0f}"):
                continue
            cx0, cx1, cy0, cy1 = rect_bounds(ccx, ccy, 2 * HD + TERR_D + 70.0, 2 * HW + 70.0, yaw)
            found = {"x": x, "y": y, "yaw": yaw, "F": F, "mn": min(zs), "mx": max(zs), "ang": ang,
                     "box": (cx0, cx1, cy0, cy1, min(zs) - 120.0, F + 1000.0)}
            break
        if found:
            spots.append(found)
    return spots


def find_court_spot(clear, lake, house_spots):
    """One volleyball-court spot: a level dry sand bed on the shore, clear of the houses."""
    wz = lake["z"]
    used = [s["ang"] for s in house_spots]
    for ai in range(40):
        ang = ai * 9.0
        if any(ang_diff(ang, u) < 22.0 for u in used):
            continue
        for backoff in COURT_BACKOFFS:
            x, y, _yaw_lake, along = shore_point(lake, ang, backoff)
            if not _in_district(x, y, DISTRICT_PAD):
                continue
            zs = grid_zs(clear, x, y, along, -1300.0, 1300.0, -780.0, 780.0, 5, 3, wz, 40.0)
            if zs is None:
                continue
            if max(zs) - min(zs) > 170.0:
                continue
            x0, x1, y0, y1 = rect_bounds(x, y, 2800.0, 1700.0, along)
            top = max(zs) + 16.0 + 850.0
            if not clear.is_clear(x0, x1, y0, y1, min(zs) - 120.0, top, margin=60.0,
                                  what=f"volleyball court at angle {ang:.0f}"):
                continue
            return {"x": x, "y": y, "yaw": along, "mn": min(zs), "mx": max(zs), "ang": ang,
                    "box": (x0, x1, y0, y1, min(zs) - 120.0, top)}
    return None


def find_bar_spot(clear, lake, house_spots):
    """One grill-bar spot behind/beside the house row: dry traced ground, clear at canopy height."""
    wz = lake["z"]
    cand_angles = []
    for hs in house_spots:
        cand_angles += [hs["ang"] - 17.0, hs["ang"], hs["ang"] + 17.0]
    if not house_spots:
        cand_angles = [ai * 18.0 for ai in range(20)]
    for ang in cand_angles:
        ang %= 360.0
        for backoff in BAR_BACKOFFS:
            x, y, yaw, _along = shore_point(lake, ang, backoff)
            if not _in_district(x, y, DISTRICT_PAD):
                continue
            zs = grid_zs(clear, x, y, yaw, -660.0, 660.0, -610.0, 610.0, 3, 3, wz, 40.0)
            if zs is None:
                continue
            if max(zs) - min(zs) > 220.0:
                continue
            x0, x1, y0, y1 = rect_bounds(x, y, 1400.0, 1300.0, yaw)
            top = max(zs) + 18.0 + 360.0
            if not clear.is_clear(x0, x1, y0, y1, min(zs) - 120.0, top, margin=60.0,
                                  what=f"grill bar at angle {ang:.0f}"):
                continue
            return {"x": x, "y": y, "yaw": yaw, "mn": min(zs), "mx": max(zs), "ang": ang,
                    "box": (x0, x1, y0, y1, min(zs) - 120.0, top)}
    return None


def claim_box(clear, spot):
    x0, x1, y0, y1, z0, z1 = spot["box"]
    clear.claim(x0, x1, y0, y1, z0, z1)


def build_lake(clear, lake, idx):
    wz = lake["z"]
    log(f"lake {idx + 1}: centre ({lake['x']:.0f}, {lake['y']:.0f}), radii {lake['rx']:.0f} x "
        f"{lake['ry']:.0f}, water top {wz:.0f}")
    houses = find_house_spots(clear, lake)
    log(f"  beach houses: {len(houses)} clear shore spots found")
    built_houses = []
    for i, spot in enumerate(houses):
        rng = random.Random(int(lake["x"] * 0.01) + int(lake["y"] * 0.01) + i * 7919 + 1105)
        try:
            claim_box(clear, spot)
            b = build_house(clear, spot, lake, rng, f"L{idx + 1}H{i + 1}")
            b.flush()
            built_houses.append(spot)
            log(f"  house {i + 1} at angle {spot['ang']:.0f}: centre ({spot['x']:.0f}, {spot['y']:.0f}), "
                f"floor {spot['F']:.0f}, ground {spot['mn']:.0f}..{spot['mx']:.0f}")
        except Exception as e:  # noqa: BLE001
            log(f"  house {i + 1} at angle {spot['ang']:.0f} failed and was skipped: {e}")
            traceback.print_exc()
    court = find_court_spot(clear, lake, built_houses)
    if court is None:
        log("  volleyball court: no level dry shore spot found, skipped")
    else:
        try:
            claim_box(clear, court)
            b = build_court(clear, court)
            b.flush()
            bump("court sets built")
            log(f"  volleyball court at angle {court['ang']:.0f}: centre ({court['x']:.0f}, {court['y']:.0f})")
        except Exception as e:  # noqa: BLE001
            log(f"  volleyball court failed and was skipped: {e}")
            traceback.print_exc()
    bar = find_bar_spot(clear, lake, built_houses)
    if bar is None:
        log("  grill bar: no clear spot behind the house row, skipped")
    else:
        try:
            claim_box(clear, bar)
            rng = random.Random(int(lake["x"] * 0.01) + int(lake["y"] * 0.01) + 4242)
            b = build_bar(clear, bar, rng, BAR_NAME)
            b.flush()
            bump("grill bars built")
            log(f"  grill bar '{BAR_NAME}' at angle {bar['ang']:.0f}: centre ({bar['x']:.0f}, {bar['y']:.0f})")
        except Exception as e:  # noqa: BLE001
            log(f"  grill bar failed and was skipped: {e}")
            traceback.print_exc()


def clean_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def run():
    load_materials()
    n_old = clean_old()
    log(f"removed {n_old} previous {P}* actors")
    refresh_ignore()
    clear = CC.Clearance(own_prefix=P, log=log)
    lakes = pick_lakes(scan_lakes())
    if not lakes:
        log("no lakx_ lakes found in the Lakeside district (job 191 r3_lakeside not run yet?): "
            "nothing built. Run r3_lakeside.py first, then re-run this script.")
        bump("lakes found", 0)
        return
    log(f"found {len(lakes)} lake(s) in the Lakeside district")
    bump("lakes found", len(lakes))
    for idx, lake in enumerate(lakes[:2]):
        build_lake(clear, lake, idx)
    log(f"done: houses={COUNT.get('beach houses', 0)}, court sets={COUNT.get('court sets built', 0)}, "
        f"grill bars={COUNT.get('grill bars built', 0)}, signs={COUNT.get('signs', 0)}, "
        f"lights={COUNT.get('lights', 0)}, clearance skipped={clear.skipped}, "
        f"vegetation cleared={clear.cleared}")


def write_log():
    path = os.path.splitext(__file__)[0] + ".txt"
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass


try:
    run()
except Exception:  # noqa: BLE001
    log(f"FAILED: {traceback.format_exc()}")
    raise
finally:
    write_log()
