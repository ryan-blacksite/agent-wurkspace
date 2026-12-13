"""par_wave_pools (SWARM.md job 637, label prefix pwvx_, folder City/Paradise/WavePools).

Ryan's request, word for word (SWARM.md row 637): "Wave-pool beaches in the apartment podiums
(rideable): a sloped sand beach into a wave pool, a wave machine house, lifeguard towers,
cabanas, a beach bar"

Governing text (SWARM.md "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for
word): "630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592:
your own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. 637 wave pools must be
rideable: a walkable sand slope into the water and a wave house, inside the apartment podiums
next to the amenity decks without moving them. ... Every RULES.md pass holds. No final pass."

And Ryan's apartment rule (top of SWARM.md): "Apartments can't be normal apartments... they have
to be fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches
and water parks (that the user can actually go on)... And everything beautiful! LFG"

What it builds (label prefix pwvx_, folder City/Paradise/WavePools; engine shapes, existing
project materials and the real palm/shrub kit meshes only, no new assets, nothing hidden):
one wave pool per apartment district (northwest, neighborhoods, uptown, gardens), each on its
own stone podium deck inside an apartment block, next to the amenity decks job 291-299 built:
  - a rectangular wave pool: open basin (tiled floor, stone walls, open water sheet below deck
    level, coping ring sunk into the wall tops, never a slab over the water), an underwater
    ledge along the walls, solid entry steps through a gap in the east wall;
  - a sloped sand beach running down into the water (three pitched sand slabs on one walkable
    slope line from the north deck, a darker wet band at the waterline, foam strips on the
    surface, stone side curbs);
  - a wave machine house on the deep (south) wall: render housing with a dark cap, three
    grille vents with steel bars and water jets into the pool, cooling fins, a name plate;
  - two glazed lifeguard towers (slanted braced legs, warm cabin, front balcony and rail,
    roof, flag, ladder) watching the water from the beach corner and the south deck;
  - a cabana row of curtained cabanas with daybeds on the east deck facing the pool
    (four, three on the smallest podium);
  - a beach bar (fluted counter, stone top, LED strip, stools, back bar with lit bottle
    shelves, post canopy with hanging lanterns, lit invented-name sign, menu board);
  - loungers with umbrellas along the beach deck, two canopy daybeds, bistro sets by the bar,
    palms (real SM_ext_palm scaled, built fallback otherwise), hollow shrub planter beds,
    tiki torches, path lamps and bollards, festoon lights over the bar court, a lit entry
    sign and a shadowless wash light over the water.

Where (checked at run time, nothing guessed): candidate spots are generated on a lattice
inside the blocks of district_plan.theme_blocks() for the four apartment districts, keeping
each footprint and its plinth rim at least 12 m inside the block line (sidewalks and crossings
stay clear). Spots nearest an existing amenity-job pool deck are tried first: the script
collects the instance centres of every "water" actor belonging to another job's amen_* prefix
and ranks spots by distance to the nearest one, so each wave pool joins a podium amenity deck
that is already there. If the level has no amenity water yet, the ranking falls back to the
most interior spots. Every spot passes city_clear.Clearance (ground traced with
clear.ground(x, y), ground range at most 300 cm, footprint and plinth rim clear up to full
height) and is claimed before building. The podium deck is built as stone-and-paver strips
round the open basin shaft, so the basin floor, walls and water show and nothing is sealed
under a solid slab; the sand slope slabs butt the side curbs and a back curb. A district
where no spot fits at any of the three sizes is logged and skipped.

Safety: the only actors ever destroyed are pwvx_* from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by
this job. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and
material), signs are lit TextRender actors, lights are shadowless point lights, and there
are no people.

Run in the live editor (PC session only, after the apartment districts and their amenity
jobs in PC order):
    py "Scripts/par_wave_pools.py"
Log: par_wave_pools.txt next to this script. Safe to re-run (destroys only pwvx_* first).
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pwvx_"
FOLDER = "City/Paradise/WavePools"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was verified under
# unreal/Content/ on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "foam": [PL + "M_PLZ_White", LX + "M_Lifex_UmbCream"],
    "jet": [PL + "M_PLZ_Jet", PL + "M_PLZ_Water"],
}

# Real kit meshes (loaded before anything is destroyed; a missing mesh only switches its
# builder to the built fallback). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m strap-leaf shrub, pivot at the soil
    "leaf": "/Game/City/StreetLife/SM_Lifex_LeafA",    # crossed leaf card for fallback crowns
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). Pools take them in order per district.
DISTRICTS = [
    ("northwest", ["SURGE BAY", "TIDELINE POOL", "BREAKER DECK"]),
    ("neighborhoods", ["CORAL SURGE", "THE WAVE POOL", "PALM BREAK BAY"]),
    ("uptown", ["SKY SURGE", "TIERED TIDELINE", "AERIE WAVE DECK"]),
    ("gardens", ["FERNWAVE POOL", "CANOPY SURGE", "THE LONG BREAK"]),
]
BAR_NAMES = ["THE WAVE BAR", "TIDE BAR", "SHORE BREAK BAR", "CURRENT BAR"]
AMEN_PREFIXES = ("amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_",
                 "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_",
                 "amtpx_", "amspx_")

LOG = []
COUNT = {}
SKIPPED = []
M = {}
POOL_PTS = []      # existing amenity-job water instance centres (world x, y), for spot ranking
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)
CHECK_H = 1000.0       # clearance height over the deck (lifeguard flagpoles are the tallest piece)
WATER_TOP = -25.0      # open water surface, local z (deck top is 0)
POOL_FLOOR = -150.0    # basin floor top
WALL_T = 40.0          # basin wall thickness
WALL_TOP = 10.0        # basin wall top (coping sits sunk into it)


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


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder uses the fallback."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


def discover_amen_pools():
    """Instance centres of every other job's amenity "water" actors, so spots nearest an
    existing podium pool deck are tried first. Read-only; if the amenity jobs have not run
    in this level yet, the list is empty and spots fall back to the most interior first."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(AMEN_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 400:                       # subsample: ranking only needs the neighbourhoods of pools
        step = int(math.ceil(len(pts) / 400.0))
        pts = pts[::step]
    POOL_PTS.extend(pts)
    log(f"amenity pool decks found in level: {len(POOL_PTS)} water instance centres"
        + (" (spots nearest one are tried first)" if pts else "; none found, interior spots first"))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwvx_ actor to clean up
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "uplight",
             "flame", "foam", "candle", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A wave pool builds into its own Batch, merged only
    if its spot checks out, so a failed pool leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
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
        """A cone centred on x, y, z, apex up, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][snap[k]:]
        del self.texts[nt:]
        del self.lights[nl:]

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pwvx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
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
    a.set_actor_label(P + uniq(label))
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

    def at(self, lx, ly):
        """World (x, y) of a frame-local point (alias of world(), for the slope builders)."""
        return self.world(lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def cone(self, label, mk, lx, ly, zc, length, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, legs, braces)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x (fix2_arts_life precedent): the old negated pitch
        # tilted every bar against its own slope
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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


# ------------------------------------------------------------------ ground, sites, plinths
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
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth
    rim stand on ground that varies by no more than slope and nothing is in the way up to h
    above the base. None (logged) if none of the first max_tries spots fits."""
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


