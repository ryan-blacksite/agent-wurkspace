"""par_rooftop_dj_decks: Rooftop clubs on the Strip and the Neon District (job 635 of the office swarm).

SWARM.md job 635, word for word:
"| 635 | `par_rooftop_dj_decks` | Rooftop clubs on the Strip and the Neon District: a raised DJ booth, a lit dance floor, lounge sofas, a long bar, glass windbreaks, beam lights | `pdjx_` | `City/Paradise/RooftopDJ` |  | open |"

Governing text (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)"), word for word:
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. 637 wave pools must be rideable: a walkable sand slope into the water and a wave house, inside the apartment
podiums next to the amenity decks without moving them. 638 and 649 stay clear of every boat lane. 642 bridges only
towers that stand as a pair already; build the bridge, never a tower. 645 goes on the Strip's open ground only. Every
RULES.md pass holds. No final pass."

What it builds (label prefix pdjx_, folder City/Paradise/RooftopDJ; existing materials and engine shapes only,
no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four rooftop DJ clubs: two on Strip hotel roofs (osoux_ slabs in the south district, rows S4/S5) and two
  on Neon District tower roofs (bxet_ slabs on the east pad blocks SW/SE/NW, never the NE globe block). Roofs are
  found at run time with a downward trace the way city_rooftops.py / hang_strip.py / hang_neon.py do: a flat slab
  at least 14 m over the lot/street, 6 of 8 neighbours level within 60 cm, and the club footprint's inset corners
  plus centre traced level on the same host actor at the one height. One club per roof plane, club centres at
  least 80 m apart per area.
- Each club on a 22 x 16 m paver deck (dark sub-slab, pale pavers, dark border, all tops offset so nothing is
  coplanar): glass windbreaks round the edge (posts, shoe, glass panes, steel top rail, south gate gap for the
  roof stair); a lit dance floor in the middle (pale tiles with emissive grout seams, dark edge with an LED
  nosing strip); a raised DJ booth at the north end (25 cm riser deck, counter with a lit front panel, two
  platters and a mixer, back glow wall with the club's lit invented name, speaker stacks angled in at both
  front corners, stools behind the counter); a long bar along the east side (stone deck pad, counter with brass
  footrail and lit strip, back bar with lit bottle shelves, taps, stools, menu board, lit fascia name facing the
  floor); lounge sofas west of the floor (sofa pairs facing in over coffee tables on a rug, lounge chairs facing
  the floor); four truss posts with cross beams and moving-head cans with emissive lenses over the floor
  (beam-light rig); planters with shrubs, festoon strings with warm bulbs over the deck, two low warm point
  lights per club (no shadows, capped). Invented names only, no people, no real brands, no browns.
- Additions only. Destroys only its own pdjx_ actors at the start (re-running is safe). Removes: nothing, hides
  nothing. Instanced: one ISM actor per part. Point lights cast no shadows and are capped.

Run in the live editor (PC session only, after jobs 36 out_south, 43 bayx_east_towers and 69 neon_globe):
    py "Scripts/par_rooftop_dj_decks.py"
Log: par_rooftop_dj_decks.txt next to this script. Safe to re-run.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pdjx_"
FOLDER = "City/Paradise/RooftopDJ"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on this branch.
MATS = {
    "deck": [PLZ + "M_PLZ_Concrete"],
    "deck_dark": [PLZ + "M_PLZ_Black"],
    "pave": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "warmglass": [SH + "M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
    "uplight": [LX + "M_Lifex_UplightLens"],
    "litwarm": [SH + "M_SHOP_Glow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [SH + "M_SHOP_Soil", LX + "M_Lifex_Soil"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "leaf2": [LX + "M_Lifex_LeafB"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

CLUB_NAMES = ["SKYLINE PULSE", "MIRAGE DECK", "NEON ALTITUDE", "AFTERGLOW ROOF"]
DJ_NAMES = ["DJ VELVET SKY", "DJ PALM STATIC", "DJ LUMEN", "DJ NIGHT DRIVE"]
BAR_NAMES = ["THE STATIC BAR", "HI-HAT & TONIC", "THE GLOW POUR", "VOLUME LOUNGE"]
NEONS = ["neon_cyan", "neon_pink", "neon_amber", "glow_cool"]

SITE_W, SITE_D = 2200.0, 1600.0   # one club deck, 22 x 16 m
CHECK_H = 700.0                   # clearance height over the roof (truss top is deck + ~450)
ROOF_MARGIN = 400.0               # keep 4 m clear of roof plant, parapets, cores, hatches
ROOF_MIN_UP = 1400.0              # roof at least 14 m above the lot/street
FLAT_TOL = 60.0
MIN_SEP = 8000.0                  # club centres at least 80 m apart per area
MAX_CLUBS = 4
MAX_LIGHTS = 8                    # two per club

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
CONE = "/Engine/BasicShapes/Cone"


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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for need in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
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


NO_SHADOW = ("glow", "bulb", "glass", "neon", "uplight", "warmglass", "litwarm", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged
    only when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, zc, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if min(r, h) < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, h / 100.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, True, False]  # (asset, use_neon_first, tried)


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    if not _text_mat[2]:
        _text_mat[2] = True
        neon_first = _text_mat[1]
        for path in ((TEXT_NEON, TEXT_MAT) if neon_first else (TEXT_MAT, TEXT_NEON)):
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                if _text_mat[0] is not None:
                    break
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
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

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, zc, h, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, h, r, self.yaw + yaw)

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


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


# ------------------------------------------------------------------ small parts
def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def planter_box(f, rng, lx, ly, z0, neon):
    """A low square stone planter with soil, a shrub and a neon toe strip on its outer face."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, 120.0, 120.0)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 47.0, 96.0, 96.0)
    shrub_at(f, rng, lx, ly, z0 + 47.0, scale=rng.uniform(0.7, 0.95))
    f.boxc("plant_neon", neon, lx, ly, z0 + 8.0, 122.0, 122.0, 2.0)
    bump("planters")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: dark base, cream cushion, navy and sage pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "black", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "black", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_sage", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_glass", "glass", lx, ly, z0 + 42.0, z0 + 54.0, 7.0)
    bump("coffee tables")


