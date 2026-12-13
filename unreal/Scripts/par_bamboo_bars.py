"""par_bamboo_bars (SWARM.md job 711, label prefix pbmbx_, folder City/Paradise/BambooBars).

Ryan's request, word for word (SWARM.md row 711): "Bamboo bars on the lagoon shores:
woven bamboo pavilions, a round bar, hanging lamps, low cushions, a sand floor".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

Governing rules (SWARM.md "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"):
697-716 are add-only hangouts with the same rules as 650-669: own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. Anything in the
bay stays clear of every boat lane (this job builds nothing in the bay: every shore
here is inland lagoon-resort ground, and the bay-water rectangles in city_clear are
not allowed). Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family). No final pass.

What it builds (found at run time, nothing guessed in advance): up to three bamboo
bars on lagoon shores, in two systems tried in order:
  1. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), centre-out per
     block, one bar per block, open front turned toward the nearest lagoon/pool
     water found by probing (within 120 m);
  2. the dry rim bands beyond the resort edge roads (the south band south of the S10
     edge road and the west band west of the K edge road, the same rects
     beach_resort.py and par_surf_lagoon.py use), front facing out to sea, with
     resort water probed seaward within 120 m.
Each bar is a stone-edged sand floor (22 x 26 m) on a stone skirt following the
traced ground, with:
  - a woven bamboo pavilion over the back of the floor: banded bamboo posts,
    stacked beams, woven screens (vertical slats woven over-under with horizontal
    straps) on the back sides with a doorway in the middle, a two-plane woven-mat
    roof with seams, battens, rafters and an eave fringe, and a lit invented-name
    sign over the open front;
  - a round bar in the middle of the pavilion: a segmented stone-top counter ring
    clad in vertical bamboo slats with brass foot rails and a warm LED strip, eight
    stools outside facing in, a central bottle island with a tiered shelf, bottles,
    glasses on the top and a hanging brass glass rack over it;
  - nine hanging lamps under the pavilion beams (woven cone shades, warm bulbs,
    one carrying the bar's real light), plus festoon strings from the front posts
    to two bamboo poles on the front terrace;
  - low cushions: two low daybeds with seat and back cushions and throw pillows on
    the front terrace facing the lagoon, two cushion benches along the pavilion
    sides facing the bar, and a floor-cushion circle round a low stone table;
  - an entrance arch with a flower garland and a lit name at the back, stone path
    slabs over the sand, a menu board, kegs and an ice chest, planter palms with
    uplights at the four corners, flower beds along the front edge, path lamps,
    and stone steps down where the sand skirt stands proud of the ground.
Repeated parts are instanced (one ISM actor per part+material, the par_tiki_bars.py
Batch pattern); no engine-cube actors are spawned one by one. Existing materials
only, first choice first, every path checked under unreal/Content/ on this branch;
a missing one stops the run before anything is destroyed.

Where: on dry trusted ground only (traced landscape, natural sand/shore, lawn or a
generic lot pad; never water, a pool or lagoon deck, a road, a roof, furniture or
another job's footprint - another job's surface is refused by its label/prefix,
read from SWARM.md at run time). The whole footprint plus skirt is checked with
Clearance (flatness, dry ground, the River Walk keep-out, other jobs' pieces),
then every piece is built inside it and the box is claimed.

Safety: the only actors ever destroyed are pbmbx_* from a previous run of this
script (destroyed after every material and mesh has loaded, so a missing asset
leaves the old build intact). Nothing existing is moved, hidden, re-materialled
or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_bamboo_bars.py"
Log: par_bamboo_bars.txt next to this script. Safe to re-run (destroys only pbmbx_* first).
Model: Muse Ember 1.1 Free
"""

import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "pbmbx_"
FOLDER = "City/Paradise/BambooBars"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was checked under
# unreal/Content/ on this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": [SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bamboo": [LX + "M_Lifex_Rattan", SF + "MI_SF_AwningCream"],
    "bamboo_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "mat": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "cushion_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "cushion_coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FlowerRed"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_shrub_a"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
}

# Real kit meshes (each loaded before anything is destroyed, like the materials).
# A missing mesh is logged once at load and its builder falls back to the old built
# piece. Paths verified under unreal/Content/ on this branch.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",          # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",        # ~1 m strap-leaf shrub, pivot at the soil
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",   # faces +x at yaw 0, pivot at the floor
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). (bar name, roof sign) per bar.
NAMES = [("LANTERN REEF", "LANTERN REEF BAMBOO BAR"),
         ("BAMBOO SHOAL", "BAMBOO SHOAL"),
         ("PALE MOON LAGOON", "PALE MOON BAMBOO BAR")]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# ---------------------------------------------------------------- site numbers
FP_LX, FP_LY = 2200.0, 2600.0   # sand floor: lx toward the lagoon, ly across the front
RIM = 120.0                     # stone skirt runs this far past the sand
SAND_OVER = 4.0                 # sand top this far over the highest traced ground
SKIRT_BELOW = 60.0              # skirt starts this far under the lowest ground
GRID = 250.0                    # ground-scan pitch
MARGIN = 100.0                  # clearance margin round the skirt
SITE_H = 950.0                  # build height claimed over the ground (palms top it)
MAX_RANGE = 150.0               # allowed ground variation under one bar
INNER_HALF = 3000.0             # buildable square half-size on a resort block (OP.EDGE_KEEP)

# The dry rim bands beyond the resort edge roads (same rects beach_resort.py uses).
SOUTH_BAND = (-136000.0, -56000.0, -128000.0, -122000.0)  # south of S10, faces south (-y)
WEST_BAND = (-146000.0, -140000.0, -118000.0, -98000.0)    # west of K, faces west (-x)

# Ring-3 road rects a bar never touches (streets live here; bars keep 500 cm clear).
ROAD_RECTS = [
    (-139330.0, -7330.0, -121500.0, -118500.0),    # south edge road
    (-139330.0, -136330.0, -121500.0, 109500.0),   # outer (west) edge road
    (-127330.0, -124330.0, -121500.0, 109500.0),   # J-K avenue
    (-139330.0, -115330.0, -109500.0, -106500.0),  # cross street between S9 and S10
]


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
    """The photoreal kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder uses the old piece."""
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


