"""par_day_spas: Day spas in the resort and wellness districts (job 656 of the office swarm).

SWARM.md job table, row 656, word for word:
"| 656 | `par_day_spas` | Day spas in the resort and wellness districts: a courtyard with a plunge pool,
treatment cabanas, a steam house, reflecting pools, palms | `pspax_` | `City/Paradise/DaySpas` |  | open |"

Governing text (SWARM.md intro and the city build-out / outside-cleanup rules): additions only,
your label prefix and folder, every spot checked with `Scripts/city_clear.py` before placing,
stand on `clear.ground(x, y)`, skip and log anything not clear, no people, no real brands,
invented names only, no browns, never on Ryan's tower, never inside another job's footprint.
Ryan's utopia rule (top of SWARM.md): tons of beautiful places to hang out and enjoy the
ambiance; a serene day-spa courtyard is one of them.

What it builds (label prefix pspax_, folder City/Paradise/DaySpas; existing project meshes and
existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four day spas, at most two in the Wellness Quarter (outskirts_plan "wellness": ring 2
  north, blocks A-D x N6-N7) and at most two in the Lagoon Resort (outskirts_plan "resort":
  ring 3 southwest, blocks E-K x S9-S10). Each is a walled-feel stone courtyard terrace
  (~44 x 34 m) on a plinth carrying:
  - a central plunge pool (open basin: tiled floor and inner walls, butt-jointed coping rim,
    water set well below the coping, submerged entry steps and bench, steel ladder, warm
    underwater glow, light lenses);
  - two long shallow reflecting pools flanking it (open basins with stone nozzle stones and
    flattened foam jets on the centreline);
  - three treatment cabanas along the north edge (black-metal posts, white roof slab with a
    dark edge course, cloth valance and back curtain, glass side screens, a massage table
    with mattress, bolster and rolled towel, a kit stool, a pendant bulb);
  - a steam house on the east edge (stone walls built as pieces round a real glass door
    opening with a lintel, two-tier stone benches inside, a warm glow strip, layered steam
    puffs, a roof slab with a steam vent);
  - a mosaic checker apron with joints round the pools, kit loungers facing the plunge
    pool under an umbrella, a towel bench with rolled towels, cypresses and real shrubs in
    stone planters, planter palms, kit lanterns, and a stone entrance blade with the spa's
    lit invented name.
- Repeated parts are instanced (one ISM actor per part and material). Point lights cast no
  shadows. No people, no real brands, invented names only, no browns anywhere.

Where (found at run time, nothing guessed): up to two sites per district, one per block, each
a flat traced-land rectangle clear of buildings, water, the River Walk keep-out and every
other job's pieces (`city_clear.Clearance`, claimed before building). Blocked or sloped spots
are skipped and logged.

Photoreal pass (job 693, pass_par_day_spas): edits this script in place, same label prefix
(pspax_) and folder, per the "Detail and props (94-111)" rules in SWARM.md. Same spas in the
same places; placements stay unless a piece was plainly wrong (every move is in the log). What
changed (real project meshes, every path checked under unreal/Content/ on this branch):
- the planter palms are the real palm mesh (Exterior/Props/SM_ext_palm, 470 cm at scale 1) in
  the Wellness kit's square stone planter (stone, coping, soil) instead of stacked boxes and
  frond cards;
- the shrub beds hold the real strap-leaf shrub (SM_ext_shrub) with real flower cards;
- the loungers are the Wellness kit's lounge frame and mattress (184 x 64) with a kit low
  table and a rolled towel, still facing the plunge pool; one kit umbrella shades them;
- the cabanas keep their 9 x 7 m pavilion, but the side screens are real glass panes
  (BeachClub SM_Hbcx_GlassPanel) in front of a warm glow strip, the back curtain is the real
  cloth curtain mesh, the stool is the kit stool (metal, seat, back), the pendant is the kit
  bulb and the towels use the BeachClub towel material;
- the steam house doorway has real glass panes with the warm interior behind them, a window on
  the south wall, and the roof vent is the Wellness kit's steam vent (rim, glow, steam plume);
- the plunge and reflecting pools are lined with the Downtown kit's pool tile and use its pool
  water; the plunge pool has four underwater light lenses and a waterline band;
- the lanterns are the Wellness kit's lantern (base, post, glow, frame), and the towel bench is
  the kit bench (top and legs).
Bugs fixed: the submerged bench ran into the second entry step and floated 50 cm off the south
wall (now butted to it, past the steps); the entry steps left a 60 cm gap to the side walls
(now 12 cm); the pool ladder stood on the deck 55 cm from the water (now over the basin edge);
the cabana pendant bulb hung 3 cm below its cord (now joined); the cabana roof edge course sat
inside the roof slab (now wraps outside it); the reflecting-pool jets floated above their
nozzles (now joined); the umbrella base and towel bench sat 2 cm into the mosaic (now on its
top); the steam-house roof edge overlapped its roof slab (now outside it).

Run in the live editor (PC session only, after the ring 2 and ring 3 districts it sits between):
    py "Scripts/par_day_spas.py"
Log: par_day_spas.txt next to this script. Safe to re-run: it destroys every pspax_ actor first.
Model: SubQ Savant 1.4 Free (photoreal pass; the original build was Muse Ember 1.1 Free)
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pspax_"
FOLDER = "City/Paradise/DaySpas"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SFI = "/Game/City/Storefronts/MI/"
HWL = "/Game/City/Hangout/Wellness/"
HRT = "/Game/City/Hangout/Downtown/"
BCL = "/Game/City/Hangout/BeachClub/"
OTW = "/Game/City/Hangout/OldTown/"
PRP = "/Game/Exterior/Props/"

# Real project meshes for the pass, all checked under unreal/Content/ on this branch. The kit
# meshes carry a DefaultMaterial slot, so every one is placed with an explicit material key.
# Sizes in the comments come from the scripts that generated the meshes (hang_wellness.py,
# hang_beach_club.py, par_palm_courtyards.py).
MESHES = {
    "palm": PRP + "SM_ext_palm",                    # 470 cm tall at scale 1, pivot at the base
    "shrub": PRP + "SM_ext_shrub",                  # ~100 cm strap-leaf shrub, pivot at the soil
    "flower_w": OTW + "SM_Hotx_flower_w",
    "pbox_stone": HRT + "SM_Hrtx_PboxStone",        # 95 cm square planter, 52 tall
    "pbox_cope": HRT + "SM_Hrtx_PboxCope",
    "pbox_soil": HRT + "SM_Hrtx_PboxSoil",
    "lounge_frame": HWL + "SM_Hwlx_LoungeFrame",    # 184 x 64, z 0..30
    "lounge_fabric": HWL + "SM_Hwlx_LoungeFabric",
    "ctable_frame": HWL + "SM_Hwlx_CtableFrame",
    "ctable_top": HWL + "SM_Hwlx_CtableTop",
    "bench_top": HWL + "SM_Hwlx_BenchTop200",
    "bench_leg": HWL + "SM_Hwlx_BenchLeg200",
    "stool_metal": HWL + "SM_Hwlx_StoolMetal",
    "stool_seat": HWL + "SM_Hwlx_StoolSeat",
    "stool_back": HWL + "SM_Hwlx_StoolBack",
    "bulb": HWL + "SM_Hwlx_Bulb",                   # 13 cm tall from its origin
    "lantern_base": HWL + "SM_Hwlx_LanternBase",
    "lantern_post": HWL + "SM_Hwlx_LanternPost",
    "lantern_glow": HWL + "SM_Hwlx_LanternGlow",
    "lantern_frame": HWL + "SM_Hwlx_LanternFrame",
    "vent_rim": HWL + "SM_Hwlx_VentRim",
    "vent_glow": HWL + "SM_Hwlx_VentGlow",
    "vent_steam": HWL + "SM_Hwlx_VentSteam",
    "umb_base": HWL + "SM_Hwlx_UmbBase",
    "umb_pole": HWL + "SM_Hwlx_UmbPole",
    "umb_canopy": HWL + "SM_Hwlx_UmbCanopy",        # r 176 at z 230, apex 270
    "glass_pane": BCL + "SM_Hbcx_GlassPanel",       # 100 x 80 x 3, centred
    "curtain": BCL + "SM_Hbcx_Curtain",             # 280 x 150 x 4, centred
}

# Existing materials only, first choice first. Every path below was checked under
# unreal/Content on this branch. A key with no loadable path stops the run before
# anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", RB + "M_RB_DarkStone"],
    "white": [PLZ + "M_PLZ_White"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_Stone"],
    "limestone": [RB + "M_RBT_Limestone", SF + "M_SF_PaleStone"],
    "glass": [SF + "M_SF_Glass"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "steam": [PLZ + "M_PLZ_Jet"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Planter"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "cloth": [SFI + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "towel": [BCL + "M_Hbcx_TowelWhite", SFI + "MI_SF_PaintCream"],
    "pooltile": [HRT + "M_Hrtx_PoolTile", PLZ + "M_PLZ_Stone"],
    "poolwater": [HRT + "M_Hrtx_PoolWater", PLZ + "M_PLZ_Water"],
}
TEXT_MAT = SF + "M_SF_Text"

SPA_NAMES = ["Stillwater Day Spa", "Casa Serena Spa", "The Fern House Spa",
             "Alba Calma Spa", "Lumeri Day Spa", "Vela Serena Spa"]

SITE_W, SITE_D = 4400.0, 3400.0     # terrace footprint, cm
FLAT_TOL = 300.0                    # max ground range across a site, cm
WATER_TOL = 5.0                     # |z - WATER_Z| under this counts as water
CHECK_TOP = 1200.0                  # palm crowns and the steam-house vent fit under this
MAX_PER_DISTRICT = 2
MAX_LIGHTS = 20
PALM_H = 470.0                     # SM_ext_palm height at scale 1 (its pivot is at the base)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


def load_meshes():
    """The real project meshes for the pass. All are required: a missing one stops the run
    before anything is destroyed, like a missing material (RULES.md checklist item 8)."""
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required mesh missing: {key} {path}")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"required mesh did not load: {key} {path}")
        MS[key] = sm
    log(f"meshes: {len(MS)} existing project meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a content path or an already-loaded mesh object; mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves a pspax_ actor to clean up next run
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is None:
            continue
        try:
            base = _m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "steam", "water", "uplight", "towel")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw=0.0, scale=1.0, mk=None, sz=None):
        """One instance of a real project mesh (MESHES[key]); sz scales height only."""
        if key not in MS:
            return False
        s = scale if sz is None else sz
        self._put(label, MS[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, s))
        return True

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(
                self.q.items(),
                key=lambda kv: (kv[0][0], kv[0][2] or "",
                                kv[0][1] if isinstance(kv[0][1], str) else kv[0][1].get_name())):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)
    unless *c (a centre height)."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw=0.0, scale=1.0, mk=None, sz=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, mk, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def lantern(f, lx, ly, z0):
    """The Wellness kit's lantern (base, slim post, warm glow, frame), scaled to a garden height."""
    s = 1.45
    f.mesh("lant_base", "lantern_base", lx, ly, z0 - 1.0, scale=s, mk="blackmetal")
    f.mesh("lant_post", "lantern_post", lx, ly, z0 - 1.0, scale=s, mk="blackmetal")
    f.mesh("lant_glow", "lantern_glow", lx, ly, z0 - 1.0, scale=s, mk="bulb")
    f.mesh("lant_frame", "lantern_frame", lx, ly, z0 - 1.0, scale=s, mk="blackmetal")
    bump("lanterns")


