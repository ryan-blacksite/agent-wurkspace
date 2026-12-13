"""par_tiki_bars (SWARM.md job 551, label prefix ptkx_, folder City/Paradise/TikiBars).

Ryan's request, word for word (SWARM.md row 551): "Tiki bars on the beaches and the
marina: thatch roofs on carved posts, a horseshoe bar, tiki torches, bamboo stools,
sand floors".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

Governing rules (SWARM.md "Utopia nights out (550-569, Dec 13): add-only"): additions
only, own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's
pieces (their prefixes are read from SWARM.md at run time). 551 sits on sand only and
never cuts a beach from 318-323. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family). No final pass.

What it builds (found at run time, nothing guessed in advance): up to four open-air
tiki bars on natural shore sand beside a beach or the marina water, in three systems
tried in order:
  1. the north pad's natural shore (the Marina pad's waterfront);
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort"));
  3. the far coast (tower_city_bay.coast()'s polar ring, outside the sea-channel
     sector; up to two bars here).
Each bar is a stone-edged sand floor (24 x 16 m) following the ground under it, with:
  - a horseshoe bar: three bamboo-clad counters round a bartender's U, stone tops,
    brass foot rails, a warm LED strip under each top overhang, bamboo stools
    outside the U, tiered bottle shelves with lit strips on the back counter;
  - a layered cream thatch roof over the bar on six carved posts (ring bands, two
    with tiki faces), rafters, course battens, a ridge roll, an eave fringe, and a
    lit invented-name sign facing the water;
  - a central fire bowl with four bamboo stools, two high cocktail tables with
    stools, a menu board, kegs and an ice chest;
  - a flower-hung entrance arch with the bar's invented name, tiki torches round
    the floor (two carrying a real warm light), four festoon poles with string
    lights over the floor, three palms with uplights, two palm planters, flower
    beds and path lamps.
Repeated parts are instanced (one ISM actor per part+material, the beach_resort.py
Batch pattern); no engine-cube actors are spawned one by one. Existing materials
only, first choice first, every path checked under unreal/Content/ on this branch; a
missing one stops the run before anything is destroyed.

Where: on natural shore ground only (traced labels naming sand, beach, shore, coast
or dunes, or bare landscape), never on a beach club tray from 318-323, the boardwalk
pier (392), another paradise/hangout piece or a road/roof/water surface. The whole
footprint is checked with Clearance (flatness, dry trusted ground, bay water level,
other jobs' pieces), then every piece is built inside it and the box is claimed.

Safety: the only actors ever destroyed are ptkx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_tiki_bars.py"
Log: par_tiki_bars.txt next to this script. Safe to re-run (destroys only ptkx_* first).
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

P = "ptkx_"
FOLDER = "City/Paradise/TikiBars"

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
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "bamboo": [LX + "M_Lifex_Rattan", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_shrub_a"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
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
NAMES = [("KAI LANI", "KAI LANI TIKI"), ("HONU COVE", "HONU TIKI BAR"),
         ("MAKAI MOON", "MAKAI TIKI"), ("NALU HOUSE", "NALU TIKI BAR")]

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
FP_W, FP_D = 2400.0, 1600.0     # sand floor (24 x 16 m)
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
    (the Utopia nights out rule). Falls back to the beach/hangout prefixes when the file
    cannot be read. Our own prefix is left out (we rebuild those anyway)."""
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptkx_ actor to clean up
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
    """A label that is unique in the run (a re-run destroys all ptkx_ actors first)."""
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
# Reserved plan rectangles (lx0, lx1, ly0, ly1) round the origin of one bar: nothing small
# (torches, poles, beds, tables) is placed inside one.
BAR_R = (-1100.0, 150.0, -700.0, 700.0)
FIRE_R = (150.0, 600.0, -260.0, 260.0)
TABLE1_R = (500.0, 1000.0, -680.0, -140.0)
TABLE2_R = (500.0, 1000.0, 140.0, 680.0)
GATE_R = (-1260.0, -1040.0, -360.0, 360.0)
PALM_SPOTS = [(1100.0, 0.0), (350.0, 700.0), (350.0, -700.0)]
POLE_SPOTS = [(-1000.0, -650.0), (-1000.0, 650.0), (1000.0, -650.0), (1000.0, 650.0)]
RESERVED = [BAR_R, FIRE_R, TABLE1_R, TABLE2_R, GATE_R,
            (-800.0, -500.0, -560.0, -440.0), (-800.0, -500.0, 440.0, 560.0),
            (-1150.0, -950.0, 380.0, 560.0)]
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
    ly = -700.0
    while ly <= 700.0:
        spots.append((-1080.0, ly))
        ly += 280.0
    for s in (-1.0, 1.0):
        lx = -800.0
        while lx <= 800.0:
            spots.append((lx, s * 700.0))
            lx += 280.0
    for ly in (-700.0, -420.0, -140.0, 140.0, 420.0, 700.0):
        spots.append((1080.0, ly))
    lit = 0
    for i, (lx, ly) in enumerate(spots):
        if not free(lx, ly, 40.0):
            continue
        want_light = (i % 9 == 0) and lit < 2
        tiki_torch(f, lx, ly, light=want_light)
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
    """A bamboo bar stool: cream pole seat on three splayed bamboo legs with a dark foot ring."""
    if "stool" in REAL:            # SM_f9_stool_back: faces +x at yaw 0, pivot at the floor
        f.mesh("bar_stool", MESH_PATHS["stool"], None, lx, ly, 0.0, yaw=yaw)
        bump("bar stools real")
    else:
        f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 20.0)
        f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
        f.cyl("stool_seat", "cushion", lx, ly, 68.0, 77.0, 20.0)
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