def load_other_prefixes():
    """Every earlier paradise/hangout job's label prefix, read from SWARM.md at run time
    (the layer-5 rule: clear of every earlier job's pieces). Falls back to the
    beach/resort prefixes when the file cannot be read. Our own prefix is left out."""
    hard = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "rsrx_", "psfx_",
            "amwpx_", "pbwx_", "pbvx_", "pbcx_", "pspdx_", "phgx_", "hrsx_", "rsrl_", "pisx_",
            "pbgx_", "pftx_", "hbcx_", "ptkx_", "plux_", "plvx_", "pmbx_", "pcix_")
    try:
        with open(os.path.join(HERE, "..", "Jobs", "SWARM.md")) as fh:
            text = fh.read()
    except Exception as e:  # noqa: BLE001
        log(f"  note: SWARM.md not read ({e}); using {len(hard)} fallback prefixes")
        return hard
    found = set(re.findall(r"`([a-z0-9]+_)`", text))
    found.discard(P)
    keep = tuple(sorted(x for x in found if len(x) <= 8 and x == x.lower()))
    if not keep:
        log("  note: no prefixes parsed from SWARM.md; using fallback list")
        return hard
    log(f"earlier-job prefixes read from SWARM.md: {len(keep)} (own {P} left out)")
    return keep


OTHER_PREFIXES = ()   # filled in run() from SWARM.md (tuple: str.startswith needs one)

# ---------------------------------------------------------------- transforms and instancing


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbmbx_ actor to clean up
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
    if base is not None and base.get_path_name() not in _flagged:   # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "tape",
             "antenna", "bottle", "towel", "flame", "ember", "lawn", "candle", "drink")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only if
    its spot checks out, so a failed bar leaves nothing behind."""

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

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(uniq(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}"), mesh,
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
    """A label that is unique in the run (a re-run destroys all pbmbx_ actors first)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its outward normal)."""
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
        # positive pitch raises local +x (fix2_arts_life precedent)
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (-90.0 if dz < 0 else 90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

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


# ---------------------------------------------------------------- platform and small parts
def platform(b, f, mn):
    """The stone skirt under the whole footprint, the sand floor on it, and the stone
    coping at the sand's edge. The frame already stands at sand top."""
    top = f.oz
    ptop = top - 6.0
    b.box("skirt", "stone", f.ox, f.oy, (mn - SKIRT_BELOW + ptop) / 2.0,
          FP_LX + 2 * RIM, FP_LY + 2 * RIM, ptop - (mn - SKIRT_BELOW), f.yaw)
    f.box("sand_floor", "sand", 0.0, 0.0, -7.0, 0.0, FP_LX - 60.0, FP_LY - 60.0)
    # the lx-side coping runs butt the ly-side coping inner faces, so the four corners
    # are closed; coping is embedded 1 cm so no two top faces sit at the same height
    for lx, ly, sx, sy in ((FP_LX / 2.0 - 15.0, 0.0, 30.0, FP_LY - 30.0),
                           (-(FP_LX / 2.0 - 15.0), 0.0, 30.0, FP_LY - 30.0),
                           (0.0, FP_LY / 2.0 - 15.0, FP_LX - 30.0, 30.0),
                           (0.0, -(FP_LY / 2.0 - 15.0), FP_LX - 30.0, 30.0)):
        f.box("coping", "stone_white", lx, ly, -1.0, 8.0, sx, sy)
    bump("sand floors")


def bamboo_post(f, lx, ly, h=300.0):
    """A bamboo roof post: pale pole with node bands, a brass collar, a stone capital
    and a stone foot disc."""
    f.cyl("post_foot", "stone", lx, ly, -2.0, 8.0, 17.0)
    f.cyl("post_pole", "bamboo", lx, ly, -2.0, h, 9.0)
    for k in range(3):
        f.cyl("post_node", "bamboo_dark", lx, ly, 62.0 + 82.0 * k, 70.0 + 82.0 * k, 10.5)
    f.cyl("post_collar", "brass", lx, ly, h - 22.0, h - 12.0, 11.0)
    f.box("post_capital", "stone_light", lx, ly, h - 8.0, h + 4.0, 26.0, 26.0)
    bump("bamboo posts")


def woven_panel(fp, length, top_h=244.0):
    """One woven bamboo screen in its own frame (ly along the panel, lx its normal):
    rails, close vertical slats, and horizontal straps alternating in front of and
    behind the slats in segments, so it reads woven up close."""
    for zc in (18.0, top_h * 0.52, top_h - 8.0):
        fp.rod("panel_rail", "bamboo_dark", 0.0, 0.0, zc, length, 3.5, roll=90.0)
    yy = -length / 2.0 + 16.0
    while yy <= length / 2.0 - 16.0:
        fp.box("panel_slat", "bamboo", 0.0, yy, 10.0, top_h - 4.0, 3.0, 15.0)
        yy += 28.0
    seg_len = 112.0
    nseg = max(1, int(length / seg_len))
    actual = length / nseg
    for row, zc in enumerate((top_h * 0.26, top_h * 0.52, top_h * 0.78)):
        for s in range(nseg):
            cy = -length / 2.0 + actual * (s + 0.5)
            off = 2.4 if (s + row) % 2 == 0 else -2.4
            fp.box("panel_strap", "bamboo_dark", off, cy, zc - 8.0, zc + 8.0, 3.2, actual - 4.0)
    bump("woven panels")


def hanging_lamp(f, lx, ly):
    """A hanging pavilion lamp: cord to the beam above, a woven cone shade with a
    brass rim, and a warm bulb under it."""
    f.cyl("lamp_cord", "wire", lx, ly, 256.0, 312.0, 0.9)
    f.cone("lamp_shade", "bamboo_dark", lx, ly, 228.0, 262.0, 36.0)
    f.cyl("lamp_rim", "brass", lx, ly, 224.0, 230.0, 35.0)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, 214.0, 7.0, 7.0, 11.0)
    bump("hanging lamps")


