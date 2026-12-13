"""par_hammock_bars (SWARM.md job 652, label prefix phbsx_, folder City/Paradise/HammockBars).

Ryan's request, word for word (SWARM.md row 652): "Hammock bars on the beaches: palm posts
strung with hammocks, a thatched bar, low tables, lanterns, a sand path to the water |
`phbsx_` | `City/Paradise/HammockBars` |  | open".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai +
Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual
world!"

Governing rules (SWARM.md "Paradise layer 4 (650-669, Dec 13): add-only", word for word):
"Same rules as 630-649: your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. 659 and 660 must be rideable: a continuous track or slope the user can follow,
with a walkable start. 655 adds the lounge inside an existing tower's top floor only (never a
new tower). 653 builds on the river's own banks, never in the boat lane. Every RULES.md pass
holds. No final pass." (630-649: "Same rules as 550-569 and 573-592: your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and
log where that finds nothing usable. Invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces."; 550-569 add: additions
only, never inside another job's footprint, 551 sits on sand only and never cuts a beach from
318-323. Every RULES.md pass holds, cross-check by another AI family. No final pass.)

What it builds (found at run time, nothing guessed in advance): up to four open-air hammock
bars on natural shore sand beside a beach or the marina water, in three systems tried in
order:
  1. the north pad's natural shore (the Marina pad's waterfront);
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort"));
  3. the far coast (tower_city_bay.coast()'s polar ring, outside the sea-channel sector,
     up to two bars here).
Each bar is a stone-edged sand floor (22 x 14 m) following the ground under it, with:
  - four hammocks strung between palm-log posts: stout planted palm-trunk posts with ring
    bands and soil mounds, set in pairs 4.2 m apart with slight opposing leans, a sagging
    segmented cloth sling (cream, teal, navy, sage cloth in turn) tied by ropes to both
    posts at 2.0 m;
  - a thatched bar at the landward end: a straight bamboo-clad counter with a stone top,
    brass foot rail and warm LED strip, four bamboo stools, a back bottle shelf with a lit
    strip, cocktails on the tops, a layered cream thatch roof on four carved posts with
    rafters, battens, a ridge roll and an eave fringe, and a lit invented-name sign facing
    the water;
  - two low lounge tables with floor cushions, three loungers with a side table and an
    umbrella, all facing the water;
  - lanterns everywhere: tiki torches round the floor (two carrying a real warm light),
    four festoon poles with string lights over the floor, hanging lanterns under the bar
    roof, path lamps along the sand path, uplights at the shade palms;
  - a sand path to the water: pale stone stepping discs from the floor's water edge toward
    the water with alternating lantern posts, stone steps where the floor stands proud;
  - a flower-hung entrance arch with the bar's invented name at the landward arrival, two
    shade palms with uplights, two palm planters and two flower beds.
Repeated parts are instanced (one ISM actor per part+material, the beach_resort.py /
par_tiki_bars.py Batch pattern); no engine-cube actors are spawned one by one. Existing
materials only, first choice first, every path checked under unreal/Content/ on this branch;
a missing one stops the run before anything is destroyed.

Where: on natural shore ground only (traced labels naming sand, beach, shore, coast or
dunes, or bare landscape), never on a beach-club tray from 318-323, the boardwalk pier
(392), another paradise/hangout piece or a road/roof/water surface. The +lx axis of every
bar faces open water or shore within 120 m (probed before the spot is accepted), so the
sand path runs toward the water. The whole footprint is checked with Clearance (flatness,
dry trusted ground, bay water level, other jobs' pieces), then every piece is built inside
it and the box is claimed.

Safety: the only actors ever destroyed are phbsx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden
by this job.

Run in the live editor (PC session only):
    py "Scripts/par_hammock_bars.py"
Log: par_hammock_bars.txt next to this script. Safe to re-run (destroys only phbsx_* first).
Model: Muse Spark 1.3 Contributor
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

P = "phbsx_"
FOLDER = "City/Paradise/HammockBars"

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
    "stone_light": ["/Game/City/Storefronts/M_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "bamboo": [LX + "M_Lifex_Rattan", SF + "MI_SF_AwningCream"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_UmbCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_shrub_a"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle", LX + "M_Lifex_Black"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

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
NAMES = [("HAMMOCK HARBOUR", "HAMMOCK HARBOUR BAR"), ("SWAY COVE", "SWAY COVE BAR"),
         ("PALM SWAY CLUB", "PALM SWAY BAR"), ("DUNE REST", "DUNE REST BAR")]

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
FP_W, FP_D = 2200.0, 1400.0     # sand floor (22 x 14 m)
RIM = 120.0                     # stone skirt runs this far past the sand
SAND_OVER = 4.0                 # sand top this far over the highest traced ground
SKIRT_BELOW = 60.0              # skirt starts this far under the lowest ground
GRID = 250.0                    # ground-scan pitch
MARGIN = 100.0                  # clearance margin round the skirt
SITE_H = 900.0                  # build height claimed over the ground (palms top it)
MAX_RANGE = 150.0               # allowed ground variation under one bar
BAY_WATER_Z = -3750.0
MIN_DRY_Z = BAY_WATER_Z + 8.0
WATER_PROBE = 12000.0           # look this far for a beach or water beside a bar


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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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
    (the utopia rule). Falls back to the beach/hangout prefixes when the file cannot be
    read. Our own prefix is left out (we rebuild those anyway)."""
    hard = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "pbwx_", "pbvx_",
            "pbcx_", "pspdx_", "phgx_", "hrsx_", "rsrl_", "pisx_", "pbgx_", "pftx_", "hbcx_",
            "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hupx_", "hartx_", "hnwx_",
            "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_",
            "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_")
    try:
        with open(os.path.join(HERE, "..", "Jobs", "SWARM.md")) as fh:
            text = fh.read()
    except Exception as e:  # noqa: BLE001
        log(f"  note: SWARM.md not read ({e}); using {len(hard)} fallback prefixes")
        return hard
    found = set(re.findall(r"`([a-z0-9]+_)`", text))
    found.discard(P)
    # Keep spans that look like job label prefixes (short, lowercase, trailing underscore).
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a phbsx_ actor to clean up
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
    """A label that is unique in the run (a re-run destroys all phbsx_ actors first)."""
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
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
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
    """A local frame: lx forward (seaward, toward the water), ly left, z up from oz.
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
        """A straight square beam between two local points (for rails, braces, ropes)."""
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


# ---------------------------------------------------------------- compound layout
# lx forward = seaward (toward the water, +lx edge); the bar and the arrival arch stand
# at the landward (-lx) end, the sand path runs from the arch to the water edge at ly 0.
# Reserved plan rectangles (lx0, lx1, ly0, ly1): nothing small (torches, poles, beds,
# tables, lamps) is placed inside one.
BAR_R = (-1080.0, -430.0, -640.0, 640.0)
BAY1_R = (-260.0, 280.0, -560.0, -240.0)     # hammock bay posts + cloth (row ly -400)
BAY2_R = (-260.0, 280.0, 240.0, 560.0)       # hammock bay (row ly +400)
BAY3_R = (330.0, 870.0, -560.0, -240.0)      # hammock bay (row ly -400, east column)
BAY4_R = (330.0, 870.0, 240.0, 560.0)        # hammock bay (row ly +400, east column)
TABLE1_R = (230.0, 430.0, 110.0, 310.0)      # low table left of the path
TABLE2_R = (560.0, 760.0, -310.0, -110.0)     # low table right of the path
GATE_R = (-1160.0, -980.0, -300.0, 300.0)
BED1_R = (470.0, 730.0, 600.0, 680.0)         # flower beds (torches skip these)
BED2_R = (470.0, 730.0, -680.0, -600.0)
PLANTER1_R = (-795.0, -605.0, 465.0, 655.0)  # palm planters (torches skip these)
PLANTER2_R = (-795.0, -605.0, -655.0, -465.0)
PALM_SPOTS = [(950.0, -560.0), (950.0, 560.0)]
POLE_SPOTS = [(-880.0, -560.0), (-880.0, 560.0), (880.0, -560.0), (880.0, 560.0)]
RESERVED = [BAR_R, BAY1_R, BAY2_R, BAY3_R, BAY4_R, TABLE1_R, TABLE2_R, GATE_R,
            BED1_R, BED2_R, PLANTER1_R, PLANTER2_R]
RESERVED += [(x - 90.0, x + 90.0, y - 90.0, y + 90.0) for x, y in PALM_SPOTS]
RESERVED += [(x - 40.0, x + 40.0, y - 40.0, y + 40.0) for x, y in POLE_SPOTS]


def free(lx, ly, pad=0.0):
    """True when (lx, ly) is not inside any reserved rectangle (grown by pad)."""
    for x0, x1, y0, y1 in RESERVED:
        if x0 - pad <= lx <= x1 + pad and y0 - pad <= ly <= y1 + pad:
            return False
    return True


# ---------------------------------------------------------------- platform, torches, palms
def platform(b, f, mn):
    """The stone skirt under the whole footprint, the sand floor on it, and the stone
    coping at the sand's edge. The frame already stands at sand top."""
    top = f.oz
    ptop = top - 6.0
    b.box("skirt", "stone", f.ox, f.oy, (mn - SKIRT_BELOW + ptop) / 2.0,
          FP_W + 2 * RIM, FP_D + 2 * RIM, ptop - (mn - SKIRT_BELOW), f.yaw)
    f.box("sand_floor", "sand", 0.0, 0.0, -7.0, 0.0, FP_W - 60.0, FP_D - 60.0)
    # the east/west coping runs butt the north/south coping inner faces, so the four
    # corners are closed (no bare notch at any corner); coping is embedded 1 cm so no
    # two top faces sit at the same height
    for lx, ly, sx, sy in ((0.0, FP_D / 2.0 - 15.0, FP_W - 30.0, 30.0),
                           (0.0, -(FP_D / 2.0 - 15.0), FP_W - 30.0, 30.0),
                           (FP_W / 2.0 - 15.0, 0.0, 30.0, FP_D - 30.0),
                           (-(FP_W / 2.0 - 15.0), 0.0, 30.0, FP_D - 30.0)):
        f.box("coping", "stone_white", lx, ly, -1.0, 8.0, sx, sy)
    bump("sand floors")


