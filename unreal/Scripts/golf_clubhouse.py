"""golf_clubhouse: golf clubhouse by the 1st tee and 18th green (job 1183 of the office swarm).

SWARM.md job row 1183, word for word:
"| 1183 | `golf_clubhouse` | Golf clubhouse by the 1st tee and 18th green: a terrace bar over 18, a pro shop, a locker lounge, a 19th-hole lounge, a playable practice putting green and short-game area, and a starter hut. | `glcx_` | `City/Attractions/Golf/Clubhouse` | 1162 | open |"

Governing text (SWARM.md, "Everything works: the Dec 17 attractions and making the city usable"):
add-only, own prefix and folder, `city_clear.Clearance` before every piece, invented names,
no real brands, no browns on furniture, never Ryan's tower or the three empty downtown lots.
Real scale, no final pass. The golf contract (row 1166, WurkitGolf plugin): tees are actors
tagged WurkGolfTee with `hole:<n>` and `par:<p>` (optional `mini`); cups are actors tagged
WurkGolfCup with `hole:<n>`; surfaces are actors tagged WurkFairway, WurkRough, WurkSand,
WurkGreen or WurkWater. Holes with a `mini` tee play with the putter only.

What it builds (label prefix glcx_, folder City/Attractions/Golf/Clubhouse; existing
materials, engine shapes and existing project meshes only, no new assets, nothing hidden,
nothing removed except its own prefix):
- One "WESTWATER LINKS" clubhouse plot (170 x 130 m) at the east end of the golf site from
  job 1162 (attractions_sites.json when the editor has written it, else the first
  GOLF_CANDS rect in sys_attraction_sites.py: open ocean west of ring 3, new ground). A
  stone-edged platform is laid over the water and everything stands on it. The rest of the
  1300 x 700 m site stays open for the course job (glfx_): the terrace faces west over the
  short-game area, which is where the 1st tee and 18th green belong (logged).
- A two-storey clubhouse: ground floor pro shop (club racks, apparel shelves, counter,
  fitting screen) and locker lounge (locker rows, benches, lounge chairs); upper floor
  19th-hole lounge (bar, back bar with lit bottles, sofas, dining sets, big screens)
  opening onto a west-facing roof terrace bar over the course ground (counter, stools,
  pergola, festoons, glass rails, lit fascia sign).
- A playable practice putting green (one WurkGreen, three WurkGolfCup cups with matching
  `mini` WurkGolfTee tees, holes 101-103, par 2) and a short-game area (three practice
  holes 104-106, par 3: WurkGolfTee tee, WurkFairway strip, WurkSand bunker, WurkGreen
  green with WurkGolfCup cup and flagstick, WurkRough apron each).
- A starter hut (counter, STARTER sign, card board, bag rack, bench), a 6-cart cart park,
  an entry gate with the club name, a drop-off drive, paved paths, a perimeter fence,
  palms in planters, shrubs, flower dots and capped point lights (the rest of the night
  glow is emissive). No people, no real brands, no browns.

Run in the live editor (PC session only):
    py "Scripts/golf_clubhouse.py"
Log: golf_clubhouse.txt next to this script. Safe to re-run: it destroys every glcx_ actor
first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and then rebuilds on the same plot.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "glcx_"
FOLDER = "City/Attractions/Golf/Clubhouse"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified in git (main).
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "soil": [PLZ + "M_PLZ_Soil"],
    "sand": [BAY + "M_Bay_Sand"],
    "rock": [BAY + "MI_Bay_Rock"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "leaf": [LX + "M_Lifex_Leaf"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAME = "WESTWATER LINKS"

# Golf site fallbacks, copied from sys_attraction_sites.py GOLF_CANDS (1300 x 700 m,
# open ocean west of ring 3, new ground). Used only when attractions_sites.json is not
# next to this script yet (job 1162 writes it when the editor runs it).
GOLF_CANDS = [
    (-280000.0, -150000.0, -100000.0, -30000.0),
    (-420000.0, -290000.0, -100000.0, -30000.0),
]

SITE_W, SITE_D = 17000.0, 13000.0   # clubhouse plot, 170 x 130 m, at the site's east end
SITE_EDGE_E = 1000.0                # margin from the site rect's east edge
FLAT_TOL = 300.0                    # max traced ground spread under a land plot (cm)
MAX_LIGHTS = 14

# Facility frame: origin at the plot centre, yaw 180 so local +lx points west toward
# the open course ground (the terrace, the short-game lanes and every sign that matters
# face +lx, i.e. world -x). Local +ly points world -y (south).
YAW = 180.0

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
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


def set_tags(a, tags):
    """Actor tags (the golf contract: WurkGolfTee, WurkGolfCup, WurkGreen, ...)."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"  note: tags {tags} not set on {a.get_actor_label()}: {e}")


