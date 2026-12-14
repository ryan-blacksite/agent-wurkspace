"""par_mezcal_cantinas (SWARM.md job 959, label prefix pmcx_, folder City/Paradise/MezcalCantinas).

SWARM.md table row 959, word for word:
"| 959 | `par_mezcal_cantinas` | Mezcal cantinas: open-front cantinas with tiled bars, string lights, "
"low lounge chairs and street patios | `pmcx_` | `City/Paradise/MezcalCantinas` |  | open |"

Governing rules (RULES.md "City build-out rules", SWARM.md utopia note Dec 13 and job 959's row):
additions only, own prefix and folder, city_clear.Clearance(own_prefix="pmcx_") before every piece,
stand on clear.ground(x, y), skip and log where that finds nothing usable. Invented names, no people,
no real brands, no browns on furniture or facades, never Ryan's tower, never inside another job's
footprint, clear of the River Walk keep-out, never on roads, crossings or tram lines. Every RULES.md
review pass holds. No final pass.

What it builds (found at run time, nothing guessed in advance): up to four open-front mezcal cantinas,
one per district tried in order (Old Town, the Arts District, Northwest, the Lagoon Resort resort
blocks), each on the first block whose centre fits a clear 48 x 36 m site (traced land, flat enough,
clear of buildings, clear of the River Walk keep-out, never in bay water). Each cantina:
  - a stepped stone pad (48 x 36 m) built down from the lowest traced ground, with a kerb ring, a
    grass apron outside it, and a 4 m entry walk through the front kerb;
  - an open-front pavilion: cream-render back and side walls with teal tile wainscot, stone pilasters,
    five stone columns carrying a deep roof slab with beams underneath, the front fully open between
    the columns and the side-wall ends, and a lit invented-name sign board on the front fascia;
  - a tiled bar across the back: charcoal body, teal tile face with a talavera accent stripe and brass
    trim, a stone top with a warm LED strip under its overhang, a brass foot rail, six bar stools, and
    a back-bar counter with a glowing back panel, brass pilasters, three glass shelves with light
    lines and rows of bottles standing on them; three brass pendants over the counter;
  - seating to hang out in: lounge-chair pairs round low tables inside and on the front patio, a stone
    fire bowl between the patio pairs, high cocktail tables with stools, side tables with lamps;
  - the street patio in front: festoon string lights on sagging wires between the roof front and six
    black poles round the patio, agave planters flanking the entry, flower troughs along the sides,
    bollards at the entry, an A-frame menu stand facing out, and warm shadowless light inside, on the
    patio and at the entry.
Repeated parts are instanced (one ISM actor per part, mesh and material); lights cast no shadows.
Existing materials and meshes only, first choice first, every path checked under unreal/Content/ on
this branch; a missing material stops the run before anything is destroyed. The hangout kit's lounge
chairs, low tables, bar stools, planters and bottles are used when they load (sizes read from each
mesh's own bounds), with built engine-shape fallbacks otherwise.

Safety: the only actors ever destroyed are pmcx_* from a previous run of this script (destroyed after
every material and kit mesh has loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_mezcal_cantinas.py"
Log: par_mezcal_cantinas.txt next to this script. Safe to re-run (destroys only pmcx_* first).
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pmcx_"
FOLDER = "City/Paradise/MezcalCantinas"

SF = "/Game/City/Storefronts/"
SFM = SF + "MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
HT = "/Game/City/Hangout/Downtown/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed (RULES checklist item 8). Every path checked under unreal/Content/ here.
MATS = {
    "pave": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "pave_border": [LX + "M_Lifex_PaverBorder", SFM + "MI_SF_PaleStone"],
    "stone": [SFM + "MI_SF_PaleStone", PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "render": [RB + "M_RBT_Render", SFM + "MI_SF_PaintCream"],
    "tile_teal": [HT + "M_Hrtx_PoolTile", "/Game/City/Shops/M_CAF_TileCharcoal"],
    "tile_charcoal": ["/Game/City/Shops/M_CAF_TileCharcoal", PLZ + "M_PLZ_StoneDark"],
    "terra": [RB + "M_RBT_Terracotta", LX + "M_Lifex_UmbTerracotta"],
    "mat_floor": ["/Game/City/Shops/M_CAF_TileCharcoal", PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", SFM + "MI_SF_BlackMetal"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SFM + "MI_SF_BlackMetal"],
    "brass": [SFM + "MI_SF_BrassGold"],
    "glass": [SFM + "MI_SF_Glass", SFM + "MI_SF_GlassUpper"],
    "amber": [SFM + "MI_SF_Amber"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "led": [SFM + "MI_SF_WarmStrip", LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "fabric_slate": [HT + "M_Hrtx_FabricSlate"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SFM + "MI_SF_AwningCream"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "leaf_light": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SFM + "MI_SF_PaleStone"],
    "grass": [PD + "MI_ParkX_Grass"],
    "kerb": [PD + "MI_ParkX_Kerb", LX + "M_Lifex_PaverBorder"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "candle": [LX + "M_Lifex_Candle"],
    "coal": [HT + "M_Hrtx_Coal", LX + "M_Lifex_Black"],
    "flame": [HT + "M_Hrtx_Flame", LX + "M_Lifex_BulbAmber"],
    "ht_black": [HT + "M_Hrtx_BlackMetal"],
    "ht_stone": [HT + "M_Hrtx_StoneMid"],
    "ht_stone_pale": [HT + "M_Hrtx_StonePale"],
    "ht_soil": [HT + "M_Hrtx_Soil"],
    "bottle_amber": [HT + "M_Hrtx_BottleAmber", SFM + "MI_SF_Bottle"],
    "bottle_clear": [HT + "M_Hrtx_BottleClear", SFM + "MI_SF_Bottle"],
    "bottle_green": [HT + "M_Hrtx_BottleGreen", SFM + "MI_SF_Bottle"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# Real Content meshes from the hangout kit (pivots at the floor, centred). Where a piece is fitted
# (stools, bottles, planter, chair-pair spacing) its size is read from the mesh's own bounds at run
# time, so nothing floats or sinks; every kit piece keeps a built engine-shape fallback.
MESHES = {
    "chair_frame": HT + "SM_Hrtx_LoungeFrame",
    "chair_fabric": HT + "SM_Hrtx_LoungeFabric",
    "ctable_frame": HT + "SM_Hrtx_CtableFrame",
    "ctable_top": HT + "SM_Hrtx_CtableTop",
    "stool_metal": HT + "SM_Hrtx_StoolMetal",
    "stool_seat": HT + "SM_Hrtx_StoolSeat",
    "planter": HT + "SM_Hrtx_PlanterStone",
    "planter_cope": HT + "SM_Hrtx_PlanterCope",
    "planter_soil": HT + "SM_Hrtx_PlanterSoil",
    "bottle": HT + "SM_Hrtx_Bottle",
}
MESH_OK = {}
MESH_BB = {}

NAME_POOL = ["LA CANTINA DEL MAGUEY", "MEZCALERIA OAXACA", "CASA AGAVE",
             "LA MILAGROSA", "EL ESPIRITU SANTO", "CANTINA LUNA DE AGUA",
             "MEZCALERIA DEL SOL", "LA FLOR DE MAGUEY", "CASA MEZCAL",
             "EL CORAZON DE AGAVE", "LA LEYENDA", "CANTINA SAN MIGUEL"]
NAME_STEMS = ["Agave", "Maguey", "Oaxaca", "Milpa", "Sol", "Luna", "Corazon",
              "Leyenda", "Flor", "Tierra", "Viento", "Semilla"]
NAME_TAILS = ["Cantina", "Mezcaleria", "Casa", "Bar"]

# district key (outskirts_plan), tried in order; one cantina per district at most
DISTRICT_ORDER = ["oldtown", "west", "northwest", "resort"]
SITE_W, SITE_D = 4800.0, 3600.0      # along the front (ly), depth back-to-patio (lx)
HALF_W, HALF_D = SITE_W / 2.0, SITE_D / 2.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
WATER_Z = -3750.0
MAX_CANTINAS = 4
MAX_LIGHTS = 12
ROOF_TOP = 368.0                      # roof slab top, over the pad
POLE_TOP = 430.0                      # festoon pole top, over the pad
_pair_d = [None]
_stool_logged = [False]

LOG = []
COUNT = {}
SKIPPED = []
MOVED = []
M = {}
_text_mat = [None]
SEQ = {"text": 0, "light": 0}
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


def moved(msg):
    MOVED.append(str(msg))
    log("MOVED: " + str(msg))


def load_materials():
    """Existing materials only, first choice first. A missing material stops the run before
    anything is destroyed (RULES.md checklist item 8); a missing kit mesh is logged and its
    builder falls back to the built piece."""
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
        ok = bool(eal.does_asset_exist(path)) and unreal.load_asset(path) is not None
        if ok:
            try:
                mesh_bb(key)
            except Exception as e:  # noqa: BLE001
                ok = False
                log(f"  note: kit mesh {key} bounds not read ({e}); built fallback used")
        MESH_OK[key] = ok
    missing = sorted(k for k, ok in MESH_OK.items() if not ok)
    log(f"materials: {len(M)} existing assets loaded, none created; kit meshes "
        f"{len(MESHES) - len(missing)}/{len(MESHES)} present"
        + (f" (missing: {', '.join(missing)}: built fallbacks)" if missing else ""))
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should always exist): {path}")


def mesh_bb(key):
    """(min_x, max_x, min_y, max_y, min_z, max_z) of a kit mesh, cached."""
    if key not in MESH_BB:
        sm = unreal.load_asset(MESHES[key])
        bb = sm.get_bounding_box()
        MESH_BB[key] = (float(bb.min.x), float(bb.max.x), float(bb.min.y), float(bb.max.y),
                        float(bb.min.z), float(bb.max.z))
    return MESH_BB[key]


def mesh_top(key, s=1.0):
    return mesh_bb(key)[5] * s


def mesh_span(key):
    b = mesh_bb(key)
    return max(1.0, b[1] - b[0], b[3] - b[2])


class Names:
    """Invented cantina names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self):
        self.pool = list(NAME_POOL)
        random.Random(OP.seed("pmcx-names")).shuffle(self.pool)
        self.stems = list(NAME_STEMS)
        self.rng = random.Random(OP.seed("pmcx-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"LA {self.rng.choice(NAME_TAILS).upper()} {self.rng.choice(self.stems)}".upper()
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pmcx_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for m_ in comp.get_materials():
        if m_ is None or not hasattr(m_, "get_base_material"):
            continue
        base = m_.get_base_material()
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "led", "flower", "candle", "shelf", "counter",
             "amber", "flame", "bottle", "grass_top")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A cantina builds into its own Batch, merged only when
    the whole cantina succeeds, so a failed cantina leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, bool(shadow)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, s=1.0, shadow=True):
        """One instance of a real Content mesh (mk None keeps the mesh's own material)."""
        if not MESH_OK.get(key):
            return False
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s), shadow=shadow)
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
        for (label, mesh, mk, shadow), ts in sorted(
                self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]), kv[0][3])):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    if _text_mat[0] is None:
        _text_mat[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_PLAIN)
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log(f"  point light {label} skipped: cap {MAX_LIGHTS} reached (emissive only)")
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
    """A local offset (lx forward/outward, ly left/along) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx toward the patio front, ly along it, z up from oz (the pad top).
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along lx), sy (along ly)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch, roll, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder of a given length centred at zc (pitch 90 = along lx, roll 90 = along ly)."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z0, yaw=0.0, s=1.0, shadow=True):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, mk, x, y, self.oz + z0, self.yaw + yaw, s=s, shadow=shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over bay water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - WATER_Z) <= WATER_TOL:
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
def planter(f, rng, lx, ly, z0):
    """A stone planter with soil, a clipped shrub and a ring of flowers (kit meshes when present,
    a tightened engine-shape pot otherwise). Stands on the frame's surface at z0."""
    if MESH_OK.get("planter") and MESH_OK.get("planter_cope") and MESH_OK.get("planter_soil"):
        s = max(0.4, min(1.8, 88.0 / mesh_span("planter")))
        f.mesh("pl_pot", "planter", "ht_stone", lx, ly, z0, s=s)
        f.mesh("pl_cope", "planter_cope", "ht_stone_pale", lx, ly, z0, s=s)
        f.mesh("pl_soil", "planter_soil", "ht_soil", lx, ly, z0, s=s)
        rim = z0 + max(mesh_top("planter", s), mesh_top("planter_cope", s), mesh_top("planter_soil", s))
        f.ell("pl_shrub", "shrub", lx, ly, rim + 24.0, 32.0, 32.0, 26.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 28.0 * s, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold")), x, y,
                  rim + 4.0, 7.0, 7.0, 5.0)
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
        f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold")), x, y,
                  z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def agave_planter(f, rng, lx, ly, z0):
    """An agave in a stone pot at the patio corners: pot, soil, a rosette of thick leaves round a
    dark centre (built leaves; no kit agave exists)."""
    pf = f.sub(lx, ly, dz=z0)
    pf.cyl("ag_plinth", "stone", 0.0, 0.0, -2.0, 8.0, 46.0)
    pf.cyl("ag_pot", "planter", 0.0, 0.0, 8.0, 58.0, 40.0)
    pf.cyl("ag_lip", "stone", 0.0, 0.0, 58.0, 66.0, 44.0)
    pf.cyl("ag_soil", "soil", 0.0, 0.0, 66.0, 68.0, 36.0)
    pf.ell("ag_core", "leaf", 0.0, 0.0, 82.0, 16.0, 16.0, 18.0)
    for k in range(9):
        a = math.radians(k * 40.0 + rng.choice((0.0, 10.0, -8.0)))
        dx, dy = 26.0 * math.cos(a), 26.0 * math.sin(a)
        pf.ell("ag_leaf", "leaf" if k % 2 else "leaf_light", dx, dy, 80.0, 20.0, 8.0, 7.0,
               yaw=math.degrees(a))
    bump("agave planters")


