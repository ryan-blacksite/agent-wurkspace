"""par_poke_beach_bars (SWARM.md job 980, label prefix ppbbx_, folder City/Paradise/PokeBeachBars).

Ryan's request, word for word (SWARM.md row 980): "Poke beach bars: thatched beach bars serving poke,
with stools in the sand and tiki torches".

The job row is the whole job text (there is no longer section for 980). It sits under the Paradise
rows, so the governing intro text is SWARM.md's "City build-out", "Outside cleanup" and "Wave 2"
sections: additions only, own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), no people, no real brands, never Ryan's tower, never another job's pieces.

What it builds (found at run time, nothing guessed in advance): up to three thatched poke beach bars on
natural shore sand beside water, tried in this order:
  1. the far coast's shore ring (tower_city_bay.coast()'s polar ring, outside the sea-channel sector);
  2. the north pad's shore (the Marina pad's waterfront);
  3. the Lagoon Resort blocks (district_plan.theme_blocks("resort")).
Each bar is a stone-edged sand floor (22 x 15 m) following the ground under it, with:
  - a thatched open pavilion: six posts (the two front ones carved with a tiki face), beams, a two-plane
    cream thatch roof with battens, ridge roll, eave fringe, gable rafters, under-eave lanterns and a lit
    invented-name fascia sign facing the water;
  - the poke counter: a cream-clad bar with a pale stone top, a brass foot rail, a warm LED strip under
    the overhang, and a chilled glass display case holding three trays of poke (rice, salmon, tuna,
    greens, sesame);
  - bowls of poke and chopsticks on the bar top, a back bar with bottle shelves, a rice cooker, a drink
    dispenser and taps;
  - stools in the sand along the bar, a sand table with two stools, a paddle picnic table with benches;
  - tiki torches round the floor (two carrying a real warm light), festoon poles with string lights,
    two palms with uplights, two palm planters, flower beds, path lamps, a menu board and a
    thatched entrance arch.
Repeated parts are instanced (one ISM actor per part+material, the beach_resort.py Batch pattern); no
engine-cube actors are spawned one by one. Existing materials only, every path checked under
unreal/Content/ on this branch; a missing one stops the run before anything is destroyed.

Where: on natural shore ground only (a traced label naming sand, beach, shore, coast or dunes, or bare
landscape), never on a beach club tray, the boardwalk pier, another paradise/hangout piece or a
road/roof/water surface. The whole footprint is checked with Clearance (flatness, dry trusted ground,
bay water level, other jobs' pieces), then every piece is built inside it and the box is claimed.

Safety: the only actors ever destroyed are ppbbx_* from a previous run of this script (destroyed after
every material has loaded, so a missing asset leaves the old build intact). Nothing existing is moved,
hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_poke_beach_bars.py"
Log: par_poke_beach_bars.txt next to this script. Safe to re-run (destroys only ppbbx_* first).
Model: SubQ Savant 1.4 Free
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

P = "ppbbx_"
FOLDER = "City/Paradise/PokeBeachBars"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed (RULES checklist item 8). Every path was checked under unreal/Content/ on
# this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "glass_clear": [SF + "MI_SF_GlassUpper", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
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
    "sesame": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
}

# Real kit meshes (each loaded before anything is destroyed, like the materials). A missing mesh is
# logged once at load and its builder skips that piece. Paths verified under unreal/Content/ on this
# branch.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",                 # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",               # ~1 m strap-leaf shrub, pivot at the soil
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). (bar name, fascia sign) per bar.
NAMES = [("NALU POKE", "NALU POKE SHACK"), ("KAI MOANA", "KAI MOANA POKE"),
         ("HONU HOUSE", "HONU POKE BAR")]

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
FP_W, FP_D = 2200.0, 1500.0     # sand floor (22 x 15 m)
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
    materials). A missing mesh is logged once here and its builder skips that piece."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): that piece is skipped")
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
    """Every earlier paradise/hangout job's label prefix, read from SWARM.md at run time (the
    Utopia nights out rule). Falls back to the beach/hangout prefixes when the file cannot be
    read. Our own prefix is left out (we rebuild those anyway)."""
    hard = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "pbwx_", "pbvx_",
            "pbcx_", "pspdx_", "phgx_", "hrsx_", "rsrl_", "pisx_", "pbgx_", "pftx_", "hbcx_",
            "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hupx_", "hartx_", "hnwx_",
            "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_",
            "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_", "ptkx_")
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ppbbx_ actor to clean up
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
             "antenna", "bottle", "towel", "flame", "ember", "lawn", "candle", "drink", "sesame",
             "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only if its
    spot checks out, so a failed bar leaves nothing behind."""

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
    """A label that is unique in the run (a re-run destroys all ppbbx_ actors first)."""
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