def path_lamp(f, lx, ly, h=300.0):
    """A slim path light: dark pole, a brass head with a glowing underside."""
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 15.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 38.0, 4.5)
    f.box("lamp_head", "brass", lx, ly, h - 42.0, h - 28.0, 24.0, 24.0)
    f.box("lamp_glow", "warm_glow", lx, ly, h - 44.0, h - 42.0, 20.0, 20.0)
    bump("path lamps")


def bamboo_stool(f, lx, ly, yaw=0.0):
    """A bar stool: the real kit stool when it loads (faces +x at yaw 0, pivot at the
    floor), else a cream seat on a steel post."""
    if "stool" in REAL:
        f.mesh("bar_stool", MESH_PATHS["stool"], None, lx, ly, 0.0, yaw=yaw)
        bump("bar stools real")
    else:
        f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 20.0)
        f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
        f.cyl("stool_seat", "cushion_cream", lx, ly, 68.0, 77.0, 20.0)
    bump("stools")


def festoon(f, p0, p1, sag=55.0):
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


def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm with an uplight: the real SM_ext_palm mesh scaled to h above the sand when it
    loads, else a slim ringed trunk with a slight lean and drooping fronds. The rng draws are
    the same either way (lean, azimuth, then five per frond), so every later jittered piece
    lands where it landed with the built palm."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    n = 13
    fronds = []
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(310.0, 400.0)
        p = rng.uniform(-4.0, 28.0) if k % 3 == 0 else -rng.uniform(4.0, 28.0)
        p2 = p - rng.uniform(24.0, 40.0)
        rl = rng.uniform(-12.0, 12.0)
        fronds.append((a, ln, p, p2, rl))
    if "palm" in REAL:                 # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        if uplight:
            f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
            f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
        bump("palms")
        return
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh - 2.0, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_bark", x, y, top + 20.0, 34.0, 34.0, 55.0)
    for a, ln, p, p2, rl in fronds:
        l1 = l2 = ln * 0.52
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
               l1, 36.0, 2.5, yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0,
               l1, 24.0, 2.5, yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    bump("palms")