def special_actor(label, parts, tags, x, y, z, folder=None):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, every instance
    in the actor's own local space (a golf tee, cup or tagged surface)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a glcx_ actor to clean up
    a.set_folder_path(folder or FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    for (part, mesh, mk), ts in sorted(parts.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
        if not ts:
            continue
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                new_class=unreal.InstancedStaticMeshComponent,
                                                                blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
            so.k2_find_subobject_data_from_handle(handle))
        sm = unreal.load_asset(mesh)
        if sm is None:
            log(f"mesh {mesh} did not load: {label}/{part} skipped")
            continue
        comp.set_static_mesh(sm)
        if mk is not None:
            comp.set_material(0, M[mk])
        shadow = not (mk and any(w in mk for w in NO_SHADOW))
        comp.set_editor_property("cast_shadow", bool(shadow))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(ts), False, True)
    set_tags(a, tags)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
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
    """A local frame: lx forward (+lx is west at yaw 180), ly left, z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=YAW):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs, lights
    and tagged special actors. flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.specials = []   # (label, parts queue, tags, x, y, z, folder)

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def special(self, label, parts, tags, x, y, z, folder=None):
        self.specials.append((label, parts, tags, x, y, z, folder or FOLDER))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.specials += other.specials

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        for (label, parts, tags, x, y, z, folder) in self.specials:
            special_actor(label, parts, tags, x, y, z, folder)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} lights; {len(self.specials)} tagged actors")
        self.q, self.texts, self.lights, self.specials = {}, [], [], []


def tagged_box(label, mk, sx, sy, sz, zc=0.0):
    """A one-part queue for a tagged actor: a box centred on the actor, actor-local."""
    return {(label, CUBE, mk): [xform(0.0, 0.0, zc, 0.0, 0.0, 0.0,
                                      sx / 100.0, sy / 100.0, sz / 100.0)]}


def tagged_cyl(label, mk, r, length, zc=0.0, ry=None):
    """A one-part queue for a tagged actor: a cylinder centred on the actor, actor-local."""
    ry = r if ry is None else ry
    return {(label, CYL, mk): [xform(0.0, 0.0, zc, 0.0, 0.0, 0.0,
                                     r / 50.0, ry / 50.0, length / 100.0)]}


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def palm_at(f, lx, ly, z0, scale=1.1):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, 90.0, scale)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, 270.0, 0.65)
    bump("palms")


def shrub_at(f, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, 45.0, scale)
    bump("shrubs")


def flower_dot(f, lx, ly, z0, mk="bloom"):
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A ribbed market parasol: a black pole, two stacked fabric discs and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    f.cyl("par_canopy", mk, lx, ly, z0 + 214.0, z0 + 230.0, 118.0, ry=118.0)
    f.cyl("par_canopy_top", mk, lx, ly, z0 + 230.0, z0 + 244.0, 70.0, ry=70.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 242.0, z0 + 256.0, 3.0)
    bump("parasols")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def dining_table(f, lx, ly, z0, mk):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    parasol(f, lx, ly, z0 + 78.0, mk)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", sx, sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", pt[0], pt[1], pt[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ layout
# Local coords: +lx west (toward the open course ground), +ly south. Frame oz = deck top.
CLUB_CX, CLUB_CY = 2500.0, 0.0
CLUB_HW, CLUB_HD = 1500.0, 800.0     # clubhouse half width / half depth
GF_Z = 52.0                          # ground floor top above the deck
GF_H = 400.0                         # ground floor wall height
UF_Z = 488.0                         # upper floor (and terrace deck) top
UF_H = 400.0                         # upper floor wall height
TERR_X0, TERR_X1 = -200.0, 1800.0    # upper terrace deck, west of the upper lounge
TERR_Y = 1100.0                      # terrace half depth
FORE_X0, FORE_X1 = -800.0, 4200.0    # ground forecourt paving (west of the clubhouse)
FORE_Y = 1400.0
PUTT_CX, PUTT_CY = 2000.0, -4200.0   # putting green centre; 3000 x 2000
PUTT_HW, PUTT_HD = 1500.0, 1000.0
LANE_LY = (-3500.0, 500.0, 4000.0)   # short-game lane centres (holes 104-106)
LANE_HW = 1100.0                     # lane apron half width
TEE_LX, GREEN_LX = -1000.0, -6500.0  # tee / green centres along each lane
GREEN_R = 800.0
HUT_X, HUT_Y = 300.0, 2300.0         # starter hut centre
CART_X, CART_Y = -100.0, -2200.0       # cart park centre


def build_platform(f, foot):
    """The facility ground over open water: a soil body from below the water, a grass
    skin on top (deck = frame 0), and a stone seawall rim round the edge."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 250.0, hd + 250.0            # grass apron past the fence
    f.box("plat_soil", "soil", 0.0, 0.0, foot, -9.0, 2 * gx, 2 * gd)
    f.box("plat_grass", "grass", 0.0, 0.0, -9.0, 0.0, 2 * gx, 2 * gd)
    # seawall rim: stone walls from the water up past the deck, butting the grass edge
    f.box("plat_wall_n", "stone", 0.0, gd + 30.0, foot + 200.0, 40.0, 2 * gx + 120.0, 60.0)
    f.box("plat_wall_s", "stone", 0.0, -gd - 30.0, foot + 200.0, 40.0, 2 * gx + 120.0, 60.0)
    f.box("plat_wall_w", "stone", -gx - 30.0, 0.0, foot + 200.0, 40.0, 60.0, 2 * gd + 120.0)
    f.box("plat_wall_e", "stone", gx + 30.0, 0.0, foot + 200.0, 40.0, 60.0, 2 * gd + 120.0)
    bump("platforms", 1)