def cypress(f, lx, ly, z0):
    """A clipped cypress in the kit's square stone planter: a tapered crown in three tiers."""
    s = 130.0 / 95.0
    f.mesh("cyp_planter", "pbox_stone", lx, ly, z0, scale=s, mk="planter")
    f.mesh("cyp_cope", "pbox_cope", lx, ly, z0, scale=s, mk="limestone")
    f.mesh("cyp_soil", "pbox_soil", lx, ly, z0, scale=s, mk="soil")
    top = z0 + 54.0 * s
    f.cyl("cyp_trunk", "stone_dark", lx, ly, top - 4.0, top + 40.0, 6.0)
    f.cone("cyp_crown", "leaf", lx, ly, top + 10.0, top + 300.0, 60.0)
    f.cone("cyp_mid", "leaf", lx, ly, top + 210.0, top + 380.0, 42.0)
    f.cone("cyp_tip", "shrub", lx, ly, top + 330.0, top + 425.0, 24.0)
    bump("cypress planters")


def shrub_ball(f, lx, ly, z0, r=42.0):
    """A real strap-leaf shrub in a low round stone bed with a ring of real flowers."""
    f.cyl("sh_bed", "stone", lx, ly, z0 - 2.0, z0 + 22.0, r + 26.0)
    f.cyl("sh_soil", "soil", lx, ly, z0 + 22.0, z0 + 25.0, r + 18.0)
    f.mesh("sh_ball", "shrub", lx, ly, z0 + 24.0, yaw=float(int(lx + ly) % 360), scale=1.1)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, r + 8.0, 0.0)
        f.mesh("sh_bloom", "flower_w", x, y, z0 + 25.0, yaw=k * 60.0)
    bump("shrub beds")