def strip(f, label, mk, x0, x1, y0, y1, z0, z1):
    """One axis-aligned box in frame-local coords from (x0, y0) to (x1, y1), z0 to z1."""
    if x1 - x0 < 0.5 or y1 - y0 < 0.5 or z1 - z0 < 0.5:
        return
    f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, x1 - x0, y1 - y0)


# ------------------------------------------------------------------ wave pool layout
# Local coords, deck top = frame oz (z 0). Pool inner faces: x0..x1 (west..east),
# y0 (south, wave house side)..y1 (north, beach side). The beach slopes from y1
# (in the water) up to beach_top (on the north deck).
def layout(w, d):
    pw = w * 0.52
    pd = d * 0.405
    x0 = -w / 2.0 + 300.0
    x1 = x0 + pw
    y0 = -d / 2.0 + 700.0
    y1 = y0 + pd
    beach_top = y1 + (d * 0.262)
    return {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "beach_top": beach_top,
            "pcx": (x0 + x1) / 2.0, "pcy": (y0 + y1) / 2.0}


def zt(L, y):
    """Sand slope top line: -70 at the pool's north edge rising to +40 at beach_top."""
    t = (y - L["y1"]) / max(1.0, L["beach_top"] - L["y1"])
    return -70.0 + t * 110.0


def waterline_y(L):
    """y where the sand top (slope line minus the slabs' 7 cm settle) meets the water surface."""
    # zt(y) - 7 = WATER_TOP  ->  zt(y) = WATER_TOP + 7
    t = (WATER_TOP + 7.0 + 70.0) / 110.0
    return L["y1"] + t * (L["beach_top"] - L["y1"])


def platform(f, s, L):
    """The wave pool's podium: stone plinth strips and a paver deck built as four strips
    round the open basin shaft (hole = pool walls + beach), so the basin, sand slope and
    water are never sealed under a solid slab. The stone rim (RIM past the footprint)
    shows round the pavers. Returns nothing; deck top is the frame's z 0."""
    w, d = s["w"], s["d"]
    zb = s["mn"] - PLINTH_BELOW - s["base"]     # plinth bottom, local z (negative)
    hx0, hx1 = L["x0"] - WALL_T, L["x1"] + WALL_T
    hy0, hy1 = L["y0"] - WALL_T, L["beach_top"] + 40.0
    ow, od = w + 2 * RIM, d + 2 * RIM
    # stone plinth strips (to just under the pavers, top -12)
    strip(f, "plinth_s", "stone", -ow / 2.0, ow / 2.0, -od / 2.0, hy0, zb, -12.0)
    strip(f, "plinth_n", "stone", -ow / 2.0, ow / 2.0, hy1, od / 2.0, zb, -12.0)
    strip(f, "plinth_w", "stone", -ow / 2.0, hx0, hy0, hy1, zb, -12.0)
    strip(f, "plinth_e", "stone", hx1, ow / 2.0, hy0, hy1, zb, -12.0)
    # paver deck slabs (top at deck level 0), inside the footprint only
    strip(f, "deck_s", "pavers", -w / 2.0, w / 2.0, -d / 2.0, hy0, -12.0, 0.0)
    strip(f, "deck_n", "pavers", -w / 2.0, w / 2.0, hy1, d / 2.0, -12.0, 0.0)
    strip(f, "deck_w", "pavers", -w / 2.0, hx0, hy0, hy1, -12.0, 0.0)
    strip(f, "deck_e", "pavers", hx1, w / 2.0, hy0, hy1, -12.0, 0.0)
    bump("podium decks")