def flower_trough(f, lx, ly, z0, along="x"):
    """A long stone trough with soil, clipped shrubs and flowers, bedded 0.6 cm into the pad top.
    along='x' runs it along ly (the patio sides); pieces butt edge to edge, soil top below the rim."""
    tf = f.sub(lx, ly, dz=z0)
    if along == "x":
        for dx in (-13.0, 13.0):
            tf.box("tr_wall", "planter", dx, 0.0, -0.6, 44.0, 6.0, 170.0)
            tf.box("tr_rim", "planter", dx, 0.0, 44.0, 50.0, 10.0, 178.0)
        for dy in (-82.0, 82.0):
            tf.box("tr_wall", "planter", 0.0, dy, -0.6, 44.0, 20.0, 6.0)
            tf.box("tr_rim", "planter", 0.0, dy, 44.0, 50.0, 28.0, 10.0)
        tf.box("tr_plinth", "planter", 0.0, 0.0, -0.6, 3.0, 36.0, 182.0)
        tf.box("tr_soil", "soil", 0.0, 0.0, 40.0, 45.0, 20.0, 158.0)
        for dy in (-52.0, 0.0, 52.0):
            tf.ell("tr_shrub", "leaf", 0.0, dy, 52.0, 14.0, 27.0, 15.0)
        for i, dy in enumerate((-64.0, -26.0, 26.0, 64.0)):
            tf.ell("tr_flower", "flower_red" if i % 2 == 0 else "flower_gold",
                   -6.0 if i % 2 == 0 else 6.0, dy, 47.0, 6.0, 6.0, 4.0)
    else:
        for dy in (-13.0, 13.0):
            tf.box("tr_wall", "planter", 0.0, dy, -0.6, 44.0, 170.0, 6.0)
            tf.box("tr_rim", "planter", 0.0, dy, 44.0, 50.0, 178.0, 10.0)
        for dx in (-82.0, 82.0):
            tf.box("tr_wall", "planter", dx, 0.0, -0.6, 44.0, 6.0, 20.0)
            tf.box("tr_rim", "planter", dx, 0.0, 44.0, 50.0, 10.0, 28.0)
        tf.box("tr_plinth", "planter", 0.0, 0.0, -0.6, 3.0, 182.0, 36.0)
        tf.box("tr_soil", "soil", 0.0, 0.0, 40.0, 45.0, 158.0, 20.0)
        for dx in (-52.0, 0.0, 52.0):
            tf.ell("tr_shrub", "leaf", dx, 0.0, 52.0, 27.0, 14.0, 15.0)
        for i, dx in enumerate((-64.0, -26.0, 26.0, 64.0)):
            tf.ell("tr_flower", "flower_red" if i % 2 == 0 else "flower_gold", dx,
                   -6.0 if i % 2 == 0 else 6.0, 47.0, 6.0, 6.0, 4.0)
    bump("flower troughs")