def palm_planter(f, rng, lx, ly, size=180.0):
    """A square stone planter with soil, a palm and four shrubs round it."""
    t = 18.0
    h = 48.0
    x0, x1, y0, y1 = lx - size / 2.0, lx + size / 2.0, ly - size / 2.0, ly + size / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                          (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("planter_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:                                      # long caps run past the ends, short caps fit between
            f.box("planter_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 5.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("planter_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 5.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("planter_soil", "soil", lx, ly, h - 8.0, h, size - 2 * t, size - 2 * t)
    palm(f, rng, lx, ly, h, rng.uniform(600.0, 720.0))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = lx + sx * (size / 2.0 - 42.0), ly + sy * (size / 2.0 - 42.0)
            if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
                f.mesh("planter_shrub", MESH_PATHS["shrub"], None, px, py, h,
                       yaw=float((int(px * 3) + int(py * 7)) % 360), sx=0.5)
            else:
                f.ell("planter_shrub", "box_leaf", px, py, h + 26.0, 26.0, 24.0, 26.0)
    bump("palm planters")


def flower_bed(f, rng, lx, ly, length, width):
    """A long low stone bed (length across ly) with clipped shrubs and hibiscus flowers."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - width / 2.0, lx + width / 2.0, ly - length / 2.0, ly + length / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                          (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, width - 2 * t, length - 2 * t)
    n = max(2, int(length / 70.0))
    for i in range(n):
        yy = ly - length / 2.0 + 45.0 + (length - 90.0) * i / max(1, n - 1)
        jx = lx + rng.uniform(-6.0, 6.0)          # same draw either way (mesh or ellipsoid)
        if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, jx, yy, h,
                   yaw=float((int(jx * 3) + int(yy * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", jx, yy, h + 28.0, width * 0.22, 28.0, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", lx - width * 0.20, yy + 14.0, h + 22.0, 12.0, 11.0, 8.0)
            f.ell("bed_flower_heart", "flower_gold", lx - width * 0.20, yy + 14.0, h + 27.0, 4.0, 4.0, 4.0)
    bump("flower beds")


def daybed(f, mk):
    """A low daybed in its own subframe, front facing local +lx: stone base, mattress,
    three seat cushions, three back cushions and two throw pillows."""
    f.box("daybed_base", "stone", 0.0, 0.0, -2.0, 32.0, 95.0, 230.0)
    f.box("daybed_mattress", mk, 0.0, 0.0, 32.0, 48.0, 88.0, 220.0)
    for i, cy in enumerate((-72.0, 0.0, 72.0)):
        f.box("daybed_seat", mk, 4.0, cy, 48.0, 62.0, 76.0, 66.0)
        f.box("daybed_back", mk, -38.0, cy, 48.0, 96.0, 15.0, 64.0)
    for s, pyaw in ((-1.0, 18.0), (1.0, -14.0)):
        f.ell("daybed_pillow", "cushion_coral" if s < 0 else "cushion_teal",
              -22.0, s * 86.0, 72.0, 13.0, 26.0, 24.0, yaw=pyaw)
    bump("daybeds")


# ---------------------------------------------------------------- the round bar
BAR_C = (-230.0, 0.0)   # round bar centre in the sand frame (lx, ly)
BAR_R = 250.0           # counter ring radius to its centreline


def round_bar(f):
    """The round bar: a segmented counter ring (stone top, bamboo-slat outer face,
    brass foot rail, LED strip under the top), stools outside facing in, a central
    bottle island with a tiered shelf and a hanging glass rack over it."""
    cx, cy = BAR_C
    n = 20
    chord_base = 2.0 * (BAR_R + 31.0) * math.sin(math.pi / n)     # outer corners butt closed
    chord_top = 2.0 * (BAR_R + 43.0) * math.sin(math.pi / n)
    for k in range(n):
        a = k * 360.0 / n
        px, py = rel(cx, cy, a, BAR_R, 0.0)
        sf = f.sub(px, py, yaw=a)
        lift = 0.6 if k % 2 else 0.0          # butted stone tops never share one plane
        sfp = f.sub(px, py, yaw=a, z=lift)
        # recessed black plinth ring, slightly inside the base ring
        qx, qy = rel(cx, cy, a, BAR_R - 8.0, 0.0)
        pf = f.sub(qx, qy, yaw=a)
        pf.box("bar_plinth", "black", 0.0, 0.0, -2.0, 8.0, 54.0,
               2.0 * (BAR_R - 8.0 + 27.0) * math.sin(math.pi / n))
        sf.box("bar_base", "bamboo", 0.0, 0.0, 6.0, 92.0, 62.0, chord_base)
        for sy in (-24.0, 0.0, 24.0):
            sf.box("bar_slat", "bamboo_dark", 32.5, sy, 10.0, 90.0, 3.0, 16.0)
        sfp.box("bar_top", "table_top", 0.0, 0.0, 92.0, 100.0, 86.0, chord_top)
        sf.box("bar_led", "warm_glow", 33.0, 0.0, 88.0, 91.0, 3.0, chord_base - 18.0)
        sf.rod("bar_footrail", "brass", 48.0, 0.0, 28.0, chord_base - 14.0, 3.0, roll=90.0)
        for sy in (-20.0, 20.0):
            sf.box("bar_bracket", "brass", 40.0, sy, 25.0, 29.0, 18.0, 4.0)
    # stools outside the ring, facing the bar centre
    for k in range(8):
        a = 22.5 + k * 45.0
        sx, sy = rel(cx, cy, a, BAR_R + 105.0, 0.0)
        bamboo_stool(f, sx, sy, yaw=a + 180.0)
    # central bottle island (bartender's ring inside the counter inner face leaves ~130 cm)
    f.cyl("island_base", "stone", cx, cy, -2.0, 92.0, 85.0)
    for z0 in (28.0, 76.0):
        f.cyl("island_band", "brass", cx, cy, z0, z0 + 5.0, 87.0)
    f.cyl("island_top", "table_top", cx, cy, 92.0, 100.0, 98.0)
    for sx, sy in ((-52.0, 0.0), (52.0, 0.0), (0.0, -52.0), (0.0, 52.0)):
        f.box("island_shelf_post", "dark_metal", cx + sx, cy + sy, 100.0, 152.0, 7.0, 7.0)
    f.cyl("island_shelf", "dark_metal", cx, cy, 150.0, 154.0, 72.0)
    for k in range(8):
        a = k * 45.0 + 10.0
        bx, by = rel(cx, cy, a, 58.0, 0.0)
        bk = ("bottle_wine", "bottle_gin", "bottle_champagne")[(k) % 3]
        if bk in REAL:
            f.mesh("island_bottle", MESH_PATHS[bk], None, bx, by, 100.0,
                   yaw=float((k * 41) % 360), sx=0.9)
            bump("island bottles real")
        else:
            f.cyl("island_bottle", "bottle", bx, by, 100.0, 122.0, 3.4)
            f.cyl("island_bottle_neck", "bottle", bx, by, 122.0, 130.0, 1.3)
        bump("island bottles")
    for k in range(6):
        a = k * 60.0 + 25.0
        bx, by = rel(cx, cy, a, 48.0, 0.0)
        bk = ("bottle_wine", "bottle_gin", "bottle_champagne")[(k + 1) % 3]
        if bk in REAL:
            f.mesh("shelf_bottle", MESH_PATHS[bk], None, bx, by, 154.0,
                   yaw=float((k * 67 + 20) % 360), sx=0.85)
        else:
            f.cyl("shelf_bottle", "bottle", bx, by, 154.0, 175.0, 3.2)
            f.cyl("shelf_bottle_neck", "bottle", bx, by, 175.0, 182.0, 1.2)
        bump("shelf bottles")
    # glasses waiting on the counter top and on the island top
    for ci, a in enumerate((35.0, 140.0, 250.0)):
        gx, gy = rel(cx, cy, a, BAR_R, 0.0)
        gk = "glass_wine" if ci % 2 == 0 else "glass_rocks"
        if gk in REAL:
            f.mesh("counter_glass", MESH_PATHS[gk], None, gx, gy, 100.0)
        else:
            f.cyl("counter_glass", "glass_teal", gx, gy, 100.0, 110.0, 4.0)
            f.cyl("counter_drink", "fruit_orange", gx, gy, 104.0, 105.5, 3.2)
    for ci, a in enumerate((70.0, 200.0, 320.0)):
        gx, gy = rel(cx, cy, a, 30.0, 0.0)
        gk = "glass_rocks" if ci % 2 == 0 else "glass_wine"
        if gk in REAL:
            f.mesh("island_glass", MESH_PATHS[gk], None, gx, gy, 100.0)
        else:
            f.cyl("island_glass", "glass_teal", gx, gy, 100.0, 109.0, 3.6)
    # hanging brass glass rack over the island, rods up to the crossing beams
    for k in range(12):
        a = k * 30.0
        px, py = rel(cx, cy, a, 130.0, 0.0)
        sf = f.sub(px, py, yaw=a)
        sf.rod("rack_ring", "brass", 0.0, 0.0, 206.0, 2.0 * 130.0 * math.sin(math.pi / 12.0) - 4.0, 2.0, roll=90.0)
        f.cyl("rack_glass", "glass_teal", px, py, 188.0, 200.0, 3.4)
    for a in (0.0, 90.0, 180.0, 270.0):
        px, py = rel(cx, cy, a, 130.0, 0.0)
        f.cyl("rack_rod", "brass", px, py, 205.0, 310.0, 1.6)
    f.light("bar_light", cx, cy, 238.0, 520.0, 1300.0)
    bump("round bars")


# ---------------------------------------------------------------- the pavilion
def pavilion(f, name, sign):
    """The woven bamboo pavilion: banded posts, stacked beams, woven screens on the
    back and sides (doorway in the back middle, open corners at the front), a woven
    mat roof on rafters, a lit sign over the front, hanging lamps, menu, kegs."""
    # posts: back row with a doorway gap between ly -220..220, front row of four
    for ly in (-850.0, -220.0, 220.0, 850.0):
        bamboo_post(f, -780.0, ly, 300.0)
    for ly in (-850.0, -280.0, 280.0, 850.0):
        bamboo_post(f, 320.0, ly, 300.0)
    # longitudinal beams (along lx) sit on the post capitals; cross beams stack on them
    for ly in (-850.0, -280.0, 0.0, 280.0, 850.0):
        f.box("beam_long", "bamboo_dark", -230.0, ly, 296.0, 310.0, 1120.0, 14.0)
    for lx in (-780.0, -230.0, 320.0):
        f.box("beam_cross", "bamboo_dark", lx, 0.0, 310.0, 324.0, 14.0, 1728.0)
    # woven screens: back wall (two panels, doorway between), side walls (rear panel
    # plus a shorter panel, front corner left open to the terrace)
    woven_panel(f.sub(-780.0, -535.0, yaw=0.0), 630.0)
    woven_panel(f.sub(-780.0, 535.0, yaw=0.0), 630.0)
    # doorway lintel woven panel above the opening
    lint = f.sub(-780.0, 0.0, yaw=0.0)
    lint.rod("lintel_rail", "bamboo_dark", 0.0, 0.0, 246.0, 440.0, 3.5, roll=90.0)
    lint.rod("lintel_rail", "bamboo_dark", 0.0, 0.0, 294.0, 440.0, 3.5, roll=90.0)
    yy = -196.0
    while yy <= 196.0:
        lint.box("lintel_slat", "bamboo", 0.0, yy, 246.0, 294.0, 3.0, 15.0)
        yy += 28.0
    woven_panel(f.sub(-465.0, -850.0, yaw=-90.0), 630.0)
    woven_panel(f.sub(-15.0, -850.0, yaw=-90.0), 270.0)
    woven_panel(f.sub(-465.0, 850.0, yaw=90.0), 630.0)
    woven_panel(f.sub(-15.0, 850.0, yaw=90.0), 270.0)
    # posts carry the free front ends of the side screens (the opening to the terrace
    # stays between lx 120 and the front corner post at lx 320)
    for ly in (-850.0, 850.0):
        bamboo_post(f, 120.0, ly, 296.0)
    # low woven screens angled at the front terrace corners (define it, do not block the lagoon)
    for s, syaw in ((-1.0, -35.0), (1.0, 35.0)):
        sp = f.sub(740.0, s * 1060.0, yaw=syaw)
        woven_panel(sp, 420.0, top_h=140.0)
        for ey in (-210.0, 210.0):
            sp.cyl("screen_post", "bamboo", 0.0, ey, -2.0, 146.0, 6.0)
            sp.cyl("screen_post_node", "bamboo_dark", 0.0, ey, 122.0, 130.0, 7.2)
    # roof: ridge along lx (ly 0, z 430), eaves at ly +-1050, z 315, ends lx -950..470.
    # Positive roll turns local +y toward -z, so the +ly plane takes +ang (outer edge down).
    ang = math.degrees(math.atan2(115.0, 1050.0))
    f.box("ridge_beam", "bamboo_dark", -240.0, 0.0, 418.0, 432.0, 1420.0, 16.0)
    for s in (-1.0, 1.0):
        f.boxc("roof_mat", "mat", -240.0, s * 525.0, 372.0, 1420.0, 1060.0, 10.0, roll=s * ang)
        # woven mat seams across the slope and bands along it, following the plane
        for mx in range(-880, 401, 200):
            f.boxc("roof_seam", "bamboo_dark", float(mx), s * 525.0, 378.0, 6.0, 1040.0, 4.0, roll=s * ang)
        for u in (0.18, 0.42, 0.66, 0.90):
            ly = s * 1050.0 * u
            zc = 430.0 - 115.0 * u + 6.0
            f.boxc("roof_band", "bamboo", -240.0, ly, zc, 1400.0, 14.0, 4.0, roll=s * ang)
        for rx in range(-880, 401, 280):
            f.bar("roof_rafter", "dark_metal", float(rx), s * 1000.0, 318.0, float(rx), s * 30.0, 424.0, 8.0)
        # eave fringe: short woven strips hanging from the eave edge
        ex = -940.0
        while ex <= 460.0:
            f.box("eave_fringe", "bamboo_dark", ex, s * 1050.0, 272.0, 315.0, 16.0, 3.0)
            ex += 46.0
        for ex in (-950.0, 470.0):       # gable rafters at the two open roof ends
            f.bar("gable_rafter", "dark_metal", float(ex), s * 1010.0, 322.0, float(ex), s * 20.0, 424.0, 9.0)
    f.rod("roof_ridge_roll", "bamboo_dark", -240.0, 0.0, 436.0, 1440.0, 13.0, pitch=90.0)
    # lit sign over the front beam, facing the lagoon (+lx), hung between the mid front posts
    f.box("sign_panel", "dark_metal", 331.0, 0.0, 230.0, 298.0, 6.0, 500.0)
    for sy in (-180.0, 180.0):
        f.box("sign_hanger", "dark_metal", 331.0, sy, 298.0, 312.0, 8.0, 6.0)
    f.box("sign_trim", "warm_glow", 335.5, 0.0, 232.0, 236.0, 3.0, 480.0)
    f.text("sign_text", sign, 337.0, 0.0, 264.0, 27.0, (255, 226, 180), yaw=0.0)
    # hanging lamps under the cross beams
    for lx in (-780.0, -230.0, 320.0):
        for ly in (-560.0, 0.0, 560.0):
            hanging_lamp(f, lx, ly)
    # menu board on a post inside the back-left corner, facing the bar (+lx)
    f.cyl("menu_post", "dark_metal", -650.0, -550.0, -2.0, 170.0, 5.0)
    f.box("menu_board", "black", -650.0, -550.0, 112.0, 166.0, 4.0, 120.0)
    f.text("menu_text", "COCONUT COOLERS", -645.0, -550.0, 150.0, 10.0, (255, 226, 180), yaw=0.0)
    f.text("menu_text2", "LAGOON BITES", -645.0, -550.0, 134.0, 10.0, (255, 226, 180), yaw=0.0)
    # kegs and an ice chest in the back-right corner, clear of the side bench
    for ly in (620.0, 500.0):
        f.cyl("keg", "steel", -650.0, ly, -2.0, 80.0, 24.0)
        f.cyl("keg_rim", "dark_metal", -650.0, ly, 80.0, 86.0, 19.0)
    f.box("ice_chest", "render", -650.0, 380.0, -2.0, 48.0, 56.0, 84.0)
    f.box("ice_chest_lid", "steel", -650.0, 380.0, 48.0, 53.0, 62.0, 90.0)
    bump("woven pavilions")


# ---------------------------------------------------------------- terrace, entrance, steps
def front_terrace(f, rng):
    """The open front terrace facing the lagoon: two low daybeds, a floor-cushion
    circle, flower beds, path lamps, festoon poles and string lights to the pavilion."""
    daybed(f.sub(620.0, -560.0, yaw=0.0), "cushion_cream")
    daybed(f.sub(620.0, 560.0, yaw=0.0), "cushion_teal")
    # floor-cushion circle round a low stone table, centre front
    f.cyl("circle_table_base", "stone", 720.0, 0.0, -2.0, 36.0, 55.0)
    f.cyl("circle_table_top", "table_top", 720.0, 0.0, 36.0, 42.0, 66.0)
    for k, a in enumerate((45.0, 135.0, 225.0, 315.0)):
        px, py = rel(720.0, 0.0, a, 118.0, 0.0)
        mk = ("cushion_teal", "cushion_cream", "cushion_coral", "cushion_cream")[k]
        f.cyl("floor_cushion", mk, px, py, -2.0, 14.0, 44.0)
        f.cyl("floor_cushion_top", mk, px, py, 14.0, 19.0, 36.0)
    f.cyl("circle_drink", "glass_teal", 700.0, -18.0, 42.0, 52.0, 4.0)
    f.cyl("circle_drink2", "fruit_orange", 745.0, 20.0, 42.0, 51.0, 3.4)
    # flower beds along the front edge and path lamps
    flower_bed(f, rng, 1020.0, -450.0, 400.0, 70.0)
    flower_bed(f, rng, 1020.0, 450.0, 400.0, 70.0)
    for ly in (-700.0, 700.0):
        path_lamp(f, 950.0, ly, h=300.0)
    # festoon poles at the front corners, strings to the pavilion front posts and across
    for s in (-1.0, 1.0):
        bamboo_post(f, 1020.0, s * 1200.0, 330.0)
    festoon(f, (1020.0, -1200.0, 326.0), (1020.0, 1200.0, 326.0), sag=60.0)
    festoon(f, (320.0, -850.0, 300.0), (1020.0, -1200.0, 326.0), sag=45.0)
    festoon(f, (320.0, 850.0, 300.0), (1020.0, 1200.0, 326.0), sag=45.0)
    f.light("terrace_light", 720.0, 0.0, 300.0, 380.0, 1400.0, (255, 205, 155))
    bump("front terraces")


def entrance(f, name):
    """The entrance at the back: a bamboo arch with a flower garland and a lit name
    facing whoever arrives, stone path slabs over the sand to the doorway, path lamps."""
    for s in (-1.0, 1.0):
        bamboo_post(f, -1050.0, s * 250.0, 300.0)
    f.box("gate_beam", "bamboo_dark", -1050.0, 0.0, 300.0, 316.0, 14.0, 560.0)
    f.box("gate_panel", "bamboo", -1050.0, 0.0, 218.0, 302.0, 6.0, 430.0)
    for gy in range(-196, 197, 56):     # woven slat strips on the arrival face
        f.box("gate_slat", "bamboo_dark", -1054.0, float(gy), 226.0, 296.0, 2.0, 16.0)
    f.box("gate_trim", "warm_glow", -1055.0, 0.0, 220.0, 224.0, 3.0, 410.0)
    f.text("gate_text", name, -1056.0, 0.0, 260.0, 26.0, (255, 226, 180), yaw=180.0)
    # garland hung on the arrival face of the gate panel (lx -1058), clear of the panel
    f.rod("garland_wire", "wire", -1058.0, 0.0, 292.0, 440.0, 1.2, roll=90.0)
    for k in range(8):
        yy = -196.0 + 56.0 * k
        f.ell("garland_leaf", "box_leaf", -1058.0, yy, 284.0, 10.0, 8.0, 6.0)
        f.ell("garland_flower", "flower_red" if k % 2 == 0 else "flower_gold",
              -1058.0, yy, 276.0, 7.0, 7.0, 5.0)
    for lx in (-990.0, -890.0):
        f.box("path_slab", "pavers", lx, 0.0, -2.0, 4.0, 72.0, 190.0)
    for ly in (-270.0, 270.0):
        path_lamp(f, -960.0, ly, h=300.0)
    bump("entrance arches")


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, what):
    """Stone steps from the sand edge outward down to the traced ground when it stands more
    than 25 cm proud there. Returns the tread count (0 when none)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the sand, none built")
        return 0
    drop = f.oz - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 12 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for {n} risers, none built")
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
    px, py = -out_ly, out_lx
    for k in range(n - 1):
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone_light", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone_light", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, f.oz)
    bump("step flights")
    return n


def build_bar(clear, b, rng, spot, names):
    """One whole bamboo bar on its own Batch. Raises on any builder error (the caller rolls
    the whole bar back)."""
    name, sign = names
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, spot["mn"])
    entrance(f, name)
    pavilion(f, name, sign)
    round_bar(f)
    # cushion benches along the pavilion sides, facing the bar
    daybed(f.sub(-450.0, -735.0, yaw=90.0), "cushion_teal")
    daybed(f.sub(-450.0, 735.0, yaw=-90.0), "cushion_cream")
    front_terrace(f, rng)
    for lx, ly in ((880.0, -1020.0), (880.0, 1020.0), (-880.0, -1020.0), (-880.0, 1020.0)):
        palm_planter(f, rng, lx, ly)
    # steps down at the entrance and at the front terrace where the sand stands proud
    step_flight(clear, f, -FP_LX / 2.0 - RIM, 0.0, -1.0, 0.0, 360.0, f"{name} gate steps")
    step_flight(clear, f, FP_LX / 2.0 + RIM, 0.0, 1.0, 0.0, 500.0, f"{name} terrace steps")
    bump("bamboo bars")


# ---------------------------------------------------------------- ground scan and spot search
# Dry trusted ground only. Anything naming water, a pool, a lagoon surface, a road, a
# roof, furniture or another job's pieces refuses the spot. Thin surfaces from other
# jobs (decks, sand trays under 40 cm) do not block Clearance, so their labels and
# prefixes are refused here: never build on a piece another job made. The one
# exception is the generic grid lot pad (gridx_lot_pad), city ground no district
# building stands on if the footprint traces show it everywhere.
GROUND_WORDS = ("sand", "beach", "shore", "coast", "dune", "lawn", "grass", "ground",
                "terrain", "lot", "pad")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana",
               "canopy", "pergola", "wall", "rail", "sign", "house", "gar_slab",
               "rt_deck", "htl_", "villa_body", "villa_core", "bc_house", "sofa",
               "chair", "lounger", "daybed", "table", "bench", "fire", "fountain",
               "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower",
               "topiary", "counter", "bar_", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_",
               "slab", "apron", "walkway", "sidewalk", P)