def wave_pool(f, L, rng):
    """Basin floor, walls, open water, coping, underwater ledges and the east entry steps,
    plus the beach curbs and back curb. The north side stays open: the sand slope runs
    down into the water there."""
    x0, x1, y0, y1 = L["x0"], L["x1"], L["y0"], L["y1"]
    cx = (x0 + x1) / 2.0
    # basin floor under the pool and the foot of the beach slope
    strip(f, "pool_floor", "pool_floor", x0 - WALL_T - 20.0, x1 + WALL_T + 20.0,
          y0 - WALL_T - 20.0, y1 + 220.0, POOL_FLOOR - 20.0, POOL_FLOOR)
    # south wall (wave house side) and west wall, full height from under the floor
    f.box("pool_wall_s", "stone_light", cx, y0 - WALL_T / 2.0, POOL_FLOOR - 20.0, WALL_TOP,
          (x1 - x0) + 2 * WALL_T, WALL_T)
    f.box("pool_wall_w", "stone_light", x0 - WALL_T / 2.0, (y0 + y1) / 2.0, POOL_FLOOR - 20.0, WALL_TOP,
          WALL_T, y1 - y0)
    # east wall in two runs round the entry-steps gap
    g0, g1 = L["pcy"] - 170.0, L["pcy"] + 170.0
    f.box("pool_wall_e0", "stone_light", x1 + WALL_T / 2.0, (y0 + g0) / 2.0, POOL_FLOOR - 20.0, WALL_TOP,
          WALL_T, g0 - y0)
    f.box("pool_wall_e1", "stone_light", x1 + WALL_T / 2.0, (g1 + y1) / 2.0, POOL_FLOOR - 20.0, WALL_TOP,
          WALL_T, y1 - g1)
    # coping sunk 2 into the wall tops (top +18, above the deck, butting edge to edge)
    f.box("pool_coping_s", "stone_white", cx, y0 - WALL_T / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          (x1 - x0) + 2 * WALL_T, WALL_T + 16.0)
    f.box("pool_coping_w", "stone_white", x0 - WALL_T / 2.0, ((y0 + 8.0) + y1) / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          WALL_T + 16.0, y1 - (y0 + 8.0))
    f.box("pool_coping_e0", "stone_white", x1 + WALL_T / 2.0, ((y0 + 8.0) + g0) / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          WALL_T + 16.0, g0 - (y0 + 8.0))
    f.box("pool_coping_e1", "stone_white", x1 + WALL_T / 2.0, (g1 + y1) / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          WALL_T + 16.0, y1 - g1)
    # open water: a volume sitting on the basin floor, surface below deck level, running
    # under the sand slope to just past the waterline so no gap shows at the sand edge
    wly = waterline_y(L)
    f.box("pool_water", "water", cx, (y0 + wly + 40.0) / 2.0, POOL_FLOOR + 2.0, WATER_TOP,
          x1 - x0, (wly + 40.0) - y0)
    # underwater ledges along the south, west and east walls (visible under the surface)
    f.box("pool_ledge_s", "pool_floor", cx, y0 + 40.0, -84.0, -60.0, (x1 - x0) - 60.0, 80.0)
    f.box("pool_ledge_w", "pool_floor", x0 + 40.0, L["pcy"], -84.0, -60.0, 80.0, (y1 - y0) - 140.0)
    f.box("pool_ledge_e0", "pool_floor", x1 - 40.0, (y0 + g0) / 2.0, -84.0, -60.0, 80.0, (g0 - y0) - 140.0)
    f.box("pool_ledge_e1", "pool_floor", x1 - 40.0, (g1 + y1) / 2.0, -84.0, -60.0, 80.0, (y1 - g1) - 140.0)
    # solid entry steps through the east gap: a threshold tread in the gap itself, then
    # solid treads from the basin floor up past the waterline
    for k, top in enumerate((-8.0, -38.0, -68.0, -98.0, -128.0)):
        f.box("pool_step", "stone_white", x1 + 30.0 - 60.0 * k, L["pcy"], POOL_FLOOR, top, 60.0, 320.0)
    # beach side curbs sunk into the shaft sides, and the back curb retaining the sand top
    f.box("beach_curb_w", "stone_white", x0 - 8.0, (y1 + L["beach_top"]) / 2.0, POOL_FLOOR - 10.0, 12.0,
          32.0, L["beach_top"] - y1)
    f.box("beach_curb_e", "stone_white", x1 + 8.0, (y1 + L["beach_top"]) / 2.0, POOL_FLOOR - 10.0, 12.0,
          32.0, L["beach_top"] - y1)
    f.box("beach_curb_back", "stone_white", cx, L["beach_top"] + 20.0, POOL_FLOOR - 10.0, 42.0,
          (x1 - x0) + 16.0, 40.0)
    bump("wave pool basins")


def sand_beach(f, L, rng):
    """The walkable sand slope: three pitched sand slabs on one slope line from the north
    deck down under the water (the amen_waterpark berm construction), a darker wet band
    lying on the slope at the waterline, and foam strips floating at the surface."""
    x0, x1, y1 = L["x0"], L["x1"], L["y1"]
    cx, wdt = (x0 + x1) / 2.0, (x1 - x0)
    run = L["beach_top"] - y1
    for k in range(3):
        y_hi = y1 + run * (k + 1) / 3.0
        y_lo = y1 + run * k / 3.0
        z_hi, z_lo = zt(L, y_hi), zt(L, y_lo)
        dy = y_hi - y_lo
        slope = math.hypot(dy, z_hi - z_lo) + 6.0   # 6 cm overhang: joints butt, tops never share a patch
        wx, wy = f.at(cx, (y_lo + y_hi) / 2.0)
        f.b.box("beach_sand", "sand", wx, wy, f.oz + (z_hi + z_lo) / 2.0 - 37.0, slope,
                wdt + 8.0, 60.0, yaw=f.yaw + 90.0, pitch=-math.degrees(math.atan2(z_hi - z_lo, dy)))
        bump("beach slope slabs")
    # wet band hugging the slope just above the waterline (same pitch as the slabs)
    wy0, wy1 = waterline_y(L) + 120.0, waterline_y(L) + 480.0
    if wy1 > L["beach_top"] - 60.0:
        wy1 = L["beach_top"] - 60.0
    if wy1 - wy0 > 60.0:
        z_hi, z_lo = zt(L, wy1) - 7.0, zt(L, wy0) - 7.0
        wx, wy = f.at(cx, (wy0 + wy1) / 2.0)
        f.b.box("beach_wet", "sand_wet", wx, wy, f.oz + (z_hi + z_lo) / 2.0 + 1.5,
                math.hypot(wy1 - wy0, z_hi - z_lo) + 12.0, wdt - 60.0, 3.0,
                yaw=f.yaw + 90.0, pitch=-math.degrees(math.atan2(z_hi - z_lo, wy1 - wy0)))
        bump("wet bands")
    # foam strips floating at the waterline
    for i in range(5):
        fx = x0 + 260.0 + (wdt - 520.0) * i / 4.0 + rng.uniform(-30.0, 30.0)
        fy = waterline_y(L) + 30.0 + rng.uniform(-20.0, 20.0)
        f.box("beach_foam", "foam", fx, fy, WATER_TOP - 1.0, WATER_TOP + 2.0,
              200.0, 22.0, yaw=rng.uniform(-8.0, 8.0))
    bump("surf foam")