def palm(f, rng, lx, ly, z0, h):
    """The real palm mesh planted at z0 (the soil top), scaled to h, with an in-grade
    uplight lens beside the trunk."""
    f.mesh("palm", "palm", lx, ly, z0, yaw=rng.uniform(0.0, 360.0), scale=h / PALM_H)
    ox, oy = rel(lx, ly, rng.uniform(0.0, 360.0), 55.0, 0.0)
    f.cyl("palm_uplight", "uplight", ox, oy, z0 - 3.0, z0 + 1.0, 8.0)
    f.cyl("palm_uplight_body", "darkmetal", ox, oy, z0 - 5.0, z0 - 3.0, 9.5)
    bump("palms")


def planter_palm(f, rng, lx, ly, z0, h=760.0):
    """The kit's square stone planter (stone, coping, soil) with the real palm in it, scaled to h."""
    pf = f.sub(lx, ly, z=z0)
    s = 170.0 / 95.0
    pf.mesh("planter_stone", "pbox_stone", 0.0, 0.0, 0.0, scale=s, mk="planter")
    pf.mesh("planter_cope", "pbox_cope", 0.0, 0.0, 0.0, scale=s, mk="limestone")
    pf.mesh("planter_soil", "pbox_soil", 0.0, 0.0, 0.0, scale=s, mk="soil")
    palm(pf, rng, 0.0, 0.0, 54.0 * s, h)
    bump("planter palms")


def lounger(f, tag, lx, ly, z0, yaw=0.0):
    """The Wellness kit's lounge frame and mattress, a rolled towel and a low side table."""
    g = f.sub(lx, ly, yaw)
    g.mesh(f"{tag}_frame", "lounge_frame", 0.0, 0.0, z0, mk="white")
    g.mesh(f"{tag}_cush", "lounge_fabric", 0.0, 0.0, z0, mk="cloth")
    g.rod(f"{tag}_towel", "towel", -50.0, 0.0, z0 + 47.0, 52.0, 9.0, roll=90.0)
    g.mesh(f"{tag}_tbl_frame", "ctable_frame", -160.0, 0.0, z0, mk="blackmetal")
    g.mesh(f"{tag}_tbl_top", "ctable_top", -160.0, 0.0, z0, mk="limestone")
    bump("loungers")


def steam_puffs(f, tag, lx, ly, ztop, rng, n=5, spread=300.0):
    """Soft layered steam over warm water or benches: flattened unlit puffs."""
    for k in range(n):
        z = ztop + 22.0 + k * rng.uniform(26.0, 36.0)
        r = rng.uniform(80.0, 130.0) * (1.0 - 0.08 * k)
        f.ell(f"{tag}_steam", "steam", lx + rng.uniform(-spread, spread),
              ly + rng.uniform(-spread * 0.6, spread * 0.6),
              z, r, r * rng.uniform(0.7, 1.0), rng.uniform(7.0, 13.0),
              yaw=rng.uniform(0.0, 360.0))
    bump("steam puffs", n)