def build_clubhouse_shell(f):
    """Two-storey clubhouse: white piers and glass on both floors, solid east back wall,
    divider between pro shop (north) and locker lounge (south), upper 19th-hole lounge
    with a west roof terrace, flat roof with parapet and fascia signs."""
    cx, cy = CLUB_CX, CLUB_CY
    # plinth and ground floor slab
    f.box("club_plinth", "stone", cx, cy, -20.0, GF_Z - 12.0, 2 * CLUB_HW + 120.0, 2 * CLUB_HD + 120.0)
    f.box("club_floor", "concrete", cx, cy, GF_Z - 12.0, GF_Z, 2 * CLUB_HW, 2 * CLUB_HD)
    # ground walls: white piers every bay, glass bands, solid east back wall
    gz1 = GF_Z + GF_H
    for k in range(11):
        xw = cx - CLUB_HW + (2 * CLUB_HW / 10.0) * k
        f.box("club_pier_w", "white", xw, cy + CLUB_HD, GF_Z, gz1, 34.0, 26.0)
    f.box("club_wall_w_lo", "white", cx, cy + CLUB_HD, GF_Z, GF_Z + 120.0, 2 * CLUB_HW, 26.0)
    f.box("club_wall_w_hi", "white", cx, cy + CLUB_HD, gz1 - 90.0, gz1, 2 * CLUB_HW, 26.0)
    f.box("club_glass_w", "glass", cx, cy + CLUB_HD, GF_Z + 122.0, gz1 - 92.0, 2 * CLUB_HW, 4.0)
    for sx in (-1.0, 1.0):
        f.box("club_side_lo", "white", cx + sx * CLUB_HW, cy, GF_Z, GF_Z + 120.0, 26.0, 2 * CLUB_HD)
        f.box("club_side_hi", "white", cx + sx * CLUB_HW, cy, gz1 - 90.0, gz1, 26.0, 2 * CLUB_HD)
        f.box("club_side_gl", "glass", cx + sx * CLUB_HW, cy, GF_Z + 122.0, gz1 - 92.0, 4.0, 2 * CLUB_HD)
    # north front (pro shop side): glass with open door bays in the middle two
    fy = cy - CLUB_HD
    for k in range(11):
        xw = cx - CLUB_HW + (2 * CLUB_HW / 10.0) * k
        f.box("club_mull", "darkmetal", xw, fy, GF_Z, gz1 - 60.0, 14.0, 14.0)
    for k in range(10):
        bx = cx - CLUB_HW + (2 * CLUB_HW / 10.0) * (k + 0.5)
        if k in (4, 5):
            f.box("club_door", "darkmetal", bx, fy, GF_Z, GF_Z + 240.0, 260.0, 6.0)
            f.box("club_fan", "glass", bx, fy, GF_Z + 250.0, gz1 - 62.0, 260.0, 4.0)
        else:
            f.box("club_glass", "glass", bx, fy, GF_Z + 2.0, gz1 - 62.0, 264.0, 4.0)
    # west front (course/forecourt side): two open door bays with a canopy and step
    wx = cx - CLUB_HW
    for s in (-150.0, 150.0):
        f.box("club_door_w", "darkmetal", wx, cy + s, GF_Z, GF_Z + 240.0, 6.0, 260.0)
        f.box("club_fan_w", "glass", wx, cy + s, GF_Z + 250.0, gz1 - 92.0, 4.0, 260.0)
    f.box("club_canopy", "darkmetal", wx - 75.0, cy, GF_Z + 300.0, GF_Z + 330.0, 150.0, 700.0)
    for s in (-280.0, 280.0):
        f.box("club_bracket", "darkmetal", wx - 75.0, cy + s, GF_Z + 270.0, GF_Z + 300.0, 8.0, 8.0)
    f.box("club_step", "stone", wx - 60.0, cy, -2.0, GF_Z, 220.0, 700.0)
    # east back wall (solid, faces the drop-off) with the club name sign
    f.box("club_back", "white", cx + CLUB_HW, cy, GF_Z, gz1, 26.0, 2 * CLUB_HD)
    f.box("club_back_band", "darkmetal", cx + CLUB_HW - 18.0, cy, GF_Z + 300.0, GF_Z + 360.0,
          10.0, 2 * CLUB_HD)
    # divider wall between pro shop (north, -ly) and locker lounge (south, +ly)
    f.box("club_divider", "white", cx, cy, GF_Z, gz1, 2 * CLUB_HW, 20.0)
    for s in (-1.0, 1.0):
        f.box("club_div_glass", "glass", cx, cy + s * 11.0, GF_Z + 120.0, gz1 - 60.0,
              2 * CLUB_HW - 400.0, 4.0)
    # upper floor slab over the whole footprint; enclosed lounge on the east part
    f.box("club_upslab", "concrete", cx, cy, gz1, UF_Z, 2 * CLUB_HW, 2 * CLUB_HD)
    ux0, ux1 = 1800.0, 4000.0
    uxc = (ux0 + ux1) / 2.0
    for k in range(9):
        xw = ux0 + ((ux1 - ux0) / 8.0) * k
        f.box("club_upier_w", "white", xw, cy - CLUB_HD, UF_Z, UF_Z + UF_H, 30.0, 24.0)
        f.box("club_upier_s", "white", xw, cy + CLUB_HD, UF_Z, UF_Z + UF_H, 30.0, 24.0)
    for sy in (-1.0, 1.0):
        f.box("club_uglass", "glass", uxc, cy + sy * CLUB_HD, UF_Z + 110.0, UF_Z + UF_H - 80.0,
              ux1 - ux0, 4.0)
        f.box("club_uwall_lo", "white", uxc, cy + sy * CLUB_HD, UF_Z, UF_Z + 108.0,
              ux1 - ux0, 24.0)
        f.box("club_uwall_hi", "white", uxc, cy + sy * CLUB_HD, UF_Z + UF_H - 78.0, UF_Z + UF_H,
              ux1 - ux0, 24.0)
    # upper west glass front (lounge opens onto the terrace): sliding panels, two open
    f.box("club_uglass_w", "glass", ux0, cy, UF_Z + 110.0, UF_Z + UF_H - 80.0, 4.0, 2 * CLUB_HD)
    for k in range(6):
        f.box("club_umull_w", "darkmetal", ux0, cy - CLUB_HD + (2 * CLUB_HD / 6.0) * (k + 0.5),
              UF_Z, UF_Z + UF_H - 70.0, 12.0, 12.0)
    f.box("club_uwall_e", "white", ux1, cy, UF_Z, UF_Z + UF_H, 24.0, 2 * CLUB_HD)
    # roof slab, parapet and fascia sign facing the course (west, world -x: local yaw 0)
    rz = UF_Z + UF_H
    f.box("club_roof", "concrete", (ux0 + 4000.0) / 2.0 - 200.0, cy, rz, rz + 36.0,
          (4000.0 - ux0) + 460.0, 2 * CLUB_HD + 60.0)
    f.box("club_fascia", "darkmetal", ux0 - 6.0, cy, rz, rz + 60.0, 12.0, 2 * CLUB_HD + 60.0)
    f.text("club_name", CLUB_NAME, ux0 - 14.0, cy, rz + 30.0, 64.0, (255, 214, 140), yaw=0.0)
    f.box("club_para", "white", ux1 + 6.0, cy, rz + 36.0, rz + 116.0, 24.0, 2 * CLUB_HD + 72.0)
    # stair block along the south wall (visual): steps from ground floor to upper floor
    for i in range(10):
        f.box("club_stair", "concrete", 3600.0 - i * 55.0, cy + CLUB_HD - 150.0,
              GF_Z, GF_Z + (i + 1) * 43.0, 55.0, 220.0)
    # terrace deck slab west of the lounge on posts from the forecourt
    txc = (TERR_X0 + TERR_X1) / 2.0
    f.box("terr_deck", "stonewhite", txc, cy, UF_Z - 36.0, UF_Z, TERR_X1 - TERR_X0, 2 * TERR_Y)
    f.box("terr_edge", "stone", txc, cy, UF_Z - 44.0, UF_Z - 36.0,
          TERR_X1 - TERR_X0 + 24.0, 2 * TERR_Y + 24.0)
    for px in (TERR_X0 + 60.0, (TERR_X0 + TERR_X1) / 2.0, TERR_X1 - 60.0):
        for py in (-TERR_Y + 60.0, TERR_Y - 60.0):
            f.box("terr_post", "darkmetal", px, py, 0.0, UF_Z - 36.0, 18.0, 18.0)
    bump("clubhouses", 1)


def build_pro_shop(f):
    """Pro shop in the north half of the ground floor: club racks, apparel shelves,
    display tables, a counter with a register, a fitting screen and a lit sign."""
    z = GF_Z
    # club racks along the east back wall: rails with standing club shafts and heads
    for rx in (2900.0, 3300.0, 3700.0):
        f.box("shop_rack", "darkmetal", rx, -400.0, z, z + 130.0, 300.0, 60.0)
        for k in range(7):
            gx = rx - 120.0 + k * 40.0
            f.cyl("shop_shaft", "steel", gx, -400.0, z + 130.0, z + 235.0, 1.6)
            f.box("shop_head", "darkmetal", gx, -392.0, z + 235.0, z + 247.0, 14.0, 10.0)
            f.cyl("shop_grip", "black", gx, -400.0, z + 130.0, z + 165.0, 2.2)
    bump("club racks", 3)
    # apparel shelves along the north wall: slatted shelves with folded colour stacks
    for sx in (1400.0, 2200.0, 3000.0):
        for zi in (z + 60.0, z + 140.0, z + 220.0):
            f.box("shop_shelf", "darkmetal", sx, -740.0, zi, zi + 8.0, 700.0, 50.0)
            for k, mk in enumerate(("fabric_cream", "fabric_navy", "fabric_sage", "fabric_red")):
                f.box("shop_fold", mk, sx - 255.0 + k * 170.0, -740.0, zi + 8.0, zi + 38.0,
                      130.0, 44.0)
    bump("apparel shelves", 3)
    # display tables with balls, gloves and shoes down the middle
    for tx in (1700.0, 2500.0):
        f.box("shop_table", "stonewhite", tx, -400.0, z, z + 90.0, 500.0, 160.0)
        for k in range(6):
            f.ell("shop_ball", "white", tx - 200.0 + k * 80.0, -400.0, z + 96.0, 4.5, 4.5, 4.5)
        f.box("shop_shoe", "fabric_navy", tx - 150.0, -340.0, z + 90.0, z + 112.0, 60.0, 26.0)
        f.box("shop_shoe_b", "white", tx + 150.0, -340.0, z + 90.0, z + 112.0, 60.0, 26.0)
    bump("display tables", 2)
    # counter with register, and a fitting screen (emissive) behind it
    f.box("shop_counter", "darkmetal", 3300.0, -150.0, z, z + 104.0, 500.0, 70.0)
    f.box("shop_top", "stonewhite", 3300.0, -150.0, z + 104.0, z + 112.0, 540.0, 96.0)
    f.box("shop_register", "black", 3200.0, -150.0, z + 112.0, z + 136.0, 40.0, 30.0)
    f.box("shop_screen", "glow_white", 3300.0, -60.0, z + 150.0, z + 300.0, 420.0, 8.0)
    f.box("shop_screen_frame", "black", 3300.0, -56.0, z + 144.0, z + 306.0, 440.0, 6.0)
    f.box("shop_sign", "black", 2500.0, -797.0, z + 220.0, z + 280.0, 700.0, 6.0)
    f.text("shop_name", "PRO SHOP", 2500.0, -793.0, z + 250.0, 34.0, (255, 214, 140), yaw=90.0)
    # warm interior glow behind the glass fronts and one capped light
    f.box("shop_glow", "glow_warm", 2500.0, -500.0, z + 40.0, z + 120.0, 2200.0, 300.0)
    f.light("shop_light", 2500.0, -400.0, z + 340.0, 50.0, 1400.0)
    bump("pro shops", 1)