def flames(f, lx, ly, z0, r=40.0, n=5, h=70.0):
    """A cluster of flame cones rising from an ember bed, with a warm glow."""
    f.cyl("ember_bed", "candle", lx, ly, z0, z0 + 2.0, r * 0.85)
    for k in range(n):
        a = k * 360.0 / n
        dx, dy = rel(0.0, 0.0, a, r * 0.55, 0.0)
        hh = h * (0.7 + 0.3 * ((k * 37) % 10) / 10.0)
        f.cone("flame", "flame", lx + dx, ly + dy, z0, z0 + hh, r * 0.3)
        f.ell("ember", "bulb_amber", lx + dx, ly + dy, z0 + hh * 0.35, r * 0.13, r * 0.13, hh * 0.3)
    f.ell("fire_glow", "warm_glow", lx, ly, z0 + 16.0, r * 0.55, r * 0.55, 24.0)
    bump("flame clusters")


# ---------------------------------------------------------------- the tiki bar pieces
def counter_run(f, cx, cy, length, along_y, customer, lift=0.0):
    """One bamboo-clad counter run: stone base, bamboo slats, stone top with an overhang,
    a brass foot rail on the customer side and a warm LED strip under the overhang.
    along_y: True when the run follows ly. customer: +1/-1, the side the drinkers stand on
    (+ly/-ly for an ly-run, +lx/-lx for an lx-run, in the run's own axes). lift raises only
    the top (never the base) so two butted tops never share one plane (no flicker)."""
    top = 100.0
    if along_y:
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
    else:
        f.box("counter_plinth", "black", cx, cy, -2.0, 8.0, length - 8.0, 62.0)
        f.box("counter_base", "thatch", cx, cy, 6.0, top - 8.0, length, 70.0)
        lx = -length / 2.0 + 13.0
        while lx <= length / 2.0 - 13.0:
            f.box("counter_slat", "thatch", cx + lx, cy + customer * 36.0, 6.0, top - 10.0, 16.0, 3.0)
            lx += 26.0
        f.box("counter_top", "table_top", cx, cy, top - 8.0 + lift, top + lift, length + 20.0, 94.0)
        f.rod("counter_rail", "brass", cx, cy + customer * 62.0, 28.0, length - 40.0, 3.0, pitch=90.0)
        for lx in (-length / 4.0, 0.0, length / 4.0):
            f.box("counter_bracket", "brass", cx + lx, cy + customer * 48.5, 26.0, 30.0, 4.0, 27.0)
        f.box("counter_led", "warm_glow", cx, cy + customer * 44.0, top - 10.0 + lift, top - 8.0 + lift,
              length - 20.0, 6.0)
    bump("counter runs")