def wave_machine(f, L):
    """The wave generator on the deep (south) wall: housing behind the wall on the south
    deck, three grille vents in its face over the water, jets into the pool, a cap,
    cooling fins and a name plate on the deck face."""
    x0, x1, y0 = L["x0"], L["x1"], L["y0"]
    cx = (x0 + x1) / 2.0
    hy1 = y0 - WALL_T                       # housing front face (butts the wall's back face)
    hy0 = hy1 - 260.0                       # housing back face
    f.box("wave_house", "render", cx, (hy0 + hy1) / 2.0, 0.0, 260.0, 1500.0, 260.0)
    f.box("wave_house_plinth", "stone", cx, (hy0 + hy1) / 2.0, -2.0, 12.0, 1560.0, 320.0)
    f.box("wave_cap", "dark_metal", cx, (hy0 + hy1) / 2.0, 260.0, 276.0, 1540.0, 300.0)
    for dx in (-420.0, 0.0, 420.0):
        f.box("wave_vent", "black", cx + dx, y0 + 2.0, -120.0, 0.0, 300.0, 12.0)
        for v in range(5):  # grille bars across each vent mouth, proud of the wall face
            f.box("wave_grille", "steel", cx + dx - 120.0 + 60.0 * v, y0 + 10.0, -120.0, 0.0, 10.0, 8.0)
        f.box("wave_jet", "jet", cx + dx, y0 + 60.0, WATER_TOP - 30.0, WATER_TOP - 8.0, 240.0, 60.0)
    for dx in (-600.0, -450.0, -300.0, 300.0, 450.0, 600.0):   # cooling fins on the deck face
        f.box("wave_fin", "dark_metal", cx + dx, hy0 - 4.0, 20.0, 250.0, 12.0, 8.0)
    f.box("wave_plate", "dark_metal", cx, hy0 - 4.0, 110.0, 190.0, 340.0, 8.0)
    f.text("wave_plate", "SWELL-9", cx, hy0 - 10.0, 150.0, 64.0, (190, 240, 255), yaw=-90.0)
    # service door on the house's west face, with a step on the south deck
    f.box("wave_door", "dark_metal", cx - 750.0 - 6.0, (hy0 + hy1) / 2.0, 12.0, 212.0, 12.0, 96.0)
    f.box("wave_door_step", "stone", cx - 750.0 - 40.0, (hy0 + hy1) / 2.0, -2.0, 10.0, 80.0, 140.0)
    bump("wave machine houses")


def cabana(f, lx, ly, dyaw, canopy_mk, curtain_mk):
    """A curtained cabana facing +lx of its frame: stone pad, back and half side walls,
    corner posts, a fabric roof with a front valance and curtain rod, and a daybed inside."""
    c = f.sub(lx, ly, dyaw)
    wdt, dep = 300.0, 260.0
    c.box("cabana_pad", "stone", 0.0, 0.0, -2.0, 6.0, dep + 50.0, wdt + 50.0)
    c.box("cabana_back", "render", -dep / 2.0 + 15.0, 0.0, 6.0, 240.0, 30.0, wdt)
    for sgn in (-1.0, 1.0):   # side walls run from the back to mid-depth; the front stays open
        c.box("cabana_side", "render", -dep / 4.0, sgn * (wdt / 2.0 - 15.0), 6.0, 240.0, dep / 2.0, 30.0)
    for sy in (-wdt / 2.0 + 15.0, wdt / 2.0 - 15.0):
        c.box("cabana_post", "dark_metal", dep / 2.0 - 15.0, sy, 6.0, 255.0, 18.0, 18.0)
        c.box("cabana_curtain", curtain_mk, dep / 2.0 - 30.0, sy, 120.0, 252.0, 14.0, 70.0)
    c.box("cabana_roof", canopy_mk, 0.0, 0.0, 255.0, 267.0, dep + 50.0, wdt + 50.0)
    c.box("cabana_valance", canopy_mk, dep / 2.0 + 21.0, 0.0, 225.0, 255.0, 8.0, wdt + 50.0)
    c.rod("cabana_rod", "brass", dep / 2.0 - 30.0, 0.0, 252.0, wdt - 60.0, 3.0, roll=90.0)
    # daybed inside: base, pad, bolster, pillows and a folded towel
    c.box("cabana_bed_base", "dark_metal", -20.0, 0.0, 6.0, 36.0, 200.0, 210.0)
    c.box("cabana_bed_pad", "cushion", -20.0, 0.0, 36.0, 52.0, 190.0, 190.0)
    c.box("cabana_bolster", "cushion", -95.0, 0.0, 52.0, 72.0, 24.0, 150.0)
    for sgn in (-1.0, 1.0):
        c.box("cabana_pillow", "flower_white", -62.0, sgn * 45.0, 52.0, 66.0, 30.0, 40.0)
    c.box("cabana_towel", "flower_gold", 30.0, 0.0, 52.0, 56.0, 70.0, 50.0)
    c.light("cabana_light", 0.0, 0.0, 220.0, 180.0, 700.0)
    bump("cabanas")


