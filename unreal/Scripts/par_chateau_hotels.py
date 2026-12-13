"""par_chateau_hotels: Chateau-style boutique hotels on the estates' edge (job 712).

SWARM.md job row 712, word for word:
"| 712 | `par_chateau_hotels` | Chateau-style boutique hotels on the estates' edge: a stone house with a courtyard pool, a terrace restaurant, clipped gardens | `pchtx_` | `City/Paradise/ChateauHotels` |  | open |"

Governing text (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"): 697-716 are
add-only hangouts with the same rules as 650-669: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. Every RULES.md pass holds. No final pass.

What it builds (label prefix pchtx_, folder City/Paradise/ChateauHotels; existing materials and
kit meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three chateau hotels on the edge blocks of the estates district (H-K x N8-N9, outer
  edge first: K-N9, K-N8, then the N9 row, then the rest), one per block, each on a clear,
  flat, dry site of about 52 x 36 m traced at run time (Edge 15 m keep respected).
- Each hotel: a stone chateau house (a three-storey central corps with quoins, tall warm-lit
  French windows with black shutters, a columned portico with a pediment, a balustraded
  balcony, slate mansard roofs with dormers and chimneys, and two two-storey side wings), a
  gravel forecourt with a central stone fountain, iron entry gates between lantern piers with
  a lit name sign, a rear courtyard pool (stone coping, steps, loungers, parasols), a
  pergola-covered terrace restaurant with dining sets and a serving counter, and clipped
  gardens (hedged parterre beds with flowers, topiary cones and balls, benches, iron lamp
  posts, festoon lights). Repeated parts are instanced (one ISM actor per part); lights cast
  no shadows. No people, no real brands, invented French-style names only.

Run in the live editor (PC session only, after the ring 3 estates district it borders):
    py "Scripts/par_chateau_hotels.py"
Log: par_chateau_hotels.txt next to this script. Safe to re-run: it destroys every pchtx_ actor first.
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

P = "pchtx_"
FOLDER = "City/Paradise/ChateauHotels"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
V2 = "/Game/Floors89/V2/"
FURN = "/Game/Furniture/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [SF + "M_SF_Stone", PLZ + "M_PLZ_Stone"],
    "limestone": [RB + "M_RBT_Limestone", SF + "M_SF_PaleStone"],
    "pale": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "slate": [SF + "M_SF_BlackStone", SH + "M_CAF_Roof"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "gravel": [RB + "M_RB_Pavers", RB + "M_RB_PathGranite"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "ceiling": [RB + "M_RBT_Render", PLZ + "M_PLZ_White"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_WarmStrip"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [LX + "M_Lifex_LeafB", PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
}

REAL = {
    "palm": ("/Game/Exterior/Props/SM_ext_palm", ["leaf"]),
    "shrub": ("/Game/Exterior/Props/SM_ext_shrub", ["shrub"]),
    "round_planter": (LX + "SM_Lifex_RoundPlanter", ["planter"]),
    "leaf_a": (LX + "SM_Lifex_LeafA", ["leaf"]),
    "leaf_b": (LX + "SM_Lifex_LeafB", ["leaf2"]),
    "bench_seat": (PD + "SM_ParkX_SlatSeat", ["dark_metal"]),
    "bench_back": (PD + "SM_ParkX_SlatBack", ["dark_metal"]),
    "bench_bar": (PD + "SM_ParkX_Bar", ["black"]),
    "pendant": (V2 + "SM_F89V2_globe_pendant", ["glass", "bulb_warm"]),
    "stool": (V2 + "SM_F89V2_stool_drum", ["dark_metal", "black"]),
    "chair": (FURN + "kt_furn_chair_guest/kt_furn_chair_guest/StaticMeshes/kt_furn_chair_guest",
              ["dark_metal", "fabric_navy"]),
    "bin": (FURN + "kt_furn_bin_waste/kt_furn_bin_waste/StaticMeshes/kt_furn_bin_waste",
            ["dark_metal", "black"]),
}
TEXT_MAT = SF + "M_SF_Text"

HOTEL_NAMES = ["Chateau Clairval", "Maison Belle Rive", "Chateau Hautverre",
               "Villa Clairbois", "Chateau Fondcombe", "Maison Hautevue"]
HOTEL_STEMS = ["Clairval", "Belle Rive", "Hautverre", "Clairbois", "Fondcombe",
               "Hautevue", "Beaulieu", "Clairmont", "Valombre", "Rochefort"]
HOTEL_TAILS = ["Chateau", "Maison", "Villa", "Domaine"]

EDGE_BLOCKS = ["K-N9", "K-N8", "J-N9", "I-N9", "H-N9", "J-N8", "I-N8", "H-N8"]
SITE_W, SITE_D = 5200.0, 3600.0
FLAT_TOL = 400.0
WATER_TOL = 5.0
MAX_HOTELS = 3
MAX_LIGHTS = 24

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
MESH = {}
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
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    M["text"] = unreal.load_asset(TEXT_MAT)
    for key, (path, mat_keys) in sorted(REAL.items()):
        for mk in mat_keys:
            if mk not in MATS:
                raise KeyError(f"pass mesh {key} names material key {mk!r}, which is not in MATS")
        if not eal.does_asset_exist(path):
            log(f"pass mesh {key} ({path}) is missing: the engine-shape fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"pass mesh {key} ({path}) did not load: the engine-shape fallback is used")
            continue
        try:
            bb = sm.get_bounding_box()
            MESH[key] = {"sm": sm, "mats": mat_keys,
                         "bounds": ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                    ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                     (bb.max.z + bb.min.z) / 2.0))}
        except Exception as e:  # noqa: BLE001
            log(f"pass mesh {key}: bounds not read ({e}); the engine-shape fallback is used")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present; "
        f"{len(MESH)} of {len(REAL)} pass meshes loaded")


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"{self.rng.choice(HOTEL_TAILS)} {self.rng.choice(self.stems)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh and its material list (an ISM component).
    The label is set first, so a failure below still leaves a pchtx_ actor that the next run cleans."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    for i, mat in enumerate(mats):
        if mat is None:
            continue
        try:
            comp.set_material(i, mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: material slot {i} not set ({e})")
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for mat in mats:
        base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "water")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A hotel builds into its own Batch, merged only
    when the whole hotel succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mks, t):
        for mk in mks:
            if mk not in MATS:
                raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, tuple(mks)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, [mk], xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, label, mk, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        """A world-space piece from z0 to z1 (the frame-style call, no centre to work out)."""
        self.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, [mk], xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, [mk], xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A real kit mesh (key in REAL); mats come from MESH[key]['mats']."""
        if key not in MESH:
            return False
        self._put(label, key, MESH[key]["mats"], xform(x, y, z, yaw, pitch, roll, sx, sy, sz))
        return True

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
        for (label, mesh, mks), ts in sorted(self.q.items()):
            shadow = not any(w in mks[0] for w in NO_SHADOW)
            tag = f"{SEQ['ism']:03d}"
            SEQ["ism"] += 1
            if mesh in MESH:
                mats = [M.get(mk) for mk in mks]
                ism_actor(f"{label}_{mesh}_{tag}", MESH[mesh]["sm"], mats, ts, shadow)
            else:
                ism_actor(f"{label}_{mks[0]}_{mesh.rsplit('/', 1)[-1]}_{tag}", mesh, [M[mks[0]]], ts, shadow)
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
        c.set_editor_property("text_material", M.get("text") or unreal.load_asset(TEXT_MAT))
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, sx=1.0, sy=None, sz=None, yaw=0.0, hang=False):
        """A real mesh standing on z (or hanging from z, its top), centred on lx, ly.
        sx is a uniform scale unless sy/sz are given; the mesh bounds set the rest."""
        m = MESH.get(key)
        if m is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        (bx, by, bz), (cx, cy, cz) = m["bounds"]
        x, y = self.world(lx, ly)
        zz = z - (cz + bz / 2.0) * sz if hang else z - (cz - bz / 2.0) * sz
        return self.b.mesh(label, key, x - cx * sx, y - cy * sy, zz, sx, sy, sz, self.yaw + yaw)

    def mesh_h(self, label, key, lx, ly, z, height, yaw=0.0, hang=False):
        """A real mesh scaled to a height in cm (its own aspect kept), standing on z or hanging from it."""
        m = MESH.get(key)
        if m is None:
            return False
        bz = m["bounds"][0][2]
        if bz < 1.0:
            return False
        return self.mesh(label, key, lx, ly, z, height / bz, yaw=yaw, hang=hang)

    def mesh_d(self, label, key, lx, ly, z, diameter, yaw=0.0):
        """A real mesh scaled to a footprint diameter in cm, standing on z."""
        m = MESH.get(key)
        if m is None:
            return False
        bx = m["bounds"][0][0]
        if bx < 1.0:
            return False
        return self.mesh(label, key, lx, ly, z, diameter / bx, yaw=yaw)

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
def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A dining parasol: a black pole, a shallow fabric dome with a rim and a valance,
    a brass hub and finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.5)
    zt = z0 + h
    f.ell("par_canopy", mk, lx, ly, zt - 18.0, 100.0, 100.0, 18.0)
    f.cyl("par_rim", mk, lx, ly, zt - 24.0, zt - 20.0, 100.0)
    f.cyl("par_valance", mk, lx, ly, zt - 40.0, zt - 24.0, 96.0)
    f.cyl("par_hub", "brass", lx, ly, zt - 4.0, zt + 3.0, 4.0)
    f.cyl("par_finial", "brass", lx, ly, zt + 3.0, zt + 12.0, 2.5)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers (the real
    lathe-turned planter and a real shrub when the kit has them)."""
    if not f.mesh_d("pl_body", "round_planter", lx, ly, z0, 96.0):
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
        f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
        soil_z = z0 + 72.0
    else:
        soil_z = z0 + 38.0
        f.cyl("pl_soil", "soil", lx, ly, soil_z, soil_z + 2.0, 40.0)
        if not f.mesh_h("pl_shrub", "shrub", lx, ly, soil_z + 2.0, 64.0):
            f.ell("pl_shrub", "shrub", lx, ly, soil_z + 30.0, 34.0, 34.0, 26.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              soil_z + 7.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin (the real kit bin when it loads)."""
    if f.mesh_h("bin_real", "bin", lx, ly, z0, 96.0):
        bump("bins")
        return
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def lamp_post(f, lx, ly, z0, h=340.0):
    """A black iron lamp post with a lantern head and a warm glowing pane."""
    f.box("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 10.0, 30.0, 30.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 10.0, z0 + h - 50.0, 5.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 60.0, z0 + h - 52.0, 7.0)
    # the lantern head: a bottom plate, four corner posts, the glowing core between
    # them, and a cap with a finial
    f.box("lamp_head_bot", "black", lx, ly, z0 + h - 50.0, z0 + h - 44.0, 30.0, 30.0)
    for ox in (-11.0, 11.0):
        for oy in (-11.0, 11.0):
            f.box("lamp_head_post", "black", lx + ox, ly + oy, z0 + h - 44.0, z0 + h - 12.0,
                  5.0, 5.0)
    f.box("lamp_pane", "bulb_warm", lx, ly, z0 + h - 44.0, z0 + h - 12.0, 18.0, 18.0)
    f.box("lamp_cap", "black", lx, ly, z0 + h - 6.0, z0 + h, 36.0, 36.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h, z0 + h + 8.0, 2.5)
    bump("lamp posts")


def bench(f, lx, ly, z0, yaw=0.0):
    """A garden bench: real slat seat and back on black steel bars (boxes if the kit is missing)."""
    bf = f.sub(lx, ly, yaw, z0)
    if "bench_seat" in MESH:
        for i, dy in enumerate((-17.0, 0.0, 17.0)):
            bf.mesh("bench_seat", "bench_seat", 0.0, dy, 44.0 + i * 0.1, 1.0, yaw=90.0)
        for i, dz in enumerate((62.0, 74.0)):
            bf.mesh("bench_back", "bench_back", -16.0, 0.0, dz, 1.0, yaw=90.0)
        for sx in (-70.0, 70.0):
            bf.box("bench_leg", "black", sx, 0.0, -2.0, 44.0, 8.0, 34.0)
            bf.box("bench_arm", "black", sx, 0.0, 44.0, 48.0, 6.0, 40.0)
    else:
        for i, dy in enumerate((-17.0, 0.0, 17.0)):
            bf.box("bench_seat", "dark_metal", 0.0, dy, 40.0 + i * 0.1, 180.0, 14.0, 4.0)
        for sx in (-70.0, 70.0):
            bf.box("bench_leg", "black", sx, 0.0, -2.0, 44.0, 8.0, 34.0)
    bump("benches")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def dining_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A round dining table for four: a pale-stone top on a brass collar and a cast pedestal,
    four chairs facing the table (the real guest chair when it loads), candles and glasses."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("din_foot", "black", 0.0, 0.0, -2.0, 3.0, 31.0)
    tf.cyl("din_stem", "black", 0.0, 0.0, 3.0, 64.0, 6.5)
    tf.cyl("din_collar", "brass", 0.0, 0.0, 58.0, 66.0, 9.0)
    tf.cyl("din_top", "pale", 0.0, 0.0, 66.0, 71.0, 62.0)
    tf.cyl("din_edge", "brass", 0.0, 0.0, 64.0, 66.0, 63.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        px, py = rel(0.0, 0.0, a, 112.0, 0.0)
        if not tf.mesh_h("din_chair", "chair", px, py, 0.0, 96.0, yaw=a + 180.0):
            tf.boxc("din_seat", "dark_metal", px, py, 45.0, 46.0, 46.0, 5.0, yaw=a)
            bx, by = rel(px, py, a, 20.0, 0.0)
            tf.boxc("din_back", "dark_metal", bx, by, 82.0, 5.0, 46.0, 55.0, yaw=a)
            for sx in (-18.0, 18.0):
                lx2, ly2 = rel(px, py, a + 90.0, 0.0, sx)
                tf.box("din_leg", "black", lx2, ly2, -2.0, 45.0, 4.0, 4.0)
    for i in range(3):
        a = i * 120.0
        gx, gy = rel(0.0, 0.0, a, 30.0, 0.0)
        tf.cyl("din_glass", "glass", gx, gy, 71.0, 82.0, 3.2)
        tf.cyl("din_glass_foot", "glass", gx, gy, 71.0, 72.0, 5.0)
    tf.cyl("din_candle", "candle", 10.0, -8.0, 71.0, 84.0, 3.0)
    tf.ell("din_flame", "bulb_warm", 10.0, -8.0, 87.0, 2.0, 2.0, 3.0)
    if umbrella:
        parasol(tf, 0.0, 0.0, 71.0, h=245.0,
                mk=rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")))
    bump("dining sets")


def lounger(f, lx, ly, z0, yaw=0.0):
    """A poolside lounger: a black frame, a cream pad in two tilted sections, a towel roll."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lou_rail_l", "dark_metal", 0.0, -28.0, 18.0, 24.0, 190.0, 5.0)
    lf.box("lou_rail_r", "dark_metal", 0.0, 28.0, 18.0, 24.0, 190.0, 5.0)
    for sx in (-80.0, 80.0):
        lf.box("lou_leg", "black", sx, 0.0, -2.0, 20.0, 6.0, 56.0)
    lf.box("lou_pad", "fabric_cream", -25.0, 0.0, 24.0, 32.0, 140.0, 56.0)
    lf.boxc("lou_back", "fabric_cream", 72.0, 0.0, 50.0, 14.0, 56.0, 52.0, roll=28.0)
    lf.cyl("lou_roll", "fabric_sage", -70.0, 0.0, 32.0, 38.0, 12.0)
    bump("loungers")


def hedge_run(f, lx, ly, z0, length, yaw=0.0, h=55.0, w=45.0):
    """A clipped hedge run: a dark soil bed, a leafy clipped box with a paler top sheen."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_bed", "soil", 0.0, 0.0, -4.0, 2.0, length, w + 16.0)
    hf.box("hedge_body", "shrub", 0.0, 0.0, 2.0, 2.0 + h, length, w)
    hf.box("hedge_top", "leaf2", 0.0, 0.0, 2.0 + h, 4.0 + h, length - 4.0, w - 4.0)
    bump("hedge runs")


def topiary(f, lx, ly, z0, kind="cone", h=170.0):
    """A clipped topiary in a square stone pot: a cone or a ball on a short clear stem."""
    f.box("top_pot", "stone", lx, ly, z0 - 2.0, z0 + 46.0, 64.0, 64.0)
    f.box("top_pot_lip", "stone_white", lx, ly, z0 + 46.0, z0 + 52.0, 70.0, 70.0)
    f.cyl("top_soil", "soil", lx, ly, z0 + 52.0, z0 + 54.0, 26.0)
    if kind == "ball":
        f.cyl("top_stem", "shrub", lx, ly, z0 + 54.0, z0 + 54.0 + h * 0.35, 5.0)
        f.ell("top_ball", "shrub", lx, ly, z0 + 54.0 + h * 0.35 + h * 0.28, h * 0.30, h * 0.30,
              h * 0.28)
    else:
        f.cyl("top_stem", "shrub", lx, ly, z0 + 54.0, z0 + 54.0 + h * 0.15, 5.0)
        f.cyl("top_cone", "shrub", lx, ly, z0 + 54.0 + h * 0.15, z0 + 54.0 + h, h * 0.30)
        f.ell("top_tip", "leaf2", lx, ly, z0 + 54.0 + h + 4.0, 8.0, 8.0, 10.0)
    bump("topiary")


def fountain(f, lx, ly, z0, r=240.0):
    """A round stone courtyard fountain: a plinth, a ring wall with pale coping, open water,
    a central pedestal with a scrolled bowl and a finial, and a shimmer disc on the water."""
    f.cyl("fou_plinth", "stone", lx, ly, z0 - 4.0, z0 + 10.0, r + 30.0)
    # the basin wall is 24 arc segments butted into a ring (never a solid over the water)
    for k in range(24):
        a = k * 15.0
        segx, segy = rel(lx, ly, a, r - 18.0, 0.0)
        f.box("fou_wall", "stone", segx, segy, z0 + 10.0, z0 + 78.0, 62.0, 46.0, yaw=a)
    f.cyl("fou_core", "stone", lx, ly, z0 + 10.0, z0 + 40.0, r - 36.0)
    f.cyl("fou_water", "water", lx, ly, z0 + 40.0, z0 + 46.0, r - 38.0)
    # coping: 24 arc segments butted into a ring (never a slab over the water)
    for k in range(24):
        a = k * 15.0
        segx, segy = rel(lx, ly, a, r - 18.0, 0.0)
        f.boxc("fou_coping", "stone_white", segx, segy, z0 + 82.0, 62.0, 46.0, 8.0, yaw=a)
    f.cyl("fou_ped", "stone", lx, ly, z0 + 40.0, z0 + 150.0, 30.0)
    f.cyl("fou_bowl", "stone_white", lx, ly, z0 + 150.0, z0 + 168.0, 90.0)
    f.cyl("fou_bowl_water", "water", lx, ly, z0 + 164.0, z0 + 168.0, 78.0)
    f.cyl("fou_col", "stone", lx, ly, z0 + 168.0, z0 + 220.0, 12.0)
    f.ell("fou_finial", "stone_white", lx, ly, z0 + 228.0, 14.0, 14.0, 18.0)
    bump("fountains")


# ------------------------------------------------------------------ the chateau house
def french_window(f, lx, z0, width=150.0, height=260.0, sill=60.0):
    """A tall French window on a wall face running along x at local ly=zface: a limestone
    surround (sides, lintel, sill), warm glass set 4 cm behind the face, a black mullion
    cross, and black shutters folded back on both sides. No face is coplanar with the wall."""
    zface = -600.0  # the wall face this window dresses (front of the corps), set by caller
    _face = zface
    f.box("win_sur_l", "limestone", lx - width / 2.0 - 14.0, _face, z0 + sill - 6.0,
          z0 + sill + height + 20.0, 28.0, 10.0)
    f.box("win_sur_r", "limestone", lx + width / 2.0 + 14.0, _face, z0 + sill - 6.0,
          z0 + sill + height + 20.0, 28.0, 10.0)
    f.box("win_lintel", "limestone", lx, _face, z0 + sill + height + 6.0, z0 + sill + height + 26.0,
          width + 56.0, 12.0)
    f.box("win_sill", "stone_white", lx, _face - 2.0, z0 + sill - 14.0, z0 + sill, width + 44.0, 20.0)
    f.box("win_glass", "warm_glass", lx, _face - 4.0, z0 + sill, z0 + sill + height, width, 3.0)
    f.box("win_mull_v", "black", lx, _face - 2.5, z0 + sill, z0 + sill + height, 6.0, 4.0)
    f.box("win_mull_h", "black", lx, _face - 2.5, z0 + sill + height * 0.55,
          z0 + sill + height * 0.55 + 6.0, width, 4.0)
    for sx in (-1.0, 1.0):
        f.box("win_shut", "black", lx + sx * (width / 2.0 + 62.0), _face + 1.0, z0 + sill - 4.0,
              z0 + sill + height + 4.0, 76.0, 4.0)
        f.box("win_shut_rail", "dark_metal", lx + sx * (width / 2.0 + 62.0), _face + 3.5,
              z0 + sill + height * 0.45, z0 + sill + height * 0.55, 68.0, 1.5)
    bump("french windows")


def mansard(f, cx0, cx1, y0, y1, zbase, w_low=340.0, h_low=380.0, h_up=220.0):
    """A slate mansard roof over the x span cx0..cx1 and y span y0..y1: five solid stepped
    courses forming the steep lower slope on all four sides (no rotated pieces, each course
    overlapping the one below), a shallow upper block, and a lead ridge cap, all overhanging
    the eaves."""
    w = cx1 - cx0
    d = y1 - y0
    cx, cy = (cx0 + cx1) / 2.0, (y0 + y1) / 2.0
    f.box("roof_eaves", "slate", cx, cy, zbase - 26.0, zbase, w + 120.0, d + 120.0)
    f.box("roof_eaves_trim", "limestone", cx, cy, zbase - 34.0, zbase - 26.0, w + 110.0, d + 110.0)
    steps = 5
    for i in range(steps):
        inset = i * (w_low / steps)
        z0 = zbase + i * (h_low / steps)
        f.box("roof_step", "slate", cx, cy, z0, z0 + h_low / steps + 14.0,
              w - 2.0 * inset + 60.0, d - 2.0 * inset + 60.0)
    top = zbase + h_low
    uw = w - 2.0 * w_low
    ud = d - 2.0 * w_low
    f.box("roof_up", "slate", cx, cy, top, top + h_up, uw + 40.0, ud + 40.0)
    f.box("roof_cap", "dark_metal", cx, cy, top + h_up, top + h_up + 18.0,
          uw * 0.35, ud * 0.5 + 40.0)
    # a guard rail round the deck so it reads as a finished roof terrace
    rw, rd = (uw + 40.0) / 2.0 - 60.0, (ud + 40.0) / 2.0 - 60.0
    if rw > 200.0 and rd > 200.0:
        f.box("roof_rail_n", "dark_metal", cx, cy + rd, top + h_up + 84.0, top + h_up + 92.0,
              2.0 * rw, 4.0)
        f.box("roof_rail_s", "dark_metal", cx, cy - rd, top + h_up + 84.0, top + h_up + 92.0,
              2.0 * rw, 4.0)
        f.box("roof_rail_e", "dark_metal", cx + rw, cy, top + h_up + 84.0, top + h_up + 92.0,
              4.0, 2.0 * rd)
        f.box("roof_rail_w", "dark_metal", cx - rw, cy, top + h_up + 84.0, top + h_up + 92.0,
              4.0, 2.0 * rd)
        nx = max(2, int(2.0 * rw / 220.0))
        ny = max(2, int(2.0 * rd / 220.0))
        for i in range(nx + 1):
            px = cx - rw + i * (2.0 * rw / nx)
            f.box("roof_rail_post", "dark_metal", px, cy + rd, top + h_up, top + h_up + 88.0,
                  5.0, 5.0)
            f.box("roof_rail_post", "dark_metal", px, cy - rd, top + h_up, top + h_up + 88.0,
                  5.0, 5.0)
        for j in range(ny + 1):
            py = cy - rd + j * (2.0 * rd / ny)
            f.box("roof_rail_post", "dark_metal", cx + rw, py, top + h_up, top + h_up + 88.0,
                  5.0, 5.0)
            f.box("roof_rail_post", "dark_metal", cx - rw, py, top + h_up, top + h_up + 88.0,
                  5.0, 5.0)
    bump("mansard roofs")
    return top + h_up + 18.0


def dormer(f, lx, z0, zface, w=110.0):
    """A slate-cheeked dormer on the lower mansard slope: cheeks, a warm-lit face with a
    mullion cross, a small gable cap."""
    f.box("dor_cheek_l", "slate", lx - w / 2.0, zface + 60.0, z0, z0 + 150.0, 10.0, 150.0)
    f.box("dor_cheek_r", "slate", lx + w / 2.0, zface + 60.0, z0, z0 + 150.0, 10.0, 150.0)
    f.box("dor_face", "limestone", lx, zface + 6.0, z0 - 6.0, z0 + 156.0, w + 16.0, 12.0)
    f.box("dor_glass", "warm_glass", lx, zface + 1.0, z0 + 10.0, z0 + 130.0, w - 30.0, 3.0)
    f.box("dor_mull", "black", lx, zface - 0.5, z0 + 10.0, z0 + 130.0, 5.0, 4.0)
    f.box("dor_cap", "slate", lx, zface + 40.0, z0 + 150.0, z0 + 164.0, w + 30.0, 190.0)
    bump("dormers")


def chateau(b, cx, cy, pz, hotel_name):
    """The stone chateau: a three-storey corps with a portico and balcony, two wings,
    mansard roofs, dormers, chimneys and quoins. Front faces -y (south)."""
    f = Frame(b, cx, cy, pz, 0.0)
    # plinth and terrace step round the whole house
    f.box("cht_plinth", "stone", 0.0, 200.0, -260.0, 6.0, 4500.0, 1500.0)
    f.box("cht_plinth_cap", "stone_white", 0.0, 200.0, 6.0, 14.0, 4520.0, 1520.0)
    # central corps walls: x +-1100, y -300..900
    f.box("cht_corps", "limestone", 0.0, 300.0, 14.0, 1064.0, 2200.0, 1200.0)
    f.box("cht_cornice", "stone_white", 0.0, 300.0, 1064.0, 1096.0, 2260.0, 1260.0)
    f.box("cht_band2", "stone_white", 0.0, -302.0, 690.0, 706.0, 2210.0, 8.0)
    f.box("cht_band1", "stone_white", 0.0, -302.0, 360.0, 374.0, 2210.0, 8.0)
    # quoins on the corps corners: alternating limestone blocks proud of the face
    for sx in (-1.0, 1.0):
        for i in range(14):
            z0 = 30.0 + i * 74.0
            off = 0.0 if i % 2 == 0 else 10.0
            f.box("cht_quoin", "pale", sx * 1106.0, -300.0 + off, z0, z0 + 70.0, 34.0, 34.0)
            f.box("cht_quoin", "pale", sx * 1106.0, 900.0 - off, z0, z0 + 70.0, 34.0, 34.0)
    # wings: x 1100..2100 and -2100..-1100, y -300..700
    for sx in (-1.0, 1.0):
        wx = sx * 1600.0
        f.box("cht_wing", "limestone", wx, 200.0, 14.0, 764.0, 1000.0, 1000.0)
        f.box("cht_wing_cornice", "stone_white", wx, 200.0, 764.0, 792.0, 1050.0, 1050.0)
        f.box("cht_wing_band", "stone_white", wx, -302.0, 380.0, 392.0, 1010.0, 8.0)
        for ex in (wx - 506.0, wx + 506.0):
            for i in range(10):
                z0 = 30.0 + i * 74.0
                off = 0.0 if i % 2 == 0 else 10.0
                f.box("cht_quoin", "pale", ex, -300.0 + off, z0, z0 + 70.0, 30.0, 30.0)
                f.box("cht_quoin", "pale", ex, 700.0 - off, z0, z0 + 70.0, 30.0, 30.0)
    # windows: corps front face at y=-300 (dressed by french_window's zface convention:
    # the helper draws at ly=-600, so call it from a sub-frame shifted +300 in y)
    wf = f.sub(0.0, 300.0)
    for i, wx in enumerate((-880.0, -440.0, 0.0, 440.0, 880.0)):
        if i == 2:
            continue  # the portico and entry stand on the centre bay
        french_window(wf, wx, 40.0)
        french_window(wf, wx, 400.0)
        french_window(wf, wx, 730.0)
    # rear face windows (the pool court side)
    wr = f.sub(0.0, 1500.0)
    for wx in (-880.0, -440.0, 0.0, 440.0, 880.0):
        french_window(wr, wx, 40.0)
        french_window(wr, wx, 400.0)
        french_window(wr, wx, 730.0)
    # wing front windows
    for sx in (-1.0, 1.0):
        ww = f.sub(sx * 1600.0, 300.0)
        for wx in (-300.0, 0.0, 300.0):
            french_window(ww, wx, 40.0)
            french_window(ww, wx, 400.0)
    # rear face windows on the wings too: they look onto the pool court and terrace
    for sx in (-1.0, 1.0):
        wwr = f.sub(sx * 1600.0, 1300.0)
        for wx in (-300.0, 0.0, 300.0):
            french_window(wwr, wx, 40.0)
            french_window(wwr, wx, 400.0)
    # entry: an applied stone portal (pilasters + entablature proud of the wall face),
    # panelled double doors set back between the pilasters, a fanlight proud of the
    # entablature face so it reads, and steps up from the forecourt
    f.box("cht_entry_pil_l", "pale", -175.0, -310.0, 14.0, 400.0, 70.0, 20.0)
    f.box("cht_entry_pil_r", "pale", 175.0, -310.0, 14.0, 400.0, 70.0, 20.0)
    f.box("cht_entry_ent", "pale", 0.0, -310.0, 330.0, 400.0, 420.0, 20.0)
    f.box("cht_door_l", "int_dark", -80.0, -308.0, 14.0, 330.0, 150.0, 6.0)
    f.box("cht_door_r", "int_dark", 80.0, -308.0, 14.0, 330.0, 150.0, 6.0)
    f.box("cht_fan", "warm_glass", 0.0, -322.0, 332.0, 388.0, 300.0, 5.0)
    f.box("cht_door_step1", "stone", 0.0, -700.0, -6.0, 0.0, 860.0, 300.0)
    f.box("cht_door_step2", "stone", 0.0, -660.0, 0.0, 7.0, 740.0, 240.0)
    f.box("cht_door_step3", "stone_white", 0.0, -625.0, 7.0, 14.0, 640.0, 190.0)
    # portico: four limestone columns, an entablature, a pediment, a balcony above
    for sx in (-450.0, -150.0, 150.0, 450.0):
        f.cyl("cht_col", "pale", sx, -650.0, 14.0, 560.0, 32.0)
        f.box("cht_col_base", "stone_white", sx, -650.0, 2.0, 44.0, 90.0, 90.0)
        f.box("cht_col_cap", "stone_white", sx, -650.0, 540.0, 570.0, 90.0, 90.0)
    f.box("cht_entab", "pale", 0.0, -650.0, 570.0, 660.0, 1200.0, 220.0)
    f.box("cht_ped", "pale", 0.0, -650.0, 660.0, 668.0, 1200.0, 220.0)
    f.box("cht_ped_tri", "limestone", 0.0, -650.0, 668.0, 820.0, 1100.0, 200.0)
    f.box("cht_bal_floor", "stone_white", 0.0, -420.0, 660.0, 676.0, 1100.0, 260.0)
    for i in range(21):
        bx = -500.0 + i * 50.0
        f.cyl("cht_bal", "pale", bx, -540.0, 676.0, 756.0, 7.0)
    f.box("cht_bal_rail", "stone_white", 0.0, -540.0, 756.0, 772.0, 1060.0, 12.0)
    f.box("cht_bal_door", "warm_glass", 0.0, -302.0, 706.0, 990.0, 220.0, 5.0)
    # mansard roofs: corps then wings; dormers on the front slopes; chimneys on the ridges
    mansard(f, -1100.0, 1100.0, -300.0, 900.0, 1096.0)
    for sx in (-1.0, 1.0):
        mansard(f, sx * 1600.0 - 500.0, sx * 1600.0 + 500.0, -300.0, 700.0, 792.0,
                w_low=280.0, h_low=300.0, h_up=170.0)
    for wx in (-660.0, 0.0, 660.0):
        dormer(wf, wx, 1100.0, -630.0)
    for sx in (-1.0, 1.0):
        wd = f.sub(sx * 1600.0, 300.0)
        for wx in (-250.0, 250.0):
            dormer(wd, wx, 796.0, -630.0)
    for sx in (-700.0, 700.0):
        f.box("cht_chimney", "stone", sx, 500.0, 1500.0, 1900.0, 90.0, 90.0)
        f.box("cht_chimney_cap", "stone_white", sx, 500.0, 1900.0, 1920.0, 120.0, 120.0)
        f.box("cht_chimney_pot", "slate", sx - 20.0, 500.0, 1920.0, 1980.0, 24.0, 24.0)
        f.box("cht_chimney_pot", "slate", sx + 20.0, 500.0, 1920.0, 1980.0, 24.0, 24.0)
    for sx in (-1.0, 1.0):
        f.box("cht_chimney", "stone", sx * 1600.0, 300.0, 1150.0, 1450.0, 80.0, 80.0)
        f.box("cht_chimney_cap", "stone_white", sx * 1600.0, 300.0, 1450.0, 1468.0, 105.0, 105.0)
    # the lit name sign on the entablature, facing the forecourt
    f.box("cht_sign_back", "black", 0.0, -761.0, 586.0, 650.0, 900.0, 4.0)
    f.box("cht_sign_glow", "glow_warm", 0.0, -764.5, 592.0, 644.0, 860.0, 1.5)
    f.text("cht_sign", hotel_name.upper(), 0.0, -767.0, 618.0, 26.0, (28, 26, 24), yaw=-90.0)
    b.light("cht_light_entry", cx, cy - 650.0, pz + 500.0, 260.0, 1400.0, (255, 205, 150))
    bump("chateaux")


# ------------------------------------------------------------------ grounds
def pool_court(b, cx, cy, pz, rng):
    """The rear courtyard pool west of the house: a stone-edged basin with open water and
    steps, a coping ring, loungers with parasols, planters and a lantern row."""
    f = Frame(b, cx, cy, pz, 0.0)
    # basin: floor, inner walls, open water 8 cm under the coping top
    f.box("pool_floor", "pale", -1150.0, 1300.0, -30.0, -24.0, 1500.0, 700.0)
    f.box("pool_wall_n", "stone", -1150.0, 1628.0, -30.0, 30.0, 1500.0, 44.0)
    f.box("pool_wall_s", "stone", -1150.0, 972.0, -30.0, 30.0, 1500.0, 44.0)
    f.box("pool_wall_e", "stone", -422.0, 1300.0, -30.0, 30.0, 44.0, 700.0)
    f.box("pool_wall_w", "stone", -1878.0, 1300.0, -30.0, 30.0, 44.0, 700.0)
    f.box("pool_water", "water", -1150.0, 1300.0, 24.0, 30.0, 1412.0, 612.0)
    # coping: four strips capping the walls and lipping the open water (never a slab over it)
    f.box("pool_cop_n", "stone_white", -1150.0, 1628.0, 30.0, 38.0, 1600.0, 60.0)
    f.box("pool_cop_s", "stone_white", -1150.0, 972.0, 30.0, 38.0, 1600.0, 60.0)
    f.box("pool_cop_e", "stone_white", -422.0, 1300.0, 30.0, 38.0, 60.0, 700.0)
    f.box("pool_cop_w", "stone_white", -1878.0, 1300.0, 30.0, 38.0, 60.0, 700.0)
    # steps into the east end: three treads down through the water surface
    for i, (zz, ww) in enumerate(((18.0, 200.0), (6.0, 200.0), (-6.0, 200.0))):
        f.box("pool_step", "pale", -520.0, 1300.0, zz - 6.0, zz, ww, 612.0)
    # deck paving round the basin, with border bands along its free north and south edges
    f.box("pool_deck", "gravel", -1150.0, 1300.0, 0.0, 4.0, 2200.0, 200.0 + 754.0 + 200.0)
    f.box("pool_deck_band_s", "band", -1150.0, 790.0, 4.0, 4.6, 2200.0, 40.0)
    f.box("pool_deck_band_n", "band", -1150.0, 1810.0, 4.0, 4.6, 2200.0, 40.0)
    # loungers along the north deck, lying head-north so they face the water, with
    # parasols between them
    for i, lxx in enumerate((-1800.0, -1400.0, -1000.0, -600.0)):
        lounger(f, lxx, 1760.0, 4.0, yaw=90.0)
        if i % 2 == 0:
            parasol(f, lxx + 200.0, 1760.0, 4.0, mk="fabric_sage")
    for px, py in ((-2050.0, 1750.0), (-250.0, 1750.0), (-2050.0, 850.0), (-250.0, 850.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-1900.0, -1150.0, -400.0):
        bollard(f, px, 1860.0, 4.0)
    b.light("pool_light", cx - 1150.0, cy + 1300.0, pz + 260.0, 200.0, 1200.0, (255, 210, 160))
    bump("courtyard pools")


def restaurant_terrace(b, cx, cy, pz, rng):
    """The terrace restaurant east of the pool: a stone terrace, an iron-and-timber pergola
    with festoon lights, dining sets, a serving counter with an awning, and lanterns."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("res_stone", "stone", 1350.0, 1150.0, 0.0, 6.0, 1900.0, 1200.0)
    f.box("res_band", "band", 1350.0, 1150.0, 6.0, 6.6, 1900.0, 90.0)
    f.box("res_nosing", "kerb", 1350.0, 560.0, 0.0, 8.0, 1900.0, 14.0)
    f.box("res_nosing_n", "kerb", 1350.0, 1740.0, 0.0, 8.0, 1900.0, 14.0)
    # pergola: six iron posts, timber beams, open slats, festoon strings under it
    for px in (650.0, 1350.0, 2050.0):
        for py in (750.0, 1550.0):
            f.box("res_post_base", "stone", px, py, 6.0, 20.0, 40.0, 40.0)
            f.cyl("res_post", "black", px, py, 20.0, 320.0, 7.0)
            f.cyl("res_post_cap", "brass", px, py, 314.0, 322.0, 10.0)
    for py in (750.0, 1550.0):
        f.box("res_beam", "dark_metal", 1350.0, py, 320.0, 344.0, 1560.0, 16.0)
    for i in range(9):
        f.box("res_slat", "dark_metal", 650.0 + i * 175.0, 1150.0, 344.0, 352.0, 12.0, 830.0)
    posts = [(cx + 650.0, cy + 750.0, pz + 300.0), (cx + 2050.0, cy + 750.0, pz + 300.0),
             (cx + 650.0, cy + 1550.0, pz + 300.0), (cx + 2050.0, cy + 1550.0, pz + 300.0)]
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    # dining sets under the pergola
    dining_set(f, 950.0, 1000.0, 6.0, rng, yaw=8.0, umbrella=False)
    dining_set(f, 1350.0, 1300.0, 6.0, rng, yaw=-10.0, umbrella=False)
    dining_set(f, 1750.0, 1000.0, 6.0, rng, yaw=5.0, umbrella=False)
    dining_set(f, 1750.0, 1420.0, 6.0, rng, yaw=-6.0, umbrella=False)
    # serving counter with a striped awning and a lit menu board
    f.box("res_bar", "black", 950.0, 1620.0, 6.0, 112.0, 420.0, 70.0)
    f.box("res_bar_top", "pale", 950.0, 1620.0, 112.0, 118.0, 440.0, 90.0)
    f.box("res_bar_glow", "counter_glow", 950.0, 1656.0, 118.0, 120.0, 400.0, 1.5)
    for i in range(6):
        f.cyl("res_bottle", "bottle", 800.0 + i * 60.0, 1600.0, 118.0, 144.0, 4.5)
    for sx in (770.0, 1130.0):
        f.cyl("res_awn_post", "black", sx, 1640.0, 118.0, 300.0, 3.5)
    f.box("res_awning", "fabric_sage", 950.0, 1540.0, 296.0, 302.0, 440.0, 200.0)
    f.box("res_awning_val", "fabric_sage", 950.0, 1445.0, 268.0, 296.0, 440.0, 12.0)
    f.box("res_menu", "black", 1230.0, 1620.0, 150.0, 260.0, 8.0, 120.0)
    f.box("res_menu_face", "glow_warm", 1235.5, 1620.0, 158.0, 252.0, 2.0, 104.0)
    lamp_post(f, 480.0, 1700.0, 6.0)
    lamp_post(f, 2220.0, 1700.0, 6.0)
    planter(f, rng, 480.0, 650.0, 6.0)
    planter(f, rng, 2220.0, 650.0, 6.0)
    b.light("res_light", cx + 1350.0, cy + 1150.0, pz + 300.0, 220.0, 1300.0, (255, 205, 150))
    waste_bin(f, 2220.0, 700.0, 6.0)
    bump("terrace restaurants")


def parterre(f, lx, ly, z0, w, d, rng):
    """A clipped parterre bed: a low hedge border, gravel inside, a flower knot, and a
    centre topiary cone."""
    pf = f.sub(lx, ly, 0.0, z0)
    hw, hd = w / 2.0, d / 2.0
    pf.box("par_bed", "soil", 0.0, 0.0, -4.0, 2.0, w, d)
    pf.box("par_gravel", "gravel", 0.0, 0.0, 2.0, 4.0, w - 100.0, d - 100.0)
    hedge_run(pf, 0.0, hd - 25.0, 4.0, w, yaw=0.0)
    hedge_run(pf, 0.0, -hd + 25.0, 4.0, w, yaw=0.0)
    hedge_run(pf, -hw + 25.0, 0.0, 4.0, d - 100.0, yaw=90.0)
    hedge_run(pf, hw - 25.0, 0.0, 4.0, d - 100.0, yaw=90.0)
    for i in range(8):
        a = i * 45.0
        kx, ky = rel(0.0, 0.0, a, min(w, d) * 0.22, 0.0)
        pf.ell("par_knot", rng.choice(("flower_red", "flower_white", "flower_gold")), kx, ky,
               10.0, 22.0, 22.0, 12.0)
    topiary(pf, 0.0, 0.0, 4.0, kind="cone", h=200.0)
    bump("parterres")


def gardens(b, cx, cy, pz, rng):
    """The clipped gardens flanking the forecourt: parterre beds, topiary rows, benches,
    iron lamp posts and festoon poles."""
    f = Frame(b, cx, cy, pz, 0.0)
    for sx in (-1.0, 1.0):
        parterre(f, sx * 1950.0, -1150.0, 0.0, 900.0, 900.0, rng)
        # topiary balls and cones marching along the forecourt edge
        for i, py in enumerate((-1500.0, -1200.0, -900.0, -650.0)):
            topiary(f, sx * 1300.0, py, 0.0, kind="ball" if i % 2 else "cone", h=170.0)
        bench(f, sx * 1950.0, -1700.0, 0.0, yaw=0.0)
        lamp_post(f, sx * 1300.0, -1700.0, 0.0)
        lamp_post(f, sx * 2450.0, -350.0, 0.0)
    # festoon poles over the forecourt corners
    posts = []
    for px, py in ((-1250.0, -1650.0), (1250.0, -1650.0), (-1250.0, -350.0), (1250.0, -350.0)):
        f.cyl("grd_pole", "black", px, py, 0.0, 380.0, 4.0)
        f.cyl("grd_pole_cap", "brass", px, py, 376.0, 384.0, 6.0)
        posts.append((cx + px, cy + py, pz + 380.0))
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    bump("clipped gardens")


def gates(b, cx, cy, pz, hotel_name):
    """The entry gates on the south line: stone piers with lanterns, open iron leaves,
    low side walls, and a lit wall sign carrying the hotel's name."""
    f = Frame(b, cx, cy, pz, 0.0)
    for sx in (-1.0, 1.0):
        f.box("gate_pier", "stone", sx * 420.0, -1750.0, 0.0, 300.0, 70.0, 70.0)
        f.box("gate_pier_cap", "stone_white", sx * 420.0, -1750.0, 300.0, 318.0, 90.0, 90.0)
        # the lantern: a base, four corner posts, the glowing panes between them, a cap
        f.box("gate_lantern_base", "black", sx * 420.0, -1750.0, 318.0, 326.0, 34.0, 34.0)
        for ox in (-11.0, 11.0):
            for oy in (-11.0, 11.0):
                f.box("gate_lantern_post", "black", sx * 420.0 + ox, -1750.0 + oy, 326.0, 364.0,
                      6.0, 6.0)
        f.box("gate_lantern_glow", "bulb_warm", sx * 420.0, -1750.0, 326.0, 364.0, 18.0, 18.0)
        f.box("gate_lantern_cap", "black", sx * 420.0, -1750.0, 364.0, 374.0, 36.0, 36.0)
        f.cyl("gate_lantern_fin", "brass", sx * 420.0, -1750.0, 374.0, 382.0, 2.5)
        # the open iron leaf: a frame of bars swung back against the pier
        gf = f.sub(sx * 420.0, -1750.0, sx * 65.0, 10.0)
        gf.box("gate_leaf_top", "black", 170.0, 0.0, 150.0, 158.0, 340.0, 8.0)
        gf.box("gate_leaf_bot", "black", 170.0, 0.0, 20.0, 28.0, 340.0, 8.0)
        for i in range(9):
            gf.box("gate_bar", "black", 20.0 + i * 37.5, 0.0, 28.0, 150.0, 5.0, 5.0)
        gf.box("gate_finial_row", "brass", 170.0, 0.0, 158.0, 166.0, 330.0, 6.0)
        # low side walls running out to the site edges
        f.box("gate_wall", "stone", sx * 1000.0, -1750.0, 0.0, 130.0, 1090.0, 36.0)
        f.box("gate_wall_cap", "stone_white", sx * 1000.0, -1750.0, 130.0, 140.0, 1100.0, 44.0)
    # wall sign east of the gates, facing the street
    f.box("gate_sign_wall", "stone", 900.0, -1750.0, 0.0, 190.0, 420.0, 40.0)
    f.box("gate_sign_back", "black", 900.0, -1771.5, 60.0, 160.0, 360.0, 4.0)
    f.box("gate_sign_glow", "glow_warm", 900.0, -1774.5, 68.0, 152.0, 330.0, 1.5)
    f.text("gate_sign", hotel_name.upper(), 900.0, -1777.0, 110.0, 22.0, (28, 26, 24), yaw=-90.0)
    f.ell("gate_sign_light", "uplight", 900.0, -1785.0, 8.0, 10.0, 10.0, 4.0)
    bump("entry gates")


def forecourt(b, cx, cy, pz, rng):
    """The gravel cour d'honneur: a bordered gravel court, a central fountain, and
    bollard lights along its edges."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("fore_soil", "soil", 0.0, -1050.0, -4.0, 0.0, 2500.0, 1400.0)
    f.box("fore_gravel", "gravel", 0.0, -1050.0, 0.0, 3.0, 2440.0, 1340.0)
    # the north border splits round the entry steps (|x| < 460)
    f.box("fore_band_n_w", "band", -840.0, -410.0, 3.0, 3.6, 760.0, 40.0)
    f.box("fore_band_n_e", "band", 840.0, -410.0, 3.0, 3.6, 760.0, 40.0)
    f.box("fore_band_s", "band", 0.0, -1690.0, 3.0, 3.6, 2440.0, 40.0)
    f.box("fore_band_e", "band", 1200.0, -1050.0, 3.0, 3.6, 40.0, 1320.0)
    f.box("fore_band_w", "band", -1200.0, -1050.0, 3.0, 3.6, 40.0, 1320.0)
    fountain(f, 0.0, -1050.0, 3.0, r=240.0)
    for px in (-1100.0, -550.0, 0.0, 550.0, 1100.0):
        bollard(f, px, -380.0, 3.0)
        bollard(f, px, -1720.0, 3.0)
    bump("forecourts")


def build_hotel(b, cx, cy, pz, hotel_name, rng):
    """The whole hotel on its site frame (axis-aligned, centre cx, cy, site top pz)."""
    forecourt(b, cx, cy, pz, rng)
    chateau(b, cx, cy, pz, hotel_name)
    pool_court(b, cx, cy, pz, rng)
    restaurant_terrace(b, cx, cy, pz, rng)
    gardens(b, cx, cy, pz, rng)
    gates(b, cx, cy, pz, hotel_name)
    b.light("hotel_light_fore", cx, cy - 1050.0, pz + 420.0, 240.0, 1500.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd, foot=None):
    """The hotel's ground: a grass apron, a gravel site pad with a stone kerb ring, all
    carried down to the lowest ground under the site (no floating edge).
    Returns the site top the hotel stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0
    base = (gz - 40.0) if foot is None else min(foot - 20.0, gz - 40.0)
    b.slab("grass_soil", "soil", cx, cy, base, gz + 6.0, 2 * gx, 2 * gd)
    b.slab("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.slab("pad_body", "soil", cx, cy, base, gz + 10.0, 2 * hw, 2 * hd)
    b.slab("pad_top", "gravel", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.slab("kerb_n", "kerb", cx, y1 - 15.0, base, gz + 31.0, 2 * hw, 30.0)
    b.slab("kerb_s", "kerb", cx, y0 + 15.0, base, gz + 31.0, 2 * hw, 30.0)
    b.slab("kerb_e", "kerb", x1 - 15.0, cy, base, gz + 31.0, 30.0, 2 * hd)
    b.slab("kerb_w", "kerb", x0 + 15.0, cy, base, gz + 31.0, 30.0, 2 * hd)
    return gz + 16.0


def try_block(b, clear, block, hotel_name, names, rng):
    """Try the block's centre as a hotel site. Returns the hotel centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} (estates edge): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    for i in range(1, 4):
        for j in range(1, 4):
            pts.append((cx - hw + i * (2 * hw / 4.0), cy - hd + j * (2 * hd / 4.0)))
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} (estates edge): no land (water or nothing under it)")
            return None
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} (estates edge): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2300.0,
                           what=f"hotel {block} (estates edge)"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd, foot=foot)
        build_hotel(local, cx, cy, pz, hotel_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"hotel FAILED on {block} (estates edge), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2300.0)
    b.merge(local)
    log(f"built {hotel_name} on {block} (estates edge) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    hotel_names = Names(HOTEL_NAMES, HOTEL_STEMS, "pchtx-hotel")
    built = []                  # (block, cx, cy)

    for block in EDGE_BLOCKS:
        if len(built) >= MAX_HOTELS:
            break
        rng = random.Random(OP.seed("pchtx-" + block))
        name = hotel_names.pop()
        at = try_block(batch, clear, block, name, hotel_names, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
        else:
            SKIPPED.append(f"{block} (nothing fitted)")
            log(f"{block}: no room for a chateau hotel")

    batch.flush()
    log(f"hotels built: {len(built)}/{MAX_HOTELS} " +
        (", ".join(f"{b}" for b, _, _ in built) or "none"))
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