def carved_post(f, lx, ly, h=320.0, face=False):
    """A carved roof post: bamboo pole with brass bands, a stone capital, and a small tiki
    face on the +lx side when face is True (shallow inlay, 1-2.5 cm proud of the pole)."""
    f.cyl("roof_post", "thatch", lx, ly, -2.0, h, 9.0)
    for k in range(3):
        f.cyl("roof_post_band", "brass", lx, ly, 60.0 + 80.0 * k, 68.0 + 80.0 * k, 10.5)
    f.box("roof_post_cap", "stone_light", lx, ly, h, h + 12.0, 26.0, 26.0)
    if face:
        f.box("post_face", "stone_light", lx + 10.0, ly, h - 120.0, h - 70.0, 6.0, 20.0)
        for s in (-1.0, 1.0):
            f.box("post_eye", "black", lx + 13.5, ly + s * 5.0, h - 108.0, h - 100.0, 2.0, 5.0)
        f.box("post_mouth", "black", lx + 13.0, ly, h - 118.0, h - 112.0, 2.5, 12.0)
    bump("carved posts")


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


def horseshoe_bar(f, rng, name):
    """The horseshoe bar: three counters round the bartender's U (opening toward +lx, the
    water), stools outside, bottle shelves on the back counter, cocktails on the tops.
    The side runs butt the back run's face edge to edge (no overlap); their tops sit
    0.6 cm higher so no two top faces share one plane."""
    # back counter along ly at lx -750 (customers on +lx), sides along lx at ly +-380
    counter_run(f, -750.0, 0.0, 760.0, along_y=True, customer=1.0)
    counter_run(f, -432.5, -380.0, 565.0, along_y=False, customer=-1.0, lift=0.6)
    counter_run(f, -432.5, 380.0, 565.0, along_y=False, customer=1.0, lift=0.6)
    # bottle shelves stand on the back counter top (z 100), facing the bartender (+lx)
    bottle_shelf(f.sub(-778.0, 0.0, z=100.0), rng, 0.0, 0.0, 640.0, 0.0, facing=1.0)
    # stools outside the U, facing their counter
    for ly in (-240.0, 0.0, 240.0):
        bamboo_stool(f, -600.0, ly, yaw=180.0)
    for cy, fyaw in ((-550.0, 90.0), (550.0, -90.0)):
        for lx in (-550.0, -300.0):
            bamboo_stool(f, lx, cy, yaw=fyaw)
    # cocktails waiting on the tops
    for ci, (cx, cy) in enumerate(((-730.0, -120.0), (-730.0, 120.0),
                                   (-450.0, -360.0), (-450.0, 360.0))):
        gk = "glass_wine" if ci % 2 == 0 else "glass_rocks"
        if gk in REAL:           # a real CEO glass standing on the counter top (pivot at its base)
            f.mesh("cocktail_glass", MESH_PATHS[gk], None, cx, cy, 100.0)
        else:
            f.cyl("cocktail_glass", "glass_teal", cx, cy, 100.0, 110.0, 4.0)
            f.cyl("cocktail_drink", "fruit_orange", cx, cy, 104.0, 105.5, 3.2)
    f.light("bar_light", -450.0, 0.0, 240.0, 520.0, 1300.0)
    bump("horseshoe bars")