def lifeguard_tower(f, lx, ly, off):
    """A lifeguard tower: four slanted legs with braces, a glazed cabin with a warm
    interior, a front rail, a roof, a flag and a ladder. The cabin front faces off."""
    t = f.sub(lx, ly, off)
    for sx in (-110.0, 110.0):
        for sy in (-110.0, 110.0):
            t.bar("tower_leg", "stone_white", sx * 1.5, sy * 1.5, 0.0, sx, sy, 330.0, 26.0)
    t.box("tower_brace0", "stone_white", 0.0, 0.0, 120.0, 150.0, 300.0, 20.0)
    t.box("tower_brace1", "stone_white", 0.0, 0.0, 120.0, 150.0, 20.0, 300.0)
    t.box("tower_floor", "dark_metal", 0.0, 0.0, 330.0, 348.0, 340.0, 340.0)
    t.box("tower_back", "render", -155.0, 0.0, 348.0, 600.0, 30.0, 340.0)
    t.box("tower_side0", "render", 0.0, -155.0, 348.0, 600.0, 340.0, 30.0)
    t.box("tower_side1", "render", 0.0, 155.0, 348.0, 600.0, 340.0, 30.0)
    t.box("tower_inner", "warm_glass", -60.0, 0.0, 360.0, 560.0, 150.0, 280.0)
    for sy in (-100.0, 0.0, 100.0):
        t.box("tower_glass", "glass", 150.0, sy, 420.0, 580.0, 12.0, 92.0)
    t.box("tower_sill", "render", 150.0, 0.0, 380.0, 420.0, 24.0, 340.0)
    t.box("tower_header", "render", 150.0, 0.0, 580.0, 600.0, 24.0, 340.0)
    t.box("tower_balcony", "dark_metal", 180.0, 0.0, 330.0, 342.0, 60.0, 340.0)
    for sy in (-150.0, 150.0):
        t.box("tower_rail_post", "dark_metal", 200.0, sy, 342.0, 434.0, 10.0, 10.0)
    t.box("tower_rail", "dark_metal", 200.0, 0.0, 424.0, 434.0, 10.0, 310.0)
    t.box("tower_roof", "render", 0.0, 0.0, 600.0, 626.0, 420.0, 420.0)
    t.box("tower_roof_trim", "awning_red", 0.0, 0.0, 626.0, 638.0, 430.0, 430.0)
    t.cyl("tower_flagpole", "steel", -120.0, 120.0, 626.0, 950.0, 5.0)
    t.box("tower_flag", "awning_red", -120.0, 60.0, 880.0, 930.0, 4.0, 120.0)
    for sy in (-40.0, 40.0):
        t.box("tower_ladder_rail", "steel", -176.0, sy, 0.0, 348.0, 8.0, 8.0)
    for k in range(7):
        t.box("tower_rung", "steel", -176.0, 0.0, 30.0 + 45.0 * k, 38.0 + 45.0 * k, 8.0, 88.0)
    t.box("tower_sign_panel", "dark_metal", 162.0, 0.0, 368.0, 432.0, 6.0, 300.0)
    t.text("tower_sign", "LIFEGUARD", 167.0, 0.0, 400.0, 52.0, (255, 90, 80), yaw=0.0)
    t.light("tower_light", 0.0, 0.0, 560.0, 320.0, 900.0)
    bump("lifeguard towers")


def beach_bar(f, rng, lx, ly, name, off):
    """The beach bar: fluted counter with a stone top and LED strip, stools, a back bar
    with lit bottle shelves, a post canopy with a fabric roof and hanging lanterns, a menu
    board and a lit invented-name sign. The counter front faces off (toward the pool)."""
    s = f.sub(lx, ly, off)
    s.box("bar_plinth", "black", -52.0, 0.0, -2.0, 10.0, 84.0, 380.0)
    s.box("bar_base", "render", -55.0, 0.0, 10.0, 100.0, 66.0, 360.0)
    s.box("bar_top", "stone_white", -48.0, 0.0, 100.0, 108.0, 92.0, 388.0)
    lyv = -170.0
    while lyv <= 170.0:
        s.box("bar_fin", "dark_metal", -20.0, lyv, 14.0, 98.0, 4.0, 8.0)
        lyv += 22.0
    s.box("bar_led", "warm_glow", -10.0, 0.0, 98.0, 100.0, 16.0, 330.0)
    for i in range(4):
        sy = -135.0 + 90.0 * i
        s.cyl("stool_base", "black", 60.0, sy, 0.0, 4.0, 20.0)
        s.cyl("stool_post", "steel", 60.0, sy, 4.0, 68.0, 3.0)
        s.cyl("stool_seat", "cushion", 60.0, sy, 68.0, 77.0, 20.0)
    s.box("back_cabinet", "render", -330.0, 0.0, 0.0, 120.0, 60.0, 380.0)
    for z in (150.0, 210.0, 270.0):
        s.box("back_shelf", "dark_metal", -296.0, 0.0, z, z + 6.0, 44.0, 360.0)
        s.box("back_strip", "warm_glow", -296.0, 0.0, z - 4.0, z - 2.0, 40.0, 350.0)
        for i in range(9):
            by = -160.0 + 40.0 * i + rng.uniform(-4.0, 4.0)
            s.cyl("back_bottle", "flower_gold" if (i + int(z)) % 2 else "glass_teal",
                  -296.0, by, z + 6.0, z + 34.0, 7.0)
    s.box("back_panel", "dark_metal", -362.0, 0.0, 120.0, 330.0, 8.0, 380.0)
    for sx, sy in ((-260.0, -230.0), (-260.0, 230.0), (120.0, -230.0), (120.0, 230.0)):
        s.box("canopy_post", "dark_metal", sx, sy, 0.0, 330.0, 16.0, 16.0)
    s.box("canopy_roof", "awning_cream", -70.0, 0.0, 330.0, 342.0, 460.0, 520.0)
    s.box("canopy_valance_f", "awning_cream", 160.0, 0.0, 300.0, 330.0, 8.0, 520.0)
    s.box("canopy_valance_b", "awning_cream", -300.0, 0.0, 300.0, 330.0, 8.0, 520.0)
    for sy in (-260.0, 260.0):
        s.box("canopy_valance_s", "awning_cream", -70.0, sy, 300.0, 330.0, 460.0, 8.0)
    s.box("canopy_cap", "dark_metal", -70.0, 0.0, 342.0, 356.0, 60.0, 60.0)
    for i, (lxv, lyv2) in enumerate(((-160.0, -120.0), (-160.0, 120.0), (20.0, 0.0))):
        s.cyl("canopy_cord", "wire", lxv, lyv2, 300.0, 331.0, 1.2)
        s.ell("canopy_lantern", "warm_glow", lxv, lyv2, 288.0, 11.0, 11.0, 13.0)
        if i == 0:
            s.light("bar_light", lxv, lyv2, 282.0, 420.0, 1100.0)
    s.box("bar_sign_panel", "dark_metal", -280.0, 0.0, 342.0, 420.0, 10.0, 320.0)
    s.text("bar_sign", name, -273.0, 0.0, 381.0, 40.0, (255, 200, 140), yaw=0.0)
    s.box("menu_board", "black", 130.0, -140.0, 120.0, 220.0, 8.0, 120.0)
    for my in (-190.0, -90.0):
        s.box("menu_leg", "dark_metal", 130.0, my, 0.0, 120.0, 8.0, 8.0)
    s.text("menu_text", "SWELL MENU", 136.0, -140.0, 200.0, 18.0, (255, 226, 170), yaw=0.0)
    bump("beach bars")