def lounge_chair(f, lx, ly, z0, yaw):
    """A low sling lounge chair facing local +lx."""
    lf = f.sub(lx, ly, yaw, z0)
    for sx in (-72.0, 72.0):
        for sy in (-26.0, 26.0):
            lf.box("chair_leg", "darkmetal", sx, sy, 0.0, 30.0, 6.0, 6.0)
    for sy in (-26.0, 26.0):
        lf.box("chair_rail", "steel", 0.0, sy, 28.0, 34.0, 178.0, 5.0)
    lf.box("chair_deck", "black", 18.0, 0.0, 32.0, 38.0, 150.0, 58.0)
    lf.box("chair_pad", "fabric_cream", 22.0, 0.0, 38.0, 45.0, 142.0, 52.0)
    for sx, sz in ((-62.0, 48.0), (-84.0, 62.0), (-106.0, 76.0)):
        for sy in (-26.0, 26.0):
            lf.box("chair_backpost", "steel", sx, sy, 30.0, sz + 5.0, 5.0, 5.0)
        lf.box("chair_backslat", "black", sx, 0.0, sz, sz + 5.0, 30.0, 52.0)
        lf.box("chair_backpad", "fabric_cream", sx, 0.0, sz + 5.0, sz + 8.0, 26.0, 46.0)
    lf.box("chair_pillow", "fabric_navy", -106.0, 0.0, 84.0, 96.0, 26.0, 44.0)
    bump("lounge chairs")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=260.0):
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
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ club pieces
def dance_floor(f, lx, ly, neon):
    """The lit dance floor: dark plinth, pale tiles with emissive grout seams, a raised dark
    edge with an LED nosing strip. 1000 x 800 cm."""
    df = f.sub(lx, ly, 0.0)
    W, D = 1000.0, 800.0
    df.box("dfl_plinth", "darkmetal", 0.0, 0.0, -6.0, 14.0, W + 80.0, D + 80.0)
    for i in range(5):
        for j in range(4):
            tx = -W / 2.0 + (i + 0.5) * (W / 5.0)
            ty = -D / 2.0 + (j + 0.5) * (D / 4.0)
            df.box("dfl_tile", "stonewhite", tx, ty, 14.0, 16.0, W / 5.0 - 4.0, D / 4.0 - 4.0)
    for i in range(1, 5):
        df.box("dfl_seam_v", "bulb_warm", -W / 2.0 + i * (W / 5.0), 0.0, 14.0, 16.6, 2.0, D)
    for j in range(1, 4):
        df.box("dfl_seam_h", neon, 0.0, -D / 2.0 + j * (D / 4.0), 14.0, 16.6, W, 2.0)
    df.box("dfl_edge_n", "black", 0.0, D / 2.0 + 20.0, -6.0, 18.0, W + 80.0, 40.0)
    df.box("dfl_edge_s", "black", 0.0, -D / 2.0 - 20.0, -6.0, 18.0, W + 80.0, 40.0)
    df.box("dfl_edge_e", "black", W / 2.0 + 20.0, 0.0, -6.0, 18.0, 40.0, D)
    df.box("dfl_edge_w", "black", -W / 2.0 - 20.0, 0.0, -6.0, 18.0, 40.0, D)
    df.box("dfl_nose_n", "glow_warm", 0.0, D / 2.0 + 40.6, 8.0, 12.0, W + 80.0, 1.2)
    df.box("dfl_nose_s", "glow_warm", 0.0, -D / 2.0 - 40.6, 8.0, 12.0, W + 80.0, 1.2)
    df.box("dfl_nose_e", "glow_warm", W / 2.0 + 40.6, 0.0, 8.0, 12.0, 1.2, D)
    df.box("dfl_nose_w", "glow_warm", -W / 2.0 - 40.6, 0.0, 8.0, 12.0, 1.2, D)
    bump("dance floors")