def open_pool(f, tag, lx, ly, w, d):
    """The plunge basin: tiled floor and inner walls (never water inside a solid deck),
    butt-jointed coping rim, water set below the coping, submerged steps and bench, a
    waterline course and underwater light lenses."""
    f.box(f"{tag}_floor", "pooltile", lx, ly, 0.5, 8.0, w + 60.0, d + 60.0)
    f.box(f"{tag}_wall_n", "pooltile", lx, ly - d / 2.0 - 15.0, 8.0, 92.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_s", "pooltile", lx, ly + d / 2.0 + 15.0, 8.0, 92.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_w", "pooltile", lx - w / 2.0 - 15.0, ly, 8.0, 92.0, 30.0, d)
    f.box(f"{tag}_wall_e", "pooltile", lx + w / 2.0 + 15.0, ly, 8.0, 92.0, 30.0, d)
    f.box(f"{tag}_water", "poolwater", lx, ly, 56.0, 64.0, w + 2.0, d + 2.0)
    f.box(f"{tag}_glow", "glow", lx, ly, 8.2, 10.0, w * 0.5, d * 0.5)
    # waterline course: a slim darker band just above the water, proud of the tile face
    f.box(f"{tag}_wl_n", "stone_dark", lx, ly - d / 2.0 + 1.0, 64.0, 72.0, w, 2.0)
    f.box(f"{tag}_wl_s", "stone_dark", lx, ly + d / 2.0 - 1.0, 64.0, 72.0, w, 2.0)
    f.box(f"{tag}_wl_w", "stone_dark", lx - w / 2.0 + 1.0, ly, 64.0, 72.0, 2.0, d)
    f.box(f"{tag}_wl_e", "stone_dark", lx + w / 2.0 - 1.0, ly, 64.0, 72.0, 2.0, d)
    # underwater light lenses on the north wall and one in the floor
    for k in (-1, 0, 1):
        f.ell(f"{tag}_lens", "uplight", lx + k * 180.0, ly - d / 2.0 + 1.0, 38.0, 9.0, 2.0, 9.0)
    f.ell(f"{tag}_flens", "uplight", lx, ly, 8.5, 10.0, 10.0, 1.0)
    # submerged entry steps at the west end, 12 cm clear of the wall faces
    for k in range(2):
        f.box(f"{tag}_sub", "limestone", lx - w / 2.0 + 40.0 + k * 55.0, ly,
              8.0 + k * 22.0, 30.0 + k * 22.0, 55.0, d - 24.0)
    # submerged bench along the south wall, butted to it and past the entry steps
    f.box(f"{tag}_bench", "limestone", lx + 50.0, ly + d / 2.0 - 29.0, 8.0, 40.0, w - 200.0, 60.0)
    # coping rim: the short strips butt between the long ones (no overlapped corners)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_cope_ns", "white", lx, ly + sgn * (d / 2.0 + 15.0), 92.0, 100.0, w + 160.0, 50.0)
        f.box(f"{tag}_cope_ew", "white", lx + sgn * (w / 2.0 + 15.0), ly, 92.0, 100.0, 50.0, d - 20.0)
    # steel ladder at the east edge, over the water: rails from the basin floor up past the coping
    for s in (-1.0, 1.0):
        f.cyl(f"{tag}_rail", "steel", lx + w / 2.0 - 30.0, ly + s * 30.0, 0.5, 130.0, 3.5)
    for k in range(3):
        f.rod(f"{tag}_rung", "steel", lx + w / 2.0 - 30.0, ly, 44.0 + k * 26.0, 60.0, 2.5, roll=90.0)
    bump("plunge pools")