def thatch_roof(f, rng, name):
    """Six carved posts, beams, two sloped thatch planes with battens, a ridge roll, an
    eave fringe, gable rafters and the lit bar sign facing the water (+lx)."""
    for lx in (-1000.0, -475.0, 50.0):
        for s in (-550.0, 550.0):
            carved_post(f, lx, s, face=(lx == 50.0))   # the two front posts carry tiki faces
    for s in (-550.0, 550.0):
        f.box("roof_beam", "dark_metal", -475.0, s, 320.0, 332.0, 1130.0, 12.0)
    for lx in (-1000.0, -475.0, 50.0):
        f.box("roof_beam_cross", "dark_metal", lx, 0.0, 332.0, 342.0, 12.0, 1112.0)
    # sloped thatch planes: ridge along lx at (ly 0, z 430), eaves at (ly +-700, z 330).
    # Positive roll turns local +y toward -z, so the +ly plane takes +ang (outer edge down).
    ang = math.degrees(math.atan2(100.0, 700.0))
    for s in (-1.0, 1.0):
        f.boxc("thatch_slope", "thatch", -475.0, s * 350.0, 380.0, 1250.0, 750.0, 14.0, roll=s * ang)
        for bi, u in enumerate((0.15, 0.35, 0.55, 0.75, 0.9)):
            ly = s * (700.0 - 700.0 * u)
            z = 330.0 + 100.0 * u + 10.0
            f.boxc("thatch_batten", "thatch" if bi % 2 == 0 else "thatch_dark",
                   -475.0, ly, z, 1240.0, 20.0, 5.0, roll=s * ang)
        for rx in (-1050.0, -800.0, -550.0, -300.0, -50.0, 100.0):
            f.bar("roof_rafter", "dark_metal", rx, s * 550.0, 332.0, rx, s * 20.0, 428.0, 8.0)
        f.box("thatch_fringe", "thatch_dark", -475.0, s * 700.0, 296.0, 330.0, 1250.0, 10.0)
    f.rod("roof_ridge", "thatch_dark", -475.0, 0.0, 432.0, 1260.0, 14.0, pitch=90.0)
    for ex in (-1080.0, 130.0):                   # gable rafters at the two open roof ends
        for s in (-1.0, 1.0):
            f.bar("gable_rafter", "dark_metal", ex, s * 690.0, 336.0, ex, s * 10.0, 428.0, 9.0)
    # sign over the front beam, facing the water (+lx): hung from a rail bracketed to the posts
    f.box("bar_sign_panel", "dark_metal", 62.0, 0.0, 226.0, 270.0, 6.0, 380.0)
    f.box("bar_sign_rail", "dark_metal", 58.0, 0.0, 270.0, 280.0, 8.0, 380.0)
    for s in (-1.0, 1.0):
        f.bar("bar_sign_bracket", "dark_metal", 58.0, s * 180.0, 276.0, 50.0, s * 545.0, 326.0, 4.0)
    f.box("bar_sign_trim", "warm_glow", 65.0, 0.0, 222.0, 226.0, 4.0, 362.0)
    f.text("bar_sign", name, 68.0, 0.0, 248.0, 28.0, (255, 226, 180), yaw=0.0)
    # lanterns under the beams
    for lx in (-900.0, -475.0, -50.0):
        for s in (-1.0, 1.0):
            f.cyl("lantern_wire", "wire", lx, s * 300.0, 280.0, 318.0, 0.8)
            f.ell("bar_lantern", "bulb_warm", lx, s * 300.0, 272.0, 6.0, 6.0, 8.0)
    # menu board on a post at the +ly end, kegs and an ice chest at the -ly end
    f.cyl("menu_post", "dark_metal", -950.0, 620.0, -2.0, 170.0, 5.0)
    f.box("menu_board", "black", -950.0, 620.0, 120.0, 168.0, 4.0, 110.0)
    f.text("menu_text", "FRUIT PUNCH", -950.0, 676.5, 150.0, 13.0, (255, 226, 180), yaw=90.0)
    f.text("menu_text2", "KALUA PLATES", -950.0, 676.5, 136.0, 13.0, (255, 226, 180), yaw=90.0)
    for ly in (-620.0, -500.0):
        f.cyl("keg", "steel", -950.0, ly, -2.0, 82.0, 24.0)
        f.cyl("keg_rim", "dark_metal", -950.0, ly, 82.0, 88.0, 19.0)
    f.box("ice_chest", "render", -950.0, -380.0, -2.0, 48.0, 84.0, 56.0)
    f.box("ice_chest_lid", "steel", -950.0, -380.0, 48.0, 53.0, 90.0, 62.0)
    festoon(f, (-1000.0, -550.0, 300.0), (50.0, -550.0, 300.0), sag=30.0)
    festoon(f, (-1000.0, 550.0, 300.0), (50.0, 550.0, 300.0), sag=30.0)
    bump("thatch roofs")


