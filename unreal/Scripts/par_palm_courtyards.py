"""par_palm_courtyards: Miami-style palm courtyards inside the Strip and Uptown blocks (SWARM.md job 579).

SWARM.md job table, row 579, word for word:
"| 579 | `par_palm_courtyards` | Miami-style palm courtyards inside the Strip and Uptown blocks: a tiled
fountain, palms in planters, bistro tables, a cocktail window, pastel walls | `ppcx_`
| `City/Paradise/PalmCourtyards` |  | open |"

SWARM.md, "More utopia (573-592, Dec 13): add-only", the intro that governs this job, word for word:
"Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with beaches and
water parks (that the user can actually go on)... And everything beautiful!" Same rules as 550-569: additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, never inside another job's footprint, clear of every earlier hangout and paradise job's pieces. 573, 574 and
583 join the apartment pool decks from the amenity jobs and 553's lazy rivers without moving them; slides must be
rideable (a continuous tube with a walkable launch). 584 builds on the boulevards' pavements only, never the road.
581 goes on the lagoon side of the bay clear of every boat lane (bay_boats, water taxis 394). 588 goes on sand only.
Every RULES.md pass holds. No final pass."

What it builds (label prefix ppcx_, folder City/Paradise/PalmCourtyards; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to six walled palm courtyards, three in the Strip (district_plan.theme_blocks("strip")) and three in
  Uptown (theme_blocks("uptown")), at most one per block, on the first block interiors with room. Each
  courtyard is fully checked with city_clear.Clearance (which already sees every hangout and paradise job's
  pieces, Ryan's tower protection and the bay water, so a spot that is not clear is skipped and logged).
- A courtyard is a 36 x 26 m pastel-walled court: a paved terrace, sage walls with white caps and a south
  entry gate with a lit invented-name sign, a round tiled fountain (white rim, navy tile band, still water,
  jets and foam), four palms in square stone planters at the corners, four bistro table sets (round stone
  tops, black metal chairs facing their table, cream umbrellas), a cocktail window in the north wall with a
  stone counter, brass rail, lit bottle shelves and a lit bar name, flower beds along the side walls, string
  lights overhead, warm lanterns and two capped point lights. Repeated parts are instanced (one ISM actor
  per part). No people, no real brands, no brown furniture.

Run in the live editor (PC session only, after the Strip and Uptown districts 35/36 it sits between):
    py "Scripts/par_palm_courtyards.py"
Log: par_palm_courtyards.txt next to this script. Safe to re-run: it destroys every ppcx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything is
destroyed) and then rebuilds the same courtyards on the same blocks.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "ppcx_"
FOLDER = "City/Paradise/PalmCourtyards"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
EXT = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "white": [PLZ + "M_PLZ_White"],
    "sage": [SF + "M_SF_PlasterSage"],
    "navy": [SF + "M_SF_PlasterNavy"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "darkmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "M_SF_PaleStone"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "bark": [EXT + "M_Ext_PalmBark"],
    "barkring": [LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

COURT_NAMES = ["PALM COURT", "THE PINK PATIO", "CORAL COURT", "BISCAYNE COURT",
               "THE PALM ROOM", "SOUTH BEACH COURT"]
BAR_NAMES = ["PALM & LIME", "THE CORAL BAR", "BISCAYNE SOCIAL", "LITTLE HAVANA",
             "THE FLAMINGO", "CASA PALMA"]
SITE_W, SITE_D = 3600.0, 2600.0   # one walled courtyard, 36 x 26 m
MARGIN = 500.0                    # extra clear box round the walls (claim only)
FLAT_TOL = 300.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_COURTS = 6
MAX_LIGHTS = 12
WALL_H = 300.0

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


def _resolve(path):
    """Full /Game paths load as-is; bare names resolve under StreetLife."""
    if path.startswith("/Game/"):
        return path
    return LX + path


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, raw in enumerate(paths):
            path = _resolve(raw)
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
    log(f"materials: {len(M)} existing materials loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "lantern", "uplight", "water", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A courtyard builds into its own Batch, merged
    into the run batch only when the whole courtyard succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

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

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ small parts
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A Miami palm in a planter: a slim ringed trunk with a slight lean, a full crown of
    drooping fronds, an uplight lens at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "barkring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "barkring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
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
    bump("palms")


def planter_palm(f, rng, lx, ly, z0, h=800.0):
    """A square stone planter (plinth, body, lip, soil) with a palm in it."""
    s = 170.0
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 80.0, s, s)
    f.box("planter_lip", "palestone", lx, ly, z0 + 80.0, z0 + 90.0, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 82.0, z0 + 87.0, s - 6.0, s - 6.0)
    palm(f, rng, lx, ly, z0 + 87.0, h)
    bump("planter palms")


def bistro_set(f, rng, lx, ly, z0, umbrella=True, chairs=3):
    """A round stone cafe table with black metal chairs facing it and a cream umbrella over it."""
    f.cyl("cafe_top", "tabletop", lx, ly, z0 + 72.0, z0 + 76.0, 42.0)
    f.cyl("cafe_stem", "black", lx, ly, z0 + 6.0, z0 + 72.0, 3.5)
    f.cyl("cafe_foot", "black", lx, ly, z0 + 4.0, z0 + 8.0, 26.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 72.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 92.0, 4.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "darkmetal", dx, dy, 4.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "darkmetal", lx, ly, z0 + 76.0, z0 + 262.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(lx, ly, a, 78.0, 0.0)
            f.boxc("umb_panel", "umbrella", cx, cy, z0 + 244.0, 165.0, 230.0, 2.5, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "darkmetal", lx, ly, z0 + 256.0, z0 + 272.0, 4.0)
    bump("bistro sets")


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A low stone bed with clipped shrubs and white/red flower edges."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 36.0, width * 0.34, 32.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flowerwhite", x + 18.0, ly - width * 0.30, z0 + 50.0, 13.0, 11.0, 8.0)
        else:
            f.ell("bed_flower", "flowerred", x - 18.0, ly + width * 0.30, z0 + 50.0, 13.0, 11.0, 8.0)
    bump("flower beds")


# ------------------------------------------------------------------ courtyard pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The court's paved terrace: a stone body from below grade and a paver skin on top."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz) / 2.0, 2 * hw, 2 * hd, pz - foot)
    f.b.box("terrace_pave", "pave", cx, cy, pz + 3.0, 2 * hw, 2 * hd, 6.0)
    return pz + 6.0


BAR_GAP = 780.0                   # cocktail-window opening in the north wall (cm)


def build_walls_gate(f, cx, cy, pz, hw, hd, name, rng):
    """Pastel walls with white caps on three full sides; the south wall leaves a gate gap with
    pillars, a beam and the lit court name; the north wall leaves the cocktail-window gap."""
    wt, wh = 40.0, WALL_H
    for (mx, my, sx, sy) in ((cx - hw + wt / 2.0, cy, wt, 2 * hd),      # west full run
                             (cx + hw - wt / 2.0, cy, wt, 2 * hd)):     # east full run
        f.b.box("wall", "sage", mx, my, pz + wh / 2.0, sx, sy, wh)
        f.b.box("wall_cap", "white", mx, my, pz + wh + 4.0, sx + 8.0, sy + 8.0, 8.0)
    for gx0, gx1 in ((cx - hw, cx - 250.0), (cx + 250.0, cx + hw)):      # south wall round the gate
        gx = (gx0 + gx1) / 2.0
        f.b.box("wall", "sage", gx, cy - hd + wt / 2.0, pz + wh / 2.0, gx1 - gx0, wt)
        f.b.box("wall_cap", "white", gx, cy - hd + wt / 2.0, pz + wh + 4.0, gx1 - gx0, wt + 8.0, 8.0)
    for nx0, nx1 in ((cx - hw, cx - BAR_GAP / 2.0), (cx + BAR_GAP / 2.0, cx + hw)):  # north wall round the bar
        nx = (nx0 + nx1) / 2.0
        f.b.box("wall", "sage", nx, cy + hd - wt / 2.0, pz + wh / 2.0, nx1 - nx0, wt)
        f.b.box("wall_cap", "white", nx, cy + hd - wt / 2.0, pz + wh + 4.0, nx1 - nx0, wt + 8.0, 8.0)
    # navy tile wainscot on every court-side wall face (3 cm proud, 3 cm embedded: no coplanar faces)
    f.b.box("wainscot_w", "navy", cx - hw + wt, cy, pz + 45.0, 6.0, 2 * hd, 90.0)
    f.b.box("wainscot_e", "navy", cx + hw - wt, cy, pz + 45.0, 6.0, 2 * hd, 90.0)
    for gx0, gx1 in ((cx - hw, cx - 250.0), (cx + 250.0, cx + hw)):
        gx = (gx0 + gx1) / 2.0
        f.b.box("wainscot_s", "navy", gx, cy - hd + wt, pz + 45.0, gx1 - gx0, 6.0, 90.0)
    for nx0, nx1 in ((cx - hw, cx - BAR_GAP / 2.0), (cx + BAR_GAP / 2.0, cx + hw)):
        nx = (nx0 + nx1) / 2.0
        f.b.box("wainscot_n", "navy", nx, cy + hd - wt, pz + 45.0, nx1 - nx0, 6.0, 90.0)
    for gx in (cx - 250.0, cx + 250.0):
        f.b.box("gate_pillar", "white", gx, cy - hd + wt / 2.0, pz + wh / 2.0 + 40.0, 64.0, 64.0, wh + 80.0)
        f.b.box("gate_cap", "navy", gx, cy - hd + wt / 2.0, pz + wh + 84.0, 80.0, 80.0, 12.0)
        # lanterns stand on the pillar caps, never floating
        f.b.box("gate_lantern", "lantern", gx, cy - hd + wt / 2.0, pz + wh + 103.0, 16.0, 16.0, 26.0)
        f.b.box("gate_lantern_cap", "darkmetal", gx, cy - hd + wt / 2.0, pz + wh + 118.0, 20.0, 20.0, 4.0)
    f.b.box("gate_beam", "darkmetal", cx, cy - hd + wt / 2.0, pz + wh + 60.0, 564.0, 24.0, 24.0)
    f.b.box("gate_sign", "navy", cx, cy - hd + wt / 2.0, pz + wh - 20.0, 380.0, 12.0, 56.0)
    for hx in (cx - 150.0, cx + 150.0):      # hanger rods: beam down to the sign top
        f.b.box("gate_hanger", "darkmetal", hx, cy - hd + wt / 2.0, pz + wh + 18.0, 4.0, 4.0, 64.0)
    f.b.text("court_name", name, cx, cy - hd + wt / 2.0 - 8.0, pz + wh - 20.0, -90.0, 26.0, (255, 244, 224))
    # threshold slab butts the terrace edge (no overlap, no flicker)
    f.b.box("gate_step", "palestone", cx, cy - hd - 60.0, pz + 2.0, 500.0, 120.0, 6.0)
    bump("gates")


def build_fountain(f, rng, cx, cy, pz):
    """The tiled court fountain: a round white basin with a navy tile band, dark floor, still
    water, a centre column with an upper bowl, a falling sheet, jets and foam."""
    r = 380.0
    ff = Frame(f.b, cx, cy, pz, 0.0)
    n = 24
    for k in range(n):
        a = k * 360.0 / n
        bx = math.cos(math.radians(a)) * r
        by = math.sin(math.radians(a)) * r
        seg = 2 * math.pi * r / n
        ff.boxc("basin_wall", "white", bx, by, 30.0, seg + 4.0, 60.0, 60.0, yaw=a + 90.0)
        # navy tile band proud of the basin's inner face (inner face at r - 30)
        ff.boxc("basin_tile", "navy", bx * (r - 28.0) / r, by * (r - 28.0) / r, 30.0,
                seg + 2.0, 10.0, 34.0, yaw=a + 90.0)
    ff.cyl("basin_floor", "stonedark", 0.0, 0.0, 2.0, 8.0, r - 30.0)
    ff.cyl("basin_water", "water", 0.0, 0.0, 10.0, 16.0, r - 40.0)
    ff.cyl("fount_column", "white", 0.0, 0.0, 16.0, 150.0, 46.0)
    ff.cyl("fount_bowl", "white", 0.0, 0.0, 150.0, 168.0, 150.0)
    ff.cyl("fount_bowl_water", "water", 0.0, 0.0, 168.0, 172.0, 132.0)
    ff.cyl("fount_sheet", "water", 0.0, 0.0, 20.0, 150.0, 140.0)
    ff.box("fount_streak", "jet", 60.0, 0.0, 60.0, 150.0, 3.0, 60.0)
    ff.box("fount_streak", "jet", -60.0, 0.0, 60.0, 150.0, 3.0, 60.0)
    for k in range(5):
        a = k * 360.0 / 5 + 18.0
        jx = math.cos(math.radians(a)) * (r - 110.0)
        jy = math.sin(math.radians(a)) * (r - 110.0)
        ff.cyl("fount_jet", "jet", jx, jy, 18.0, 90.0, 5.0)
        ff.ell("fount_foam", "foam", jx, jy, 24.0, 16.0, 16.0, 5.0, yaw=a)
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(60.0, r - 70.0)
        ff.ell("basin_foam", "foam", math.cos(a) * rr, math.sin(a) * rr, 20.0,
               rng.uniform(8.0, 16.0), rng.uniform(8.0, 14.0), 3.0, yaw=a)
    ff.light("fountain_glow", 0.0, 0.0, 220.0, 260.0, 900.0, (190, 225, 255))
    bump("fountains")


def build_cocktail_window(f, rng, cx, cy, pz, hd, bar_name):
    """The cocktail window in the north wall's gap: navy jambs, a sage header over the opening,
    a stone counter projecting into the court with a brass foot rail and stools, a navy bar
    cabinet filling the gap with lit bottle shelves, and the lit bar name over it."""
    wy = cy + hd - 20.0
    # jambs stand slightly proud of the wall faces (44 vs 40 cm) so nothing is coplanar
    for jx in (cx - BAR_GAP / 2.0 - 20.0, cx + BAR_GAP / 2.0 + 20.0):
        f.b.box("bar_jamb", "navy", jx, wy, pz + 150.0, 80.0, 44.0, WALL_H)
    f.b.box("bar_header", "sage", cx, wy, pz + 245.0, BAR_GAP + 120.0, 44.0, 110.0)
    f.b.box("bar_sill", "palestone", cx, wy - 10.0, pz + 108.0, BAR_GAP - 60.0, 70.0, 12.0)
    # counter projecting into the court, clear of the wall faces
    f.b.box("bar_body", "white", cx, wy - 160.0, pz + 55.0, 640.0, 90.0, 110.0)
    f.b.box("bar_top", "palestone", cx, wy - 160.0, pz + 112.0, 680.0, 110.0, 10.0)
    f.b.box("bar_rail", "brass", cx, wy - 105.0, pz + 30.0, 600.0, 6.0, 6.0)
    for sx in (cx - 200.0, cx, cx + 200.0):       # counter stools facing the window
        # NOTE: Batch.cyl takes a centre height and a full length (not bottom/top)
        f.b.cyl("bar_stool_seat", "darkmetal", sx, wy - 280.0, pz + 66.0, 8.0, 22.0)
        f.b.cyl("bar_stool_pole", "black", sx, wy - 280.0, pz + 34.0, 56.0, 3.0)
        f.b.cyl("bar_stool_base", "black", sx, wy - 280.0, pz + 8.0, 8.0, 20.0)
    # bar cabinet closing the gap: navy front and sides, shelves with lit bottles facing the court
    f.b.box("bar_cabinet", "navy", cx, wy + 10.0, pz + 95.0, 620.0, 44.0, 190.0)
    for k in range(2):
        sz = pz + 70.0 + k * 60.0
        f.b.box("bar_shelf", "glass", cx, wy - 16.0, sz, 600.0, 30.0, 4.0)
        f.b.box("bar_glow", "shelfglow", cx, wy - 16.0, sz + 3.5, 590.0, 22.0, 3.0)
        for j in range(8):
            bx = cx - 262.0 + j * 75.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(18.0, 28.0)
            # NOTE: Batch.cyl takes a centre height and a full length: the bottle stands on the shelf top
            f.b.cyl("bar_bottle", rng.choice(("bottle", "bottle", "glass", "glow")), bx, wy - 16.0,
                    sz + 2.0 + bh / 2.0, bh, rng.uniform(3.2, 4.4))
    f.b.cyl("bar_candle", "lantern", cx - 220.0, wy - 160.0, pz + 117.0, 12.0, 4.5)
    f.b.cyl("bar_candle", "lantern", cx + 220.0, wy - 160.0, pz + 117.0, 12.0, 4.5)
    f.b.box("bar_sign", "navy", cx, wy - 24.0, pz + 245.0, 560.0, 10.0, 52.0)
    f.b.text("bar_name", bar_name, cx, wy - 30.0, pz + 245.0, -90.0, 24.0, (255, 244, 224))
    f.b.light("bar_light", cx, wy - 160.0, pz + 260.0, 300.0, 900.0, (255, 205, 150))
    bump("cocktail windows")


def build_string_lights(f, cx, cy, pz, hw, hd):
    """Three string-light runs across the court: a thin dark wire and warm bulbs sagging below it."""
    for ly in (-hd + 550.0, 0.0, hd - 550.0):
        y = cy + ly
        f.b.box("wire", "darkmetal", cx, y, pz + 430.0, 2 * hw - 120.0, 2.0, 2.0)
        x = cx - hw + 120.0
        while x <= cx + hw - 100.0:
            sag = 26.0 * math.sin(math.pi * (x - (cx - hw + 60.0)) / (2 * hw - 120.0))
            f.b.ell("string_bulb", "bulb", x, y, pz + 424.0 - sag, 4.5, 4.5, 6.0)
            bump("string bulbs")
            x += 95.0
    bump("string runs", 3)


def build_court(b, rng, cx, cy, pz, court_name, bar_name):
    """Queue one full courtyard into local Batch b. Raises on any internal error."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, 0.0, 0.0, 0.0)
    pz_top = build_platform(f, cx, cy, pz, FOOT[0], hw, hd)
    build_walls_gate(f, cx, cy, pz_top, hw, hd, court_name, rng)
    build_fountain(f, rng, cx, cy, pz_top)
    build_cocktail_window(f, rng, cx, cy, pz_top, hd, bar_name)
    for (px, py) in ((-hw + 400.0, -hd + 350.0), (hw - 400.0, -hd + 350.0),
                     (-hw + 400.0, hd - 350.0), (hw - 400.0, hd - 350.0)):
        planter_palm(f, rng, cx + px, cy + py, pz_top, rng.uniform(750.0, 880.0))
    bistro_set(f, rng, cx - 1000.0, cy - 620.0, pz_top, umbrella=True)
    bistro_set(f, rng, cx + 1000.0, cy - 620.0, pz_top, umbrella=False)
    bistro_set(f, rng, cx - 1000.0, cy + 620.0, pz_top, umbrella=False)
    bistro_set(f, rng, cx + 1000.0, cy + 620.0, pz_top, umbrella=True)
    flower_bed(f, rng, cx - hw + 220.0, cy, pz_top, 200.0, 1500.0)
    flower_bed(f, rng, cx + hw - 220.0, cy, pz_top, 200.0, 1500.0)
    build_string_lights(f, cx, cy, pz_top, hw, hd)
    for lx in (-hw + 500.0, hw - 500.0):   # lanterns mounted on the north wall's court face
        f.b.box("wall_lantern", "lantern", cx + lx, cy + hd - 46.0, pz_top + 200.0, 14.0, 14.0, 24.0)
        f.b.box("wall_lantern_cap", "darkmetal", cx + lx, cy + hd - 46.0, pz_top + 214.0, 18.0, 18.0, 4.0)