def tiki_torch(f, lx, ly, h=215.0, light=False):
    """A tiki torch: dark base, bamboo shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    segs = 5
    lo, hi = 5.0, h - 60.0
    for k in range(segs):
        z0 = lo + (hi - lo) * k / segs
        z1 = lo + (hi - lo) * (k + 1) / segs
        f.cyl("torch_shaft", "thatch", lx, ly, z0, z1 - 2.0, 2.6)
        f.cyl("torch_band", "brass", lx, ly, z1 - 2.0, z1, 3.2)
    top = h - 60.0
    f.cyl("torch_cup", "brass", lx, ly, top, top + 12.0, 5.0)
    f.cone("torch_flame", "flame", lx, ly, top + 12.0, top + 50.0, 4.0)
    f.ell("torch_ember", "bulb_amber", lx, ly, top + 26.0, 2.5, 2.5, 8.0)
    if light:
        f.light("torch_light", lx, ly, top + 34.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def torch_ring(f):
    """Tiki torches round the sand floor, skipping anything reserved; two carry a real light."""
    spots = []
    ly = -600.0
    while ly <= 600.0:
        spots.append((-980.0, ly))
        ly += 300.0
    for s in (-1.0, 1.0):
        lx = -700.0
        while lx <= 700.0:
            spots.append((lx, s * 600.0))
            lx += 300.0
    for ly in (-600.0, -300.0, 0.0, 300.0, 600.0):
        spots.append((980.0, ly))
    lit = 0
    placed = 0
    for lx, ly in spots:
        if not free(lx, ly, 40.0):
            continue
        want_light = (placed % 11 == 0) and lit < 2
        tiki_torch(f, lx, ly, light=want_light)
        placed += 1
        lit += 1 if want_light else 0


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


def palm_planter(f, rng, lx, ly, size=190.0):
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
    palm(f, rng, lx, ly, h, rng.uniform(330.0, 420.0))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = lx + sx * (size / 2.0 - 45.0), ly + sy * (size / 2.0 - 45.0)
            if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
                f.mesh("planter_shrub", MESH_PATHS["shrub"], None, px, py, h,
                       yaw=float((int(px * 3) + int(py * 7)) % 360), sx=0.5)
            else:
                f.ell("planter_shrub", "box_leaf", px, py, h + 26.0, 26.0, 24.0, 26.0)
    bump("palm planters")


def flower_bed(f, rng, lx, ly, length, width):
    """A long low stone bed with clipped shrubs and hibiscus flowers (length along local lx)."""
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
    n = max(2, int(length / 60.0))
    for i in range(n):
        x = lx - length / 2.0 + 50.0 + (length - 100.0) * i / max(1, n - 1)
        jy = ly + rng.uniform(-6.0, 6.0)          # same draw either way (mesh or ellipsoid)
        if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, jy, h,
                   yaw=float((int(x * 3) + int(jy * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, jy, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 14.0, ly - width * 0.20, h + 22.0, 12.0, 11.0, 8.0)
            f.ell("bed_flower_heart", "flower_gold", x + 14.0, ly - width * 0.20, h + 27.0, 4.0, 4.0, 4.0)
    bump("flower beds")


def path_lamp(f, lx, ly, light=False):
    """A slim path light: dark pole, a brass head with a glowing underside."""
    h = 400.0
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 16.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 40.0, 5.0)
    f.box("lamp_head", "brass", lx, ly, h - 44.0, h - 30.0, 26.0, 26.0)
    f.box("lamp_glow", "warm_glow", lx, ly, h - 46.0, h - 44.0, 22.0, 22.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def bamboo_stool(f, lx, ly, yaw=0.0):
    """A bamboo bar stool: the real stool mesh when it loads, else a pole seat on a disc foot."""
    if "stool" in REAL:            # SM_f9_stool_back: faces +x at yaw 0, pivot at the floor
        f.mesh("bar_stool", MESH_PATHS["stool"], None, lx, ly, 0.0, yaw=yaw)
        bump("bar stools real")
    else:
        f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 20.0)
        f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
        f.cyl("stool_seat", "cream", lx, ly, 68.0, 77.0, 20.0)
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


def lantern_post(f, lx, ly, base=0.0, h=185.0):
    """A slim path lantern: dark pole, a hanging warm bulb under a small cap."""
    f.cyl("lantern_post", "black", lx, ly, base, base + h, 5.0)
    f.cyl("lantern_base", "dark_metal", lx, ly, base - 2.0, base + 10.0, 16.0)
    f.rod("lantern_arm", "black", lx + 24.0, ly, base + h - 8.0, 95.0, 3.5, pitch=90.0)
    x, y = rel(lx, ly, 0.0, 42.0, 0.0)
    f.cyl("lantern_cord", "wire", x, y, base + h - 22.0, base + h - 6.0, 1.5)
    f.ell("lantern_lamp", "bulb_warm", x, y, base + h - 36.0, 9.0, 9.0, 11.0)
    f.box("lantern_cap", "black", x, y, base + h - 48.0, base + h - 42.0, 24.0, 24.0)
    bump("path lanterns")


# ---------------------------------------------------------------- the hammock bar pieces
def hammock_bay(f, rng, cx, cy, cloth_mk):
    """One hammock strung between two planted palm-log posts 4.2 m apart: ringed trunks
    with slight opposing leans, soil mounds, rope ties, and a sagging segmented cloth sling."""
    g = f.sub(cx, cy)
    lean = rng.uniform(3.0, 6.0)
    for sgn in (-1.0, 1.0):
        # a planted palm-log post: stout trunk with ring bands, leaning away from the cloth
        px = sgn * 210.0
        segs = 6
        sh = 200.0 / segs
        x = px
        for k in range(segs):
            r = 24.0 - k * 1.2
            dx = sgn * math.sin(math.radians(lean)) * sh
            g.cyl("post_trunk", "palm_bark", x + dx / 2.0, 0.0, k * sh - 2.0, (k + 1) * sh, r)
            g.cyl("post_ring", "palm_bark", x + dx, 0.0, (k + 1) * sh - 7.0, (k + 1) * sh - 2.0, r + 2.5)
            x = x + dx
        top = 200.0
        g.ell("post_cap", "palm_bark", x, 0.0, top + 8.0, 26.0, 26.0, 14.0)
        g.cyl("post_mound", "soil", px, 0.0, -2.0, 10.0, 55.0)
        g.cyl("post_uplight", "bulb_warm", px + sgn * 62.0, 0.0, 0.0, 5.0, 16.0)
        g.ell("post_uplight_glow", "warm_glow", px + sgn * 62.0, 0.0, 12.0, 22.0, 22.0, 9.0)
        # ropes from the cloth ends up to each post at 200 cm
        g.bar("hammock_rope", "wire", sgn * 165.0, 0.0, 118.0, x - sgn * 6.0, 0.0, 200.0, 2.2)
        g.bar("hammock_rope2", "wire", sgn * 165.0, 22.0, 116.0, x - sgn * 6.0, 8.0, 196.0, 1.6)
        g.bar("hammock_rope2", "wire", sgn * 165.0, -22.0, 116.0, x - sgn * 6.0, -8.0, 196.0, 1.6)
        bump("hammock ropes", 3)
    # the cloth: seven sagging segments, top ends at the ropes, middle sagging to 56 cm
    segs = 7
    span = 330.0
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0, x1 = -span / 2 + span * t0, -span / 2 + span * t1
        z0 = 118.0 - 62.0 * math.sin(math.pi * t0)
        z1 = 118.0 - 62.0 * math.sin(math.pi * t1)
        ln = math.hypot(x1 - x0, z1 - z0) + 12.0
        pitch = -math.degrees(math.asin(max(-1.0, min(1.0, (z1 - z0) / ln))))
        g.box(f"hammock_cloth_{cloth_mk}", cloth_mk, (x0 + x1) / 2.0, 0.0,
              (z0 + z1) / 2.0 - 3.0, (z0 + z1) / 2.0 + 3.0, ln, 78.0, pitch=pitch)
    bump("hammock cloths", segs)
    bump("hammock bays")


def carved_post(f, lx, ly, h=320.0):
    """A carved roof post: bamboo pole with brass bands and a stone capital."""
    f.cyl("roof_post", "thatch", lx, ly, -2.0, h, 9.0)
    for k in range(3):
        f.cyl("roof_post_band", "brass", lx, ly, 60.0 + 80.0 * k, 68.0 + 80.0 * k, 10.5)
    f.box("roof_post_cap", "stone_light", lx, ly, h, h + 12.0, 26.0, 26.0)
    bump("carved posts")


def counter_run(f, cx, cy, length, customer, lift=0.0):
    """One straight bamboo-clad counter run along ly: stone base, bamboo slats, stone top
    with an overhang, a brass foot rail on the customer side (+ly when customer is +1)
    and a warm LED strip under the overhang. lift raises only the top (never the base)
    so two butted tops never share one plane (no flicker)."""
    top = 100.0
    f.box("counter_plinth", "black", cx, cy, -2.0, 8.0, 62.0, length - 8.0)
    f.box("counter_base", "thatch", cx, cy, 6.0, top - 8.0, 70.0, length)
    ly = -length / 2.0 + 13.0
    while ly <= length / 2.0 - 13.0:
        f.box("counter_slat", "thatch", cx + customer * 36.0, cy + ly, 6.0, top - 10.0, 3.0, 16.0)
        ly += 26.0
    f.box("counter_top", "table_top", cx, cy, top - 8.0 + lift, top + lift, 94.0, length + 20.0)
    f.rod("counter_rail", "brass", cx + customer * 62.0, cy, 28.0, length - 40.0, 3.0, roll=90.0)
    for ly in (-length / 4.0, 0.0, length / 4.0):
        f.box("counter_bracket", "brass", cx + customer * 48.5, cy + ly, 26.0, 30.0, 27.0, 4.0)
    f.box("counter_led", "warm_glow", cx + customer * 44.0, cy, top - 10.0 + lift, top - 8.0 + lift,
          6.0, length - 20.0)
    bump("counter runs")


def bottle_shelf(f, rng, lx, ly, length, z0, facing=1.0):
    """Two bottle shelves on the back counter with a warm strip under each shelf, on
    uprights standing on the counter top."""
    for sx in (-length / 2.0 + 10.0, 0.0, length / 2.0 - 10.0):
        f.box("backbar_upright", "black", lx + sx, ly, z0, z0 + 120.0, 8.0, 8.0)
    for si, sz in enumerate((z0 + 48.0, z0 + 86.0)):
        f.box("backbar_shelf", "steel", lx, ly, sz - 2.0, sz + 1.0, 12.0, length)
        f.box("backbar_shelf_strip", "warm_glow", lx + facing * 4.0, ly, sz - 4.0, sz - 2.0, 3.0, length - 6.0)
        i, yy = 0, -length / 2.0 + 15.0
        while yy <= length / 2.0 - 15.0:
            bk = ("bottle_wine", "bottle_gin", "bottle_champagne")[(i + si) % 3]
            if bk in REAL:       # a real CEO bottle on the shelf, scaled to clear the shelf above
                f.mesh("bottle", MESH_PATHS[bk], None, lx, ly + yy, sz + 1.0,
                       yaw=float((i * 37 + si * 53) % 360), sx=0.9)
                bump("bar bottles real")
            else:
                f.cyl("bottle", "bottle", lx, ly + yy, sz + 1.0, sz + 22.0, 3.4)
                f.cyl("bottle_neck", "bottle", lx, ly + yy, sz + 22.0, sz + 30.0, 1.3)
            bump("bar bottles")
            yy += 50.0
            i += 1
    bump("back bars")


def thatch_bar(f, rng, name):
    """The thatched bar at the landward end, front facing the water (+lx): a straight
    counter with stools, bottle shelves behind it, a four-post layered thatch roof and a
    lit invented-name sign facing the water."""
    # counter along ly at lx -750 (customers on +lx), back shelf behind it at lx -810
    counter_run(f, -750.0, 0.0, 640.0, customer=1.0)
    bottle_shelf(f.sub(-778.0, 0.0, z=100.0), rng, 0.0, 0.0, 560.0, 0.0, facing=1.0)
    for ly in (-225.0, -75.0, 75.0, 225.0):
        bamboo_stool(f, -600.0, ly, yaw=180.0)
    # cocktails waiting on the top
    for ci, (cx, cy) in enumerate(((-750.0, -120.0), (-750.0, 120.0), (-750.0, 0.0))):
        gk = "glass_wine" if ci % 2 == 0 else "glass_rocks"
        if gk in REAL:           # a real CEO glass standing on the counter top (pivot at its base)
            f.mesh("cocktail_glass", MESH_PATHS[gk], None, cx, cy, 100.0)
        else:
            f.cyl("cocktail_glass", "glass_teal", cx, cy, 100.0, 110.0, 4.0)
            f.cyl("cocktail_drink", "fruit_orange", cx, cy, 104.0, 105.5, 3.2)
    f.light("bar_light", -640.0, 0.0, 240.0, 520.0, 1300.0)
    # four carved posts, beams, two sloped thatch planes with battens, a ridge roll,
    # an eave fringe and the lit bar sign facing the water (+lx)
    for lx in (-950.0, -550.0):
        for s in (-420.0, 420.0):
            carved_post(f, lx, s)
    for s in (-420.0, 420.0):
        f.box("roof_beam", "dark_metal", -750.0, s, 320.0, 332.0, 480.0, 12.0)
    for lx in (-950.0, -550.0):
        f.box("roof_beam_cross", "dark_metal", lx, 0.0, 332.0, 342.0, 12.0, 852.0)
    # sloped thatch planes: ridge along lx at (ly 0, z 430), eaves at (ly +-560, z 330).
    # Positive roll turns local +y toward -z, so the +ly plane takes +ang (outer edge down).
    ang = math.degrees(math.atan2(100.0, 560.0))
    for s in (-1.0, 1.0):
        f.boxc("thatch_slope", "thatch", -750.0, s * 280.0, 380.0, 560.0, 610.0, 14.0, roll=s * ang)
        for bi, u in enumerate((0.15, 0.35, 0.55, 0.75, 0.9)):
            ly = s * (560.0 - 560.0 * u)
            z = 330.0 + 100.0 * u + 10.0
            f.boxc("thatch_batten", "thatch" if bi % 2 == 0 else "thatch_dark",
                   -750.0, ly, z, 550.0, 20.0, 5.0, roll=s * ang)
        for rx in (-1000.0, -850.0, -700.0, -550.0, -500.0):
            f.bar("roof_rafter", "dark_metal", rx, s * 420.0, 332.0, rx, s * 20.0, 428.0, 8.0)
        f.box("thatch_fringe", "thatch_dark", -750.0, s * 560.0, 296.0, 330.0, 560.0, 10.0)
    f.rod("roof_ridge", "thatch_dark", -750.0, 0.0, 432.0, 570.0, 14.0, pitch=90.0)
    for ex in (-1000.0, -500.0):                   # gable rafters at the two open roof ends
        for s in (-1.0, 1.0):
            f.bar("gable_rafter", "dark_metal", ex, s * 550.0, 336.0, ex, s * 10.0, 428.0, 9.0)
    # sign over the front beam, facing the water (+lx): hung from a rail bracketed to the posts
    f.box("bar_sign_panel", "dark_metal", -488.0, 0.0, 226.0, 270.0, 6.0, 380.0)
    f.box("bar_sign_rail", "dark_metal", -492.0, 0.0, 270.0, 280.0, 8.0, 380.0)
    for s in (-1.0, 1.0):
        f.bar("bar_sign_bracket", "dark_metal", -492.0, s * 180.0, 276.0, -550.0, s * 415.0, 326.0, 4.0)
    f.box("bar_sign_trim", "warm_glow", -485.0, 0.0, 222.0, 226.0, 4.0, 362.0)
    f.text("bar_sign", name, -482.0, 0.0, 248.0, 28.0, (255, 226, 180), yaw=0.0)
    # lanterns under the beams
    for lx in (-900.0, -750.0, -600.0):
        for s in (-1.0, 1.0):
            f.cyl("lantern_wire", "wire", lx, s * 220.0, 280.0, 318.0, 0.8)
            f.ell("bar_lantern", "bulb_warm", lx, s * 220.0, 272.0, 6.0, 6.0, 8.0)
    # menu board on a post at the +ly end, kegs and an ice chest at the -ly end
    f.cyl("menu_post", "dark_metal", -950.0, 500.0, -2.0, 170.0, 5.0)
    f.box("menu_board", "black", -950.0, 500.0, 120.0, 168.0, 4.0, 110.0)
    f.text("menu_text", "RUM PUNCH", -947.0, 500.0, 150.0, 13.0, (255, 226, 180), yaw=0.0)
    f.text("menu_text2", "COCONUT PLATES", -947.0, 500.0, 136.0, 13.0, (255, 226, 180), yaw=0.0)
    for ly in (-500.0, -380.0):
        f.cyl("keg", "steel", -950.0, ly, -2.0, 82.0, 24.0)
        f.cyl("keg_rim", "dark_metal", -950.0, ly, 82.0, 88.0, 19.0)
    f.box("ice_chest", "render", -950.0, -260.0, -2.0, 48.0, 84.0, 56.0)
    f.box("ice_chest_lid", "steel", -950.0, -260.0, 48.0, 53.0, 90.0, 62.0)
    festoon(f, (-950.0, -420.0, 300.0), (-550.0, -420.0, 300.0), sag=30.0)
    festoon(f, (-950.0, 420.0, 300.0), (-550.0, 420.0, 300.0), sag=30.0)
    bump("thatch roofs")


def low_table(f, rng, lx, ly, cushion_mk):
    """A low lounge table: black pedestal base, stone top at 45 cm, four floor cushions
    round it in alternating cloth colours."""
    f.box("low_table_base", "black", lx, ly, -2.0, 38.0, 70.0, 70.0)
    f.box("low_table_top", "table_top", lx, ly, 38.0, 45.0, 130.0, 130.0)
    f.box("low_table_trim", "warm_glow", lx, ly, 34.0, 38.0, 120.0, 120.0)
    for i, (dx, dy) in enumerate(((-105.0, 0.0), (105.0, 0.0), (0.0, -105.0), (0.0, 105.0))):
        mk = cushion_mk if i % 2 == 0 else "cream"
        f.box("floor_cushion", mk, lx + dx, ly + dy, 0.0, 22.0, 62.0, 62.0)
        f.box("floor_cushion_piping", "navy", lx + dx, ly + dy, 17.0, 20.5, 64.0, 64.0)
    bump("low tables")


def lounger(f, lx, ly, yaw=0.0):
    """A sun lounger on the sand: frame, cushion bed and a raised backrest at the -lx end."""
    g = f.sub(lx, ly, yaw)
    g.box("lounger_frame", "black", 0.0, 0.0, -3.0, 12.0, 175.0, 60.0)
    g.box("lounger_bed", "cream", 0.0, 0.0, 9.0, 32.0, 185.0, 70.0)
    g.box("lounger_rest", "cream", -72.0, 0.0, 32.0, 68.0, 60.0, 70.0, pitch=-28.0)
    bump("loungers")


def side_table(f, lx, ly):
    f.cyl("side_table_top", "table_top", lx, ly, 52.0, 55.0, 30.0)
    f.cyl("side_table_stem", "black", lx, ly, 3.0, 52.0, 3.0)
    f.cyl("side_table_foot", "black", lx, ly, 0.0, 3.0, 20.0)
    bump("side tables")


def umbrella(f, lx, ly, mk="teal"):
    """A market umbrella: a steel pole, four sloping fabric panels and a finial."""
    f.cyl("umb_pole", "steel", lx, ly, 0.0, 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, 248.0, 262.0, 4.0)
    bump("umbrellas")


def entrance_arch(f, rng, name):
    """The flower-hung entrance: two bamboo pillars, a beam, a thatch name panel and a lit
    sign facing the landward arrival (-lx)."""
    for s in (-1.0, 1.0):
        f.cyl("gate_post", "thatch", 0.0, s * 250.0, -2.0, 300.0, 10.0)
        for k in range(4):
            f.cyl("gate_band", "brass", 0.0, s * 250.0, 30.0 + 70.0 * k, 36.0 + 70.0 * k, 12.0)
        f.cyl("gate_finial", "brass", 0.0, s * 250.0, 316.0, 332.0, 13.0)
        f.ell("gate_flame", "flame", 0.0, s * 250.0, 344.0, 6.0, 6.0, 12.0)
    f.box("gate_beam", "dark_metal", 0.0, 0.0, 300.0, 316.0, 12.0, 540.0)
    f.box("gate_sign_panel", "thatch", 0.0, 0.0, 316.0, 372.0, 8.0, 380.0)
    f.box("gate_sign_trim", "warm_glow", -5.0, 0.0, 318.0, 322.0, 2.0, 360.0)
    f.text("gate_sign", name, -6.8, 0.0, 344.0, 26.0, (255, 226, 180), yaw=180.0)
    for s in (-1.0, 1.0):
        f.rod("garland_wire", "wire", 0.0, s * 200.0, 297.0, 280.0, 1.2, pitch=90.0)
        f.cyl("garland_tie", "wire", 0.0, s * 200.0, 296.0, 300.0, 1.0)   # up to the beam above
        for k in range(5):                             # flower garland hung on the wire
            x = -110.0 + 55.0 * k
            f.ell("garland_leaf", "box_leaf", x, s * 200.0, 293.0, 10.0, 8.0, 6.0)
            if k % 2 == 0:
                f.ell("garland_flower", "flower_red" if k % 4 == 0 else "flower_gold",
                      x, s * 200.0, 300.0, 7.0, 7.0, 5.0)
    bump("entrance arches")


def light_poles(f):
    """Four festoon poles with warm caps, and six spans of string lights over the sand floor."""
    for lx, ly in POLE_SPOTS:
        f.cyl("pole_base", "dark_metal", lx, ly, -2.0, 8.0, 22.0)
        f.cyl("pole", "dark_metal", lx, ly, 6.0, 330.0, 5.0)
        f.ell("pole_cap", "bulb_warm", lx, ly, 335.0, 5.0, 5.0, 5.0)
    a, b, c, d = POLE_SPOTS
    for p0, p1 in ((a, b), (c, d), (a, c), (b, d), (a, d), (b, c)):
        festoon(f, (p0[0], p0[1], 326.0), (p1[0], p1[1], 326.0), sag=60.0)
    bump("light poles")


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, what):
    """Stone steps from the sand edge outward down to the traced ground when it stands more
    than 25 cm proud there. Returns the tread count (or 0 when none)."""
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


CLOTHS = ("cream", "teal", "navy", "sage")


def build_bar(clear, b, rng, spot, names):
    """One whole hammock bar on its own Batch. Raises on any builder error (the caller rolls
    the whole bar back)."""
    bar, sign = names
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, spot["mn"])
    light_poles(f)
    torch_ring(f)
    thatch_bar(f, rng, sign)
    # four hammock bays in two columns, cloth colours in turn
    bays = [(10.0, -400.0), (10.0, 400.0), (600.0, -400.0), (600.0, 400.0)]
    for i, (cx, cy) in enumerate(bays):
        hammock_bay(f, rng, cx, cy, CLOTHS[i % len(CLOTHS)])
    # low lounge tables flanking the path, cushions in turn
    low_table(f, rng, 330.0, 210.0, "teal")
    low_table(f, rng, 660.0, -210.0, "navy")
    # loungers facing the water with a side table and an umbrella
    lounger(f, 950.0, -250.0)
    lounger(f, 950.0, -50.0)
    side_table(f, 950.0, -150.0)
    umbrella(f, 950.0, 150.0, "cream")
    lounger(f, 950.0, 350.0)
    # shore palms at the water corners, planters and flower beds landward
    for lx, ly in PALM_SPOTS:
        palm(f, rng, lx, ly, 0.0, rng.uniform(620.0, 720.0))
    palm_planter(f, rng, -700.0, -560.0)
    palm_planter(f, rng, -700.0, 560.0)
    flower_bed(f, rng, 600.0, 640.0, 260.0, 80.0)
    flower_bed(f, rng, 600.0, -640.0, 260.0, 80.0)
    # entrance arch at the landward arrival, clear of the sand edge coping
    entrance_arch(f.sub(-1020.0, 0.0), rng, bar)
    # sand path: stone stepping discs down the middle from east of the bar stools to the
    # water edge, clear of both low tables
    discs = 0
    lx = -380.0
    while lx <= 980.0:        # discs stop at the water edge; the path continues past the floor below
        f.cyl("path_disc", "stone_light", lx, 0.0, -2.0, 2.0, 68.0)
        discs += 1
        lx += 220.0
    bump("path discs", discs)
    # lantern posts alternating along the path, clear of the tables and bays
    for i, lx in enumerate((-700.0, -300.0, 100.0, 500.0, 900.0)):
        side = 150.0 if i % 2 else -150.0
        if free(lx, side, 60.0):
            lantern_post(f, lx, side, 0.0)
    for lx, ly in ((800.0, 120.0), (-700.0, 680.0), (-700.0, -680.0)):
        if free(lx, ly, 30.0):
            path_lamp(f, lx, ly, light=False)
    f.light("floor_light", 330.0, 0.0, 300.0, 420.0, 1500.0, (255, 205, 155))
    # steps down at the gate (landward) and the water edge (seaward) where the sand stands proud
    step_flight(clear, f, -FP_W / 2.0 - RIM, 0.0, -1.0, 0.0, 360.0, f"{bar} gate steps")
    step_flight(clear, f, FP_W / 2.0 + RIM, 0.0, 1.0, 0.0, 300.0, f"{bar} water steps")
    bump("hammock bars")


# ---------------------------------------------------------------- ground scan and spot search
# Natural shore ground only: landscape or a label naming sand/beach/shore/coast/dunes.
# Anything naming water, a road, a roof, furniture or another job's pieces refuses the
# spot. Thin sand trays from the beach clubs (318-323) don't block Clearance (under the
# 40 cm surface threshold), so their prefixes are refused by label here: never cut a
# beach built by another job.
SAND_WORDS = ("sand", "beach", "shore", "coast", "dune")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue",
               "asphalt", "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", P)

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


def is_shore(label):
    """True when a traced hit names natural shore ground a hammock bar may stand on: never
    water, a road, a roof, furniture, or another job's pieces (their prefixes are read
    from SWARM.md at run time)."""
    if label == "landscape":
        return True
    low = label.lower()
    if low.startswith(OTHER_PREFIXES):
        return False
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in SAND_WORDS)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def try_spot(clear, cx, cy, yaw, what=""):
    """5 quick traces, then the full grid under the skirt, then Clearance.is_clear, then a
    cross-check against city_clear's own ground trace. Returns (mn, mx, aabb) or (None, reason)."""
    ahw = (FP_W + 2 * RIM) / 2.0
    ahd = (FP_D + 2 * RIM) / 2.0
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        if RWK.rw_keepout(wx, wy):
            return None, "inside the River Walk keep-out"
        z, label = trace_point(wx, wy)
        if z is None:
            return None, "no ground under the footprint"
        if z <= MIN_DRY_Z:
            return None, f"at/below bay water ({label} z {z:.0f})"
        if not is_shore(label):
            return None, f"not natural shore ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, "ground varies too much"
    zs = []
    labels = {}
    nx = max(3, int(round((FP_W + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_D + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_W + 2 * RIM) * i / nx
            dy = -ahd + (FP_D + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            if RWK.rw_keepout(wx, wy):
                return None, "inside the River Walk keep-out"
            z, label = trace_point(wx, wy)
            if z is None:
                return None, "no ground under the footprint"
            if z <= MIN_DRY_Z:
                return None, f"at/below bay water ({label} z {z:.0f})"
            if not is_shore(label):
                return None, f"not natural shore ({label})"
            labels[label] = labels.get(label, 0) + 1
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_W + 2 * RIM, FP_D + 2 * RIM, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - SKIRT_BELOW - 20.0, mx + SAND_OVER + SITE_H,
                          margin=MARGIN, what=what):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    top_labels = ", ".join(f"{k} ({v})" for k, v in sorted(labels.items(), key=lambda kv: -kv[1])[:3])
    return (mn, mx, (x0, x1, y0, y1), top_labels), None


def water_ahead(cx, cy, yaw):
    """True when open water or shore lies within 120 m in front of the spot (+lx): the sand
    path must run toward the water. Probes start just past the footprint edge (1220 cm)
    so the bar's own sand never counts."""
    for lat in (-800.0, 0.0, 800.0):
        k = 1300.0
        while k <= WATER_PROBE:
            x, y = rel(cx, cy, yaw, k, lat)
            z, label = trace_point(x, y)
            if z is not None:
                low = label.lower()
                if z <= BAY_WATER_Z + 8.0 or "water" in low or "sand" in low or "beach" in low \
                        or "shore" in low or "coast" in low:
                    return True
            k += 1000.0
    return False


def beach_near(cx, cy, yaw):
    """True when a beach, sand or water lies within WATER_PROBE of the spot in any direction."""
    for dx, dy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        k = 1500.0
        while k <= WATER_PROBE:
            for lat in (-800.0, 0.0, 800.0):
                x, y = rel(cx, cy, yaw, dx * k - dy * lat, dy * k + dx * lat)
                z, label = trace_point(x, y)
                if z is None:
                    continue
                low = label.lower()
                if z <= BAY_WATER_Z + 8.0 or "water" in low or "sand" in low or "beach" in low \
                        or "shore" in low or "coast" in low:
                    return True
            k += 1500.0
    return False


def first_water_yaw(clear, cx, cy, yaws, tally, what):
    """First yaw whose spot passes try_spot and faces water ahead; counts the rejects."""
    for yaw in yaws:
        got, reason = try_spot(clear, cx, cy, yaw, what)
        if got is None:
            tally[reason] = tally.get(reason, 0) + 1
            continue
        if not water_ahead(cx, cy, yaw):
            tally["no water in front of the bar"] = tally.get("no water in front of the bar", 0) + 1
            continue
        return yaw, got
    return None, None


NORTH_X = (-4250.0, 8450.0)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0
CHANNEL_EXCLUDE = 24.0
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
FINDCAP = [480]     # far-coast candidate cap, so a bad ring never runs for ever


def find_north_spots(clear, want, tally):
    """Accepted spots on the north pad's natural shore (the Marina pad's waterfront),
    scanning south to north, west to east; each bar faces the water ahead."""
    found = []
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        x = NORTH_X[0]
        while x <= NORTH_X[1]:
            if any(math.hypot(x - s["cx"], y - s["cy"]) < 5000.0 for s in found):
                x += 750.0
                continue
            yaw, got = first_water_yaw(clear, x, y, (90.0, 0.0, 180.0, -90.0), tally,
                                       "north pad hammock bar")
            if yaw is None:
                pass
            elif not beach_near(x, y, yaw):
                tally["no beach or water within 120 m"] = tally.get("no beach or water within 120 m", 0) + 1
            else:
                mn, mx, aabb, top_labels = got
                found.append({"cx": x, "cy": y, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                              "labels": top_labels, "where": "north pad shore (marina waterfront)"})
                if len(found) >= want:
                    return found
            x += 750.0
        y += 750.0
    return found


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre, degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_resort_spots(clear, want, tally):
    """Accepted spots on the Lagoon Resort blocks, centre-out per block; each bar faces
    the water ahead."""
    found = []
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                          block_centre(bl)[1] - centre[1]))
    lim = OP.EDGE_KEEP * 2.0 - 100.0 - max(FP_W, FP_D) / 2.0 - RIM - 200.0
    offs = block_offsets(lim)
    for block in block_order:
        if len(found) >= want:
            break
        base = front_yaw(block)
        yaws = (base, base + 90.0, base - 90.0, base + 180.0)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            yaw, got = first_water_yaw(clear, cx, cy, yaws, tally, f"resort hammock bar {block}")
            if yaw is None:
                continue
            if not beach_near(cx, cy, yaw):
                tally["no beach or water within 120 m"] = tally.get("no beach or water within 120 m", 0) + 1
                continue
            mn, mx, aabb, top_labels = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "labels": top_labels, "where": f"resort block {block}"})
            break
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spots(clear, want, tally, found):
    """Accepted spots on the far coast's polar ring (outside the sea-channel sector); each
    bar faces the water ahead."""
    angles = []
    seen = set()
    a = 0.0
    while True:
        for cand in ((a,) if a == 0.0 else (a, -a)):
            v = cand
            while v < -44.0:
                v += 360.0
            while v >= 360.0:
                v -= 360.0
            if -44.0 <= v <= 184.0 and _ang_diff(v, CHANNEL_HEADING) >= CHANNEL_EXCLUDE and v not in seen:
                seen.add(v)
                angles.append(v)
        a += 6.0
        if a >= 188.0:
            break
    for ang in angles:
        if len(found) >= want:
            return found
        base = ang + 180.0      # face the tower (the bay) first, then the other cardinals
        yaws = (base - 360.0 if base >= 180.0 else base, base + 90.0, base - 90.0, base + 180.0)
        th = math.radians(ang)
        for rad in FAR_RADII:
            if FINDCAP[0] <= 0:
                tally["far coast search cap reached"] = tally.get("far coast search cap reached", 0) + 1
                return found
            FINDCAP[0] -= 1
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            yaw, got = first_water_yaw(clear, cx, cy, yaws, tally, "far coast hammock bar")
            if yaw is None:
                continue
            if not beach_near(cx, cy, yaw):
                tally["no beach or water within 120 m"] = tally.get("no beach or water within 120 m", 0) + 1
                continue
            mn, mx, aabb, top_labels = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "labels": top_labels,
                          "where": f"far coast angle {ang:.0f} deg radius {rad:.0f}"})
            break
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
    # allow_water: the shore systems sit inside city_clear's coarse WATER plan rectangles; the
    # dry shore traces and level checks keep every piece on dry land (par_tiki_bars precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    plan = []
    tally_all = {}

    def add_system(name, spots, want):
        if len(spots) < want:
            log(f"{name}: {len(spots)} of {want} bars found")
        for spot in spots:
            plan.append((NAMES[len(plan) % len(NAMES)], spot))

    tally = {}
    add_system("north pad shore", find_north_spots(clear, 1, tally), 1)
    tally_all.update(tally)
    tally = {}
    add_system("Lagoon Resort", find_resort_spots(clear, 1, tally), 1)
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spots(clear, 2, tally, [])
    if not far:
        log("far coast: no ground found")
    else:
        add_system("far coast", far, 2)
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    built = []
    for names, spot in plan:
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"], names[0])
        if got is None:
            log(f"skip {names[0]}: spot no longer clear ({reason})")
            SKIPPED.append(names[0])
            continue
        if not water_ahead(spot["cx"], spot["cy"], spot["yaw"]):
            log(f"skip {names[0]}: no water in front of the bar any more")
            SKIPPED.append(names[0])
            continue
        b = Batch()
        rng = random.Random(6520 + len(built))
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
    log(f"hammock bars built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("hammock bars", "sand floors", "counter runs", "carved posts", "thatch roofs",
                "back bars", "stools", "bar stools real", "bar bottles", "bar bottles real",
                "low tables", "loungers", "side tables", "umbrellas", "hammock bays",
                "hammock cloths", "hammock ropes", "tiki torches", "light poles",
                "festoon spans", "festoon bulbs", "path lanterns", "entrance arches",
                "palms", "palms real", "palm planters", "flower beds", "path lamps",
                "path discs", "step flights", "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