# ---------------------------------------------------------------- compound layout
# Reserved plan rectangles (lx0, lx1, ly0, ly1) round the origin of one bar: nothing small
# (torches, poles, beds, tables) is placed inside one.
BAR_R = (-1000.0, -330.0, -430.0, 430.0)      # counter, back bar, menu board
TABLE1_R = (450.0, 830.0, -680.0, -250.0)
TABLE2_R = (450.0, 830.0, 250.0, 680.0)
GATE_R = (960.0, 1120.0, -340.0, 340.0)
PALM_SPOTS = [(980.0, -520.0), (980.0, 520.0)]
PLANTER_SPOTS = [(200.0, -560.0), (200.0, 560.0)]
BED_SPOTS = [(-300.0, -685.0, 400.0, 60.0), (-300.0, 685.0, 400.0, 60.0)]
POLE_SPOTS = [(-1020.0, -690.0), (-1020.0, 690.0), (860.0, -690.0), (860.0, 690.0)]
POST_SPOTS = [(px, py) for px in (-1080.0, -560.0, -40.0) for py in (-660.0, 660.0)]
LAMP_SPOTS = [(520.0, -120.0), (-350.0, -560.0), (-350.0, 560.0)]
RESERVED = [BAR_R, TABLE1_R, TABLE2_R, GATE_R]
RESERVED += [(x - 90.0, x + 90.0, y - 90.0, y + 90.0) for x, y in PALM_SPOTS]
RESERVED += [(x - 120.0, x + 120.0, y - 120.0, y + 120.0) for x, y in PLANTER_SPOTS]
RESERVED += [(x - ln / 2.0 - 20.0, x + ln / 2.0 + 20.0, y - w / 2.0 - 20.0, y + w / 2.0 + 20.0)
             for x, y, ln, w in BED_SPOTS]
RESERVED += [(x - 40.0, x + 40.0, y - 40.0, y + 40.0) for x, y in POLE_SPOTS]
RESERVED += [(x - 70.0, x + 70.0, y - 70.0, y + 70.0) for x, y in POST_SPOTS]


def free(lx, ly, pad=0.0):
    """True when (lx, ly) is not inside any reserved rectangle (grown by pad)."""
    for x0, x1, y0, y1 in RESERVED:
        if x0 - pad <= lx <= x1 + pad and y0 - pad <= ly <= y1 + pad:
            return False
    return True


# ---------------------------------------------------------------- platform, torches, palms
def platform(b, f, mn):
    """The stone skirt under the whole footprint, the sand floor on it, and the stone coping
    at the sand's edge. The frame already stands at sand top."""
    top = f.oz
    ptop = top - 7.0
    b.box("skirt", "stone", f.ox, f.oy, (mn - SKIRT_BELOW + ptop) / 2.0,
          FP_W + 2 * RIM, FP_D + 2 * RIM, ptop - (mn - SKIRT_BELOW), f.yaw)
    f.box("sand_floor", "sand", 0.0, 0.0, -7.0, 0.0, FP_W - 60.0, FP_D - 60.0)
    # the north/south coping runs the full width and the east/west runs butt between them, so
    # the four corners are closed with no overlapping top faces (no flicker)
    for lx, ly, sx, sy in ((0.0, FP_D / 2.0 - 15.0, FP_W, 30.0),
                          (0.0, -(FP_D / 2.0 - 15.0), FP_W, 30.0),
                          (FP_W / 2.0 - 15.0, 0.0, 30.0, FP_D - 60.0),
                          (-(FP_W / 2.0 - 15.0), 0.0, 30.0, FP_D - 60.0)):
        f.box("coping", "stone_white", lx, ly, -1.0, 8.0, sx, sy)
    bump("sand floors")