def build_locker_lounge(f):
    """Locker lounge in the south half of the ground floor: two locker rows, benches,
    lounge chairs, a towel shelf and a lit sign."""
    z = GF_Z
    # locker rows along the south and east walls: tall units with dark door insets
    for lx in (1600.0, 2200.0, 2800.0, 3400.0):
        f.box("locker_unit", "steel", lx, 700.0, z, z + 210.0, 260.0, 60.0)
        f.box("locker_door", "darkmetal", lx, 668.0, z + 20.0, z + 190.0, 220.0, 4.0)
        f.box("locker_vent", "black", lx, 664.0, z + 150.0, z + 180.0, 180.0, 4.0)
    for lz in (200.0, 500.0):
        f.box("locker_unit_e", "steel", 3900.0, lz, z, z + 210.0, 60.0, 220.0)
        f.box("locker_door_e", "darkmetal", 3868.0, lz, z + 20.0, z + 190.0, 4.0, 180.0)
    bump("locker rows", 2)
    # benches in front of the lockers and lounge chairs with a towel shelf
    bench(f, 1900.0, 450.0, z, yaw=90.0)
    bench(f, 3100.0, 450.0, z, yaw=90.0)
    sofa(f, 1900.0, 150.0, z, 0.0)
    coffee_table(f, 1900.0, -40.0, z)
    sofa(f, 3100.0, 150.0, z, 180.0)
    f.box("locker_shelf", "darkmetal", 2500.0, 726.0, z + 100.0, z + 108.0, 700.0, 40.0)
    for k in range(5):
        f.box("locker_towel", "fabric_cream", 2280.0 + k * 110.0, 726.0, z + 108.0, z + 128.0,
              80.0, 34.0)
    f.box("locker_sign", "black", 2500.0, 797.0, z + 220.0, z + 280.0, 700.0, 6.0)
    f.text("locker_name", "LOCKER LOUNGE", 2500.0, 793.0, z + 250.0, 30.0, (255, 236, 205),
           yaw=270.0)
    f.box("locker_glow", "glow_warm", 2500.0, 400.0, z + 40.0, z + 120.0, 2200.0, 300.0)
    f.light("locker_light", 2500.0, 400.0, z + 340.0, 50.0, 1400.0)
    bump("locker lounges", 1)


def build_lounge_19th(f):
    """19th-hole lounge on the upper floor: bar with back bar, sofas, dining sets,
    big screens, and a lit sign; it opens west onto the terrace bar."""
    z = UF_Z
    # bar counter along the east wall with stools, LED strip and bottle shelves
    f.box("lounge_bar", "darkmetal", 3700.0, 0.0, z, z + 104.0, 70.0, 900.0)
    f.box("lounge_top", "stonewhite", 3700.0, 0.0, z + 104.0, z + 112.0, 96.0, 940.0)
    f.box("lounge_led", "bulb_warm", 3661.0, 0.0, z + 94.0, z + 100.0, 4.0, 900.0)
    for k in range(6):
        f.cyl("lounge_stool_seat", "fabric_navy", 3610.0, -350.0 + k * 140.0, z + 62.0, z + 72.0,
              24.0)
        f.cyl("lounge_stool_post", "steel", 3610.0, -350.0 + k * 140.0, z, z + 62.0, 3.5)
    for zi in (z + 130.0, z + 185.0):
        f.box("lounge_shelf", "darkmetal", 3840.0, 0.0, zi, zi + 6.0, 30.0, 900.0)
        for k in range(9):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl("lounge_bottle", mk, 3840.0, -360.0 + k * 90.0, zi + 6.0, zi + 32.0, 4.6)
    # big screens (emissive) on the east wall between the shelves
    for sy in (-550.0, 550.0):
        f.box("lounge_screen", "glow_white", 3852.0, sy, z + 220.0, z + 340.0, 6.0, 420.0)
        f.box("lounge_screen_frame", "black", 3856.0, sy, z + 214.0, z + 346.0, 5.0, 436.0)
    # sofas and dining sets facing the terrace glass
    sofa(f, 2500.0, -450.0, z, 0.0)
    coffee_table(f, 2500.0, -650.0, z)
    sofa(f, 2500.0, 450.0, z, 0.0)
    coffee_table(f, 2500.0, 650.0, z)
    dining_table(f, 3100.0, -450.0, z, "fabric_sage")
    dining_table(f, 3100.0, 450.0, z, "fabric_cream")
    bench(f, 2000.0, 0.0, z, yaw=90.0)
    for sxx in (2600.0, 3200.0):
        f.box("lounge_sign_post", "darkmetal", sxx, 0.0, z, z + 330.0, 10.0, 10.0)
    f.box("lounge_sign", "black", 2900.0, 0.0, z + 270.0, z + 330.0, 620.0, 8.0)
    f.text("lounge_name", "THE 19TH HOLE", 2900.0, -6.0, z + 300.0, 44.0, (255, 214, 140),
           yaw=90.0)
    f.box("lounge_glow", "glow_warm", 2900.0, 0.0, z + 40.0, z + 120.0, 1600.0, 900.0)
    f.light("lounge_light", 2900.0, 0.0, z + 340.0, 50.0, 1300.0)
    bump("19th-hole lounges", 1)