def tiki_statue(f, lx, ly, h=180.0):
    """A carved stone tiki post facing +lx: body, head, brow, eyes, bared mouth with teeth,
    headdress. The eyes and mouth are shallow dark inlay (1-2.5 cm proud of the face), not
    slabs stuck out of it."""
    f.box("tiki_body", "stone_light", lx, ly, -2.0, h * 0.60, 34.0, 34.0)
    f.box("tiki_collar", "brass", lx, ly, h * 0.56, h * 0.60, 40.0, 40.0)
    f.box("tiki_head", "stone_light", lx, ly, h * 0.60, h * 0.94, 44.0, 40.0)
    f.box("tiki_brow", "stone_light", lx + 26.0, ly, h * 0.80, h * 0.85, 8.0, 32.0)
    for s in (-1.0, 1.0):
        f.box("tiki_eye", "black", lx + 23.0, ly + s * 10.0, h * 0.72, h * 0.77, 3.0, 9.0)
    f.box("tiki_nose", "stone_light", lx + 26.0, ly, h * 0.66, h * 0.74, 8.0, 7.0)
    f.box("tiki_mouth", "black", lx + 21.0, ly, h * 0.62, h * 0.67, 4.0, 26.0)
    for k in range(5):
        f.box("tiki_teeth", "stone_white", lx + 23.5, ly - 10.0 + 5.0 * k, h * 0.63, h * 0.66, 3.0, 3.0)
    f.cone("tiki_headdress", "flower_red", lx, ly, h * 0.94, h * 0.94 + 30.0, 20.0)
    for s in (-1.0, 1.0):
        f.cone("tiki_feather", "frond", lx, ly + s * 16.0, h * 0.94, h * 0.94 + 24.0, 6.0)
    bump("tiki statues")


def fire_lounge(f):
    """A round fire bowl with a flame cluster, four bamboo stools round it."""
    f.cyl("pit_outer", "stone", 0.0, 0.0, -2.0, 24.0, 145.0)
    f.cyl("pit_ring", "stone_white", 0.0, 0.0, 24.0, 30.0, 138.0)
    f.cyl("pit_inner", "black", 0.0, 0.0, 30.0, 33.0, 122.0)
    flames(f, 0.0, 0.0, 33.0, r=38.0, n=6, h=68.0)
    f.light("lounge_fire_light", 0.0, 0.0, 110.0, 560.0, 1400.0, (255, 170, 95))
    for k in range(4):
        a = 45.0 + 90.0 * k
        bx, by = rel(0.0, 0.0, a, 225.0, 0.0)
        bamboo_stool(f.sub(bx, by), 0.0, 0.0, yaw=a + 180.0)   # front toward the fire
    for a in (0.0, 180.0):
        tx, ty = rel(0.0, 0.0, a, 300.0, 0.0)
        tiki_statue(f.sub(tx, ty, yaw=a - 90.0), 0.0, 0.0, h=150.0)
    bump("fire lounges")


def cocktail_table(f, lx, ly):
    """A high round cocktail table with two bamboo stools."""
    f.cyl("table_base", "black", lx, ly, -2.0, 6.0, 24.0)
    f.cyl("table_post", "dark_metal", lx, ly, 6.0, 100.0, 4.0)
    f.cyl("table_top", "table_top", lx, ly, 100.0, 106.0, 45.0)
    f.ell("table_drink", "fruit_orange", lx + 12.0, ly, 108.0, 4.0, 4.0, 3.0)
    bamboo_stool(f, lx - 85.0, ly, yaw=0.0)
    bamboo_stool(f, lx + 85.0, ly, yaw=180.0)
    bump("cocktail tables")