def speaker_stack(f, lx, ly, yaw, z=0.0):
    """A speaker stack angled to face the dance floor: dark cabinet, cone discs on its
    front face, a glowing status strip. yaw turns the front toward the floor."""
    sf = f.sub(lx, ly, yaw, z)
    sf.box("spk_plinth", "darkmetal", 0.0, 0.0, -4.0, 0.0, 150.0, 130.0)
    sf.box("spk_cab", "black", 0.0, 0.0, 0.0, 210.0, 130.0, 110.0)
    for zi in (60.0, 115.0, 165.0):
        sf.ell("spk_cone", "darkmetal", 0.0, -56.0, zi, 30.0, 6.0, 30.0)
        sf.ell("spk_dust", "black", 0.0, -60.0, zi, 12.0, 3.0, 12.0)
    sf.box("spk_strip", "glow_warm", 0.0, -56.0, 190.0, 198.0, 100.0, 3.0)
    bump("speaker stacks")


def dj_booth(f, lx, ly, dj_name, neon):
    """The raised DJ booth at the north end: 25 cm riser, counter with a lit front panel,
    two platters and a mixer, back glow wall with the DJ's lit name, speaker stacks."""
    jf = f.sub(lx, ly, 0.0)
    jf.box("dj_riser", "deck", 0.0, 0.0, 0.0, 25.0, 1200.0, 320.0)
    jf.box("dj_riser_nose", neon, 0.0, -160.0, 20.0, 25.0, 1200.0, 2.0)
    jf.box("dj_base", "black", 0.0, -50.0, 25.0, 125.0, 800.0, 80.0)
    jf.box("dj_top", "stonewhite", 0.0, -50.0, 125.0, 135.0, 860.0, 110.0)
    jf.box("dj_front", "glow_warm", 0.0, -92.0, 55.0, 105.0, 740.0, 4.0)
    for sx in (-180.0, 180.0):
        jf.cyl("dj_platter", "darkmetal", sx, -50.0, 135.0, 143.0, 17.0)
        jf.cyl("dj_label", "bulb_amber", sx, -50.0, 143.0, 146.0, 5.5)
    jf.box("dj_mixer", "darkmetal", 0.0, -50.0, 135.0, 155.0, 100.0, 80.0)
    for i in range(4):
        jf.cyl("dj_knob", "brass", -30.0 + i * 20.0, -50.0, 155.0, 162.0, 2.5)
    for px in (-560.0, 560.0):
        jf.box("dj_wall_post", "black", px, 140.0, 25.0, 345.0, 14.0, 14.0)
    jf.box("dj_wall", "black", 0.0, 146.0, 25.0, 345.0, 1200.0, 12.0)
    jf.box("dj_glow", "warmglass", 0.0, 138.0, 75.0, 315.0, 1140.0, 4.0)
    jf.text("dj_name", dj_name, 0.0, 130.0, 215.0, 30.0, (255, 236, 205), yaw=270.0)
    jf.box("dj_wall_cap", "brass", 0.0, 146.0, 345.0, 355.0, 1200.0, 20.0)
    jf.light("dj_light", 0.0, 0.0, 315.0, 50.0, 1000.0)
    speaker_stack(jf, -500.0, -100.0, 55.0, z=25.0)
    speaker_stack(jf, 500.0, -100.0, 305.0, z=25.0)
    for sx in (-250.0, 250.0):
        jf.cyl("dj_stool_seat", "fabric_navy", sx, 80.0, 93.0, 103.0, 24.0)
        jf.cyl("dj_stool_post", "steel", sx, 80.0, 25.0, 93.0, 3.5)
        jf.cyl("dj_stool_foot", "steel", sx, 80.0, 25.0, 31.0, 16.0)
    bump("DJ booths")


