"""par_supper_clubs: Bougie Chicago-style supper clubs in ring 2 (job 409; photoreal pass job 537).

SWARM.md job row 409, word for word:
"| 409 | `par_supper_clubs` | Bougie Chicago-style supper clubs: low glass pavilions with terraces,
a piano lounge inside, a lit drive-up canopy, set in ring 2 | `pscx_` | `City/Paradise/SupperClubs` |  | open |"

Photoreal pass (job 537, edits this script in place, same prefix and folder): real kit meshes where
the project has one (palms, shrubs, leaf cards, the lathe-turned round planter, ParkX bench slats,
F89 pendants and drum stools, the guest chair and the waste bin), warm lit glass with a real
interior (back wall, ceiling cove, downlights), real thickness on counters, tables, the canopy and
the pylon, brass/steel/stone in place of flat blocks, and no browns. Bug fixes in the same pass:
the pad was drawn with frame-style arguments (it never built), the pavilion door glass was
coplanar with the curtain wall, the parasol stood inside the fire pit, the pylon stood in the
drive lane, the car wheel axles pointed the wrong way and the pendant cords ran through the roof.

Governing text (SWARM.md, "Island evenings (406-415, Dec 13)" and the utopia rule): Ryan's utopia rule,
in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside
another job's footprint; skip and log instead. 409 reads blocks from `outskirts_plan.py` and stays off
asphalt. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds (label prefix pscx_, folder City/Paradise/SupperClubs; existing materials and kit
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three supper clubs, one per ring 2 district (tried in order: oldtown, gardens, techpark,
  wellness, sports, hillside), on the first block whose centre fits a clear 56 x 36 m site (flat
  traced land, clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each club: a stone terrace pad with a lawn edge and kerb ring; a low glass pavilion (cream stone
  end walls, full-height glass fronts with slim black mullions, deep roof slab with a lit name band)
  with a piano lounge inside (a black grand piano on a riser, a bar with a lit back-bar and bottles,
  booths, dining tables with candles, warm pendants); an outdoor terrace with dining tables, parasols,
  a fire pit, planters and string lights; and a lit drive-up canopy with a valet stand, two parked
  cars and a pylon sign carrying the club's invented name. Repeated parts are instanced (one ISM actor
  per part); lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_supper_clubs.py"
Log: par_supper_clubs.txt next to this script. Safe to re-run: it destroys every pscx_ actor first.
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

P = "pscx_"
FOLDER = "City/Paradise/SupperClubs"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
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
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "mirror": ["/Game/Bay/East/Infill/M_Neix_Mirror", SF + "M_SF_Glass"],
    "ceiling": [SGM + "MI_SF_Ceiling", PLZ + "M_PLZ_White"],
    "int_cream": [SGM + "MI_SF_IntCream", PLZ + "M_PLZ_White"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "paving": [SGM + "MI_SF_Paving", PD + "MI_ParkX_Pave"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "warm_strip": [SF + "M_SF_WarmStrip", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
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

# Existing kit meshes, loaded with their own bounds at run time. Material slots are overridden with
# keys from MATS (missing assets are logged and the engine-shape fallback is used).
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

CLUB_NAMES = ["The Velvet Hour", "Marlowe & Rye", "The Gilded Booth",
              "Candlewick Club", "The Brass Fork", "Velvet & Vine"]
CLUB_STEMS = ["Velvet", "Marlowe", "Gilded", "Candlewick", "Brass", "Sable",
              "Juniper", "Wren", "Ember", "Vellum"]
CLUB_TAILS = ["Supper Club", "Room", "House", "Club", "Table"]

RING2_ORDER = ["oldtown", "gardens", "techpark", "wellness", "sports", "hillside"]
SITE_W, SITE_D = 5600.0, 3600.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_CLUBS = 3
MAX_LIGHTS = 30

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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(CLUB_TAILS)}"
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
    The label is set first, so a failure below still leaves a pscx_ actor that the next run cleans."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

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
    """A dark-metal litter bin beside the terrace (the real kit bin when it loads)."""
    if f.mesh_h("bin_real", "bin", lx, ly, z0, 96.0):
        bump("bins")
        return
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def palm(f, lx, ly, z0, height=520.0, label="palm"):
    """A real kit palm scaled to height, standing on z0 (a fronded stand-in if the mesh is missing)."""
    if f.mesh_h(label, "palm", lx, ly, z0, height):
        bump("palms")
        return
    f.cyl("palm_trunk", "concrete", lx, ly, z0, z0 + height * 0.62, 12.0)
    for k in range(7):
        a = k * 51.4
        fx, fy = rel(lx, ly, a, height * 0.16, 0.0)
        f.boxc("palm_frond", "leaf", fx, fy, z0 + height * 0.66, height * 0.34, 26.0, 3.0,
               yaw=a, pitch=-18.0)
    bump("palms")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench: real slat seat and back on black steel bars (boxes if the kit is missing)."""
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
    """A round dining table for four: a marble top on a brass collar and a cast pedestal,
    four chairs facing the table (the real guest chair when it loads), candles and glasses."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("din_foot", "black", 0.0, 0.0, -2.0, 3.0, 31.0)
    tf.cyl("din_stem", "black", 0.0, 0.0, 3.0, 64.0, 6.5)
    tf.cyl("din_collar", "brass", 0.0, 0.0, 58.0, 66.0, 9.0)
    tf.cyl("din_apron", "black", 0.0, 0.0, 66.0, 70.0, 40.0)
    tf.cyl("din_top", "marble", 0.0, 0.0, 70.0, 75.0, 62.0)
    tf.cyl("din_edge", "brass", 0.0, 0.0, 68.0, 70.5, 63.0)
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
        tf.cyl("din_glass", "glass", gx, gy, 75.0, 86.0, 3.2)
        tf.cyl("din_glass_foot", "glass", gx, gy, 75.0, 76.0, 5.0)
    tf.cyl("din_candle", "candle", 10.0, -8.0, 75.0, 88.0, 3.0)
    tf.ell("din_flame", "bulb_warm", 10.0, -8.0, 91.0, 2.0, 2.0, 3.0)
    if umbrella:
        parasol(tf, 0.0, 0.0, 75.0, h=245.0,
                mk=rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")))
    bump("dining sets")


def booth(f, lx, ly, z0, yaw=0.0):
    """A supper-club booth: an upholstered banquette round a marble table, a brass-trimmed
    back, a lit pendant above and a candle on the table."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 170.0
    bf.box("booth_back_base", "black", 0.0, -D / 2.0, -2.0, 8.0, W, 22.0)
    bf.box("booth_back", "fabric_navy", 0.0, -D / 2.0 + 5.0, 8.0, 104.0, W - 8.0, 14.0)
    bf.box("booth_back_roll", "fabric_navy", 0.0, -D / 2.0 + 3.0, 104.0, 112.0, W - 2.0, 18.0)
    bf.box("booth_back_trim", "brass", 0.0, -D / 2.0 + 2.0, 100.0, 102.0, W - 2.0, 1.5)
    for sx in (-1.0, 1.0):
        bf.box("booth_side_base", "black", sx * (W / 2.0 - 8.0), 4.0, -2.0, 8.0, 16.0, D - 26.0)
        bf.box("booth_side", "fabric_navy", sx * (W / 2.0 - 8.0), 4.0, 8.0, 100.0, 16.0, D - 30.0)
        bf.box("booth_side_roll", "fabric_navy", sx * (W / 2.0 - 8.0), 4.0, 100.0, 108.0, 18.0, D - 26.0)
    bf.box("booth_seat_base", "black", 0.0, -30.0, -2.0, 36.0, W - 40.0, 56.0)
    bf.box("booth_seat", "fabric_navy", 0.0, -30.0, 36.0, 50.0, W - 40.0, 60.0)
    bf.box("booth_seat_edge", "brass", 0.0, 0.5, 46.0, 49.0, W - 44.0, 2.0)
    bf.box("booth_ped", "black", 0.0, 52.0, -2.0, 70.0, 12.0, 12.0)
    bf.box("booth_ped_foot", "black", 0.0, 52.0, -2.0, 2.0, 42.0, 30.0)
    bf.box("booth_table", "marble", 0.0, 52.0, 72.0, 77.0, 150.0, 70.0)
    bf.box("booth_table_edge", "brass", 0.0, 52.0, 70.0, 72.0, 146.0, 66.0)
    bf.cyl("booth_candle", "candle", -30.0, 52.0, 77.0, 90.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 52.0, 93.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 52.0, 77.0, 88.0, 3.2)
    bf.cyl("booth_vase", "stone_white", 8.0, 60.0, 77.0, 92.0, 4.0)
    bf.ell("booth_bloom", "bloom", 8.0, 60.0, 96.0, 5.0, 5.0, 5.0)
    bf.cyl("booth_cord", "black", 0.0, 18.0, 284.0, 388.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 18.0, 258.0, 286.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 18.0, 254.0, 4.0, 4.0, 6.0)
    bump("booths")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A black grand piano on a low riser: curved rim, raised lid on a prop stick, the key bed
    with black keys, three legs on brass casters, a padded bench and a music lamp. No people."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("piano_riser", "dark_metal", 0.0, 0.0, -2.0, 10.0, 430.0, 370.0)
    pf.box("piano_riser_edge", "brass", 0.0, 0.0, 10.0, 11.5, 426.0, 366.0)
    H = 11.5  # riser top; heights below are from it
    pf.box("piano_body", "black", -20.0, 0.0, H + 60.0, H + 92.0, 220.0, 150.0)
    pf.ell("piano_tail", "black", -130.0, 0.0, H + 76.0, 60.0, 75.0, 16.0)
    pf.box("piano_rim", "brass", -20.0, 0.0, H + 90.0, H + 93.0, 216.0, 146.0)
    # the lid: hinged on the bass side, tilted open, held by a prop stick
    pf.box("piano_lid", "black", -25.0, 12.0, H + 130.0, H + 135.0, 226.0, 148.0, roll=20.0)
    pf.rod("piano_stick", "brass", -70.0, 55.0, H + 112.0, 52.0, 1.6, pitch=55.0)
    pf.box("piano_keys", "stone_white", 102.0, 0.0, H + 60.0, H + 66.0, 32.0, 122.0)
    pf.box("piano_key_rail", "black", 104.0, 0.0, H + 66.0, H + 69.0, 28.0, 126.0)
    for i in range(8):
        pf.box("piano_key_b", "black", 110.0, -52.0 + i * 15.0, H + 66.0, H + 70.0, 14.0, 6.0)
    pf.box("piano_music", "black", 60.0, 0.0, H + 92.0, H + 112.0, 6.0, 90.0, pitch=-20.0)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_leg", "black", sx, sy, H, H + 60.0, 4.5)
        pf.cyl("piano_cup", "brass", sx, sy, H - 3.0, H + 3.0, 7.0)
    pf.box("piano_bench", "black", 170.0, 0.0, H + 40.0, H + 48.0, 70.0, 34.0)
    pf.box("piano_bench_pad", "fabric_navy", 170.0, 0.0, H + 48.0, H + 54.0, 64.0, 30.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "black", 170.0 + sx, 0.0, H, H + 40.0, 4.0, 30.0)
    pf.cyl("piano_lamp", "brass", -10.0, -50.0, H + 92.0, H + 130.0, 1.8)
    pf.ell("piano_lamp_glow", "bulb_warm", -10.0, -50.0, H + 132.0, 4.0, 4.0, 5.0)
    bump("grand pianos")


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The lounge bar: a stone-topped counter with a brass foot rail, a lit back bar with a
    mirror, glass shelves and bottles, real drum stools and two globe pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 700.0
    bf.box("bar_kick", "black", 0.0, 0.0, -2.0, 8.0, W, 56.0)
    bf.box("bar_front", "black", 0.0, 0.0, 8.0, 104.0, W, 58.0)
    bf.box("bar_panel", "dark_metal", 0.0, 30.0, 16.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_top", "marble", 0.0, 0.0, 104.0, 110.0, W + 20.0, 90.0)
    bf.box("bar_top_edge", "brass", 0.0, 46.0, 104.0, 110.0, W + 20.0, 2.0)
    bf.rod("bar_rail", "brass", 0.0, 60.0, 20.0, W - 40.0, 2.0, pitch=90.0)
    for i in range(5):
        bx = -W / 2.0 + 70.0 + i * ((W - 140.0) / 4.0)
        bf.box("bar_rail_brk", "brass", bx, 45.0, 16.0, 20.0, 4.0, 30.0)
    # back bar: a lit mirror between glass shelves, a lower cabinet
    bf.box("bar_back", "black", 0.0, -280.0, -2.0, 280.0, W, 40.0)
    bf.box("bar_back_low", "dark_metal", 0.0, -235.0, -2.0, 86.0, W - 20.0, 50.0)
    bf.box("bar_back_counter", "marble", 0.0, -232.0, 86.0, 90.0, W - 10.0, 56.0)
    bf.box("bar_mirror", "mirror", 0.0, -259.0, 96.0, 250.0, W - 60.0, 2.0)
    bf.box("bar_glow", "counter_glow", 0.0, -256.0, 250.0, 256.0, W - 60.0, 1.5)
    for sz in (96.0, 168.0):
        bf.box("bar_shelf", "glass", 0.0, -243.0, sz, sz + 3.0, W - 90.0, 18.0)
        bf.box("bar_shelf_edge", "brass", 0.0, -233.0, sz, sz + 3.0, W - 90.0, 2.0)
    rng_b = random.Random(7)
    for i in range(20):
        bx = -W / 2.0 + 60.0 + i * ((W - 120.0) / 19.0)
        h = rng_b.choice((22.0, 26.0, 30.0))
        bz = 99.0 if i % 2 else 171.0
        bf.cyl("bar_bottle", "bottle", bx, -243.0, bz, bz + h, 4.5)
        bf.cyl("bar_bottle_neck", "bottle", bx, -243.0, bz + h, bz + h + 5.0, 1.6)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        if not bf.mesh_h("bar_stool_m", "stool", sx, 120.0, 0.0, 74.0):
            bf.cyl("bar_stool", "dark_metal", sx, 120.0, 72.0, 78.0, 17.0)
            bf.cyl("bar_stool_stem", "black", sx, 120.0, -2.0, 72.0, 2.6)
            bf.cyl("bar_stool_foot", "steel", sx, 120.0, 12.0, 15.0, 14.0)
    for sx in (-180.0, 180.0):
        if not bf.mesh_h("bar_pendant_m", "pendant", sx, 0.0, 374.0, 34.0, hang=True):
            bf.cyl("bar_shade", "brass", sx, 0.0, 342.0, 374.0, 26.0)
            bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 338.0, 4.5, 4.5, 6.5)
        bf.cyl("bar_cord", "black", sx, 0.0, 374.0, 388.0, 1.2)
    bump("bars")


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: a ring wall with a pale coping, dark coals, an emissive ember
    bed, a low glass wind guard and a ring of cushioned seats on black legs."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 132.0)
    f.cyl("fire_wall", "stone", lx, ly, z0 + 6.0, z0 + 48.0, 120.0)
    f.cyl("fire_coping", "stone_white", lx, ly, z0 + 48.0, z0 + 54.0, 128.0)
    f.cyl("fire_coals", "black", lx, ly, z0 + 54.0, z0 + 58.0, 100.0)
    f.cyl("fire_ember", "counter_glow", lx, ly, z0 + 58.0, z0 + 60.0, 70.0)
    for k in range(8):
        a = k * 45.0
        gx, gy = rel(lx, ly, a, 106.0, 0.0)
        f.boxc("fire_guard", "glass", gx, gy, z0 + 70.0, 60.0, 2.0, 28.0, yaw=a)
    for k in range(5):
        a = k * 72.0
        fx, fy = rel(lx, ly, a, 34.0, 0.0)
        f.ell("fire_flame", "bulb_amber", fx, fy, z0 + 72.0, 7.0, 7.0, 14.0)
    for k in range(6):
        a = k * 60.0
        bx, by = rel(lx, ly, a, 210.0, 0.0)
        f.box("fire_seat", "dark_metal", bx, by, 38.0, 46.0, 60.0, 60.0, yaw=a)
        f.box("fire_seat_cushion", "fabric_sage", bx, by, 46.0, 52.0, 56.0, 56.0, yaw=a)
        for sx in (-22.0, 22.0):
            ex, ey = rel(bx, by, a, 0.0, sx)
            f.box("fire_seat_leg", "black", ex, ey, -2.0, 38.0, 5.0, 5.0)
    bump("fire pits")