def daybed(f, lx, ly, yaw, canopy_mk):
    """A beach daybed: a low platform with a cushion pad, bolster pillows, a folded towel,
    four posts and a fabric canopy. Faces yaw."""
    d = f.sub(lx, ly, yaw)
    d.box("daybed_base", "dark_metal", 0.0, 0.0, 0.0, 36.0, 220.0, 200.0)
    d.box("daybed_pad", "cushion", 0.0, 0.0, 36.0, 52.0, 200.0, 180.0)
    d.box("daybed_bolster", "cushion", -80.0, 0.0, 52.0, 72.0, 24.0, 150.0)
    for sgn in (-1.0, 1.0):
        d.box("daybed_pillow", "flower_white", -52.0, sgn * 45.0, 52.0, 64.0, 30.0, 40.0)
    d.box("daybed_towel", "flower_gold", 50.0, 0.0, 52.0, 55.0, 70.0, 50.0)
    for sx in (-100.0, 100.0):
        for sy in (-90.0, 90.0):
            d.box("daybed_post", "dark_metal", sx, sy, 0.0, 250.0, 10.0, 10.0)
    d.box("daybed_canopy", canopy_mk, 0.0, 0.0, 250.0, 262.0, 240.0, 220.0)
    d.box("daybed_valance", canopy_mk, 110.0, 0.0, 226.0, 250.0, 6.0, 210.0)
    bump("daybeds")