def reflecting_pool(f, tag, lx, ly, w, d):
    """A long shallow reflecting basin: stone floor and inner walls, butt-jointed coping,
    still water just below the rim, nozzle stones with flattened foam jets."""
    f.box(f"{tag}_floor", "pooltile", lx, ly, 0.5, 8.0, w + 60.0, d + 60.0)
    f.box(f"{tag}_wall_n", "pooltile", lx, ly - d / 2.0 - 15.0, 8.0, 58.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_s", "pooltile", lx, ly + d / 2.0 + 15.0, 8.0, 58.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_w", "pooltile", lx - w / 2.0 - 15.0, ly, 8.0, 58.0, 30.0, d)
    f.box(f"{tag}_wall_e", "pooltile", lx + w / 2.0 + 15.0, ly, 8.0, 58.0, 30.0, d)
    f.box(f"{tag}_water", "poolwater", lx, ly, 40.0, 46.0, w + 2.0, d + 2.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_cope_ns", "white", lx, ly + sgn * (d / 2.0 + 15.0), 58.0, 66.0, w + 160.0, 50.0)
        f.box(f"{tag}_cope_ew", "white", lx + sgn * (w / 2.0 + 15.0), ly, 58.0, 66.0, 50.0, d - 20.0)
    for j in range(3):
        nx = lx - w / 3.0 + j * w / 3.0
        f.ell(f"{tag}_nozzle", "stone_dark", nx, ly, 44.0, 26.0, 26.0, 14.0)
        f.ell(f"{tag}_jet", "steam", nx, ly, 65.0, 42.0, 42.0, 7.0)
    bump("reflecting pools")


def cabana(f, tag, lx, ly, z0):
    """A treatment cabana opening south (-ly): slim posts on stone feet, a white roof with
    a dark edge course and a cloth valance, a real cloth back curtain, glass side screens
    with a warm cove light behind them, a massage table with bolster and towels, the kit
    stool and a pendant bulb. The table faces the opening."""
    w, d, h = 900.0, 700.0, 310.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post_foot", "stone", lx + sx * (w / 2.0 - 20.0), ly + sy * (d / 2.0 - 20.0),
                  z0 - 2.0, z0 + 8.0, 26.0, 26.0)
            f.box(f"{tag}_post", "blackmetal", lx + sx * (w / 2.0 - 20.0), ly + sy * (d / 2.0 - 20.0),
                  z0 + 8.0, z0 + h, 14.0, 14.0)
    # post-to-post beams under the roof, so the 9 x 7 m slab reads supported
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_beam_x", "blackmetal", lx, ly + sy * (d / 2.0 - 20.0), z0 + h - 20.0, z0 + h,
              w - 40.0, 14.0)
    for sx in (-1.0, 1.0):
        f.box(f"{tag}_beam_y", "blackmetal", lx + sx * (w / 2.0 - 20.0), ly, z0 + h - 20.0, z0 + h,
              14.0, d - 40.0)
    # real cloth curtain panels across the back, on a brass rod
    f.rod(f"{tag}_curtain_rod", "brass", lx, ly + d / 2.0 - 24.0, z0 + 246.0, 700.0, 2.0, pitch=90.0)
    for sx in (-1.0, 1.0):
        f.mesh(f"{tag}_curtain", "curtain", lx + sx * 185.0, ly + d / 2.0 - 24.0, z0 + 170.0,
               yaw=90.0, mk="cloth")
    # glass side screens: real panes in a 3 x 3 field with a warm cove at the floor and top
    for sx in (-1.0, 1.0):
        gx = lx + sx * (w / 2.0 - 26.0)
        for iy in range(3):
            for iz in range(3):
                f.mesh(f"{tag}_screen", "glass_pane", gx, ly + 40.0 + iy * 100.0,
                       z0 + 60.0 + iz * 80.0, mk="glass")
        f.box(f"{tag}_cove_lo", "bulb", gx - sx * 9.0, ly + 140.0, z0 + 14.0, z0 + 20.0, 3.0, 280.0)
        f.box(f"{tag}_cove_hi", "bulb", gx - sx * 9.0, ly + 140.0, z0 + 250.0, z0 + 256.0, 3.0, 280.0)
    # roof: white slab, dark edge course wrapping its rim, cloth valance
    f.box(f"{tag}_roof", "white", lx, ly, z0 + h, z0 + h + 26.0, w + 60.0, d + 60.0)
    f.box(f"{tag}_edge_f", "blackmetal", lx, ly - d / 2.0 - 34.0, z0 + h + 4.0, z0 + h + 30.0, w + 68.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box(f"{tag}_edge_s", "blackmetal", lx + sx * (w / 2.0 + 34.0), ly, z0 + h + 4.0, z0 + h + 30.0,
              8.0, d + 60.0)
    f.box(f"{tag}_valance", "cloth", lx, ly - d / 2.0 + 8.0, z0 + h - 44.0, z0 + h, w - 80.0, 6.0)
    # rug, massage table (stone base, cloth mattress, head bolster, rolled towel), kit stool
    f.box(f"{tag}_rug", "stone_dark", lx, ly + 20.0, z0 + 0.0, z0 + 2.0, 420.0, 320.0)
    f.box(f"{tag}_tbl_base", "limestone", lx, ly + 20.0, z0 + 2.0, z0 + 42.0, 190.0, 78.0)
    f.box(f"{tag}_tbl_top", "cloth", lx, ly + 20.0, z0 + 42.0, z0 + 58.0, 196.0, 84.0)
    f.rod(f"{tag}_bolster", "towel", lx - 62.0, ly + 20.0, z0 + 70.0, 64.0, 12.0, roll=90.0)
    f.rod(f"{tag}_towel", "towel", lx + 68.0, ly + 20.0, z0 + 66.0, 48.0, 9.0, roll=90.0)
    f.mesh(f"{tag}_stool_metal", "stool_metal", lx + 180.0, ly + 20.0, z0, yaw=180.0, mk="blackmetal")
    f.mesh(f"{tag}_stool_seat", "stool_seat", lx + 180.0, ly + 20.0, z0, yaw=180.0, mk="cloth")
    f.mesh(f"{tag}_stool_back", "stool_back", lx + 180.0, ly + 20.0, z0, yaw=180.0, mk="blackmetal")
    # pendant bulb at the cord's end
    f.cyl(f"{tag}_cord", "blackmetal", lx, ly - 60.0, z0 + h - 70.0, z0 + h, 1.5)
    f.mesh(f"{tag}_pend", "bulb", lx, ly - 60.0, z0 + h - 76.0, mk="bulb")
    bump("treatment cabanas")


def steam_house(f, tag, lx, ly, rng):
    """A stone steam house (950 x 1150) whose door faces west (-lx) into the courtyard.
    Walls are pieces round the opening: two front segments either side of a 130 cm door
    and a lintel above it, so nothing buries the doorway. Inside: two-tier stone benches
    along the east wall, a warm glow strip, steam puffs and a vent stack on the roof."""
    hw, hd = 475.0, 575.0
    wt = 24.0                     # wall thickness
    wh = 310.0                    # wall height above the cap (z 0.5)
    z0 = 0.5
    # east (back) wall and the north and south walls, butt-jointed at the corners
    f.box(f"{tag}_wall_e", "stone", lx + hw - wt / 2.0, ly, z0, z0 + wh, wt, 2.0 * hd)
    f.box(f"{tag}_wall_n", "stone", lx, ly + hd - wt / 2.0, z0, z0 + wh, 2.0 * hw - 2.0 * wt, wt)
    # south wall built round a 220 x 90 window opening (x +-110, z 170..260)
    sw = 2.0 * hw - 2.0 * wt
    f.box(f"{tag}_wall_s_w", "stone", lx - (sw + 220.0) / 4.0, ly - hd + wt / 2.0, z0, z0 + wh,
          (sw - 220.0) / 2.0, wt)
    f.box(f"{tag}_wall_s_e", "stone", lx + (sw + 220.0) / 4.0, ly - hd + wt / 2.0, z0, z0 + wh,
          (sw - 220.0) / 2.0, wt)
    f.box(f"{tag}_wall_s_lo", "stone", lx, ly - hd + wt / 2.0, z0, z0 + 170.0, 220.0, wt)
    f.box(f"{tag}_wall_s_hi", "stone", lx, ly - hd + wt / 2.0, z0 + 260.0, z0 + wh, 220.0, wt)
    # west (front) wall: segments either side of the door, lintel above it
    seg = hd - 65.0               # from the corner to the door jamb
    f.box(f"{tag}_wall_w1", "stone", lx - hw + wt / 2.0, ly - 65.0 - seg / 2.0, z0, z0 + wh, wt, seg)
    f.box(f"{tag}_wall_w2", "stone", lx - hw + wt / 2.0, ly + 65.0 + seg / 2.0, z0, z0 + wh, wt, seg)
    f.box(f"{tag}_lintel", "stone", lx - hw + wt / 2.0, ly, z0 + 215.0, z0 + wh, wt, 130.0)
    # door jambs and real glass panes in the opening (the warm interior shows through)
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_jamb", "blackmetal", lx - hw + wt / 2.0, ly + sy * 59.0, z0, z0 + 215.0, wt + 2.0, 12.0)
    for k in range(2):
        f.mesh(f"{tag}_door_glass", "glass_pane", lx - hw + wt / 2.0, ly, z0 + 55.0 + k * 80.0, mk="glass")
    # proud limestone plinth course round the base (butt-jointed like the walls; the
    # doorway stays clear so guests step straight in)
    f.box(f"{tag}_plinth_e", "limestone", lx + hw - wt / 2.0, ly, z0, z0 + 28.0, wt + 4.0, 2.0 * hd)
    f.box(f"{tag}_plinth_n", "limestone", lx, ly + hd - wt / 2.0, z0, z0 + 28.0, 2.0 * hw - 2.0 * wt - 4.0, wt + 4.0)
    f.box(f"{tag}_plinth_s", "limestone", lx, ly - hd + wt / 2.0, z0, z0 + 28.0, 2.0 * hw - 2.0 * wt - 4.0, wt + 4.0)
    f.box(f"{tag}_plinth_w1", "limestone", lx - hw + wt / 2.0, ly - 65.0 - seg / 2.0, z0, z0 + 28.0, wt + 4.0, seg)
    f.box(f"{tag}_plinth_w2", "limestone", lx - hw + wt / 2.0, ly + 65.0 + seg / 2.0, z0, z0 + 28.0, wt + 4.0, seg)
    # half curtain over the glass (top only) and a brass pull handle on the door
    f.box(f"{tag}_curtain", "cloth", lx - hw + wt + 4.0, ly, z0 + 175.0, z0 + 215.0, 6.0, 118.0)
    f.rod(f"{tag}_handle", "brass", lx - hw - 6.0, ly - 38.0, z0 + 110.0, 26.0, 3.0)
    # dark stone floor slab inside (sits on the cap, clear of the walls all round)
    f.box(f"{tag}_floor", "stone_dark", lx, ly, z0, z0 + 4.0, 2.0 * hw - 2.0 * wt - 4.0, 2.0 * hd - 2.0 * wt - 4.0)
    # two-tier benches along the east wall (lower then upper, stepping up to the wall)
    f.box(f"{tag}_bench_lo", "limestone", lx + hw - wt - 92.0, ly, z0 + 4.0, z0 + 52.0, 64.0, 900.0)
    f.box(f"{tag}_bench_hi", "limestone", lx + hw - wt - 32.0, ly, z0 + 4.0, z0 + 100.0, 56.0, 900.0)
    # a towel shelf with folded cream towels on the south wall (shelf butts the wall face)
    f.box(f"{tag}_shelf", "limestone", lx - 120.0, ly - hd + wt + 20.0, z0 + 130.0, z0 + 137.0, 320.0, 40.0)
    for j in range(3):
        f.box(f"{tag}_fold", "towel", lx - 220.0 + j * 100.0, ly - hd + wt + 20.0,
              z0 + 137.0, z0 + 157.0, 56.0, 30.0)
    # warm glow strip on the east wall above the benches, seated 2 cm off the face
    f.box(f"{tag}_glowstrip", "bulb", lx + hw - wt - 4.0, ly, z0 + 236.0, z0 + 244.0, 4.0, 820.0)
    steam_puffs(f, tag, lx + hw - wt - 180.0, ly, z0 + 100.0, rng, n=5, spread=50.0)
    # glazed window on the south wall over the towel shelf, with a warm sill cove inside
    for k in (-1.0, 1.0):
        f.mesh(f"{tag}_win_glass", "glass_pane", lx + k * 50.0, ly - hd + wt / 2.0, z0 + 215.0,
               yaw=90.0, mk="glass")
    f.box(f"{tag}_win_mull", "blackmetal", lx, ly - hd + wt / 2.0, z0 + 170.0, z0 + 260.0, 6.0, wt + 2.0)
    f.box(f"{tag}_win_sill", "limestone", lx, ly - hd + wt / 2.0, z0 + 168.0, z0 + 174.0, 226.0, wt + 6.0)
    f.box(f"{tag}_win_head", "blackmetal", lx, ly - hd + wt / 2.0, z0 + 256.0, z0 + 262.0, 226.0, wt + 2.0)
    f.box(f"{tag}_win_glow", "bulb", lx, ly - hd + wt + 8.0, z0 + 176.0, z0 + 182.0, 200.0, 2.0)
    # roof slab with a dark west edge course and the kit steam vent at the north-east corner
    f.box(f"{tag}_roof", "white", lx, ly, z0 + wh, z0 + wh + 28.0, 2.0 * hw + 80.0, 2.0 * hd + 80.0)
    f.box(f"{tag}_roof_edge", "blackmetal", lx - hw - 44.0, ly, z0 + wh + 4.0, z0 + wh + 32.0, 8.0, 2.0 * hd + 60.0)
    f.mesh(f"{tag}_vent_rim", "vent_rim", lx + hw - 140.0, ly + hd - 140.0, z0 + wh + 28.0, scale=0.6, mk="stone")
    f.mesh(f"{tag}_vent_glow", "vent_glow", lx + hw - 140.0, ly + hd - 140.0, z0 + wh + 28.0, scale=0.6, mk="glow")
    f.mesh(f"{tag}_vent_steam", "vent_steam", lx + hw - 140.0, ly + hd - 140.0, z0 + wh + 28.0, scale=0.6, mk="steam")
    f.light(f"{tag}_steam", lx - 60.0, ly, z0 + 240.0, 900.0, 1500.0)
    bump("steam houses")


def mosaic_field(f, tag, lx0, lx1, ly0, ly1, tile=100.0, gap=2.0, skip=()):
    """A mosaic checker apron: alternating white and dark stone tiles with joints, plus a
    dark border course. Top at z 2.5, over the terrace slab cap. Tiles whose centre falls
    inside a skip rect (x0, x1, y0, y1) are left out (pools stand on the cap instead)."""
    nx = max(1, int(round((lx1 - lx0) / tile)))
    ny = max(1, int(round((ly1 - ly0) / tile)))
    tx, ty = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    n = 0
    for i in range(nx):
        for j in range(ny):
            cx, cy = lx0 + (i + 0.5) * tx, ly0 + (j + 0.5) * ty
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for (sx0, sx1, sy0, sy1) in skip):
                continue
            border = (i == 0 or j == 0 or i == nx - 1 or j == ny - 1)
            mk = "stone_dark" if border or (i + j) % 2 else "white"
            f.boxc(f"{tag}_tile", mk, cx, cy, 1.5, tx - gap, ty - gap, 2.0)
            n += 1
    bump("mosaic tiles", n)