def parked_car(f, lx, ly, z0, yaw, body_mk, rng):
    """A parked luxury sedan: lower body, tapered nose and tail, a glass cabin with pillars,
    four wheels on their axles, a chrome sill, emissive head and tail lights. z0 is the drive top."""
    cf = f.sub(lx, ly, yaw, z0)
    L, W = 470.0, 190.0
    cf.box("car_body", body_mk, 0.0, 0.0, 42.0, 92.0, L, W)
    cf.box("car_shoulder", body_mk, -10.0, 0.0, 92.0, 100.0, L - 60.0, W - 10.0)
    cf.box("car_nose", body_mk, L / 2.0 - 30.0, 0.0, 42.0, 80.0, 90.0, W - 14.0)
    cf.box("car_tail", body_mk, -L / 2.0 + 25.0, 0.0, 42.0, 88.0, 70.0, W - 10.0)
    cf.box("car_cabin", "glass", -20.0, 0.0, 96.0, 142.0, 240.0, W - 30.0)
    cf.box("car_roof", body_mk, -20.0, 0.0, 142.0, 150.0, 200.0, W - 44.0)
    cf.box("car_belt", "black", -20.0, 0.0, 92.0, 96.0, 244.0, W - 26.0)
    for sx in (-140.0, 100.0):
        cf.box("car_pillar", "black", sx, 0.0, 96.0, 146.0, 6.0, W - 28.0)
    cf.box("car_skirt", "black", 0.0, 0.0, 30.0, 44.0, L - 40.0, W + 4.0)
    cf.box("car_sill", "steel", 0.0, 0.0, 44.0, 46.0, L - 80.0, W + 6.0)
    for sy in (-1.0, 1.0):
        cf.box("car_door_seam", "black", -20.0, sy * (W / 2.0 + 0.5), 46.0, 92.0, 1.5, 1.0)
    for sx in (-150.0, 150.0):
        for sy in (-1.0, 1.0):
            cf.rod("car_tyre", "black", sx, sy * (W / 2.0 - 6.0), 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_hub", "steel", sx, sy * (W / 2.0 + 6.0), 36.0, 4.0, 16.0, roll=90.0)
            cf.rod("car_disc", "dark_metal", sx, sy * (W / 2.0 - 10.0), 36.0, 20.0, 22.0, roll=90.0)
    for sy in (-1.0, 1.0):
        cf.box("car_head", "glow_white", L / 2.0 + 15.0, sy * 62.0, 56.0, 70.0, 3.0, 30.0)
        cf.box("car_tail_l", "glow_warm", -L / 2.0 - 9.5, sy * 62.0, 58.0, 72.0, 3.0, 26.0)
    cf.box("car_plate", "glow_white", -L / 2.0 - 11.0, 0.0, 50.0, 60.0, 1.5, 34.0)
    bump("parked cars")


def drive_canopy(f, lx, ly, z0, yaw, club_name, rng):
    """The lit drive-up canopy: four slim steel columns on stone islands, a deep roof blade
    with a glowing edge and a lit club-name band, soffit downlights, a valet stand and two cars."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 1400.0, 700.0, 380.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (W / 2.0 - 80.0), sy * (D / 2.0 - 80.0)
            cf.box("can_plate", "dark_metal", px, py, 0.0, 2.0, 46.0, 46.0)
            cf.cyl("can_col", "steel", px, py, 2.0, H, 13.0)
            cf.cyl("can_foot", "dark_metal", px, py, 2.0, 14.0, 21.0)
            cf.cyl("can_cap", "dark_metal", px, py, H - 12.0, H, 19.0)
    cf.box("can_roof", "concrete", 0.0, 0.0, H, H + 32.0, W, D)
    cf.box("can_roof_top", "stone_white", 0.0, 0.0, H + 32.0, H + 36.0, W - 24.0, D - 24.0)
    cf.box("can_soffit", "ceiling", 0.0, 0.0, H - 4.0, H, W - 60.0, D - 60.0)
    cf.box("can_fascia", "black", 0.0, D / 2.0 - 4.0, H - 62.0, H + 32.0, W, 16.0)
    cf.box("can_glow", "glow_warm", 0.0, D / 2.0 + 5.0, H - 50.0, H - 12.0, W - 180.0, 2.0)
    cf.text("can_name", club_name, 0.0, D / 2.0 + 8.0, H - 31.0, 20.0, (30, 28, 26), yaw=90.0)
    cf.box("can_edge", "glow_warm", 0.0, -D / 2.0 + 6.0, H + 36.0, H + 38.0, W - 60.0, 3.0)
    for sx in (-420.0, -140.0, 140.0, 420.0):
        cf.cyl("can_down", "dark_metal", sx, 0.0, H - 10.0, H - 4.0, 7.0)
        cf.ell("can_down_glow", "bulb_warm", sx, 0.0, H - 11.0, 5.0, 5.0, 3.0)
    # valet stand at the canopy's east end
    vf = cf.sub(W / 2.0 - 180.0, -D / 2.0 - 60.0)
    vf.box("valet_base", "black", 0.0, 0.0, -2.0, 104.0, 120.0, 60.0)
    vf.box("valet_top", "marble", 0.0, 0.0, 104.0, 110.0, 130.0, 70.0)
    vf.box("valet_sign", "black", 0.0, 0.0, 200.0, 262.0, 8.0, 120.0)
    vf.box("valet_face", "glow_warm", 4.5, 0.0, 206.0, 256.0, 1.0, 110.0)
    vf.text("valet_text", "VALET", 7.0, 0.0, 231.0, 14.0, (30, 28, 26), yaw=0.0)
    for sx in (-50.0, 50.0):
        vf.cyl("valet_post", "steel", sx, 0.0, 110.0, 200.0, 2.5)
    # two parked cars under the canopy
    parked_car(cf, -280.0, -50.0, 0.0, 0.0, rng.choice(("black", "steel", "dark_metal")), rng)
    parked_car(cf, 300.0, 55.0, 0.0, 3.0, rng.choice(("black", "steel", "stone_white")), rng)
    bump("drive canopies")


def pylon(f, lx, ly, z0, club_name):
    """A lit pylon sign at the club's street corner: two posts, a deep board with a glowing
    face, a brass reveal and the club's name."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-130.0, 130.0):
        sf.box("py_post", "black", 0.0, sy, 0.0, 280.0, 10.0, 10.0)
        sf.box("py_post_base", "dark_metal", 0.0, sy, 0.0, 8.0, 22.0, 22.0)
    sf.box("py_board", "black", 0.0, 0.0, 260.0, 340.0, 14.0, 320.0)
    sf.box("py_face", "glow_warm", 7.5, 0.0, 268.0, 332.0, 1.5, 300.0)
    sf.box("py_reveal", "brass", 6.5, 0.0, 264.0, 268.0, 2.0, 308.0)
    sf.text("py_name", club_name, 10.0, 0.0, 300.0, 15.0, (30, 28, 26), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ one club
def pavilion(b, cx, cy, pz, club_name, rng):
    """The low glass pavilion with its piano lounge inside, on the pad frame: a stone back
    wall, a glass front with slim mullions and framed doors, a ceiling with a warm cove and
    downlights, and the lit name band on the roof fascia."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 3000.0, 1400.0, 420.0
    FL = 4.5                       # interior floor top
    # floor slab, interior floor with a paver field, roof slab with an overhang and parapet
    f.box("pav_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("pav_floor_in", "concrete", 0.0, 0.0, 0.5, FL, W, D)
    f.box("pav_floor_field", "paving", 0.0, 0.0, FL, FL + 0.5, W - 320.0, D - 240.0)
    f.box("pav_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("pav_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("pav_parapet", "stone_white", 0.0, 0.0, H + 36.0, H + 42.0, W + 140.0, D + 140.0)
    f.box("pav_parapet_cap", "brass", 0.0, 0.0, H + 42.0, H + 44.0, W + 144.0, D + 144.0)
    # the name band on the front fascia: recessed lightbox, brass reveal, dark lettering
    f.box("pav_fascia", "black", 0.0, D / 2.0 + 73.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("pav_band_frame", "brass", 0.0, D / 2.0 + 77.0, H - 74.0, H - 30.0, W - 260.0, 1.5)
    f.box("pav_band", "glow_warm", 0.0, D / 2.0 + 78.5, H - 70.0, H - 34.0, W - 300.0, 1.2)
    f.text("pav_name", club_name, 0.0, D / 2.0 + 81.0, H - 52.0, 19.0, (30, 28, 26), yaw=90.0)
    for px in (-1050.0, -525.0, 525.0, 1050.0):
        f.ell("pav_soffit_light", "bulb_warm", px, D / 2.0 + 40.0, H - 28.0, 5.0, 5.0, 2.0)
    # stone end walls and back wall; glass front with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("pav_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("pav_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
        f.box("pav_end_reveal", "brass", sx * (W / 2.0 - 61.5), 0.0, 4.0, H - 26.0, 3.0, D - 40.0)
    f.box("pav_back", "int_cream", 0.0, -D / 2.0 + 20.0, FL, H - 26.0, W - 120.0, 40.0)
    f.box("pav_back_wainscot", "int_dark", 0.0, -D / 2.0 + 38.5, FL, 120.0, W - 200.0, 3.0)
    f.box("pav_glass", "glass", 0.0, D / 2.0 - 4.0, 4.0, H - 26.0, W - 120.0, 3.0)
    f.box("pav_sill", "black", 0.0, D / 2.0 - 4.0, 4.0, 22.0, W - 120.0, 8.0)
    f.box("pav_head", "black", 0.0, D / 2.0 - 4.0, H - 44.0, H - 26.0, W - 120.0, 8.0)
    f.box("pav_transom", "warm_glass", 0.0, D / 2.0 - 8.0, 306.0, H - 44.0, 272.0, 3.0)
    f.box("pav_transom_bar", "black", 0.0, D / 2.0 - 4.0, 300.0, 306.0, W - 120.0, 6.0)
    f.box("pav_threshold", "brass", 0.0, D / 2.0 - 4.0, 4.0, 4.6, 276.0, 12.0)
    n = 12
    for i in range(n + 1):
        if i == n // 2:
            continue                      # the door frame stands there
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("pav_mull", "black", mx, D / 2.0 - 4.0, 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass: 5 thick (the glass is 3) so no face is coplanar
    f.box("pav_door_l", "glass", -90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 5.0)
    f.box("pav_door_r", "glass", 90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 5.0)
    f.box("pav_door_stile", "brass", -134.0, D / 2.0 - 4.0, 4.0, 300.0, 4.0, 7.0)
    f.box("pav_door_stile", "brass", 134.0, D / 2.0 - 4.0, 4.0, 300.0, 4.0, 7.0)
    f.box("pav_door_frame", "brass", 0.0, D / 2.0 - 4.0, 4.0, 306.0, 8.0, 8.0)
    for dx in (-110.0, 110.0):
        f.box("pav_pull", "brass", dx, D / 2.0 + 2.0, 120.0, 220.0, 4.0, 4.0)
    # ceiling with a warm cove round it and downlights; the room reads lit through the glass
    f.box("pav_ceiling", "ceiling", 0.0, 0.0, H - 32.0, H - 26.0, W - 120.0, D - 120.0)
    f.box("pav_cove_front", "glow_warm", 0.0, 580.0, H - 36.0, H - 32.0, W - 320.0, 20.0)
    f.box("pav_cove_back", "glow_warm", 0.0, -580.0, H - 36.0, H - 32.0, W - 320.0, 20.0)
    for sx in (-1.0, 1.0):
        f.box("pav_cove_end", "glow_warm", sx * 1380.0, 0.0, H - 36.0, H - 32.0, 20.0, D - 320.0)
    for i in range(7):
        px = -W / 2.0 + 300.0 + i * ((W - 600.0) / 6.0)
        for py in (-260.0, 260.0):
            f.ell("pav_downlight", "bulb_warm", px, py, H - 33.0, 5.0, 5.0, 1.5)
    # the piano lounge inside: piano west, bar east, booths on the back wall
    grand_piano(f, -850.0, -100.0, FL, yaw=90.0)
    club_bar(f, 750.0, -250.0, FL, yaw=0.0)
    booth(f, -250.0, -470.0, FL, yaw=0.0)
    booth(f, 150.0, -470.0, FL, yaw=0.0)
    dining_set(f, -450.0, 250.0, FL, rng, yaw=15.0, umbrella=False)
    dining_set(f, 150.0, 300.0, FL, rng, yaw=-12.0, umbrella=False)
    planter(f, rng, -1260.0, 420.0, FL)
    planter(f, rng, 1260.0, 420.0, FL)
    # two real lights: one over the piano, one over the bar (the rest is emissive)
    b.light("pav_light_piano", cx - 850.0, cy - 200.0, pz + 330.0, 220.0, 900.0, (255, 205, 150))
    b.light("pav_light_bar", cx + 750.0, cy - 350.0, pz + 330.0, 220.0, 900.0, (255, 205, 150))
    bump("pavilions")


def terrace(b, cx, cy, pz, club_name, rng):
    """The outdoor terrace north of the pavilion: dining sets, parasols, a fire pit,
    planters, palms, string lights, a glass wind screen and bollards."""
    f = Frame(b, cx, cy, pz, 0.0)
    # terrace stone sits on the pad top
    f.box("ter_stone", "stone", 0.0, 1400.0, -2.0, 4.0, 3400.0, 900.0)
    f.box("ter_band", "field", 0.0, 1400.0, 4.0, 6.0, 3400.0, 120.0)
    f.box("ter_nosing", "kerb", 0.0, 955.0, -2.0, 5.0, 3400.0, 14.0)
    dining_set(f, -1100.0, 1400.0, 7.0, rng, yaw=8.0, umbrella=True)
    dining_set(f, -350.0, 1400.0, 7.0, rng, yaw=-6.0, umbrella=True)
    dining_set(f, 450.0, 1400.0, 7.0, rng, yaw=5.0, umbrella=(rng.random() < 0.5))
    # the parasol stood inside the fire pit (both at 1100, 1400): it moved to the south edge
    parasol(f, 1100.0, 1080.0, 7.0, mk="fabric_navy")
    fire_pit(f, 1100.0, 1520.0, 7.0)
    for px, py in ((-1500.0, 1050.0), (1500.0, 1050.0), (-1500.0, 1750.0), (1500.0, 1750.0)):
        planter(f, rng, px, py, 4.0)
    palm(f, -1500.0, 1750.0, 40.0, height=520.0, label="ter_palm")
    palm(f, 1500.0, 1750.0, 40.0, height=520.0, label="ter_palm")
    waste_bin(f, -1200.0, 1700.0, 4.0)
    for px in (-700.0, 0.0, 700.0):
        bollard(f, px, 1780.0, 4.0)
    # glass wind screen along the north edge, between the corner posts
    for px in (-1100.0, 0.0, 1100.0):
        f.box("ter_screen", "glass", px, 1800.0, 8.0, 128.0, 1000.0, 2.0)
        f.box("ter_screen_rail", "steel", px, 1800.0, 128.0, 132.0, 1010.0, 4.0)
        f.box("ter_screen_kerb", "stone", px, 1800.0, 4.0, 8.0, 1010.0, 8.0)
    posts = []
    for px, py in ((-1650.0, 1000.0), (1650.0, 1000.0), (-1650.0, 1800.0), (1650.0, 1800.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 465.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + py, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy + 1300.0, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_club(b, cx, cy, pz, club_name, names_rng, rng):
    """The whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    pavilion(b, cx, cy - 100.0, pz, club_name, rng)
    terrace(b, cx, cy - 100.0, pz, club_name, rng)
    # walkways along the pavilion's east and west sides, from the drive to the terrace
    f.box("walk_e", "paving", 1750.0, 35.0, 0.0, 2.0, 260.0, 1830.0)
    f.box("walk_e_edge", "band", 1620.0, 35.0, 0.0, 2.4, 12.0, 1830.0)
    f.box("walk_w", "paving", -1750.0, 35.0, 0.0, 2.0, 260.0, 1830.0)
    f.box("walk_w_edge", "band", -1620.0, 35.0, 0.0, 2.4, 12.0, 1830.0)
    # drive loop south of the pavilion: asphalt with a painted edge, canopy, valet, pylon
    f.box("drv_loop", "black", 0.0, -1250.0, -2.0, 1.5, 4200.0, 700.0)
    f.box("drv_line", "stone_white", 0.0, -1250.0, 1.5, 2.2, 4200.0, 8.0)
    f.box("drv_kerb_n", "kerb", 0.0, -886.0, -2.0, 4.0, 4200.0, 14.0)
    f.box("drv_kerb_s", "kerb", 0.0, -1605.0, -2.0, 4.0, 4200.0, 14.0)
    drive_canopy(f, -600.0, -1250.0, 1.5, 0.0, club_name, rng)
    pylon(f, 2430.0, -1250.0, 0.0, club_name)   # was in the drive lane at 1900: moved off it
    # lawn edging and planting round the pad
    for px, py in ((-2400.0, 1500.0), (2400.0, 1500.0), (-2400.0, -1500.0), (2400.0, -1500.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, px, -860.0, 0.0)
    for px, py in ((-2850.0, -1850.0), (2850.0, -1850.0), (-2850.0, 1850.0), (2850.0, 1850.0)):
        palm(f, px, py, -4.0, height=560.0, label="site_palm")
        f.ell("palm_uplight", "uplight", px + 120.0, py, -2.0, 9.0, 9.0, 3.0)
    for px in range(-2000, 2001, 400):
        f.mesh_h("lawn_shrub", "shrub", float(px), 1960.0, -4.0, 62.0)
    bench(f, 2200.0, 900.0, 0.0, yaw=180.0)
    bench(f, -2200.0, 900.0, 0.0, yaw=180.0)
    b.light("club_light", cx - 600.0, cy - 1250.0, pz + 420.0, 220.0, 1200.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd, foot=None):
    """The club's ground: a grass apron, a paved pad with a darker paver border and a kerb
    ring, all carried down to the lowest ground under the site (no floating edge).
    Returns the pad top the club stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    base = (gz - 40.0) if foot is None else min(foot - 20.0, gz - 40.0)
    b.slab("grass_soil", "soil", cx, cy, base, gz + 6.0, 2 * gx, 2 * gd)
    b.slab("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.slab("pad_body", "soil", cx, cy, base, gz + 10.0, 2 * hw, 2 * hd)
    b.slab("pad_top", "pave", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    for px, py, sx, sy in ((cx, y0 + 30.0, 2 * hw, 60.0),
                          (x0 + 30.0, cy, 60.0, 2 * hd - 120.0), (x1 - 30.0, cy, 60.0, 2 * hd - 120.0)):
        b.slab("pad_border", "band", px, py, gz + 16.0, gz + 16.6, sx, sy)
    b.slab("kerb_n", "kerb", cx, y1 - 15.0, base, gz + 31.0, 2 * hw, 30.0)
    b.slab("kerb_s", "kerb", cx, y0 + 15.0, base, gz + 31.0, 2 * hw, 30.0)
    b.slab("kerb_e", "kerb", x1 - 15.0, cy, base, gz + 31.0, 30.0, 2 * hd)
    b.slab("kerb_w", "kerb", x0 + 15.0, cy, base, gz + 31.0, 30.0, 2 * hd)
    return gz + 16.0


def try_block(b, clear, block, district, club_name, names, rng):
    """Try the block's centre as a club site. Returns the club centre or None."""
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
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    for i in range(1, 4):                       # a 4 x 4 grid: the pad is carried to the lowest ground
        for j in range(1, 4):
            pts.append((cx - hw + i * (2 * hw / 4.0), cy - hd + j * (2 * hd / 4.0)))
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0,
                           what=f"club {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd, foot=min(zs))
        build_club(local, cx, cy, pz, club_name, names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0)
    b.merge(local)
    log(f"built {club_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pscx-club")
    built = []                  # (district, block, cx, cy)

    for district in RING2_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pscx-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, club_names, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a club")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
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