def club_chair_built(cf):
    """Engine-shape fallback: a low lounge chair in near-black with brass feet. Local frame:
    faces +lx, stands on z 0."""
    cf.box("chair_seat", "black", 0.0, 0.0, 34.0, 48.0, 72.0, 68.0)
    cf.box("chair_cushion", "fabric_slate", 0.0, 2.0, 48.0, 56.0, 60.0, 56.0)
    cf.boxc("chair_back", "black", -34.0, 0.0, 84.0, 14.0, 72.0, 68.0, pitch=-8.0)
    cf.boxc("chair_back_pad", "fabric_slate", -27.0, 0.0, 84.0, 9.0, 56.0, 56.0, pitch=-8.0)
    for sy in (-1.0, 1.0):
        cf.box("chair_arm", "black", 2.0, sy * 39.0, 48.0, 78.0, 68.0, 12.0)
        cf.box("chair_arm_top", "fabric_slate", 2.0, sy * 39.0, 78.0, 84.0, 70.0, 14.0)
        for sx in (-26.0, 30.0):
            cf.cyl("chair_foot", "brass", sx, sy * 32.0, -2.0, 6.0, 3.0)
    bump("lounge chairs")


def lounge_chair(f, lx, ly, z0, yaw=0.0):
    """A low lounge chair facing +lx at yaw 0 (the kit mesh faces +x unturned, so it needs no
    extra turn in this frame); the built fallback otherwise. Stands on z0."""
    cf = f.sub(lx, ly, yaw, z0)
    if MESH_OK.get("chair_frame") and MESH_OK.get("chair_fabric"):
        cf.mesh("chair_frame", "chair_frame", None, 0.0, 0.0, 0.0)
        cf.mesh("chair_fabric", "chair_fabric", None, 0.0, 0.0, 0.0)
        bump("lounge chairs (kit)")
    else:
        club_chair_built(cf)