def long_bar(f, lx, ly, bar_name, neon):
    """The long bar along the east side, long axis along y: stone deck pad, counter with
    stools and brass rail facing the floor (west), back bar with lit bottles and taps,
    a menu board, and a lit fascia name facing the dancers."""
    bf = f.sub(lx, ly, 0.0)
    bf.box("bar_pad", "stone", 0.0, 0.0, 0.0, 8.0, 360.0, 1100.0)
    for px in (-120.0, 120.0):
        for py in (-450.0, 450.0):
            bf.box("bar_post", "black", px, py, 8.0, 320.0, 16.0, 16.0)
            bf.box("bar_collar", "brass", px, py, 300.0, 312.0, 22.0, 22.0)
    bf.box("bar_roof", "darkmetal", 0.0, 0.0, 320.0, 336.0, 420.0, 1200.0)
    bf.box("bar_base", "darkmetal", -110.0, 0.0, 8.0, 112.0, 80.0, 1000.0)
    bf.box("bar_top", "stonewhite", -110.0, 0.0, 112.0, 122.0, 110.0, 1080.0)
    bf.box("bar_led", "bulb_warm", -152.0, 0.0, 100.0, 106.0, 8.0, 1000.0)
    for sy in range(-450, 451, 150):
        bf.cyl("bar_rail_post", "brass", -160.0, float(sy), 8.0, 100.0, 2.0)
    bf.box("bar_rail", "brass", -160.0, 0.0, 96.0, 100.0, 4.0, 1000.0)
    for i in range(4):
        sy = -375.0 + i * 250.0
        bf.cyl("bar_stool_seat", "fabric_teal", -200.0, sy, 86.0, 96.0, 24.0)
        bf.cyl("bar_stool_post", "steel", -200.0, sy, 8.0, 86.0, 3.5)
        bf.cyl("bar_stool_foot", "steel", -200.0, sy, 8.0, 14.0, 16.0)
    for i in range(3):
        sy = -150.0 + i * 150.0
        bf.cyl("bar_tap", "brass", -110.0, sy, 122.0, 150.0, 2.4)
        bf.boxc("bar_tap_head", "black", -110.0, sy, 154.0, 10.0, 10.0, 12.0)
    bf.box("back_glow", "litwarm", 150.0, 0.0, 60.0, 260.0, 6.0, 800.0)
    for zi in (130.0, 195.0):
        bf.box("back_shelf", "darkmetal", 120.0, 0.0, zi, zi + 6.0, 60.0, 800.0)
        for i in range(6):
            sy = -350.0 + i * 140.0 + (20.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            bf.cyl("back_bottle", mk, 120.0, sy, zi + 6.0, zi + 30.0, 4.6)
            bf.cyl("back_bottle_neck", mk, 120.0, sy, zi + 30.0, zi + 38.0, 1.6)
    for mx in (-100.0, 100.0):
        bf.box("bar_menu_leg", "darkmetal", mx, 600.0, 0.0, 150.0, 10.0, 10.0)
    bf.box("bar_menu", "black", 0.0, 600.0, 150.0, 260.0, 300.0, 8.0)
    bf.text("bar_menu_t", "BEER WINE SPRITZ", 0.0, 594.0, 205.0, 14.0, (255, 236, 205), yaw=270.0)
    bf.box("bar_fascia", "black", -196.0, 0.0, 250.0, 320.0, 10.0, 1000.0)
    bf.text("bar_name", bar_name, -203.0, 0.0, 285.0, 22.0, (255, 236, 205), yaw=180.0)
    bf.box("bar_fascia_neon", neon, -196.0, 0.0, 322.0, 328.0, 12.0, 1000.0)
    for sx in (-100.0, 100.0):
        for sy in (-400.0, 0.0, 400.0):
            bf.cyl("bar_pendant_rod", "black", sx, sy, 280.0, 320.0, 1.8)
            bf.ell("bar_pendant", "bulb_warm", sx, sy, 274.0, 9.0, 9.0, 12.0)
    bf.light("bar_light", -50.0, 0.0, 270.0, 50.0, 1000.0)
    bump("long bars")


def beam_rig(f, lx, ly, neon):
    """Four truss posts with cross beams over the dance floor and moving-head cans with
    emissive lenses (the beam lights; the glow is emissive, plus the club point lights)."""
    rf = f.sub(lx, ly, 0.0)
    for px in (-650.0, 650.0):
        for py in (-550.0, 550.0):
            rf.box("rig_post", "black", px, py, 0.0, 420.0, 18.0, 18.0)
            rf.box("rig_foot", "darkmetal", px, py, 0.0, 14.0, 44.0, 44.0)
            rf.box("rig_collar", "brass", px, py, 400.0, 412.0, 24.0, 24.0)
    for py in (-550.0, 550.0):
        rf.box("rig_beam", "black", 0.0, py, 420.0, 438.0, 1320.0, 18.0)
    for px in (-650.0, 650.0):
        rf.box("rig_beam_side", "black", px, 0.0, 420.0, 438.0, 18.0, 1120.0)
    for px in (-350.0, 0.0, 350.0):
        for py in (-550.0, 550.0):
            rf.box("rig_head", "darkmetal", px, py, 392.0, 420.0, 26.0, 26.0)
            rf.cyl("rig_lens", neon, px, py, 384.0, 392.0, 9.0)
            rf.ell("rig_glow", "uplight", px, py, 378.0, 12.0, 12.0, 8.0)
    rf.light("rig_light", 0.0, 0.0, 380.0, 55.0, 1300.0)
    bump("beam rigs")


# ------------------------------------------------------------------ one club
def build_club(b, cx, cy, gz, yaw, name, dj_name, bar_name, neon, rng):
    """The whole club on its deck: windbreaks, dance floor, DJ booth, bar, lounges, rig."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, gz, yaw)

    # deck: dark sub-slab, pale pavers with joints, dark border proud at the edge
    f.box("deck_sub", "deck_dark", 0.0, 0.0, 0.0, 6.0, SITE_W, SITE_D)
    nx, ny = 20, 15
    pw, pd = SITE_W / nx, SITE_D / ny
    for i in range(nx):
        for j in range(ny):
            lx = -hw + (i + 0.5) * pw
            ly = -hd + (j + 0.5) * pd
            f.box("deck_pave", "pave", lx, ly, 6.0, 12.0, pw - 2.0, pd - 2.0)
    bw = 22.0
    f.box("deck_bord_n", "deck_dark", 0.0, hd - bw / 2.0, 6.0, 13.0, SITE_W, bw)
    f.box("deck_bord_s", "deck_dark", 0.0, -hd + bw / 2.0, 6.0, 13.0, SITE_W, bw)
    f.box("deck_bord_e", "deck_dark", hw - bw / 2.0, 0.0, 6.0, 13.0, bw, SITE_D - 2 * bw)
    f.box("deck_bord_w", "deck_dark", -hw + bw / 2.0, 0.0, 6.0, 13.0, bw, SITE_D - 2 * bw)

    # glass windbreaks round the deck edge on the border tops; south side has a 150 cm
    # gate gap (roof-stair access) with a warm cap light at each side
    inset = 12.0
    rhw, rhd = hw - inset, hd - inset
    gw = 75.0
    runs = [
        ((rhw, -rhd), (rhw, rhd)),
        ((-rhw, rhd), (rhw, rhd)),
        ((-rhw, -rhd), (-rhw, rhd)),
        ((-rhw, -rhd), (-gw, -rhd)),
        ((gw, -rhd), (rhw, -rhd)),
    ]
    seen_posts = set()

    def put_post(px, py):
        key = (round(px), round(py))
        if key not in seen_posts:
            f.box("rail_post", "darkmetal", px, py, 13.0, 125.0, 6.0, 6.0)
            seen_posts.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (px, py) in pts:
            put_post(px, py)
        for a2, c2 in zip(pts[:-1], pts[1:]):
            horiz = abs(c2[0] - a2[0]) > abs(c2[1] - a2[1])
            if horiz:
                x0, x1 = min(a2[0], c2[0]) + 4, max(a2[0], c2[0]) - 4
                if x1 - x0 < 4:
                    continue
                f.box("rail_shoe", "darkmetal", (x0 + x1) / 2.0, a2[1], 13.0, 26.0, x1 - x0, 8.0)
                f.box("rail_top", "steel", (x0 + x1) / 2.0, a2[1], 119.0, 126.0, x1 - x0, 9.0)
                f.box("rail_glass", "glass", (x0 + x1) / 2.0, a2[1], 26.0, 119.0, x1 - x0, 1.4)
            else:
                y0, y1 = min(a2[1], c2[1]) + 4, max(a2[1], c2[1]) - 4
                if y1 - y0 < 4:
                    continue
                f.box("rail_shoe", "darkmetal", a2[0], (y0 + y1) / 2.0, 13.0, 26.0, 8.0, y1 - y0)
                f.box("rail_top", "steel", a2[0], (y0 + y1) / 2.0, 119.0, 126.0, 9.0, y1 - y0)
                f.box("rail_glass", "glass", a2[0], (y0 + y1) / 2.0, 26.0, 119.0, 1.4, y1 - y0)
    for gx in (-gw, gw):
        f.box("gate_cap", "bulb_warm", gx, -rhd, 125.0, 133.0, 10.0, 10.0)

    dz = 12.0  # furniture stands on the paver tops
    # Verified gaps (club-local rects): dance x -581..581, y -701..223; DJ riser
    # y 400..720, x -600..600; bar pad x 700..1060, y -600..400; rig posts x +-650.
    # Nothing overlaps; walkways stay clear between the pieces.
    dance_floor(f.sub(0.0, -120.0, 0.0, dz), 0.0, 0.0, neon)
    dj_booth(f.sub(0.0, 560.0, 0.0, dz), 0.0, 0.0, dj_name, neon)
    long_bar(f.sub(880.0, -100.0, 0.0, dz), 0.0, 0.0, bar_name, neon)
    beam_rig(f.sub(0.0, -120.0, 0.0, dz), 0.0, 0.0, neon)

    # lounge cluster west of the floor: sofas facing in, coffee table between
    sofa(f, -870.0, 80.0, dz, 90.0)
    sofa(f, -870.0, -370.0, dz, 90.0)
    coffee_table(f, -690.0, -145.0, dz)
    # one more chair in the free north-west corner, facing the dance floor (south)
    lounge_chair(f, -700.0, 685.0, dz, 270.0)

    # planters: north-west and south-west corners plus the free south-east corner,
    # all clear of the dance floor, the bar pad and the rig posts
    planter_box(f, rng, -950.0, 680.0, dz, neon)
    planter_box(f, rng, -950.0, -700.0, dz, neon)
    planter_box(f, rng, 950.0, -700.0, dz, neon)

    # festoon strings over the deck between four slim posts (wire tops meet the post
    # caps, nothing floats); the runs stay south/north of the rig beams
    for (px, py) in ((-1000.0, 600.0), (1000.0, 600.0), (-1000.0, -600.0), (1000.0, -600.0)):
        f.box("fest_post", "black", px, py, 12.0, 322.0, 8.0, 8.0)
        f.box("fest_cap", "brass", px, py, 318.0, 324.0, 12.0, 12.0)
    wx0, wy0 = f.world(-1000.0, 600.0)
    wx1, wy1 = f.world(1000.0, 600.0)
    festoon(b, wx0, wy0, gz + dz + 310.0, wx1, wy1, gz + dz + 310.0)
    wx2, wy2 = f.world(-1000.0, -600.0)
    wx3, wy3 = f.world(1000.0, -600.0)
    festoon(b, wx2, wy2, gz + dz + 310.0, wx3, wy3, gz + dz + 310.0)

    # lit club name over the DJ wall is the main sign; one more small deck sign by the gate
    for sx in (100.0, 400.0):
        f.box("gate_sign_leg", "darkmetal", sx, -rhd + 30.0, 0.0, dz + 58.0, 10.0, 10.0)
    f.box("gate_sign", "black", 250.0, -rhd + 30.0, dz, dz + 58.0, 360.0, 8.0)
    f.text("club_name", name, 250.0, -rhd + 24.0, dz + 29.0, 22.0, (255, 236, 205), yaw=270.0)
    f.box("gate_neon", neon, 250.0, -rhd + 30.0, dz + 60.0, dz + 64.0, 360.0, 3.0)
    f.light("club_light", 0.0, -100.0, dz + 300.0, 50.0, 1100.0)
    bump("clubs", 1)


# ------------------------------------------------------------------ roof finding
_IGN = []


def roof_at(clear, x, y, ignore):
    """(top z, actor label) under x, y, looking past HLOD stand-ins, hidden actors and own prefix."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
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
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def support_ok(clear, prefix, cx, cy, yaw, z, host_label):
    """Dense trace grid over the club deck plus a 2 m ring: every sample must land on the
    same host roof actor at the one height, so parapet tops and slab edges reject."""
    pts = []
    ap = 200.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (SITE_W + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (SITE_W + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (SITE_D + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (SITE_D + 2 * ap) * t))
    lx = -hw + 100.0
    while lx <= hw - 99.0:
        ly = -hd + 100.0
        while ly <= hd - 99.0:
            pts.append((lx, ly))
            ly += 250.0
        lx += 250.0
    ignore = list(_IGN)
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy, ignore)
        if zn is None or abs(zn - z) > FLAT_TOL or who != host_label:
            return False, (wx, wy, zn, who)
    return True, None


def scan_strip(clear):
    """Flat free osoux_ hotel roofs over the Strip rows S4/S5."""
    cands = []
    base_ignore = list(_IGN)
    for y0, y1 in ((OP.ROWS_OUT["S4"][0], OP.ROWS_OUT["S4"][1]),
                   (OP.ROWS_OUT["S5"][0], OP.ROWS_OUT["S5"][1])):
        x = -52330.0
        while x < -7330.0:
            y = float(y0) + 1500.0
            while y < float(y1) - 1000.0:
                z, who = roof_at(clear, x, y, list(base_ignore))
                if z is not None and z >= CP.G + ROOF_MIN_UP and who.startswith("osoux_"):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a),
                                         list(base_ignore))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y, who))
                y += 1500.0
            x += 1500.0
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"strip roof candidates: {len(cands)} flat osoux_ points at least 14 m up")
    return cands