def tiki_torch(f, lx, ly, h=190.0, light=False):
    """A tiki torch: dark base, cream shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    segs = 4
    lo, hi = 5.0, h - 52.0
    for k in range(segs):
        z0 = lo + (hi - lo) * k / segs
        z1 = lo + (hi - lo) * (k + 1) / segs
        f.cyl("torch_shaft", "thatch", lx, ly, z0, z1 - 2.0, 2.6)
        f.cyl("torch_band", "brass", lx, ly, z1 - 2.0, z1, 3.2)
    top = h - 52.0
    f.cyl("torch_cup", "brass", lx, ly, top, top + 10.0, 5.0)
    f.cone("torch_flame", "flame", lx, ly, top + 10.0, top + 44.0, 4.0)
    f.ell("torch_ember", "bulb_amber", lx, ly, top + 22.0, 2.5, 2.5, 7.0)
    if light:
        f.light("torch_light", lx, ly, top + 30.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def torch_ring(f):
    """Tiki torches round the sand floor, skipping anything reserved; two carry a real light."""
    spots = []
    ly = -700.0
    while ly <= 700.0:
        spots.append((-1040.0, ly))
        ly += 280.0
    for s in (-1.0, 1.0):
        lx = -760.0
        while lx <= 760.0:
            spots.append((lx, s * 700.0))
            lx += 280.0
    for ly in (-700.0, -420.0, -140.0, 140.0, 420.0, 700.0):
        spots.append((1040.0, ly))
    kept = 0
    for lx, ly in spots:
        if not free(lx, ly, 25.0):
            continue
        want_light = kept in (1, 6)          # two lit torches among the placed ones
        tiki_torch(f, lx, ly, light=want_light)
        kept += 1


def palm(f, lx, ly, z0=0.0, h=650.0, yaw=0.0, uplight=True):
    """A palm from the real SM_ext_palm mesh (pivot at its base), scaled to h, with an uplight.
    Skipped (and logged at load) when the mesh is missing: no low-poly stand-in is built."""
    if "palm" not in REAL:
        return
    s = h / PALM_H[0]
    f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=yaw, sx=s)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    bump("palms")


def palm_planter(f, lx, ly, size=190.0):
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
                  a1 - a0, b1 - b0)
    f.box("planter_soil", "soil", lx, ly, h - 8.0, h, size - 2 * t, size - 2 * t)
    palm(f, lx, ly, h, 380.0)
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
                  a1 - a0, b1 - b0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 60.0))
    for i in range(n):
        x = lx - length / 2.0 + 50.0 + (length - 100.0) * i / max(1, n - 1)
        jy = ly + rng.uniform(-2.0, 2.0)          # same draw either way (mesh or ellipsoid)
        if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, jy, h,
                   yaw=float((int(x * 3) + int(jy * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, jy, h + 28.0, 28.0, width * 0.15, 28.0)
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
        f.cone("flame", "flame", lx + dx, ly + dy, z0, z0 + hh, r * 0.24)
        f.ell("ember", "bulb_amber", lx + dx, ly + dy, z0 + hh * 0.35, r * 0.13, r * 0.13, hh * 0.3)
    f.ell("fire_glow", "warm_glow", lx, ly, z0 + 16.0, r * 0.55, r * 0.55, 24.0)
    bump("flame clusters")


# ---------------------------------------------------------------- stools, tables, poke
def sand_stool(f, lx, ly, yaw=0.0):
    """A backless bar stool standing in the sand: cream cushion, brass rim, four splayed dark
    legs with a brass foot ring, seat at 72 cm."""
    seat = 72.0
    f.cyl("stool_legs_top", "dark_metal", lx, ly, seat - 14.0, seat - 8.0, 12.0)
    f.cyl("stool_seat", "cushion", lx, ly, seat - 8.0, seat, 19.0)
    f.cyl("stool_seat_rim", "brass", lx, ly, seat - 10.0, seat - 8.0, 20.0)
    for k in range(4):
        a = yaw + 45.0 + 90.0 * k
        dx, dy = rel(0.0, 0.0, a, 1.0, 0.0)
        f.bar("stool_leg", "dark_metal", lx + dx * 8.0, ly + dy * 8.0, seat - 10.0,
              lx + dx * 24.0, ly + dy * 24.0, 0.0, 3.5)
    for k in range(4):                     # brass foot ring: four short rails at 20 cm
        a0, a1 = yaw + 45.0 + 90.0 * k, yaw + 135.0 + 90.0 * k
        x0, y0 = rel(lx, ly, a0, 20.0, 0.0)
        x1, y1 = rel(lx, ly, a1, 20.0, 0.0)
        f.bar("stool_ring", "brass", x0, y0, 20.0, x1, y1, 20.0, 2.0)
    bump("stools")


def sand_table(f, lx, ly):
    """A round sand table with two stools and a poke bowl."""
    f.cyl("table_base", "black", lx, ly, -2.0, 4.0, 26.0)
    f.cyl("table_post", "dark_metal", lx, ly, 4.0, 58.0, 4.0)
    f.cyl("table_edge", "brass", lx, ly, 56.0, 58.0, 56.0)
    f.cyl("table_top", "table_top", lx, ly, 58.0, 64.0, 55.0)
    poke_bowl(f, lx + 12.0, ly, 64.0, r=11.0)
    f.cyl("table_drink", "glass", lx - 18.0, ly + 10.0, 64.0, 76.0, 3.5)
    f.cyl("table_drink_top", "fruit_yellow", lx - 18.0, ly + 10.0, 74.0, 76.0, 3.0)
    sand_stool(f, lx - 90.0, ly, yaw=0.0)
    sand_stool(f, lx + 90.0, ly, yaw=180.0)
    bump("sand tables")


def picnic_table(f, lx, ly):
    """A paddle-top picnic table with two benches (the paddle is an oval top on a dark frame)."""
    f.box("picnic_frame", "dark_metal", lx, ly, 4.0, 8.0, 220.0, 60.0)
    for s in (-1.0, 1.0):
        f.box("picnic_leg", "dark_metal", lx + s * 90.0, ly, -2.0, 70.0, 8.0, 70.0)
    f.ell("picnic_top", "table_top", lx, ly, 72.0, 130.0, 42.0, 4.0)
    f.ell("picnic_top_edge", "brass", lx, ly, 66.0, 131.0, 43.0, 2.0)
    for s in (-1.0, 1.0):
        f.box("bench_frame", "dark_metal", lx, ly + s * 95.0, 34.0, 40.0, 180.0, 8.0)
        f.box("bench_seat", "cushion", lx, ly + s * 95.0, 40.0, 46.0, 190.0, 26.0)
        for e in (-1.0, 1.0):
            f.box("bench_leg", "dark_metal", lx + e * 70.0, ly + s * 95.0, -2.0, 34.0, 8.0, 8.0)
    poke_bowl(f, lx, ly, 76.0, r=12.0)
    f.cyl("picnic_drink", "glass", lx + 35.0, ly - 12.0, 76.0, 88.0, 3.5)
    bump("picnic tables")


def poke_bowl(f, lx, ly, z, r=9.0):
    """A poke bowl: clear glass bowl, rice, cubes of salmon, tuna and green onion, sesame."""
    f.cyl("bowl_glass", "glass_clear", lx, ly, z, z + 9.0, r)
    f.cyl("bowl_rice", "cushion", lx, ly, z + 5.0, z + 8.0, r - 1.5)
    f.box("bowl_salmon", "fruit_orange", lx + 2.0, ly + 2.0, z + 8.0, z + 11.0, 7.0, 7.0)
    f.box("bowl_tuna", "fruit_red", lx - 3.0, ly - 2.0, z + 8.0, z + 10.6, 6.0, 6.0)
    f.box("bowl_onion", "fruit_green", lx - 1.0, ly + 4.0, z + 8.0, z + 10.0, 4.0, 4.0)
    f.ell("bowl_sesame", "sesame", lx + 1.0, ly - 3.0, z + 11.2, 1.2, 1.2, 0.6)
    bump("poke bowls")


def chopsticks(f, lx, ly, z, yaw=0.0):
    """A pair of dark chopsticks resting on a small brass rest, on a top at z."""
    f.box("chopstick_rest", "brass", lx + 8.0, ly, z, z + 1.2, 3.0, 5.0)
    for s in (-1.0, 1.0):
        f.box("chopstick", "black", lx, ly + s * 1.6, z + 1.2, z + 1.9, 24.0, 0.9, yaw=yaw)


def cocktail_glass(f, lx, ly, z, tall=False):
    """A real CEO glass on a top when the mesh exists, else a small glass cylinder with a drink."""
    gk = "glass_wine" if not tall else "glass_rocks"
    if gk in REAL:           # pivot at its base
        f.mesh("cocktail_glass", MESH_PATHS[gk], None, lx, ly, z)
    else:
        f.cyl("cocktail_glass", "glass_clear", lx, ly, z, z + 10.0, 4.0)
        f.cyl("cocktail_drink", "fruit_orange", lx, ly, z + 4.0, z + 5.5, 3.2)


# ---------------------------------------------------------------- the poke bar pieces
def poke_counter(f):
    """The bar: cream-clad counter with a pale stone top, slat face, brass foot rail and a warm
    LED strip under the overhang. Customer side +lx."""
    cx = -520.0
    f.box("counter_plinth", "black", cx, 0.0, -2.0, 8.0, 62.0, 760.0)
    f.box("counter_base", "thatch", cx, 0.0, 6.0, 97.0, 70.0, 780.0)
    ly = -370.0
    while ly <= 370.0:
        f.box("counter_slat", "thatch", cx + 36.0, ly, 6.0, 95.0, 3.0, 16.0)
        ly += 26.0
    f.box("counter_top", "table_top", cx, 0.0, 97.0, 105.0, 94.0, 800.0)
    f.rod("counter_rail", "brass", cx + 62.0, 0.0, 28.0, 720.0, 3.0, roll=90.0)
    for ly in (-190.0, 0.0, 190.0):
        f.box("counter_bracket", "brass", cx + 48.5, ly, 26.0, 30.0, 27.0, 4.0)
    f.box("counter_led", "warm_glow", cx + 44.0, 0.0, 95.0, 97.0, 6.0, 760.0)
    bump("counter runs")


def display_case(f):
    """The chilled poke case on the bar: stainless base and top, glass front/back/ends, three
    trays of poke inside, a small chalk label."""
    cx = -520.0
    f.box("case_base", "steel", cx, 0.0, 105.0, 112.0, 80.0, 620.0)
    f.box("case_top", "steel", cx, 0.0, 166.0, 168.0, 80.0, 620.0)
    f.box("case_front", "glass_clear", cx + 39.0, 0.0, 112.0, 166.0, 2.0, 620.0)
    f.box("case_back", "glass_clear", cx - 39.0, 0.0, 112.0, 166.0, 2.0, 620.0)
    for s in (-1.0, 1.0):
        f.box("case_end", "glass_clear", cx, s * 309.0, 112.0, 166.0, 80.0, 2.0)
        f.box("case_frame", "steel", cx, s * 305.0, 112.0, 168.0, 82.0, 5.0)
    for i, yy in enumerate((-200.0, 0.0, 200.0)):
        f.box("tray", "steel", cx, yy, 112.0, 118.0, 64.0, 180.0)
        f.box("tray_ice", "glass_clear", cx, yy, 118.0, 124.0, 60.0, 172.0)
        for j in range(4):
            px = cx - 20.0 + 13.0 * j
            py = yy - 60.0 + 40.0 * j
            mk = ("fruit_orange", "fruit_red", "fruit_green", "cushion")[(i + j) % 4]
            f.box("tray_poke", mk, px, py, 124.0, 130.0, 10.0, 10.0)
        f.box("tray_label", "black", cx + 33.5, yy, 112.0, 120.0, 3.0, 60.0)
        f.text("case_text", ("SALMON", "AHI", "LIMU")[i], cx + 36.0, yy, 116.0, 9.0, (255, 226, 180), yaw=0.0)
    f.box("case_light", "warm_glow", cx, 0.0, 164.0, 166.0, 40.0, 600.0)
    bump("poke cases")


def back_bar(f, rng):
    """Behind the bar: a low cabinet with a steel top, three bottle shelves on uprights with warm
    strips, a rice cooker, a drink dispenser and two taps."""
    bx = -880.0
    f.box("backbar_cabinet", "thatch", bx, 0.0, -2.0, 96.0, 44.0, 700.0)
    f.box("backbar_top", "steel", bx, 0.0, 96.0, 100.0, 50.0, 720.0)
    for ly in (-340.0, 0.0, 340.0):
        f.box("backbar_upright", "black", bx - 14.0, ly, 100.0, 300.0, 8.0, 8.0)
    for si, sz in enumerate((160.0, 215.0, 270.0)):
        f.box("backbar_shelf", "steel", bx - 14.0, 0.0, sz - 3.0, sz, 14.0, 700.0)
        f.box("backbar_strip", "warm_glow", bx - 8.0, 0.0, sz - 5.0, sz - 3.0, 3.0, 690.0)
        i, yy = 0, -320.0
        while yy <= 320.0:
            bk = ("bottle_wine", "bottle_gin", "bottle_champagne")[(i + si) % 3]
            if bk in REAL:       # a real CEO bottle on the shelf, scaled to clear the shelf above
                f.mesh("bottle", MESH_PATHS[bk], None, bx - 14.0, yy, sz, yaw=float((i * 37 + si * 53) % 360),
                       sx=0.85)
                bump("bar bottles real")
            else:
                f.cyl("bottle", "bottle", bx - 14.0, yy, sz, sz + 22.0, 3.4)
                f.cyl("bottle_neck", "bottle", bx - 14.0, yy, sz + 22.0, sz + 30.0, 1.3)
            bump("bar bottles")
            yy += 46.0
            i += 1
    # rice cooker (white body, dark lid, a warm keep-warm light) and a glass drink dispenser
    f.cyl("rice_cooker", "stone_white", bx, 250.0, 100.0, 136.0, 21.0)
    f.cyl("rice_cooker_lid", "dark_metal", bx, 250.0, 136.0, 142.0, 19.5)
    f.ell("rice_cooker_light", "bulb_warm", bx + 19.0, 250.0, 120.0, 2.0, 2.0, 2.0)
    f.cyl("dispenser", "glass_clear", bx, -250.0, 100.0, 170.0, 14.0)
    f.cyl("dispenser_juice", "fruit_yellow", bx, -250.0, 104.0, 160.0, 12.0)
    f.cyl("dispenser_lid", "steel", bx, -250.0, 170.0, 174.0, 15.0)
    f.rod("dispenser_tap", "brass", bx + 14.0, -250.0, 116.0, 18.0, 1.6, pitch=90.0)
    for s in (-1.0, 1.0):                 # beer taps on the cabinet top
        f.cyl("tap_base", "brass", bx, s * 120.0, 100.0, 108.0, 5.0)
        f.cyl("tap_column", "steel", bx, s * 120.0, 108.0, 140.0, 2.6)
        f.rod("tap_handle", "black", bx + 8.0, s * 120.0, 136.0, 22.0, 2.0, pitch=30.0)
    bump("back bars")


def carved_post(f, lx, ly, h=320.0, face=False):
    """A carved roof post: cream pole with brass bands, a stone capital, and a small tiki face on
    the +lx side when face is True (shallow inlay, 1-2.5 cm proud of the pole)."""
    f.cyl("roof_post", "thatch", lx, ly, -2.0, h, 9.0)
    for k in range(3):
        f.cyl("roof_post_band", "brass", lx, ly, 40.0 + 60.0 * k, 48.0 + 60.0 * k, 10.5)
    f.box("roof_post_cap", "stone_light", lx, ly, h, h + 12.0, 26.0, 26.0)
    if face:
        f.box("post_face", "stone_light", lx + 10.0, ly, h - 120.0, h - 70.0, 6.0, 20.0)
        for s in (-1.0, 1.0):
            f.box("post_eye", "black", lx + 13.5, ly + s * 5.0, h - 108.0, h - 100.0, 2.0, 5.0)
        f.box("post_mouth", "black", lx + 13.0, ly, h - 118.0, h - 112.0, 2.5, 12.0)
    bump("carved posts")


def thatch_roof(f, name):
    """Six carved posts, beams, two sloped thatch planes with battens, a ridge roll, an eave
    fringe, gable rafters, under-eave lanterns and the lit sign facing the water (+lx)."""
    for lx in (-1080.0, -560.0, -40.0):
        for s in (-660.0, 660.0):
            carved_post(f, lx, s, h=308.0, face=(lx == -40.0))   # the two front posts carry tiki faces
    for s in (-660.0, 660.0):
        f.box("roof_beam", "dark_metal", -560.0, s, 320.0, 332.0, 1070.0, 12.0)
    for lx in (-1080.0, -560.0, -40.0):
        f.box("roof_beam_cross", "dark_metal", lx, 0.0, 332.0, 342.0, 12.0, 1332.0)
    # sloped thatch planes: ridge along lx at (ly 0, z 470), eaves at (ly +-760, z 330).
    # Positive roll turns local +y toward -z, so the +ly plane takes +ang (outer edge down).
    ang = math.degrees(math.atan2(140.0, 760.0))
    slope = 760.0 / math.cos(math.radians(ang))     # exact slope length: the two planes meet at the ridge
    for s in (-1.0, 1.0):
        f.boxc("thatch_slope", "thatch", -560.0, s * 380.0, 400.0, 1060.0, slope, 14.0, roll=s * ang)
        for u in (0.15, 0.35, 0.55, 0.75, 0.9):
            ly = s * (760.0 - 760.0 * u)
            z = 470.0 - 140.0 * (1.0 - u) + 9.0      # just on the slope's top face
            f.boxc("thatch_batten", "thatch" if u < 0.5 else "thatch_dark",
                   -560.0, ly, z, 1050.0, 20.0, 5.0, roll=s * ang)
        for rx in (-1090.0, -840.0, -590.0, -340.0, -90.0, 40.0):
            f.bar("roof_rafter", "dark_metal", rx, s * 660.0, 332.0, rx, s * 20.0, 460.0, 8.0)
        f.box("thatch_fringe", "thatch_dark", -560.0, s * 760.0, 296.0, 330.0, 1060.0, 10.0)
    f.rod("roof_ridge", "thatch_dark", -560.0, 0.0, 474.0, 1080.0, 14.0, pitch=90.0)
    for ex in (-1100.0, -20.0):                   # gable rafters at the two open roof ends
        for s in (-1.0, 1.0):
            f.bar("gable_rafter", "dark_metal", ex, s * 750.0, 336.0, ex, s * 10.0, 466.0, 9.0)
    # fascia sign over the front beam, facing the water (+lx): a thatch-backed panel with a lit
    # trim and the invented name
    f.box("bar_sign_panel", "thatch", -30.0, 0.0, 270.0, 318.0, 8.0, 380.0)
    f.box("bar_sign_trim", "warm_glow", -25.5, 0.0, 273.0, 277.0, 2.0, 360.0)
    f.text("bar_sign", name, -24.0, 0.0, 294.0, 26.0, (255, 226, 180), yaw=0.0)
    # lanterns hung from the cross beams
    for lx in (-1080.0, -560.0, -40.0):
        for s in (-330.0, 330.0):
            f.cyl("lantern_wire", "wire", lx, s, 300.0, 332.0, 0.8)
            f.ell("bar_lantern", "bulb_warm", lx, s, 292.0, 6.0, 6.0, 8.0)
    bump("thatch roofs")


def menu_board(f, rng):
    """A dark menu board on two posts beside the bar, facing the customers (+lx), with the
    invented bar name and its poke lines."""
    bx = -980.0
    for s in (-100.0, 100.0):
        f.cyl("menu_post", "dark_metal", bx, s, -2.0, 340.0, 5.0)
    f.box("menu_panel", "black", bx, 0.0, 150.0, 330.0, 4.0, 200.0)
    f.box("menu_trim", "brass", bx + 2.5, 0.0, 146.0, 150.0, 2.0, 204.0)
    f.text("menu_title", "POKE BAR", bx + 3.0, 0.0, 305.0, 16.0, (255, 226, 180), yaw=0.0)
    for i, line in enumerate(("AHI BOWL", "SALMON POKE", "LIMU GREENS", "RICE + SIDE")):
        f.text(f"menu_line{i}", line, bx + 3.0, 0.0, 270.0 - 34.0 * i, 11.0, (255, 226, 180), yaw=0.0)
    # a surfboard-shaped chalk board hung at the other end with a hand-drawn wave, facing +lx
    f.ell("surfboard", "stone_white", bx, -180.0, 240.0, 3.0, 16.0, 52.0)
    f.ell("surfboard_wave", "glass", bx + 3.2, -180.0, 240.0, 0.4, 12.0, 30.0)
    f.ell("surfboard_eye", "black", bx + 3.5, -180.0, 262.0, 0.3, 1.5, 1.5)
    bump("menu boards")


def entrance_arch(f, name):
    """The flower-hung entrance: two posts, a beam, a thatch name panel and a lit sign facing
    out along +lx."""
    ax = 1040.0
    for s in (-250.0, 250.0):
        f.cyl("gate_post", "thatch", ax, s, -2.0, 300.0, 10.0)
        for k in range(4):
            f.cyl("gate_band", "brass", ax, s, 30.0 + 70.0 * k, 36.0 + 70.0 * k, 12.0)
        f.cyl("gate_finial", "brass", ax, s, 316.0, 332.0, 13.0)
    f.box("gate_beam", "dark_metal", ax, 0.0, 300.0, 316.0, 12.0, 540.0)
    f.box("gate_sign_panel", "thatch", ax + 6.0, 0.0, 250.0, 300.0, 8.0, 380.0)
    f.box("gate_sign_trim", "warm_glow", ax + 10.5, 0.0, 254.0, 258.0, 2.0, 360.0)
    f.text("gate_sign", name, ax + 12.0, 0.0, 274.0, 24.0, (255, 226, 180), yaw=0.0)
    bump("entrance arches")


def light_poles(f):
    """Four festoon poles with warm caps, and six spans of string lights over the sand floor."""
    for lx, ly in POLE_SPOTS:
        f.cyl("pole_base", "dark_metal", lx, ly, -2.0, 8.0, 22.0)
        f.cyl("pole", "dark_metal", lx, ly, 6.0, 320.0, 5.0)
        f.ell("pole_cap", "bulb_warm", lx, ly, 325.0, 5.0, 5.0, 5.0)
    a, b, c, d = POLE_SPOTS
    for p0, p1 in ((a, b), (c, d), (a, c), (b, d), (a, d), (b, c)):
        festoon(f, (p0[0], p0[1], 316.0), (p1[0], p1[1], 316.0), sag=60.0)
    bump("light poles")


def fire_bowl(f, lx, ly):
    """A small round fire bowl with a flame cluster and a warm light."""
    f.cyl("pit_outer", "stone", lx, ly, -2.0, 22.0, 70.0)
    f.cyl("pit_ring", "stone_white", lx, ly, 22.0, 28.0, 66.0)
    f.cyl("pit_inner", "black", lx, ly, 28.0, 31.0, 58.0)
    flames(f, lx, ly, 31.0, r=30.0, n=6, h=60.0)
    f.light("fire_bowl_light", lx, ly, 100.0, 420.0, 1100.0, (255, 170, 95))
    bump("fire bowls")


def build_bar(clear, b, rng, spot, names):
    """One whole poke beach bar on its own Batch. Raises on any builder error (the caller rolls
    the whole bar back)."""
    bar, sign = names
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, spot["mn"])
    light_poles(f)
    torch_ring(f)
    poke_counter(f)
    display_case(f)
    back_bar(f, rng)
    thatch_roof(f, sign)
    menu_board(f, rng)
    entrance_arch(f, bar)
    for ly in (-300.0, -100.0, 100.0, 300.0):
        sand_stool(f, -280.0, ly, yaw=0.0)
    for ly in (-355.0, 355.0):
        poke_bowl(f, -545.0, ly, 105.0, r=8.0)
        chopsticks(f, -505.0, ly - 22.0, 105.0)
    cocktail_glass(f, -560.0, -330.0, 105.0)
    cocktail_glass(f, -560.0, 330.0, 105.0, tall=True)
    sand_table(f, 640.0, -450.0)
    picnic_table(f, 640.0, 450.0)
    fire_bowl(f, 160.0, 0.0)
    for lx, ly in PALM_SPOTS:
        palm(f, lx, ly, 0.0, rng.uniform(620.0, 720.0))
    for lx, ly in PLANTER_SPOTS:
        palm_planter(f, lx, ly)
    for lx, ly, ln, w in BED_SPOTS:
        flower_bed(f, rng, lx, ly, ln, w)
    for lx, ly in LAMP_SPOTS:
        if free(lx, ly, 30.0):
            path_lamp(f, lx, ly, light=False)
    f.light("floor_light", 300.0, 0.0, 300.0, 420.0, 1500.0, (255, 205, 155))
    bump("poke beach bars")


# ---------------------------------------------------------------- ground scan and spot search
# Natural shore ground only: landscape or a label naming sand/beach/shore/coast/dunes. Anything
# naming water, a road, a roof, furniture or another job's pieces refuses the spot. Thin sand trays
# from the beach clubs don't block Clearance (under the 40 cm surface threshold), so their prefixes
# are refused by label here: never cut a beach built by another job.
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
    """True when a traced hit names natural shore ground a poke bar may stand on: never water, a
    road, a roof, furniture, or another job's pieces (their prefixes are read from SWARM.md at
    run time)."""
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
    cross-check against city_clear's own ground trace. Returns (mn, mx, aabb, top labels) or (None, reason)."""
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


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spots(clear, want, tally):
    """Accepted spots on the far coast's polar ring (outside the sea-channel sector), facing
    inward toward the water."""
    found = []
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
        yaw = ang + 180.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            if FINDCAP[0] <= 0:
                tally["far coast search cap reached"] = tally.get("far coast search cap reached", 0) + 1
                return found
            FINDCAP[0] -= 1
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 6000.0 for s in found):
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