def entrance_arch(f, rng, name):
    """The flower-hung entrance: two bamboo pillars, a beam, a thatch name panel and a lit sign."""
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
    """One whole tiki bar on its own Batch. Raises on any builder error (the caller rolls
    the whole bar back)."""
    bar, sign = names
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, spot["mn"])
    light_poles(f)
    torch_ring(f)
    horseshoe_bar(f, rng, sign)
    thatch_roof(f, rng, sign)
    fire_lounge(f.sub(375.0, 0.0))
    cocktail_table(f, 750.0, -410.0)
    cocktail_table(f, 750.0, 410.0)
    entrance_arch(f.sub(-1150.0, 0.0), rng, bar)
    for lx, ly in PALM_SPOTS:
        palm(f, rng, lx, ly, 0.0, rng.uniform(620.0, 720.0))
    palm_planter(f, rng, 250.0, -560.0)
    palm_planter(f, rng, 250.0, 560.0)
    flower_bed(f, rng, 620.0, 640.0, 260.0, 80.0)
    flower_bed(f, rng, 620.0, -640.0, 260.0, 80.0)
    for lx, ly in ((900.0, 0.0), (-700.0, 750.0), (-700.0, -750.0)):
        if free(lx, ly, 30.0):
            path_lamp(f, lx, ly, light=False)
    f.light("floor_light", 375.0, 0.0, 300.0, 420.0, 1500.0, (255, 205, 155))
    # steps down at the gate where the sand stands proud of the ground
    step_flight(clear, f, -FP_W / 2.0 - RIM, 0.0, -1.0, 0.0, 360.0, f"{bar} gate steps")
    bump("tiki bars")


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
    """True when a traced hit names natural shore ground a tiki bar may stand on: never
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


NORTH_X = (-4250.0, 8450.0)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0
CHANNEL_EXCLUDE = 24.0
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
FINDCAP = [480]     # far-coast candidate cap, so a bad ring never runs for ever


def find_north_spots(clear, want, tally):
    """Accepted spots on the north pad's natural shore (the Marina pad's waterfront, yaw 180),
    scanning south to north, west to east."""
    found = []
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        x = NORTH_X[0]
        while x <= NORTH_X[1]:
            if any(math.hypot(x - s["cx"], y - s["cy"]) < 5000.0 for s in found):
                x += 750.0
                continue
            got, reason = try_spot(clear, x, y, 180.0)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
            elif not beach_near(x, y, 180.0):
                tally["no beach or water within 120 m"] = tally.get("no beach or water within 120 m", 0) + 1
            else:
                mn, mx, aabb, top_labels = got
                found.append({"cx": x, "cy": y, "yaw": 180.0, "mn": mn, "mx": mx, "aabb": aabb,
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
    """Accepted spots on the Lagoon Resort blocks, centre-out per block."""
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
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
            elif not beach_near(cx, cy, yaw):
                tally["no beach or water within 120 m"] = tally.get("no beach or water within 120 m", 0) + 1
            else:
                mn, mx, aabb, top_labels = got
                found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                              "labels": top_labels, "where": f"resort block {block}"})
                break
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spots(clear, want, tally, found):
    """Accepted spots on the far coast's polar ring (outside the sea-channel sector)."""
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
        yaw = ang - 90.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            if FINDCAP[0] <= 0:
                tally["far coast search cap reached"] = tally.get("far coast search cap reached", 0) + 1
                return found
            FINDCAP[0] -= 1
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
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
    # dry shore traces and level checks keep every piece on dry land (par_luau_grounds precedent).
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
        b = Batch()
        rng = random.Random(5510 + len(built))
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
    log(f"tiki bars built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("tiki bars", "sand floors", "counter runs", "carved posts", "thatch roofs",
                "back bars", "stools", "bar stools real", "bar bottles", "bar bottles real",
                "cocktail tables", "fire lounges", "tiki torches", "light poles",
                "festoon spans", "festoon bulbs", "entrance arches", "palms", "palms real",
                "palm planters", "flower beds", "path lamps", "tiki statues", "flame clusters",
                "step flights", "signs", "lights"):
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