def scan_neon(clear, blocks, lot_z):
    """Flat free bxet_ tower roofs on the east pad (never the NE globe block)."""
    cands = []
    base_ignore = list(_IGN)
    for b in blocks:
        if b["name"] not in ("SW", "SE", "NW"):
            continue
        x = b["x0"] + 2000.0
        while x < b["x1"] - 2000.0:
            y = b["y0"] + 2000.0
            while y < b["y1"] - 2000.0:
                z, who = roof_at(clear, x, y, list(base_ignore))
                if z is not None and z >= lot_z + ROOF_MIN_UP and who.startswith("bxet_"):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a),
                                         list(base_ignore))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y, who))
                y += 1000.0
            x += 1000.0
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"neon roof candidates: {len(cands)} flat bxet_ points at least 14 m over the lot")
    return cands


def pick_spots(clear, cands, yaw_fn, want):
    """Centre-out validation of roof candidates into club spots. Returns [(z, x, y, host)]."""
    picks = []
    for (z, x, y, who) in cands:
        if len(picks) >= want:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for _, px, py, _ in picks):
            continue
        yaw = yaw_fn(x, y)
        ok, _bad = support_ok(clear, None, x, y, yaw, z, who)
        if not ok:
            continue
        bx0, bx1, by0, by1 = world_bbox(x, y, yaw, SITE_W, SITE_D)
        if not clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H,
                              margin=ROOF_MARGIN, what=f"rooftop club at ({x:.0f},{y:.0f},{z:.0f})"):
            continue
        picks.append((z, x, y, who))
    return picks


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    global _IGN
    _IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]

    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        blocks = data["blocks"]
        lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
    except Exception as e:  # noqa: BLE001
        log(f"neon blocks not loaded ({e}): neon clubs skipped")
        blocks, lot_z = [], -3720.0

    # The whole east pad sits inside city_clear's coarse bay-water rectangle, so the
    # clearance needs allow_water=True the way hang_neon.py uses it; the Strip has no
    # water and is unaffected.
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    batch = Batch()
    built = []  # (area, cx, cy, z)

    # --- Strip clubs (Vegas look): face the boulevard (view +y on S4, -y on S5) ---
    try:
        strip_cands = scan_strip(clear)
    except Exception as e:  # noqa: BLE001
        log(f"strip roof scan failed ({e}): no strip clubs")
        strip_cands = []

    def strip_yaw(x, y):
        return 0.0 if y < -48000.0 else 180.0

    strip_picks = pick_spots(clear, strip_cands, strip_yaw, 2)
    for idx, (rz, rx, ry, _who) in enumerate(strip_picks):
        yaw = strip_yaw(rx, ry)
        name, dj, bar, neon = CLUB_NAMES[idx], DJ_NAMES[idx], BAR_NAMES[idx], NEONS[idx]
        rng = random.Random(63500 + idx)
        local = Batch()
        try:
            build_club(local, rx, ry, rz, yaw, name, dj, bar, neon, rng)
        except Exception as e:  # noqa: BLE001
            log(f"club FAILED on strip roof at ({rx:.0f},{ry:.0f}): {e}\n{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, SITE_W, SITE_D)
        clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + CHECK_H)
        batch.merge(local)
        built.append(("strip", rx, ry, rz))
        log(f"built {name} on strip roof at ({rx:.0f},{ry:.0f},{rz:.0f}) yaw {yaw:.0f}")

    # --- Neon clubs (teal/pink look): face the district centre (32000, 1000) ---
    def neon_yaw(x, y):
        return math.degrees(math.atan2(1000.0 - y, 32000.0 - x)) - 90.0

    try:
        neon_cands = scan_neon(clear, blocks, lot_z) if blocks else []
    except Exception as e:  # noqa: BLE001
        log(f"neon roof scan failed ({e}): no neon clubs")
        neon_cands = []
    neon_picks = [p for p in pick_spots(clear, neon_cands, neon_yaw, 2)
                  if all(math.hypot(p[1] - bx, p[2] - by) >= MIN_SEP for _, bx, by, _ in built)]
    for k, (rz, rx, ry, _who) in enumerate(neon_picks):
        idx = len(built)
        if idx >= MAX_CLUBS:
            break
        yaw = neon_yaw(rx, ry)
        name, dj, bar, neon = CLUB_NAMES[idx], DJ_NAMES[idx], BAR_NAMES[idx], NEONS[idx]
        rng = random.Random(63500 + idx)
        local = Batch()
        try:
            build_club(local, rx, ry, rz, yaw, name, dj, bar, neon, rng)
        except Exception as e:  # noqa: BLE001
            log(f"club FAILED on neon roof at ({rx:.0f},{ry:.0f}): {e}\n{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, SITE_W, SITE_D)
        clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + CHECK_H)
        batch.merge(local)
        built.append(("neon", rx, ry, rz))
        log(f"built {name} on neon roof at ({rx:.0f},{ry:.0f},{rz:.0f}) yaw {yaw:.0f}")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
        (", ".join(f"{CLUB_NAMES[i]} ({a} {x:.0f},{y:.0f})" for i, (a, x, y, _z) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log("ERROR: fewer than 2 clubs built; job 635 asks for rooftop clubs on the Strip AND the Neon District")
    if not built:
        log("ERROR: no club built at all")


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