def build_terrace_bar(f):
    """The roof terrace bar over the course ground: counter and stools, back bar, lounge
    and dining sets under a pergola, festoons, glass rails, palms and a lit fascia sign
    facing the course (west)."""
    z = UF_Z
    tyc = 0.0
    # bar counter along the east half with stone top, LED strip, stools, bottle shelf
    f.box("tbar_counter", "darkmetal", 1200.0, tyc - 100.0, z, z + 104.0, 700.0, 70.0)
    f.box("tbar_top", "stonewhite", 1200.0, tyc - 100.0, z + 104.0, z + 112.0, 740.0, 96.0)
    f.box("tbar_led", "bulb_warm", 1200.0, tyc - 63.0, z + 94.0, z + 100.0, 700.0, 4.0)
    for k in range(5):
        sx = 950.0 + k * 130.0
        f.cyl("tbar_stool_seat", "fabric_navy", sx, tyc - 10.0, z + 62.0, z + 72.0, 24.0)
        f.cyl("tbar_stool_post", "steel", sx, tyc - 10.0, z, z + 62.0, 3.5)
    for zi in (z + 130.0, z + 185.0):
        f.box("tbar_shelf", "darkmetal", 1200.0, tyc - 240.0, zi, zi + 6.0, 700.0, 30.0)
        for k in range(7):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl("tbar_bottle", mk, 900.0 + k * 100.0, tyc - 240.0, zi + 6.0, zi + 32.0, 4.6)
    # lounge and dining sets on the open deck
    sofa(f, 200.0, tyc + 550.0, z, 0.0)
    coffee_table(f, 200.0, tyc + 300.0, z)
    sofa(f, 200.0, tyc - 550.0, z, 180.0)
    dining_table(f, 900.0, tyc + 550.0, z, "fabric_sage")
    dining_table(f, 900.0, tyc - 550.0, z, "fabric_cream")
    # pergola over the dining half: posts, slats and a lit sign board facing the course
    for px in (500.0, 1300.0):
        for py in (tyc + 250.0, tyc + 850.0, tyc - 250.0, tyc - 850.0):
            f.box("tbar_perg_post", "darkmetal", px, py, z, z + 300.0, 12.0, 12.0)
    for k in range(9):
        f.box("tbar_perg_slat", "darkmetal", 900.0, tyc - 900.0 + k * 225.0, z + 300.0,
              z + 312.0, 1000.0, 14.0)
    for pyy in (-350.0, 350.0):
        f.box("tbar_sign_post", "darkmetal", TERR_X0 + 100.0, pyy, z, z + 300.0, 10.0, 10.0)
    f.box("tbar_sign", "black", TERR_X0 + 100.0, tyc, z + 200.0, z + 300.0, 12.0, 700.0)
    f.text("tbar_name", "TERRACE BAR", TERR_X0 + 92.0, tyc, z + 250.0, 40.0, (255, 214, 140),
           yaw=0.0)
    # festoon posts at the four deck corners and two spans over the deck
    for (fx, fy) in ((TERR_X0 + 60.0, -TERR_Y + 60.0), (TERR_X0 + 60.0, TERR_Y - 60.0),
                     (TERR_X1 - 60.0, -TERR_Y + 60.0), (TERR_X1 - 60.0, TERR_Y - 60.0)):
        f.box("tbar_fest_post", "darkmetal", fx, fy, z, z + 360.0, 12.0, 12.0)
        f.cyl("tbar_fest_lamp", "bulb_warm", fx, fy, z + 360.0, z + 378.0, 8.0)
    wx0, wy0 = f.world(TERR_X0 + 60.0, -TERR_Y + 60.0)
    wx1, wy1 = f.world(TERR_X1 - 60.0, -TERR_Y + 60.0)
    festoon(f.b, wx0, wy0, f.oz + z + 340.0, wx1, wy1, f.oz + z + 340.0)
    wx2, wy2 = f.world(TERR_X0 + 60.0, TERR_Y - 60.0)
    wx3, wy3 = f.world(TERR_X1 - 60.0, TERR_Y - 60.0)
    festoon(f.b, wx2, wy2, f.oz + z + 340.0, wx3, wy3, f.oz + z + 340.0)
    # glass rails round the deck edges (set inside the slab edge, never overhanging)
    f.box("tbar_rail_w", "steel", TERR_X0 + 12.0, tyc, z, z + 100.0, 6.0, 2 * TERR_Y)
    f.box("tbar_glass_w", "glass", TERR_X0 + 12.0, tyc, z + 12.0, z + 94.0, 3.0, 2 * TERR_Y - 12.0)
    for sx in (-1.0, 1.0):
        f.box("tbar_rail_s", "steel", (TERR_X0 + TERR_X1) / 2.0, sx * (TERR_Y - 12.0), z,
              z + 100.0, TERR_X1 - TERR_X0, 6.0)
        f.box("tbar_glass_s", "glass", (TERR_X0 + TERR_X1) / 2.0, sx * (TERR_Y - 12.0),
              z + 12.0, z + 94.0, TERR_X1 - TERR_X0 - 12.0, 3.0)
    palm_at(f, -100.0, tyc + 950.0, z, scale=0.9)
    palm_at(f, -100.0, tyc - 950.0, z, scale=0.9)
    f.light("tbar_light", 900.0, tyc, z + 320.0, 50.0, 1400.0)
    f.light("tbar_deck", 0.0, tyc, z + 300.0, 45.0, 1200.0)
    bump("terrace bars", 1)


def cup_and_flag(f, bx, hole, top, flag_mk):
    """A tagged cup actor (chrome ring, dark hole) plus its flagstick and pennant.
    The actor origin sits at the surface top so the golf system reads the pin."""
    x, y = f.world(bx[0], bx[1])
    parts = dict(tagged_cyl("cup_ring", "chrome", 8.0, 4.0, zc=2.0))
    parts.update({("cup_hole", CYL, "black"): [xform(0.0, 0.0, 0.5, 0.0, 0.0, 0.0,
                                                     6.0 / 50.0, 6.0 / 50.0, 3.0 / 100.0)]})
    f.b.special(f"cup_h{hole}", parts, ["WurkGolfCup", f"hole:{hole}"], x, y, f.oz + top)
    f.cyl("cup_stick", "steel", bx[0], bx[1], top, top + 190.0, 2.0)
    f.box("cup_flag", flag_mk, bx[0] + 26.0, bx[1], top + 150.0, top + 188.0, 52.0, 2.0)
    bump("cups", 1)


def tee_marker(f, bx, hole, par, top, mini=False):
    """A tagged tee actor (a low turf disc) with two side markers. The actor origin
    sits at the disc top so the golf system places the ball on it."""
    x, y = f.world(bx[0], bx[1])
    tags = ["WurkGolfTee", f"hole:{hole}", f"par:{par}"]
    if mini:
        tags.append("mini")
    f.b.special(f"tee_h{hole}", tagged_cyl("tee_disc", "turf", 150.0, 4.0, zc=2.0), tags,
                x, y, f.oz + top)
    for s in (-1.0, 1.0):
        f.cyl("tee_mark", "stonewhite", bx[0], bx[1] + s * 190.0, top, top + 14.0, 8.0)
    bump("tees", 1)