# ------------------------------------------------------------------ the spa
PLUNGE = (-400.0, 0.0, 1300.0, 700.0)        # centre lx, ly, basin w, d
REFL_N = (-400.0, 600.0, 1700.0, 200.0)
REFL_S = (-400.0, -720.0, 1700.0, 200.0)


def basin_rect(c):
    lx, ly, w, d = c
    return (lx - w / 2.0 - 90.0, lx + w / 2.0 + 90.0, ly - d / 2.0 - 90.0, ly + d / 2.0 + 90.0)


def build_spa(b, cx, cy, deck, tag, name, rng):
    """Queue one whole day spa on its terrace frame (oz = deck top)."""
    f = Frame(b, cx, cy, deck)
    hd = SITE_D / 2.0
    # mosaic apron round the pools (tiles skipped where the basins stand)
    mosaic_field(f, f"{tag}mos", -1800.0, 1050.0, -1500.0, 850.0,
                 skip=(basin_rect(PLUNGE), basin_rect(REFL_N), basin_rect(REFL_S)))
    open_pool(f, f"{tag}plunge", PLUNGE[0], PLUNGE[1], PLUNGE[2], PLUNGE[3])
    reflecting_pool(f, f"{tag}refln", REFL_N[0], REFL_N[1], REFL_N[2], REFL_N[3])
    reflecting_pool(f, f"{tag}refls", REFL_S[0], REFL_S[1], REFL_S[2], REFL_S[3])
    steam_puffs(f, f"{tag}plungeup", PLUNGE[0], PLUNGE[1], 64.0, rng, n=4, spread=PLUNGE[2] * 0.22)
    # three treatment cabanas along the north edge, openings facing the pools
    for i, lx in enumerate((-1400.0, -300.0, 800.0)):
        cabana(f, f"{tag}cab{i}_", lx, 1320.0, 0.5)
    # the steam house on the east edge, door facing the plunge pool
    steam_house(f, f"{tag}steam", 1650.0, 100.0, rng)
    # loungers facing the plunge pool from the south apron (front toward +ly), under one umbrella
    for i in range(3):
        lounger(f, f"{tag}lg{i}", -1050.0 + i * 550.0, -1250.0, 2.5, yaw=90.0)
    uf = f.sub(-775.0, -1350.0, z=2.5)
    uf.mesh("umb_base", "umb_base", 0.0, 0.0, 0.0, mk="stone")
    uf.mesh("umb_pole", "umb_pole", 0.0, 0.0, 0.0, mk="steel")
    uf.mesh("umb_canopy", "umb_canopy", 0.0, 0.0, 0.0, mk="cloth")
    # towel bench east of the plunge pool: kit bench, rolled towels, a folded stack
    f.mesh(f"{tag}_twbench_top", "bench_top", 680.0, 0.0, 2.5, scale=1.3, mk="limestone")
    f.mesh(f"{tag}_twbench_leg", "bench_leg", 680.0, 0.0, 2.5, scale=1.3, mk="blackmetal")
    for j in range(3):
        f.rod(f"{tag}_troll", "towel", 680.0, -100.0 + j * 80.0, 74.0, 44.0, 10.0, pitch=90.0)
    for j in range(2):
        f.box(f"{tag}_tfold", "towel", 680.0, 100.0, 66.0 + j * 16.0, 82.0 + j * 16.0, 44.0, 40.0)
    # planter palms at three corners, clear of the cabanas, steam house and loungers
    for (lx, ly) in ((-1980.0, 1420.0), (-1980.0, -1420.0), (1980.0, -1420.0)):
        planter_palm(f, rng, lx, ly, 0.5)
    # cypress cones along the west edge, clear of the reflecting pools and mosaic
    for ly in (-600.0, 0.0, 600.0):
        cypress(f, -1980.0, ly, 0.5)
    # shrubs along the south edge, clear of the loungers and the entrance blade
    for lx in (-1500.0, 900.0):
        shrub_ball(f, lx, -1420.0, 2.5)
    # lanterns at the terrace corners and flanking the spa entrance
    for (lx, ly) in ((-2120.0, -1580.0), (2120.0, -1580.0), (-2120.0, 1580.0), (2120.0, 1580.0),
                     (-520.0, -1520.0), (520.0, -1520.0)):
        lantern(f, lx, ly, 0.5)
    # entrance blade with the spa's lit name, south edge facing the street
    f.box(f"{tag}_blade", "stone", 0.0, -hd + 130.0, 0.5, 250.0, 760.0, 36.0)
    f.box(f"{tag}_blade_cap", "white", 0.0, -hd + 130.0, 250.0, 262.0, 790.0, 48.0)
    f.text(f"{tag}_name", name, 0.0, -hd + 108.0, 150.0, 52, (255, 224, 178), yaw=-90.0)
    f.light(f"{tag}_pool", PLUNGE[0], PLUNGE[1], 420.0, 1200.0, 2400.0, (255, 214, 170))
    f.light(f"{tag}_entry", 0.0, -hd + 320.0, 300.0, 800.0, 1200.0)
    log(f"  spa '{name}' at ({cx:.0f}, {cy:.0f}) deck {deck:.0f}")
    bump("spas")