def low_table(f, lx, ly, z0, rng):
    """A low cocktail table with a candle and two poured glasses (kit table when present)."""
    if MESH_OK.get("ctable_frame") and MESH_OK.get("ctable_top"):
        f.mesh("lot_frame", "ctable_frame", "ht_black", lx, ly, z0)
        f.mesh("lot_top", "ctable_top", "ht_stone_pale", lx, ly, z0)
        top = z0 + mesh_top("ctable_top")
        tf = f.sub(lx, ly, dz=z0)
        tf.cyl("lot_candle", "candle", 10.0, -6.0, top - z0, top - z0 + 12.0, 2.8)
        tf.ell("lot_flame", "bulb_warm", 10.0, -6.0, top - z0 + 15.0, 1.8, 1.8, 2.8)
        for a in (140.0, 220.0):
            gx, gy = rel(0.0, 0.0, a, 22.0, 0.0)
            tf.cyl("lot_glass", "glass", gx, gy, top - z0, top - z0 + 10.0, 3.0)
            tf.cyl("lot_pour", "amber", gx, gy, top - z0, top - z0 + 5.0, 2.2)
    else:
        tf = f.sub(lx, ly, dz=z0)
        tf.cyl("lot_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
        tf.cyl("lot_stem", "black", 0.0, 0.0, 2.0, 44.0, 4.0)
        tf.cyl("lot_top", "stone", 0.0, 0.0, 44.0, 50.0, 52.0)
        tf.cyl("lot_rim", "brass", 0.0, 0.0, 42.0, 45.0, 53.0)
        tf.cyl("lot_candle", "candle", 10.0, -6.0, 50.0, 62.0, 2.8)
        tf.ell("lot_flame", "bulb_warm", 10.0, -6.0, 65.0, 1.8, 1.8, 2.8)
        for a in (140.0, 220.0):
            gx, gy = rel(0.0, 0.0, a, 24.0, 0.0)
            tf.cyl("lot_glass", "glass", gx, gy, 50.0, 60.0, 3.0)
            tf.cyl("lot_pour", "amber", gx, gy, 50.0, 55.0, 2.2)
    bump("low tables")


def table_lamp(f, lx, ly, z0):
    """A low table lamp: brass stem, glowing drum shade, warm bulb inside."""
    f.cyl("lamp_base", "brass", lx, ly, z0, z0 + 4.0, 10.0)
    f.cyl("lamp_stem", "brass", lx, ly, z0 + 4.0, z0 + 34.0, 1.8)
    f.cyl("lamp_shade", "glow_warm", lx, ly, z0 + 34.0, z0 + 52.0, 13.0)
    f.cyl("lamp_cap", "black", lx, ly, z0 + 51.0, z0 + 55.0, 13.5)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, z0 + 42.0, 3.0, 3.0, 4.0)
    bump("table lamps")


def side_table_with_lamp(f, lx, ly, z0):
    """A small side table between two chairs with a low lamp on top."""
    f.box("side_top", "stone", lx, ly, z0 + 44.0, z0 + 49.0, 44.0, 44.0)
    f.box("side_body", "black", lx, ly, z0 - 2.0, z0 + 44.0, 30.0, 30.0)
    f.box("side_trim", "brass", lx, ly, z0 + 40.0, z0 + 44.0, 32.0, 32.0)
    table_lamp(f, lx, ly, z0 + 49.0)
    bump("side tables")


def chair_pair(f, lx, ly, z0, yaw, rng):
    """Two lounge chairs facing each other across a low table, lamp side table behind.
    Chair spacing is measured from the kit bounds so fronts never overlap the table."""
    pf = f.sub(lx, ly, yaw, z0)
    if _pair_d[0] is None:
        d = 95.0
        if MESH_OK.get("ctable_top") and MESH_OK.get("chair_frame"):
            try:
                tb = mesh_bb("ctable_top")
                cb = mesh_bb("chair_frame")
                d = max(95.0, (tb[1] - tb[0]) / 2.0 + 10.0 + (cb[1] - cb[0]) / 2.0)
            except Exception:  # noqa: BLE001
                d = 95.0
        _pair_d[0] = d
        if abs(d - 95.0) > 0.5:
            moved(f"chair pairs: chairs at +-95 -> +-{d:.0f} cm so the kit table and chair "
                  f"fronts keep a 10 cm gap")
    d = _pair_d[0]
    lounge_chair(pf, 0.0, -d, 0.0, yaw=90.0)
    lounge_chair(pf, 0.0, d, 0.0, yaw=-90.0)
    low_table(pf, 0.0, 0.0, 0.0, rng)
    side_table_with_lamp(pf, -95.0, 0.0, 0.0)
    bump("chair pairs")


def bar_stool(f, lx, ly, z0):
    """A bar stool with its seat at a real bar height (76 cm), kit meshes fitted to that."""
    if MESH_OK.get("stool_seat") and MESH_OK.get("stool_metal"):
        s = max(0.5, min(1.6, 76.0 / max(1.0, mesh_top("stool_seat"))))
        if not _stool_logged[0]:
            _stool_logged[0] = True
            log(f"bar stools: kit meshes fitted to a 76 cm seat top, scale {s:.2f}")
        f.mesh("bar_stool", "stool_metal", "ht_black", lx, ly, z0, s=s)
        f.mesh("bar_stool_seat", "stool_seat", "fabric_slate", lx, ly, z0, s=s)
    else:
        f.cyl("stool_seat", "fabric_slate", lx, ly, z0 + 70.0, z0 + 76.0, 17.0)
        f.cyl("stool_stem", "dark_metal", lx, ly, z0 - 2.0, z0 + 70.0, 2.6)
        f.cyl("stool_foot", "brass", lx, ly, z0 + 12.0, z0 + 15.0, 14.0)
    bump("bar stools")