def build_putting_green(f):
    """Playable practice putting green: one WurkGreen with three cups (holes 101-103),
    each with its own `mini` par-2 tee, plus rim stones, a bench and a lit sign."""
    gxc, gyc = PUTT_CX, PUTT_CY
    f.box("putt_base", "soil", gxc, gyc, 0.0, 6.0, 2 * PUTT_HW, 2 * PUTT_HD)
    f.box("putt_turf", "turf", gxc, gyc, 6.0, 12.0, 2 * PUTT_HW, 2 * PUTT_HD)
    # the tagged green surface, 4 proud of the turf
    x, y = f.world(gxc, gyc)
    f.b.special("putt_green", tagged_box("green_turf", "turf", 2 * PUTT_HW - 200.0,
                                         2 * PUTT_HD - 200.0, 8.0, zc=-4.0), ["WurkGreen"],
                x, y, f.oz + 16.0, FOLDER + "/Practice")
    bump("practice greens", 1)
    # stone rim round the green
    f.box("putt_rim_n", "stone", gxc, gyc - PUTT_HD, 0.0, 14.0, 2 * PUTT_HW + 40.0, 20.0)
    f.box("putt_rim_s", "stone", gxc, gyc + PUTT_HD, 0.0, 14.0, 2 * PUTT_HW + 40.0, 20.0)
    f.box("putt_str_w", "stone", gxc - PUTT_HW, gyc, 0.0, 14.0, 20.0, 2 * PUTT_HD + 40.0)
    f.box("putt_str_e", "stone", gxc + PUTT_HW, gyc, 0.0, 14.0, 20.0, 2 * PUTT_HD + 40.0)
    # three cups with mini tees 6 m away (tee, cup, flag colour)
    for hole, cx, cy, tx, flag_mk in ((101, 1400.0, -4500.0, 2000.0, "fabric_red"),
                                      (102, 2300.0, -4100.0, 1700.0, "fabric_navy"),
                                      (103, 2000.0, -3700.0, 2600.0, "fabric_sage")):
        cup_and_flag(f, (cx, cy), hole, 16.0, flag_mk)
        tee_marker(f, (tx, cy), hole, 2, 16.0, mini=True)
    f.box("putt_sign_post", "darkmetal", gxc + 850.0, gyc + 1250.0, 0.0, 120.0, 10.0, 10.0)
    f.box("putt_sign", "black", gxc + 850.0, gyc + 1250.0, 120.0, 180.0, 420.0, 6.0)
    f.text("putt_name", "PUTTING", gxc + 850.0, gyc + 1256.0, 150.0, 22.0, (255, 236, 205),
           yaw=270.0)
    bench(f, gxc + 850.0, gyc - 200.0, 2.0, yaw=180.0)
    f.light("putt_light", gxc, gyc, 320.0, 45.0, 2600.0)
    bump("putting greens", 1)


def build_short_lane(f, hole, lyc, bunker_side):
    """One short-game practice hole: WurkRough apron, WurkFairway strip, WurkSand
    bunker, WurkGreen green with a WurkGolfCup cup and flag, and a WurkGolfTee tee
    about 55 m out (par 3, full bag)."""
    # rough apron under the whole lane (butts the forecourt edge at lx -800)
    x, y = f.world(-4050.0, lyc)
    f.b.special(f"lane{hole}_rough", tagged_box("lane_rough", "grass", 6500.0, 2 * LANE_HW,
                                                8.0, zc=-4.0), ["WurkRough"], x, y, f.oz + 8.0,
                FOLDER + "/Practice")
    # mowed fairway strip, 4 proud of the rough (the tee stands on its east end)
    x, y = f.world(-3550.0, lyc)
    f.b.special(f"lane{hole}_fairway", tagged_box("lane_fair", "turf", 5500.0, 900.0, 4.0,
                                                  zc=-2.0), ["WurkFairway"], x, y, f.oz + 12.0,
                FOLDER + "/Practice")
    # bunker beside the fairway: stone rim with sand 2 proud of the rough
    bxx, byy = -3750.0, lyc + bunker_side * 700.0
    f.cyl("lane_bunk_rim", "stone", bxx, byy, 8.0, 14.0, 350.0)
    x, y = f.world(bxx, byy)
    f.b.special(f"lane{hole}_sand", tagged_cyl("lane_sand", "sand", 320.0, 4.0, zc=-2.0),
                ["WurkSand"], x, y, f.oz + 12.0, FOLDER + "/Practice")
    for rr in (240.0, 170.0):
        f.cyl("lane_bunk_ring", "soil", bxx, byy, 12.0, 13.0, rr)
    # green disc past the fairway end, 4 proud of the fairway
    x, y = f.world(GREEN_LX, lyc)
    parts = {("green_disc", CYL, "turf"): [xform(0.0, 0.0, -4.0, 0.0, 0.0, 0.0,
                                                 GREEN_R / 50.0, GREEN_R / 50.0, 8.0 / 100.0)]}
    f.b.special(f"lane{hole}_green", parts, ["WurkGreen"], x, y, f.oz + 16.0,
                FOLDER + "/Practice")
    f.cyl("lane_green_ring", "stone", GREEN_LX, lyc, 8.0, 14.0, GREEN_R + 40.0)
    # cup with flag, and the tee 55 m out with a numbered sign facing the player
    flag_mk = ("fabric_red", "fabric_navy", "fabric_sage")[hole % 3]
    cup_and_flag(f, (GREEN_LX, lyc), hole, 16.0, flag_mk)
    tee_marker(f, (TEE_LX, lyc), hole, 3, 12.0)
    f.box("lane_sign_post", "darkmetal", TEE_LX - 100.0, lyc + 650.0, 8.0, 128.0, 10.0, 10.0)
    f.box("lane_sign", "black", TEE_LX - 100.0, lyc + 650.0, 128.0, 178.0, 90.0, 6.0)
    f.text("lane_num", f"{hole}", TEE_LX - 49.0, lyc + 650.0, 153.0, 22.0, (255, 236, 205),
           yaw=180.0)
    # dune mounds flanking the green, a palm at the lane mouth and a bench
    for ms in (-1.0, 1.0):
        f.ell("lane_dune", "grass", GREEN_LX - 200.0, lyc + ms * 850.0, 8.0, 260.0, 200.0,
              70.0)
    shrub_at(f, GREEN_LX - 100.0, lyc + 850.0, 60.0, scale=0.7)
    palm_at(f, -900.0, lyc + 750.0, 8.0, scale=0.95)
    bench(f, TEE_LX - 200.0, lyc + 700.0, 8.0, yaw=180.0)
    f.light(f"lane_light_h{hole}", GREEN_LX, lyc, 340.0, 55.0, 3200.0)
    bump("short-game holes", 1)