def find_sites(clear, district):
    """Up to MAX_PER_DISTRICT flat clear rectangles in one district, one per block."""
    blocks = OP.district_blocks(district)
    rng = random.Random(OP.seed("par_day_spas-" + district))
    sites = []
    for block in blocks:
        if len(sites) >= MAX_PER_DISTRICT:
            break
        try:
            x0, x1, y0, y1 = OP.block(block)
        except Exception as e:  # noqa: BLE001
            log(f"skip block {block}: no rect ({e})")
            SKIPPED.append(block)
            continue
        ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
        iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
        if ix1 - ix0 < SITE_W + 400.0 or iy1 - iy0 < SITE_D + 400.0:
            log(f"skip block {block}: inner rect too small for a spa terrace")
            SKIPPED.append(block)
            continue
        xs = [ix0 + SITE_W / 2.0 + 200.0, (ix0 + ix1) / 2.0, ix1 - SITE_W / 2.0 - 200.0]
        ys = [iy0 + SITE_D / 2.0 + 200.0, (iy0 + iy1) / 2.0, iy1 - SITE_D / 2.0 - 200.0]
        cands = [(x, y) for x in xs for y in ys]
        rng.shuffle(cands)
        placed = False
        for (cx, cy) in cands:
            if keepout(cx, cy):
                continue
            zs = []
            ok = True
            for i in range(9):
                for j in range(7):
                    sx = cx - SITE_W / 2.0 + SITE_W * i / 8.0
                    sy = cy - SITE_D / 2.0 + SITE_D * j / 6.0
                    if keepout(sx, sy):
                        ok = False
                        break
                    z = land(clear, sx, sy)
                    if z is None:
                        ok = False
                        break
                    zs.append(z)
                if not ok:
                    break
            if not ok or not zs:
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            mn, mx = min(zs), max(zs)
            # the plinth runs 150 cm past the terrace on every side: check and claim
            # that wider box too, so the rim never lands on another job's piece
            hx, hy = SITE_W / 2.0 + 200.0, SITE_D / 2.0 + 200.0
            if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy,
                                  mn - 200.0, mx + CHECK_TOP, 50.0,
                                  what=f"spa terrace {block}"):
                continue
            deck = mx + 15.0
            clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, mn - 200.0, mx + CHECK_TOP)
            sites.append({"cx": cx, "cy": cy, "mn": mn, "mx": mx, "deck": deck,
                          "block": block, "district": district})
            placed = True
            log(f"site {len(sites)} ({district}): block {block} centre ({cx:.0f}, {cy:.0f}) "
                f"ground {mn:.0f}..{mx:.0f} deck {deck:.0f}")
            break
        if not placed:
            SKIPPED.append(block)
            log(f"skip block {block}: no flat clear {SITE_W:.0f}x{SITE_D:.0f} m site")
    return sites