FOOT = [0.0]  # terrace footing z, set per site (module-level so build_court stays small)


# ------------------------------------------------------------------ one courtyard on one block
def try_block(b, clear, block, district, court_name, bar_name, rng):
    """Try block interiors as a courtyard site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + MARGIN, hd + MARGIN
    cands = [((x0 + x1) / 2.0, (y0 + y1) / 2.0)]
    for ox in (-1200.0, 1200.0):
        for oy in (-900.0, 900.0):
            cands.append(((x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy))
    for (cx, cy) in cands:
        if not (x0 + 2000.0 <= cx - gx and cx + gx <= x1 - 2000.0
                and y0 + 2000.0 <= cy - gd and cy + gd <= y1 - 2000.0):
            continue  # keep 20 m to the block line: streets, sidewalks and lamps stay clear
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
               (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
        zs = []
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                break
            zs.append(z)
        if len(zs) != len(pts):
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 100.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1600.0,
                              what=f"palm courtyard {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        FOOT[0] = foot
        try:
            build_court(local, rng, cx, cy, gz, court_name, bar_name)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"courtyard FAILED on {block} ({district}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1600.0)
        b.merge(local)
        log(f"built {court_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {gz:.0f})")
        return (cx, cy)
    log(f"skip {block} ({district}): no interior spot with room for a courtyard")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district, theme in (("south", "strip"), ("north", "uptown")):
        want = MAX_COURTS // 2
        try:
            blocks = DP.theme_blocks(theme)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        have = 0
        for block in sorted(blocks, key=OP.seed):
            if have >= want or len(built) >= MAX_COURTS:
                break
            rng = random.Random(OP.seed("ppcx-" + block))
            court_name = COURT_NAMES[len(built) % len(COURT_NAMES)]
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            at = try_block(batch, clear, block, district, court_name, bar_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                have += 1
        if not have:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a courtyard")
        else:
            log(f"{district}: {have} courtyard(s) placed")

    batch.flush()
    log(f"courtyards built: {len(built)}/{MAX_COURTS} " +
        (", ".join(f"{COURT_NAMES[i % len(COURT_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} courtyard(s) built; job 579 asks for palm courtyards inside "
            "the Strip and Uptown blocks (every block was tried; see the skip lines above)")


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