def build_starter_hut(f):
    """Starter hut between the forecourt and the practice ground: counter, STARTER sign,
    card board, bag rack, bench and a light. The open serving side faces north, toward
    the path from the forecourt."""
    hx, hy = HUT_X, HUT_Y
    f.box("hut_plinth", "stone", hx, hy, -6.0, 14.0, 700.0, 500.0)
    f.box("hut_floor", "concrete", hx, hy, 14.0, 26.0, 600.0, 400.0)
    # three walls (back south, sides east/west with glass); open serving side north
    f.box("hut_back", "white", hx, hy + 190.0, 26.0, 286.0, 600.0, 20.0)
    for sx in (-1.0, 1.0):
        f.box("hut_side", "white", hx + sx * 290.0, hy, 26.0, 286.0, 20.0, 400.0)
        f.box("hut_side_glass", "glass", hx + sx * 302.0, hy + 100.0, 120.0, 230.0, 4.0,
              300.0)
    f.box("hut_counter", "darkmetal", hx, hy - 160.0, 26.0, 130.0, 360.0, 60.0)
    f.box("hut_counter_top", "stonewhite", hx, hy - 160.0, 130.0, 138.0, 380.0, 80.0)
    f.box("hut_roof", "darkmetal", hx, hy, 286.0, 310.0, 660.0, 460.0)
    f.box("hut_fascia", "white", hx, hy - 200.0, 250.0, 310.0, 660.0, 60.0)
    f.text("hut_name", "STARTER", hx, hy - 232.0, 280.0, 26.0, (255, 214, 140), yaw=270.0)
    # card board with today's holes, bag rack with bags, bench
    f.box("hut_board", "black", hx - 150.0, hy + 100.0, 26.0, 220.0, 200.0, 6.0)
    f.text("hut_board_text", "101-106", hx - 150.0, hy + 109.0, 150.0, 20.0, (255, 236, 205),
           yaw=90.0)
    for k in range(3):
        f.box("hut_bag", "fabric_navy" if k % 2 else "fabric_sage", hx + 180.0,
              hy - 100.0 + k * 90.0, 26.0, 120.0, 40.0, 40.0)
    f.box("hut_rail", "steel", hx + 180.0, hy - 10.0, 120.0, 128.0, 6.0, 320.0)
    bench(f, hx + 480.0, hy + 100.0, 0.0, yaw=90.0)
    f.light("hut_light", hx, hy, 330.0, 40.0, 900.0)
    bump("starter huts", 1)


def build_cart_park(f):
    """Cart park south of the forecourt: a paved pad with six carts and a sign."""
    px, py = CART_X, CART_Y
    f.box("cart_pad", "pave", px, py, 0.0, 6.0, 1400.0, 1000.0)
    f.box("cart_rim", "stone", px, py - 500.0, 0.0, 8.0, 1440.0, 20.0)
    f.box("cart_rim_n", "stone", px, py + 500.0, 0.0, 8.0, 1440.0, 20.0)
    for i in range(3):
        for j in range(2):
            cx, cy = px - 350.0 + i * 350.0, py - 250.0 + j * 500.0
            # a simple golf cart: body, canopy, bench seat, steering post, four wheels
            f.box("cart_body", "white", cx, cy, 6.0, 66.0, 220.0, 120.0)
            f.box("cart_dash", "darkmetal", cx + 90.0, cy, 66.0, 96.0, 30.0, 110.0)
            f.cyl("cart_post", "darkmetal", cx + 60.0, cy, 96.0, 196.0, 3.0)
            f.box("cart_seat", "fabric_navy", cx - 40.0, cy, 66.0, 86.0, 70.0, 110.0)
            f.box("cart_back", "fabric_navy", cx - 70.0, cy, 86.0, 150.0, 12.0, 110.0)
            for wx in (cx - 70.0, cx + 70.0):
                for wy in (cy - 62.0, cy + 62.0):
                    f.cyl("cart_wheel", "black", wx, wy, 6.0, 46.0, 20.0)
            for wx in (cx - 110.0, cx + 110.0):
                f.box("cart_canopy_post", "darkmetal", wx, cy - 50.0, 96.0, 206.0, 8.0, 8.0)
                f.box("cart_canopy_post_b", "darkmetal", wx, cy + 50.0, 96.0, 206.0, 8.0, 8.0)
            f.box("cart_canopy", "fabric_cream", cx, cy, 206.0, 218.0, 260.0, 130.0)
    bump("carts", 6)
    f.box("cart_sign_post", "darkmetal", px + 500.0, py + 350.0, 6.0, 126.0, 10.0, 10.0)
    f.box("cart_sign", "black", px + 500.0, py + 350.0, 126.0, 186.0, 200.0, 6.0)
    f.text("cart_name", "CARTS", px + 500.0, py + 356.0, 156.0, 20.0, (255, 236, 205),
           yaw=270.0)
    f.light("cart_light", px, py, 320.0, 40.0, 1200.0)
    bump("cart parks", 1)


def build_grounds(f):
    """Forecourt, entry drive with drop-off, paths, gate, fence and planting."""
    # forecourt paving west and round the clubhouse (top 6, butted edge to edge)
    f.box("fore_pave", "pave", (FORE_X0 + FORE_X1) / 2.0, 0.0, 0.0, 6.0,
          FORE_X1 - FORE_X0, 2 * FORE_Y)
    f.box("fore_edge", "stone", (FORE_X0 + FORE_X1) / 2.0, FORE_Y, 0.0, 8.0,
          FORE_X1 - FORE_X0, 16.0)
    f.box("fore_edge_s", "stone", (FORE_X0 + FORE_X1) / 2.0, -FORE_Y, 0.0, 8.0,
          FORE_X1 - FORE_X0, 16.0)
    f.light("fore_light", 1700.0, 0.0, 340.0, 45.0, 1800.0)
    # entry drive from the east gate with a wide drop-off by the clubhouse east face
    f.box("drive_wide", "pave", 5100.0, 0.0, 0.0, 6.0, 1800.0, 1400.0)
    f.box("drive_narrow", "pave", 7225.0, 0.0, 0.0, 6.0, 2450.0, 700.0)
    for bx in (4600.0, 5600.0):
        for s in (-1.0, 1.0):
            bollard(f, bx, s * 420.0, 6.0)
    for bx in (6600.0, 7600.0):
        for s in (-1.0, 1.0):
            bollard(f, bx, s * 300.0, 6.0)
    f.light("drop_light", 5100.0, 0.0, 340.0, 45.0, 1300.0)
    # paths: forecourt to putting green, to the lane mouths, to the hut and the carts
    f.box("path_putt", "pave", 2000.0, -2300.0, 0.0, 6.0, 220.0, 1800.0)
    f.box("path_lanes", "pave", -3900.0, -1800.0, 0.0, 6.0, 6200.0, 200.0)
    f.box("path_hut", "pave", 300.0, 1750.0, 0.0, 6.0, 220.0, 700.0)
    f.box("path_cart", "pave", -300.0, -1550.0, 0.0, 6.0, 220.0, 300.0)
    for bx in (-3000.0, -5000.0):
        bollard(f, bx, -1650.0, 0.0)
        bollard(f, bx, -1950.0, 0.0)
    # east entry gate: pylons with the club name, beam, check-in board
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", 8300.0, s * 420.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", 8300.0, s * 420.0, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", 8300.0, s * 420.0, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 8300.0, 0.0, 300.0, 330.0, 24.0, 900.0)
    f.box("gate_sign", "black", 8300.0, 0.0, 330.0, 400.0, 10.0, 760.0)
    f.text("gate_name", CLUB_NAME, 8311.0, 0.0, 365.0, 30.0, (255, 214, 140), yaw=180.0)
    f.light("gate_light", 8300.0, 0.0, 360.0, 40.0, 900.0, (255, 214, 140))
    bump("gates", 1)