# ------------------------------------------------------------------ run
def main():
    load_materials()
    load_meshes()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log(f"removed {removed} old {P} actors (idempotent cleanup, own prefix only)")

    sites = []
    for district in ("wellness", "resort"):
        sites.extend(find_sites(clear, district))
    if not sites:
        log("no clear flat site in the wellness or resort districts: built nothing")
    rng = random.Random(OP.seed("par_day_spas-build"))
    names = SPA_NAMES[:]
    rng.shuffle(names)
    b = Batch()
    for i, s in enumerate(sites):
        tag = f"s{i}_"
        # plinth from below the lowest ground to the deck, with a proud cap course
        f0 = Frame(b, s["cx"], s["cy"], s["deck"])
        f0.box(f"{tag}plinth", "stone", 0.0, 0.0, s["mn"] - 100.0 - s["deck"], -6.0,
               SITE_W + 300.0, SITE_D + 300.0)
        f0.box(f"{tag}plinth_cap", "granite", 0.0, 0.0, -6.0, 0.5, SITE_W + 308.0, SITE_D + 308.0)
        build_spa(b, s["cx"], s["cy"], s["deck"], tag, names[i % len(names)], rng)
    b.flush()
    log(f"sites built: {len(sites)}; skipped blocks: {', '.join(SKIPPED) or 'none'}; "
        f"spots not clear: {clear.skipped}")
    log(f"counts: {COUNT}")


try:
    main()
except Exception:
    log("PAR_DAY_SPAS FAILED:")
    log(traceback.format_exc())
    raise
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception as e:  # noqa: BLE001
        print(f"could not write log file: {e}")