_world = [None]
_tcache = {}


def trace_point(x, y):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key in _tcache:
        return _tcache[key]
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = []
    out = (None, "")
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0]:
            break
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            out = (t[5].z, "landscape")
        else:
            out = (t[5].z, (actor.get_actor_label() if actor is not None else ""))
        break
    _tcache[key] = out
    return out


def is_dry(label):
    """True when a traced hit names dry ground a bar may stand on: never water, a road,
    a roof, furniture, or another job's pieces (their prefixes are read from SWARM.md
    at run time). The generic grid lot pad is the one other-job surface allowed."""
    if label == "landscape":
        return True
    low = label.lower()
    if low.startswith("gridx_") and "lot_pad" in low:
        return True
    if low.startswith(OTHER_PREFIXES):
        return False
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def try_spot(clear, cx, cy, yaw, what=""):
    """5 quick traces, then the full grid under the skirt, then Clearance, then a
    cross-check against city_clear's own ground trace. Returns (mn, mx, aabb, labels)
    or (None, reason)."""
    ahw = (FP_LX + 2 * RIM) / 2.0
    ahd = (FP_LY + 2 * RIM) / 2.0
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    probes = [(cx, cy)] + [rel(cx, cy, yaw, dx, dy) for dx, dy in
                           ((ahw, ahd), (-ahw, ahd), (ahw, -ahd), (-ahw, -ahd))]
    if any(RWK.rw_keepout(px, py) for (px, py) in probes):
        return None, "inside the River Walk keep-out"
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy)
        if z is None:
            return None, "no ground under the footprint"
        if not is_dry(label):
            return None, f"not dry trusted ground ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, "ground varies too much"
    zs = []
    labels = {}
    nx = max(3, int(round((FP_LX + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_LY + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_LX + 2 * RIM) * i / nx
            dy = -ahd + (FP_LY + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            if RWK.rw_keepout(wx, wy):
                return None, "inside the River Walk keep-out"
            z, label = trace_point(wx, wy)
            if z is None:
                return None, "no ground under the footprint"
            if not is_dry(label):
                return None, f"not dry trusted ground ({label})"
            labels[label] = labels.get(label, 0) + 1
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_LX + 2 * RIM, FP_LY + 2 * RIM, yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - SKIRT_BELOW - 20.0, mx + SAND_OVER + SITE_H,
                           margin=MARGIN)
    if why is not None:
        return None, f"blocked by {why}"
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    top_labels = ", ".join(f"{k} ({v})" for k, v in sorted(labels.items(), key=lambda kv: -kv[1])[:3])
    return (mn, mx, (x0, x1, y0, y1), top_labels), None


def lagoon_dir(cx, cy):
    """(yaw degrees toward the water, water label) for the nearest lagoon/pool water hit
    within 120 m in the four world cardinal directions, lagoon-labelled hits first;
    (None, '') when none is found. Yaw is the direction's angle, so a bar turned to it
    faces the water with its local +lx."""
    dirs = ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))
    for want_lagoon in (True, False):
        k = 1000.0
        while k <= 12000.0:
            for dx, dy in dirs:
                for lat in (-1500.0, 0.0, 1500.0):
                    x = cx + dx * k - dy * lat
                    y = cy + dy * k + dx * lat
                    if RWK.rw_keepout(x, y):
                        continue
                    z, label = trace_point(x, y)
                    if z is None:
                        continue
                    low = label.lower()
                    if "water" not in low and "ocean" not in low:
                        continue
                    if want_lagoon and "lagoon" not in low:
                        continue
                    return math.degrees(math.atan2(dy, dx)), label
            k += 1000.0
    return None, ""


def water_seaward(cx, cy, yaw):
    """True when lagoon/pool/sea water (a water-labelled hit) lies within 120 m in the
    local +lx direction from the footprint's front edge."""
    k = FP_LX / 2.0 + 500.0
    while k <= FP_LX / 2.0 + 12000.0:
        for lat in (-2000.0, -1000.0, 0.0, 1000.0, 2000.0):
            x, y = rel(cx, cy, yaw, k, lat)
            z, label = trace_point(x, y)
            if z is not None:
                low = label.lower()
                if "water" in low or "ocean" in low:
                    return True
        k += 1000.0
    return False


def clear_of_roads(cx, cy, yaw):
    """True when the footprint plus its skirt keeps 500 cm clear of every ring-3 road rect."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_LX + 2 * RIM + 1000.0, FP_LY + 2 * RIM + 1000.0, yaw)
    for rx0, rx1, ry0, ry1 in ROAD_RECTS:
        if x0 < rx1 and rx0 < x1 and y0 < ry1 and ry0 < y1:
            return False
    return True


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_resort_spots(clear, want, tally, found):
    """Accepted spots on the Lagoon Resort blocks, centre-out per block, front turned
    toward the lagoon water probed nearest. One bar per block."""
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    lim = INNER_HALF - 100.0 - max(FP_LX, FP_LY) / 2.0 - RIM
    offs = block_offsets(lim)
    for block in block_order:
        if len(found) >= want:
            break
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            yaw, wlabel = lagoon_dir(cx, cy)
            if yaw is None:
                tally["no lagoon water within 120 m"] = tally.get("no lagoon water within 120 m", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx, aabb, top_labels = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "labels": top_labels,
                          "where": f"resort block {block}, water {wlabel}"})
            break        # one bar per block; move on so the bars spread over the resort
    return found


def find_rim_spots(clear, band, yaw, want, tally, found):
    """Accepted spots in a rim band (1000 cm candidate grid), front facing the band's
    outward direction, with water probed seaward."""
    x0, x1, y0, y1 = band
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * (FP_LX / 2.0 + RIM) + abs(math.sin(r)) * (FP_LY / 2.0 + RIM)
    hy = abs(math.sin(r)) * (FP_LX / 2.0 + RIM) + abs(math.cos(r)) * (FP_LY / 2.0 + RIM)
    gx0, gx1 = x0 + hx + 100.0, x1 - hx - 100.0
    gy0, gy1 = y0 + hy + 100.0, y1 - hy - 100.0
    if gx0 > gx1 or gy0 > gy1:
        tally["band too narrow for the footprint"] = tally.get("band too narrow for the footprint", 0) + 1
        return found
    nx = max(1, int((gx1 - gx0) / 1000.0))
    ny = max(1, int((gy1 - gy0) / 1000.0))
    for i in range(nx + 1):
        if len(found) >= want:
            break
        for j in range(ny + 1):
            if len(found) >= want:
                break
            cx = gx0 + (gx1 - gx0) * i / max(1, nx)
            cy = gy0 + (gy1 - gy0) * j / max(1, ny)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            if not clear_of_roads(cx, cy, yaw):
                tally["too near a ring-3 road"] = tally.get("too near a ring-3 road", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_seaward(cx, cy, yaw):
                tally["no water within 120 m seaward"] = tally.get("no water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb, top_labels = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "labels": top_labels, "where": f"rim band {band}"})
            break        # one bar per grid row; keep scanning other rows for the next
    return found


# ---------------------------------------------------------------- run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_real_meshes()
    global OTHER_PREFIXES
    OTHER_PREFIXES = tuple(load_other_prefixes())
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water stays False: every shore here is inland lagoon-resort ground and the
    # bay-water rectangles in city_clear must never count as clear building ground.
    clear = CC.Clearance(own_prefix=P, log=log)
    # One shared spot list: each finder appends to it (and wants are totals in it),
    # so the bars spread across systems and never overlap each other.
    spots = []
    tally_all = {}

    def merge_tally(tally):
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v

    tally = {}
    find_resort_spots(clear, 2, tally, spots)
    merge_tally(tally)
    log(f"Lagoon Resort blocks: {len(spots)} bar spot(s) found")
    if len(spots) < 3:
        tally = {}
        find_rim_spots(clear, SOUTH_BAND, -90.0, 3, tally, spots)
        merge_tally(tally)
        log(f"south rim band: {len(spots)} bar spot(s) found so far")
    if len(spots) < 3:
        tally = {}
        find_rim_spots(clear, WEST_BAND, 180.0, 3, tally, spots)
        merge_tally(tally)
        log(f"west rim band: {len(spots)} bar spot(s) found so far")
    plan = [(NAMES[i % len(NAMES)], spot) for i, spot in enumerate(spots[:3])]

    built = []
    for names, spot in plan:
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"], names[0])
        if got is None:
            log(f"skip {names[0]}: spot no longer clear ({reason})")
            SKIPPED.append(names[0])
            continue
        # refresh the traced heights (same spot, same yaw: the re-check above is authoritative)
        spot = dict(spot)
        spot["mn"], spot["mx"], spot["aabb"], spot["labels"] = got[0], got[1], got[2], got[3]
        # the spot must also pass Clearance.is_clear itself before anything is built
        # (is_clear logs the blocker; clear.skipped counts it)
        x0, x1, y0, y1 = spot["aabb"]
        if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - SKIRT_BELOW - 20.0,
                              spot["mx"] + SAND_OVER + SITE_H, margin=MARGIN,
                              what=f"{names[0]} final check"):
            SKIPPED.append(names[0])
            continue
        b = Batch()
        rng = random.Random(7110 + len(built))
        snap = b.snapshot()
        try:
            build_bar(clear, b, rng, spot, names)
        except Exception:
            b.rollback(snap)
            log(f"builder failed for {names[0]} (bar discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(names[0])
            continue
        b.flush()
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - SKIRT_BELOW - 20.0,
                    spot["mx"] + SAND_OVER + SITE_H)
        built.append(names[0])
        log(f"built {names[0]} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
            f"{spot['where']}, ground {spot['mn']:.0f}..{spot['mx']:.0f}, sand top "
            f"{spot['mx'] + SAND_OVER:.0f}, traces: {spot.get('labels', '?')}")
    log(f"bamboo bars built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("bamboo bars", "sand floors", "woven pavilions", "woven panels", "bamboo posts",
                "round bars", "stools", "bar stools real", "island bottles", "island bottles real",
                "shelf bottles", "hanging lamps", "daybeds", "front terraces", "entrance arches",
                "festoon spans", "festoon bulbs", "palms", "palms real", "palm planters",
                "flower beds", "path lamps", "step flights", "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")
    log(f"clearance skips: {clear.skipped}; vegetation cleared: {clear.cleared}")


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
finally:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
    print(f"wrote {LOG_PATH}")