def lounger(f, lx, ly, yaw):
    """A poolside lounger: a dark frame, a cushion pad, a stepped reclined back, a towel.
    The sitter's feet point along +lx of its frame."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cushion", 0.0, 0.0, 38.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cushion", -82.0, 0.0, 38.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cushion", -90.0, 0.0, 52.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "flower_white", 30.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A parasol: a weighted base, a pole, a fabric cone canopy and a finial ball."""
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 275.0, 60.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 309.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A palm with an uplight: the real SM_ext_palm mesh scaled to h above the soil when
    it loads, else a slim ringed trunk with a slight lean and a leaf-card crown. The rng
    draws are the same either way, so every later jittered piece lands where it landed."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        if uplight:
            f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
            f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:  # leaf-card crown, no smooth blobs
        if "leaf" in REAL:
            f.mesh("palm_leaf", MESH_PATHS["leaf"], None, x, y, top + 30.0, yaw=a, pitch=tilt, sx=2.6)
        else:
            f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "flower_gold", x, y, top, 22.0, 22.0, 22.0)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    if light:
        f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with clipped shrubs and a flower edge (length along lx)."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, h=420.0, light=False):
    """A slim path light: a dark pole on a base plate, a lit head with a glowing underside."""
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 16.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 40.0, 5.0)
    f.box("lamp_head", "brass", lx, ly, h - 44.0, h - 30.0, 26.0, 26.0)
    f.box("lamp_glow", "warm_glow", lx, ly, h - 46.0, h - 44.0, 22.0, 22.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def bollard(f, lx, ly):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard_body", "black", lx, ly, 0.0, 70.0, 11.0)
    f.cyl("bollard_band", "warm_glow", lx, ly, 52.0, 60.0, 11.5)
    f.cyl("bollard_cap", "black", lx, ly, 70.0, 74.0, 12.0)
    bump("bollards")


def tiki_torch(f, lx, ly, light=False):
    """A tiki torch: dark base, bamboo shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    f.cyl("torch_shaft", "awning_cream", lx, ly, 5.0, 155.0, 2.6)
    f.cyl("torch_band", "brass", lx, ly, 150.0, 157.0, 3.2)
    f.cyl("torch_cup", "brass", lx, ly, 155.0, 167.0, 5.0)
    f.ell("torch_flame", "flame", lx, ly, 185.0, 4.0, 4.0, 18.0)
    f.ell("torch_glow", "warm_glow", lx, ly, 178.0, 9.0, 9.0, 12.0)
    if light:
        f.light("torch_light", lx, ly, 190.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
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
        # positive pitch raises local +x (the wire's own direction)
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0,
                4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bistro_set(f, rng, lx, ly):
    """A round cafe table with two chairs facing it."""
    f.cyl("bistro_base", "black", lx, ly, 0.0, 3.0, 24.0)
    f.cyl("bistro_post", "black", lx, ly, 3.0, 72.0, 3.0)
    f.cyl("bistro_top", "table_top", lx, ly, 72.0, 76.0, 38.0)
    f.cyl("bistro_drink", "flower_gold", lx + 10.0, ly - 8.0, 76.0, 88.0, 4.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 62.0, ly, dyaw)
        cf.box("bistro_seat", "dark_metal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("bistro_back", "dark_metal", -20.0, 0.0, 48.0, 86.0, 4.0, 40.0)
        for u in (-18.0, 18.0):
            for v in (-18.0, 18.0):
                cf.box("bistro_leg", "dark_metal", u, v, 0.0, 44.0, 4.0, 4.0)
    bump("bistro sets")


def entry_sign(f, name, ex, ey):
    """The wave pool's entrance sign on the north deck: two stone pillars, a panel and a lit
    invented name readable from both the entry walk (north) and the deck (south)."""
    for sx in (ex - 330.0, ex + 330.0):
        f.box("sign_pillar", "stone", sx, ey, -2.0, 300.0, 60.0, 60.0)
    f.box("sign_panel", "dark_metal", ex, ey, 210.0, 290.0, 720.0, 30.0)
    f.box("sign_cap", "stone_white", ex, ey, 290.0, 302.0, 740.0, 44.0)
    f.text("park_sign", name, ex, ey + 20.0, 250.0, 54.0, (255, 236, 200), yaw=90.0)
    f.text("park_sign_b", name, ex, ey - 20.0, 250.0, 54.0, (255, 236, 200), yaw=-90.0)
    f.light("sign_light", ex, ey, 250.0, 300.0, 800.0)
    bump("entry signs")


def steps_down(f, clear, s, what):
    """Stone steps from the deck's north edge (at the entry walk) down to the traced ground
    when the deck stands more than 25 cm proud there."""
    d = s["d"]
    entry_x = s["entry_x"]
    edge = d / 2.0 + RIM
    gz = None
    n = run = 0
    foot = edge + 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(entry_x, foot)
        g = clear.ground(x, y)
        if g is None:
            log(f"  steps at {what}: no ground outside the deck, none built")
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
        foot = edge + run + 17.0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  steps at {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz
    for k in range(5):
        x, y = f.world(entry_x, edge + run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(entry_x, edge + run / 2.0 + 2.0), 940.0, run + 76.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        cly = edge + 17.0 + 34.0 * k
        top = -rise * (k + 1)
        f.box("step_tread", "stone_light", entry_x, cly, zlo - s["base"] - 30.0, top, 900.0, 34.0)
    for sgn in (-1.0, 1.0):
        f.box("step_cheek", "stone", entry_x + sgn * 470.0, edge + run / 2.0,
              zlo - s["base"] - 30.0, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from podium")
    return n


# ------------------------------------------------------------------ the wave pool
def build_pool(b, clear, s, rng, name, bar_name):
    """Everything in one wave-pool podium (local coords, deck top = frame oz). Fronts face
    the pool centre, so every seat looks at the water whatever yaw the podium was built at.
    East-deck zoning (south to north): a daybed, the beach bar with its festoon court, two
    bistro sets flanking it, then the cabana row; the north-east daybed sits clear of the
    beach lifeguard tower."""
    f = site_frame(b, s)
    L = layout(s["w"], s["d"])
    s["entry_x"] = L["pcx"]
    pcx, pcy = L["pcx"], L["pcy"]

    def face(px, py):
        return math.degrees(math.atan2(pcy - py, pcx - px)) - f.yaw

    build = Batch()
    bf = Frame(build, f.ox, f.oy, f.oz, f.yaw)
    platform(bf, s, L)
    wave_pool(bf, L, rng)
    sand_beach(bf, L, rng)
    wave_machine(bf, L)
    # lifeguard towers: beach north-east corner, and the south-west deck corner
    lifeguard_tower(bf, L["x1"] + 330.0, L["beach_top"] - 80.0,
                    face(L["x1"] + 330.0, L["beach_top"] - 80.0))
    lifeguard_tower(bf, -s["w"] / 2.0 + 380.0, -s["d"] / 2.0 + 380.0,
                    face(-s["w"] / 2.0 + 380.0, -s["d"] / 2.0 + 380.0))
    # beach bar on the south-east deck, front facing the pool
    bar_x, bar_y = L["x1"] + 1200.0, L["y0"] + 380.0
    beach_bar(bf, rng, bar_x, bar_y, bar_name, face(bar_x, bar_y))
    # cabana row along the north-east deck edge, fronts facing the pool
    cab_x = s["w"] / 2.0 - 380.0
    cab_hi, cab_lo = L["beach_top"] - 150.0, L["y0"] + 1050.0
    n_cab = 4 if s["d"] >= 3900.0 else 3   # at the smallest size four roofs would touch
    for i in range(n_cab):
        cyv = cab_hi - i * (cab_hi - cab_lo) / max(1, n_cab - 1)
        cabana(bf, cab_x, cyv, face(cab_x, cyv),
               "awning_cream" if i % 2 == 0 else "awning_teal",
               "awning_cream" if i % 2 else "awning_teal")
    # daybeds: north-east deck (clear of the lifeguard tower) and south-east deck
    daybed(bf, L["x1"] + 850.0, L["beach_top"] + 180.0, face(L["x1"] + 850.0, L["beach_top"] + 180.0), "awning_cream")
    daybed(bf, L["x1"] + 650.0, L["y0"] - 280.0, face(L["x1"] + 650.0, L["y0"] - 280.0), "awning_teal")
    # bistro sets flanking the bar court, clear of the daybeds and cabanas
    bistro_set(bf, rng, L["x1"] + 620.0, L["y0"] + 1450.0)
    bistro_set(bf, rng, L["x1"] + 350.0, L["y0"] + 150.0)
    # loungers along the north deck facing the water, umbrellas behind every other one
    for i, lx in enumerate((L["x0"] + 450.0, L["x0"] + 1250.0, L["x0"] + 2050.0, L["x1"] - 700.0)):
        ly = L["beach_top"] + 330.0
        lounger(bf, lx, ly, face(lx, ly))
        if i % 2 == 0:
            umbrella(bf, lx + 190.0, min(ly + 240.0, s["d"] / 2.0 - 200.0),
                     "awning_red" if i % 4 == 0 else "umbrella")
    # palms: deck corners with uplights (the south-west one clear of its lifeguard tower),
    # and two in the sand flanking the slope
    palm(bf, rng, -s["w"] / 2.0 + 170.0, L["pcy"] + 900.0, 0.0, rng.uniform(650.0, 850.0), light=True)
    palm(bf, rng, s["w"] / 2.0 - 250.0, -s["d"] / 2.0 + 250.0, 0.0, rng.uniform(650.0, 850.0))
    palm(bf, rng, -s["w"] / 2.0 + 250.0, s["d"] / 2.0 - 250.0, 0.0, rng.uniform(650.0, 850.0))
    palm(bf, rng, s["w"] / 2.0 - 250.0, s["d"] / 2.0 - 250.0, 0.0, rng.uniform(650.0, 850.0))
    by = L["beach_top"] - 260.0
    bz = zt(L, by) - 7.0
    palm(bf, rng, L["x0"] + 280.0, by, bz - 3.0, rng.uniform(600.0, 800.0))
    palm(bf, rng, L["x1"] - 280.0, by, bz - 3.0, rng.uniform(600.0, 800.0))
    # planter beds: north deck east end, and the west deck strip (turned along y)
    planter_bed(bf, rng, L["x1"] - 100.0, s["d"] / 2.0 - 300.0, 520.0, 130.0)
    pb2 = bf.sub(-s["w"] / 2.0 + 160.0, L["pcy"], 90.0)
    planter_bed(pb2, rng, 0.0, 0.0, 520.0, 130.0)
    # tiki torches along the beach top, path lamps and entry bollards on the north deck
    for i, tx in enumerate((L["x0"] + 300.0, L["pcx"] - 600.0, L["pcx"] + 600.0, L["x1"] - 300.0)):
        tiki_torch(bf, tx, L["beach_top"] + 120.0, light=(i == 1))
    lamp_post(bf, L["x0"] + 200.0, s["d"] / 2.0 - 220.0, light=True)
    lamp_post(bf, L["x1"] - 200.0, s["d"] / 2.0 - 220.0)
    for bx in (L["pcx"] - 420.0, L["pcx"], L["pcx"] + 420.0):
        bollard(bf, bx, s["d"] / 2.0 - 160.0)
    # festoon wires over the bar court: four poles, wires round all sides
    pole_tops = []
    fcx, fcy = min(bar_x + 150.0, s["w"] / 2.0 - 560.0), bar_y
    for px, py in ((fcx - 520.0, fcy - 480.0), (fcx - 520.0, fcy + 480.0),
                   (fcx + 520.0, fcy - 480.0), (fcx + 520.0, fcy + 480.0)):
        bf.cyl("festoon_pole", "dark_metal", px, py, 0.0, 5.0, 12.0)
        bf.cyl("festoon_pole", "dark_metal", px, py, 5.0, 320.0, 4.0)
        pole_tops.append((px, py, 314.0))
        bump("festoon poles")
    for p0, p1 in ((pole_tops[0], pole_tops[1]), (pole_tops[2], pole_tops[3]),
                   (pole_tops[0], pole_tops[2]), (pole_tops[1], pole_tops[3])):
        festoon(bf, p0, p1)
    entry_sign(bf, name, L["pcx"], s["d"] / 2.0 - 180.0)
    bf.light("deck_wash", pcx, pcy, 320.0, 380.0, 1300.0, (190, 225, 255))
    bf.light("beach_wash", pcx, L["beach_top"] - 200.0, 300.0, 300.0, 1200.0)
    bump("wave pools built")
    # entry steps down from the north edge of the podium (checked and claimed inside)
    steps_down(bf, clear, s, f"wave pool '{name}' steps")
    b.merge(build)


# ------------------------------------------------------------------ spot search
def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a
    6 m lattice, keeping the footprint and its plinth rim at least INSET inside the block
    line. The front (+x local, the beach/bar side) faces the nearest block edge. Sorted
    nearest an existing amenity pool deck first (buckets of 30 m), then most interior, with
    a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("par_wave_pools-" + kind))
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
                    if POOL_PTS:
                        near = min(math.hypot(cx - px, cy - py) for (px, py) in POOL_PTS)
                    else:
                        near = 0.0
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random(), near))
                cy += step
            cx += step
    spots.sort(key=lambda s: (int(s[6] // 3000.0), -int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ run
def build_place(batch, clear, blocks, names, kind, built_n):
    """Find and build one wave pool in this district into batch (its own Batch first, merged
    on success). Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = [(5000.0, 4200.0), (4600.0, 3900.0), (4200.0, 3600.0)]
    for (w, d) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, CHECK_H, f"wave pool {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_wave_pools-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "THE WAVE POOL"
        bar_nm = BAR_NAMES[built_n % len(BAR_NAMES)]
        try:
            build_pool(local, clear, s, rng, nm, bar_nm)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED wave pool '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"wave pool {kind} '{nm}' (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        batch.merge(local)
        log(f"  wave pool '{nm}' + '{bar_nm}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) "
            f"yaw {s['yaw']:.0f} ({w / 100:.0f} x {d / 100:.0f} m)")
        return True
    SKIPPED.append(f"wave pool {kind} (no clear spot)")
    return False


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_real_meshes()          # likewise: a missing kit mesh only loses its upgrade (built fallback), never the build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_amen_pools()
    batch = Batch()
    built_n = 0
    for (kind, names) in DISTRICTS:
        blocks = DP.theme_blocks(kind)
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_wave_pools-names-" + kind)).shuffle(pool_names)
        try:
            ok = build_place(batch, clear, blocks, pool_names, kind, built_n)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a wave pool in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"wave pool {kind} (search error)")
            ok = False
        if not ok:
            log(f"no wave pool built in {kind} this round (see skip lines above)")
        else:
            built_n += 1
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