def high_table(f, lx, ly, z0):
    """A round high cocktail table (105 cm) with a brass-rimmed stone top, two poured glasses."""
    tf = f.sub(lx, ly, dz=z0)
    tf.cyl("ht_foot", "black", 0.0, 0.0, 0.0, 4.0, 24.0)
    tf.cyl("ht_stem", "black", 0.0, 0.0, 4.0, 98.0, 3.0)
    tf.cyl("ht_collar", "brass", 0.0, 0.0, 88.0, 93.0, 5.0)
    tf.cyl("ht_top", "stone", 0.0, 0.0, 98.0, 105.0, 38.0)
    tf.cyl("ht_rim", "brass", 0.0, 0.0, 97.0, 99.0, 38.5)
    for a in (60.0, 240.0):
        gx, gy = rel(0.0, 0.0, a, 16.0, 0.0)
        tf.cyl("ht_glass", "glass", gx, gy, 105.0, 115.0, 3.0)
        tf.cyl("ht_pour", "amber", gx, gy, 105.0, 110.0, 2.2)
    bump("high tables")


def fire_bowl(f, lx, ly, z0):
    """A stone fire bowl on the patio: stepped base, stone bowl, glowing coals and flames."""
    ff = f.sub(lx, ly, dz=z0)
    ff.cyl("fire_base", "stone_dark", 0.0, 0.0, -2.0, 10.0, 78.0)
    ff.cyl("fire_ped", "stone", 0.0, 0.0, 10.0, 30.0, 52.0)
    ff.cyl("fire_bowl", "dark_metal", 0.0, 0.0, 30.0, 48.0, 68.0)
    ff.cyl("fire_rim", "stone_dark", 0.0, 0.0, 48.0, 56.0, 70.0)
    ff.ell("fire_coals", "coal", 0.0, 0.0, 54.0, 52.0, 52.0, 10.0)
    rng_f = random.Random(7101)
    for k in range(7):
        a = math.radians(k * 51.4 + rng_f.choice((0.0, 8.0)))
        fx, fy = 30.0 * math.cos(a), 30.0 * math.sin(a)
        ff.ell("fire_flame", "flame", fx, fy, 68.0, 7.0, 7.0, 16.0)
    ff.ell("fire_flame_c", "bulb_amber", 0.0, 0.0, 74.0, 10.0, 10.0, 20.0)
    bump("fire bowls")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def menu_stand(f, lx, ly, z0):
    """An A-frame menu stand facing +lx: two black boards at a brass hinge, a cream panel with
    dark menu lines pitched flush with the street face, and brass feet."""
    mf = f.sub(lx, ly, dz=z0)
    for sdk in (-16.0, 16.0):
        mf.ell("menu_foot", "brass", sdk, 0.0, 2.6, 3.2, 3.2, 2.6)
    mf.boxc("menu_front", "black", 12.0, 0.0, 47.0, 3.0, 58.0, 88.0, pitch=12.0)
    mf.boxc("menu_back", "black", -12.0, 0.0, 47.0, 3.0, 58.0, 88.0, pitch=-12.0)
    mf.boxc("menu_hinge", "brass", 0.0, 0.0, 89.0, 5.0, 62.0, 5.0)
    pcx = 12.0 + 2.2 * math.cos(math.radians(12.0))
    pcz = 47.0 + 2.2 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", "fabric_cream", pcx, 0.0, pcz, 1.2, 50.0, 74.0, pitch=12.0)
    for h in (-24.0, -8.0, 8.0, 24.0):
        lx2 = pcx + 1.1 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.1 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", "black", lx2, 0.0, lz2, 0.8, 38.0, 2.2, pitch=12.0)
    bump("menu stands")


def festoon(f, lx0, ly0, z0, lx1, ly1, z1, sag=60.0, step=300.0):
    """A sagging wire with warm bulbs between two frame points (above head height).
    Wire segments are square beams; positive pitch raises local +x toward the far end
    (the tiki bar() convention), so segment ends meet at the joints."""
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    zz0, zz1 = f.oz + z0, f.oz + z1
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    zz0 + (zz1 - zz0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        seg = math.hypot(hl, dz)
        if seg < 0.5:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        f.b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                seg, 1.0, 1.0, yaw, pitch)
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fest_socket", "black", p[0], p[1], p[2] - 1.5, 3.0, 1.6)
        f.b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0,
                3.4, 3.4, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ pad