def find_north_spots(clear, want, tally):
    """Accepted spots on the north pad's natural shore (the Marina pad's waterfront, yaw 180),
    scanning south to north, west to east."""
    found = []
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        x = NORTH_X[0]
        while x <= NORTH_X[1]:
            if any(math.hypot(x - s["cx"], y - s["cy"]) < 6000.0 for s in found):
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 6000.0 for s in found):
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
    # allow_water: the shore systems sit inside city_clear's coarse WATER plan rectangles; the dry
    # shore traces and level checks keep every piece on dry land (par_luau_grounds precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    plan = []
    tally_all = {}

    def add_system(name, spots, want):
        if len(spots) < want:
            log(f"{name}: {len(spots)} of {want} bars found")
        for spot in spots:
            plan.append((NAMES[len(plan) % len(NAMES)], spot))

    tally = {}
    far = find_far_spots(clear, 2, tally)
    if not far:
        log("far coast: no ground found")
    else:
        add_system("far coast", far, 2)
    tally_all.update(tally)
    tally = {}
    add_system("north pad shore", find_north_spots(clear, 1, tally), 1)
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    if len(plan) < 3:
        tally = {}
        add_system("Lagoon Resort", find_resort_spots(clear, 1, tally), 1)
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
        rng = random.Random(9800 + len(built))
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
    log(f"poke beach bars built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("poke beach bars", "sand floors", "counter runs", "poke cases", "back bars",
                "carved posts", "thatch roofs", "menu boards", "entrance arches", "stools",
                "sand tables", "picnic tables", "poke bowls", "fire bowls", "tiki torches",
                "light poles", "festoon spans", "festoon bulbs", "palms", "palm planters",
                "flower beds", "path lamps", "bar bottles", "bar bottles real", "flame clusters",
                "signs", "lights"):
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