def build_fence_planting(f):
    """Perimeter fence inset from the plot edge with an east gate gap, plus palms,
    shrubs and flower dots round the edges, clear of every play surface."""
    hw, hd = SITE_W / 2.0 - 150.0, SITE_D / 2.0 - 150.0
    xs = [hw * -1.0 + k * 400.0 for k in range(int(2 * hw / 400.0) + 1)]
    ys = [hd * -1.0 + k * 400.0 for k in range(int(2 * hd / 400.0) + 1)]
    for x in xs:
        if abs(x) >= 480.0:
            f.box("fence_post_s", "darkmetal", x, -hd, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_n", "darkmetal", x, hd, 0.0, 150.0, 10.0, 10.0)
    for y in ys:
        f.box("fence_post_w", "darkmetal", -hw, y, 0.0, 150.0, 10.0, 10.0)
        if abs(y) >= 480.0:
            f.box("fence_post_e", "darkmetal", hw, y, 0.0, 150.0, 10.0, 10.0)
    for zc in (60.0, 130.0):
        f.box("fence_rail_n", "steel", 0.0, hd, zc - 3.0, zc + 3.0, 2 * hw, 4.0)
        f.box("fence_rail_s", "steel", 0.0, -hd, zc - 3.0, zc + 3.0, 2 * hw, 4.0)
        f.box("fence_rail_w", "steel", -hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_ne", "steel", hw, (hd + 480.0) / 2.0, zc - 3.0, zc + 3.0,
              4.0, hd - 480.0)
        f.box("fence_rail_se", "steel", hw, (-hd - 480.0) / 2.0, zc - 3.0, zc + 3.0,
              4.0, hd - 480.0)
    for (qx, qy) in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)):
        f.box("fence_corner", "darkmetal", qx, qy, 0.0, 150.0, 14.0, 14.0)
    bump("fence runs", 1)
    # planting: palms along the north and south edges, shrubs and flowers by the fence
    for x in (-6000.0, -3000.0, 0.0, 3000.0, 6000.0):
        palm_at(f, x, hd - 450.0, 0.0)
        palm_at(f, x + 1500.0, -hd + 450.0, 0.0)
    for x in (-7000.0, -5500.0, 5500.0, 7000.0):
        shrub_at(f, x, hd - 350.0, 0.0, scale=0.85)
        shrub_at(f, x, -hd + 350.0, 0.0, scale=0.85)
        flower_dot(f, x + 200.0, hd - 500.0, 0.0)
        flower_dot(f, x + 200.0, -hd + 500.0, 0.0, "flower_gold")
    bump("planting beds", 1)


# ------------------------------------------------------------------ siting
WATER_TOL = 5.0


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def golf_rects():
    """The golf site rects east-end first: attractions_sites.json when the editor has
    written it (job 1162), else the GOLF_CANDS fallbacks from sys_attraction_sites.py."""
    try:
        with open(os.path.join(HERE, "attractions_sites.json"), encoding="utf-8") as fh:
            sites = json.load(fh)
        g = sites.get("golf")
        if g:
            rect = (float(g["x0"]), float(g["x1"]), float(g["y0"]), float(g["y1"]))
            log(f"golf site from attractions_sites.json: {rect}")
            return [(rect, float(g.get("z", CP.WATER_Z)), "attractions_sites.json")]
        log("attractions_sites.json has no golf rect, using GOLF_CANDS fallbacks")
    except Exception as e:  # noqa: BLE001
        log(f"no attractions_sites.json ({e}), using GOLF_CANDS fallbacks")
    return [(rect, CP.WATER_Z, "GOLF_CANDS fallback") for rect in GOLF_CANDS]


def try_plot(batch, clear, rect, z, src):
    """Try the east end of one golf site rect as the clubhouse plot. Returns the plot
    centre or None."""
    x0, x1, y0, y1 = rect
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    cx = x1 - SITE_EDGE_E - hw
    cy = (y0 + y1) / 2.0
    if cx - hw < x0:
        log(f"skip {src} rect ({x0:.0f}..{x1:.0f}): too narrow for the plot at its east end")
        return None
    pts = [(cx + dx, cy + dy) for dx in (-hw, 0.0, hw) for dy in (-hd, 0.0, hd)]
    zs = [land(clear, qx, qy) for (qx, qy) in pts]
    dry = [v for v in zs if v is not None]
    if (len(dry) >= 5 and max(dry) - min(dry) <= FLAT_TOL
            and max(dry) > CP.WATER_Z + 50.0):
        pz = max(dry) + 14.0
        foot = min(dry) - 100.0 - pz
        how = f"traced land (spread {max(dry) - min(dry):.0f})"
    else:
        pz = CP.WATER_Z + 300.0
        foot = CP.WATER_Z - 500.0 - pz
        how = "open water: platform datum 300 over the water"
    if not clear.is_clear(cx - hw - 300.0, cx + hw + 300.0, cy - hd - 300.0, cy + hd + 300.0,
                           pz + foot, pz + 2500.0,
                           what=f"golf clubhouse ({src} {x0:.0f}..{x1:.0f})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, cx, cy, pz, YAW)
        build_platform(f, foot)
        build_clubhouse_shell(f)
        build_pro_shop(f)
        build_locker_lounge(f)
        build_lounge_19th(f)
        build_terrace_bar(f)
        build_putting_green(f)
        for hole, lyc, side in zip((104, 105, 106), LANE_LY, (1.0, -1.0, 1.0)):
            build_short_lane(f, hole, lyc, side)
        build_starter_hut(f)
        build_cart_park(f)
        build_grounds(f)
        build_fence_planting(f)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"facility FAILED on {src} rect, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - hw - 300.0, cx + hw + 300.0, cy - hd - 300.0, cy + hd + 300.0,
                pz + foot, pz + 2500.0)
    batch.merge(local)
    log(f"built {CLUB_NAME} clubhouse on {src} rect at ({cx:.0f}, {cy:.0f}, deck {pz:.0f}): {how}")
    return (cx, cy, pz)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = None

    for rect, z, src in golf_rects():
        at = try_plot(batch, clear, rect, z, src)
        if at is not None:
            built = (src, rect, at[0], at[1], at[2])
            break
        SKIPPED.append(src)
    if built is None:
        log("ERROR: no golf site rect had room for the clubhouse "
            "(every rect was tried; see the skip lines above)")

    batch.flush()
    if built is not None:
        _src, rect, cx, cy, pz = built
        log(f"facility built: 1/1 on {_src} rect ({rect[0]:.0f}..{rect[1]:.0f}, "
            f"{rect[2]:.0f}..{rect[3]:.0f}) at ({cx:.0f}, {cy:.0f}, deck {pz:.0f})")
        log("course anchor (golf_course, glfx_): plot occupies the site's east end "
            f"(lx {cx - SITE_W / 2.0:.0f}..{cx + SITE_W / 2.0:.0f}); lay hole 1's tee and "
            "hole 18's green on the open ground west of the terrace (the terrace bar "
            "faces west over lanes 104-106); practice holes are 101-106 (101-103 mini, par 2).")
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