def build_pad(b, cx, cy, gz, zbase, yaw, rng):
    """The cantina ground: stepped stone pad (body, border course, tile field with 1 cm joints),
    a kerb ring outside it (front kerb split for the entry), and a grass apron ring outside the kerb.
    Returns the pad-top frame. The pad top is gz + 16.5; every piece stands on it (or z0 on it)."""
    f = Frame(b, cx, cy, gz + 16.5, yaw)
    # body down to the lowest ground, border course, then the tile field on top
    f.box("pad_body", "stone_dark", 0.0, 0.0, zbase - (gz + 16.5), -1.5, SITE_D, SITE_W)
    tile = 400.0
    nx = int(SITE_D // tile)
    ny = int(SITE_W // tile)
    for ix in range(nx):
        for iy in range(ny):
            lx = -HALF_D + (ix + 0.5) * tile
            ly = -HALF_W + (iy + 0.5) * tile
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "pave_border" if (ix in (0, nx - 1) or iy in (0, ny - 1)) else \
                ("stone" if h == 0 else ("pave_border" if h in (5, 17) else "pave"))
            f.box("pad_tile", mk, lx, ly, -1.5, 0.0, tile - 1.0, tile - 1.0)
    # kerb ring just outside the paving: base plus a cap 2 cm proud of the tile top.
    # The front (+lx) kerb is split at the entry (|ly| < 250 stays open).
    kz0 = zbase - (gz + 16.5)
    for (lx, ly, sx, sy) in ((-(HALF_D + 15.0), 0.0, 30.0, SITE_W + 60.0),
                             (0.0, HALF_W + 15.0, SITE_D, 30.0),
                             (0.0, -(HALF_W + 15.0), SITE_D, 30.0)):
        f.box("kerb_base", "kerb", lx, ly, kz0, -4.5, sx, sy)
        f.box("kerb_cap", "kerb", lx, ly, -4.5, 2.0, sx + 4.0, sy + 4.0)
    for sgn in (-1.0, 1.0):
        seg_ly = sgn * (250.0 + (HALF_W - 250.0) / 2.0)
        seg_len = HALF_W - 250.0
        f.box("kerb_base", "kerb", HALF_D + 15.0, seg_ly, kz0, -4.5, 30.0, seg_len)
        f.box("kerb_cap", "kerb", HALF_D + 15.0, seg_ly, -4.5, 2.0, 34.0, seg_len + 4.0)
    # grass apron ring outside the kerb (never under the paving)
    ap = 330.0
    gx0, gx1 = -(HALF_D + 30.0), HALF_D + 30.0
    gy0, gy1 = -(HALF_W + 30.0), HALF_W + 30.0
    for (lx0, lx1, ly0, ly1) in ((gx0, gx1, gy0, gy0 - ap), (gx0, gx1, gy1 + ap, gy1),
                                (gx0 - ap, gx0, gy0, gy1), (gx1, gx1 + ap, gy0, gy1)):
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        f.box("grass_soil", "soil", mx, my, kz0, -6.5, abs(lx1 - lx0), abs(ly1 - ly0))
        f.box("grass_top", "grass", mx, my, -6.5, -0.5, abs(lx1 - lx0), abs(ly1 - ly0))
    # entry walk through the front kerb gap, top 2 cm under the pad, sitting on the apron soil
    f.box("entry_walk", "pave_border", HALF_D + 180.0, 0.0, -6.5, -2.0, 330.0, 500.0)
    f.box("entry_walk_top", "pave", HALF_D + 180.0, 0.0, -2.0, -0.4, 330.0, 500.0)
    bump("pads")
    return f


# ------------------------------------------------------------------ the cantina
def tiled_bar(f):
    """The tiled bar across the back of the pavilion, with the back-bar bottle shelves.
    The bar front faces +lx (the stools and the open front). Counter top at z 114."""
    bf = f.sub(-1250.0, 0.0)
    # charcoal body, teal tile face proud of it, talavera accent stripe, brass trim
    bf.box("bar_body", "tile_charcoal", 0.0, 0.0, 0.0, 108.0, 70.0, 3600.0)
    bf.box("bar_tile_face", "tile_teal", 38.0, 0.0, 12.0, 96.0, 6.0, 3560.0)
    bf.box("bar_trim_top", "brass", 39.0, 0.0, 96.0, 100.0, 8.0, 3560.0)
    bf.box("bar_trim_base", "brass", 39.0, 0.0, 8.0, 12.0, 8.0, 3560.0)
    accent = ("tile_teal", "stone", "terra")
    for i in range(44):
        ly = -1700.0 + (i + 0.5) * (3400.0 / 44.0)
        bf.box("bar_talavera", accent[i % 3], 41.0, ly, 84.0, 96.0, 4.0, 3400.0 / 44.0 - 3.0)
    # stone top with a bull-nose front rod and a warm LED strip under the front overhang
    bf.box("bar_top", "stone", 15.0, 0.0, 108.0, 114.0, 150.0, 3680.0)
    bf.rod("bar_nose", "stone", 90.0, 0.0, 111.0, 3680.0, 3.0, roll=90.0)
    bf.box("bar_led", "led", 82.0, 0.0, 104.0, 107.0, 3.0, 3520.0)
    # brass foot rail on brackets, clear of the tile face
    bf.rod("bar_footrail", "brass", 85.0, 0.0, 24.0, 3400.0, 2.0, roll=90.0)
    for ly in (-1500.0, -500.0, 500.0, 1500.0):
        bf.box("bar_rail_arm", "brass", 60.0, ly, 22.0, 26.0, 50.0, 4.0)
    # glasses on the top
    for i, ly in enumerate((-900.0, -300.0, 300.0, 900.0)):
        bf.cyl("bar_glass", "glass", 30.0, ly, 114.0, 124.0, 3.2)
        bf.cyl("bar_pour", "amber", 30.0, ly, 114.0, 119.0, 2.2)
    bump("tiled bars")
    # back-bar: worktop against the back wall, glowing panel on the wall face, three glass
    # shelves butted to the wall with bottles standing on them (bk origin at local lx -1660,
    # so the wall face -1700 is local -40 and the shelf front edge is local +32)
    bk = f.sub(-1660.0, 0.0)
    bk.box("back_counter", "black", 0.0, 0.0, 0.0, 92.0, 80.0, 3600.0)
    bk.box("back_counter_top", "stone", 0.0, 0.0, 92.0, 98.0, 88.0, 3660.0)
    bk.box("back_glow", "counter_glow", -38.0, 0.0, 120.0, 300.0, 4.0, 3540.0)
    for sgn in (-1.0, 1.0):
        bk.box("back_pilaster", "brass", -34.0, sgn * (1800.0 - 10.0), 118.0, 302.0, 8.0, 20.0)
    bk.box("back_toprail", "brass", -34.0, 0.0, 300.0, 308.0, 8.0, 3540.0)
    rng_b = random.Random(47)
    for sz in (138.0, 208.0, 278.0):
        bk.box("back_shelf", "glass", -4.0, 0.0, sz, sz + 3.0, 72.0, 3480.0)
        bk.box("back_shelf_light", "shelf_glow", 34.0, 0.0, sz - 4.0, sz - 2.0, 3.0, 3440.0)
        n = 16
        for i in range(n):
            ly = -1680.0 + i * (3360.0 / (n - 1))
            h = 24.0 + rng_b.choice((0.0, 3.0, 6.0))
            mk = rng_b.choice(("bottle_amber", "bottle_clear", "bottle_green"))
            if MESH_OK.get("bottle"):
                s = max(0.3, min(2.0, h / max(1.0, mesh_top("bottle"))))
                bk.mesh("back_bottle", "bottle", mk, -10.0, ly, sz + 3.0, s=s, shadow=False)
            else:
                bk.cyl("back_bottle", mk, -10.0, ly, sz + 3.0, sz + 3.0 + h, 4.2)
                bk.cyl("back_neck", mk, -10.0, ly, sz + 3.0 + h, sz + 7.0 + h, 1.6)
    bump("back bars")
    # pendants over the counter, cords running up to the roof slab underside (z 340)
    for ly in (-1200.0, 0.0, 1200.0):
        pf = f.sub(-1250.0, ly)
        pf.cyl("pend_cord", "black", 0.0, 0.0, 248.0, 340.0, 1.2)
        pf.cyl("pend_shade", "brass", 0.0, 0.0, 224.0, 252.0, 26.0)
        pf.cyl("pend_cap", "black", 0.0, 0.0, 252.0, 256.0, 8.0)
        pf.ell("pend_bulb", "bulb_warm", 0.0, 0.0, 220.0, 5.0, 5.0, 7.0)
    bump("pendants", 3)


def pavilion(f, name, rng):
    """The open-front pavilion over the back two thirds of the pad: render walls with tile
    wainscot, stone pilasters, five front columns, a deep roof with beams and a lit sign."""
    # back wall (lx -1750..-1700) and tile wainscot butted to its inner face
    f.box("back_wall", "render", -1725.0, 0.0, 0.6, 340.0, 50.0, 4800.0)
    f.box("back_wainscot", "tile_teal", -1694.0, 0.0, 0.6, 120.0, 12.0, 4800.0)
    f.box("back_wainscot_trim", "brass", -1694.0, 0.0, 120.0, 124.0, 14.0, 4800.0)
    # side walls: from the back wall to lx +300; the front third stays open (the cantina front)
    for sgn in (-1.0, 1.0):
        ly = sgn * 2375.0
        f.box("side_wall", "render", -700.0, ly, 0.6, 340.0, 2000.0, 50.0)
        f.box("side_wainscot", "tile_teal", -700.0, ly - sgn * 31.0, 0.6, 120.0, 2000.0, 12.0)
        f.box("side_wainscot_trim", "brass", -700.0, ly - sgn * 31.0, 120.0, 124.0, 2000.0, 14.0)
        # stone pilaster capping the open wall end
        f.box("wall_end_pier", "stone", 300.0, ly, 0.6, 344.0, 80.0, 90.0)
        f.box("wall_end_cap", "stone_dark", 300.0, ly, 344.0, 350.0, 92.0, 102.0)
    # back corner pilasters
    for sgn in (-1.0, 1.0):
        f.box("corner_pier", "stone", -1725.0, sgn * 2375.0, 0.6, 344.0, 110.0, 110.0)
    bump("pavilion walls")
    # five columns on the open front line (lx +280): plate, stone shaft, tile band, brass collar, capital
    for ly in (-2200.0, -1100.0, 0.0, 1100.0, 2200.0):
        f.box("col_plate", "black", 280.0, ly, 0.0, 4.0, 40.0, 40.0)
        f.box("col_shaft", "stone", 280.0, ly, 4.0, 312.0, 28.0, 28.0)
        f.box("col_tile", "tile_teal", 280.0, ly, 90.0, 132.0, 32.0, 32.0)
        f.box("col_band", "brass", 280.0, ly, 132.0, 136.0, 33.0, 33.0)
        f.cyl("col_collar", "brass", 280.0, ly, 298.0, 306.0, 18.0)
        f.box("col_capital", "stone", 280.0, ly, 306.0, 330.0, 44.0, 44.0)
    bump("front columns", 5)
    # beam along the column heads, then the roof slab, fascia and underside beams
    f.box("front_beam", "dark_metal", 280.0, 0.0, 330.0, 344.0, 36.0, 4800.0)
    f.box("roof_slab", "render", -710.0, 0.0, 340.0, ROOF_TOP, 2180.0, 5000.0)
    f.box("roof_fascia_front", "dark_metal", 388.0, 0.0, 336.0, ROOF_TOP, 16.0, 5020.0)
    f.box("roof_fascia_back", "dark_metal", -1808.0, 0.0, 336.0, ROOF_TOP, 16.0, 5020.0)
    for sgn in (-1.0, 1.0):
        f.box("roof_fascia_side", "dark_metal", -710.0, sgn * 2508.0, 336.0, ROOF_TOP, 2180.0, 16.0)
    # finished roof field proud of the slab, inset from the fascia all round
    f.box("roof_field", "stone_dark", -710.0, 0.0, ROOF_TOP, ROOF_TOP + 4.0, 1940.0, 4760.0)
    for lx in (-1400.0, -600.0, 200.0):
        f.box("roof_beam", "black", lx, 0.0, 314.0, 340.0, 20.0, 4760.0)
    for ly in (-1800.0, -900.0, 900.0, 1800.0):
        f.box("roof_joist", "black", -710.0, ly, 322.0, 340.0, 2100.0, 12.0)
    bump("roofs")
    # lit sign board on the front fascia, lettering just proud of its front face
    f.box("sign_board", "tile_charcoal", 404.0, 0.0, 318.0, 362.0, 16.0, 3400.0)
    f.box("sign_glow", "glow_warm", 413.0, 0.0, 322.0, 358.0, 2.0, 3300.0)
    f.text("cantina_sign", name, 416.0, 0.0, 340.0, 34.0, (255, 220, 170))
    bump("signs")


def build_cantina(b, cx, cy, gz, zbase, yaw, name, rng):
    """One whole cantina on its pad frame (axis-aligned to yaw, pad top gz + 16.5)."""
    f = build_pad(b, cx, cy, gz, zbase, yaw, rng)
    # interior tile mat over the pavilion floor (top 0.6 over the pad; furniture stands on it)
    f.box("floor_mat", "mat_floor", -700.0, 0.0, 0.0, 0.6, 2300.0, 4700.0)
    pavilion(f, name, rng)
    tiled_bar(f)
    # six stools at the bar, clear of the counter front face
    for i in range(6):
        ly = -1500.0 + i * 600.0
        bar_stool(f, -1060.0, ly, 0.6)
    # inside: two chair pairs by the side walls, angled toward the room centre
    chair_pair(f, -350.0, -1550.0, 0.6, 90.0, rng)
    chair_pair(f, -350.0, 1550.0, 0.6, -90.0, rng)
    # patio: fire bowl centre-front, chair pairs facing it, high tables, lamps
    fire_bowl(f, 1000.0, 0.0, 0.0)
    chair_pair(f, 1050.0, -1350.0, 0.0, 90.0, rng)
    chair_pair(f, 1050.0, 1350.0, 0.0, -90.0, rng)
    for ly in (-700.0, 700.0):
        high_table(f, 650.0, ly, 0.0)
        bar_stool(f, 650.0, ly - 64.0, 0.0)
        bar_stool(f, 650.0, ly + 64.0, 0.0)
    lounge_chair(f, 1500.0, -380.0, 0.0, yaw=0.0)
    lounge_chair(f, 1500.0, 380.0, 0.0, yaw=0.0)
    side_table_with_lamp(f, 1500.0, 0.0, 0.0)
    # planting: agaves flanking the entry, flower troughs along the patio sides, planters at the corners
    agave_planter(f, rng, 1650.0, -2100.0, 0.0)
    agave_planter(f, rng, 1650.0, 2100.0, 0.0)
    flower_trough(f, 900.0, -2250.0, 0.0, along="x")
    flower_trough(f, 900.0, 2250.0, 0.0, along="x")
    planter(f, rng, -1500.0, -2150.0, 0.0)
    planter(f, rng, -1500.0, 2150.0, 0.0)
    # entry dressing: bollards, menu stand facing the street, festoon poles
    bollard(f, HALF_D + 150.0, -350.0, -0.5)
    bollard(f, HALF_D + 150.0, 350.0, -0.5)
    menu_stand(f, 1560.0, 820.0, 0.0)
    pole_tops = []
    for (lx, ly) in ((1700.0, -2300.0), (1700.0, 2300.0), (1700.0, -1150.0), (1700.0, 1150.0),
                     (450.0, -2300.0), (450.0, 2300.0)):
        f.box("fest_plate", "black", lx, ly, 0.0, 3.0, 26.0, 26.0)
        f.cyl("fest_pole", "black", lx, ly, 3.0, POLE_TOP - 8.0, 3.2)
        f.cyl("fest_pole_band", "brass", lx, ly, POLE_TOP - 22.0, POLE_TOP - 16.0, 4.4)
        f.ell("fest_finial", "brass", lx, ly, POLE_TOP - 2.0, 3.4, 3.4, 4.5)
        pole_tops.append((lx, ly, POLE_TOP - 10.0))
    bump("festoon poles", len(pole_tops))
    # string lights: front span in three parts on two mid poles (the entry axis stays clear),
    # side spans back to the pavilion, and two diagonals from the roof front corners
    festoon(f, 1700.0, -2300.0, POLE_TOP - 10.0, 1700.0, -1150.0, POLE_TOP - 10.0, sag=50.0)
    festoon(f, 1700.0, -1150.0, POLE_TOP - 10.0, 1700.0, 1150.0, POLE_TOP - 10.0, sag=60.0)
    festoon(f, 1700.0, 1150.0, POLE_TOP - 10.0, 1700.0, 2300.0, POLE_TOP - 10.0, sag=50.0)
    festoon(f, 1700.0, -2300.0, POLE_TOP - 10.0, 450.0, -2300.0, POLE_TOP - 10.0, sag=45.0)
    festoon(f, 1700.0, 2300.0, POLE_TOP - 10.0, 450.0, 2300.0, POLE_TOP - 10.0, sag=45.0)
    festoon(f, 380.0, -2420.0, 344.0, 1700.0, -1150.0, POLE_TOP - 10.0, sag=60.0)
    festoon(f, 380.0, 2420.0, 344.0, 1700.0, 1150.0, POLE_TOP - 10.0, sag=60.0)
    # warm light: inside the pavilion, on the patio, at the entry (no shadows)
    f.light("inside_light", -500.0, 0.0, 290.0, 320.0, 1300.0)
    f.light("patio_light", 1050.0, 0.0, 300.0, 260.0, 1300.0)
    f.light("entry_light", HALF_D + 220.0, 0.0, 260.0, 160.0, 700.0)
    bump("cantinas")
    return f


def try_block(b, clear, block, district, yaw, name, rng):
    """Try the block's centre as a cantina site. Returns True when built and claimed."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (HALF_D, HALF_W) if yaw in (0.0, 180.0) else (HALF_W, HALF_D)
    if (cx - hx - 300.0 < x0 + 500.0 or cx + hx + 300.0 > x1 - 500.0
            or cy - hy - 300.0 < y0 + 500.0 or cy + hy + 300.0 > y1 - 500.0):
        return False
    corners = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx - hx, cy + hy), (cx + hx, cy + hy),
               (cx, cy), (cx - hx, cy), (cx + hx, cy), (cx, cy - hy), (cx, cy + hy),
               (cx - hx - 300.0, cy - hy - 300.0), (cx + hx + 300.0, cy - hy - 300.0),
               (cx - hx - 300.0, cy + hy + 300.0), (cx + hx + 300.0, cy + hy + 300.0)]
    for qx, qy in corners:
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return False
    zs = []
    for (qx, qy) in corners:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz, zbase = max(zs), min(zs) - 40.0
    gx, gy = hx + 330.0, hy + 330.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gy, cy + gy, zbase, gz + 16.5 + POLE_TOP + 40.0,
                          what=f"cantina {block} ({district})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        build_cantina(local, cx, cy, gz, zbase, yaw, name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"cantina FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - gx, cx + gx, cy - gy, cy + gy, zbase, gz + 16.5 + POLE_TOP + 40.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {gz + 16.5:.0f}, base {zbase:.0f}, front yaw {yaw:.0f})")
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names()
    built = []
    yaws = [0.0, 90.0, 180.0, 270.0]

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_CANTINAS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        yaw = yaws[min(len(built), 3)]
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pmcx-" + block))
            name = names.pop()
            if try_block(batch, clear, block, district, yaw, name, rng):
                built.append((district, block))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a cantina")

    batch.flush()
    log(f"cantinas built: {len(built)}/{MAX_CANTINAS} " +
        (", ".join(f"{bl} ({d})" for d, bl in built) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("moved: " + ("; ".join(MOVED) or "none"))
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
