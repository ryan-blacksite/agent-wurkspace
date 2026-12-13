"""par_splash_pads: Splash pads in ring 2 and ring 3 parks (job 403 of the office swarm).

SWARM.md job row 403, word for word:
"| 403 | `par_splash_pads` | Splash pads in ring 2 and ring 3 parks: ground jets, water arches,
shade sails, a cafe kiosk, benches | `pspdx_` | `City/Paradise/SplashPads` |  | open |"

Governing text (SWARM.md, "Water and Vegas touches (396-405, Dec 13): add-only"): still
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that
finds nothing usable, skip the spot and log it. Invented names, no people, no real brands,
no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip
and log instead. 400, 403 and 405 read blocks from `outskirts_plan.py` and stay off
asphalt. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family).

What it builds (label prefix pspdx_, folder City/Paradise/SplashPads; existing materials,
meshes and engine shapes only, no new assets, nothing hidden, nothing removed except its
own prefix):
- Up to three splash pads, each on the first empty block centre found at run time in the
  park-friendly districts tried in this order (gardens, wellness, sports, techpark, oldtown,
  then resort, lakeside, campus, market, music, cinema, fashion, estates), at most two pads
  per ring and at least one pad in each ring where ground allows. A site is a 36 x 28 m pad
  (plus a grass apron) centred in its 90 m block, at least 5 m inside the block line, with
  traced dry land everywhere under it (spread at most 250 cm), clear of every existing
  building with `city_clear.Clearance`, and clear of the River Walk keep-out. A district
  with no fitting block is logged and the next is tried; a pad that cannot be built is
  skipped whole, never half.
- Each pad: a grass apron with planting, a pale non-slip deck with a shallow water sheet
  and coloured rubber inlay bands, a grid of ground jets (steel nozzles, water columns,
  foam collars), two walk-through water arches, a mushroom fountain, a tipping bucket on a
  steel A-frame, a shade sail over cafe tables with parasols and stools, a cafe kiosk
  (counter, back bar with lit bottles, menu board, lit invented-name fascia), benches,
  bollard path lights, lanterns, planters, palms, festoon lights and a lit entrance sign.
  Point lights cast no shadows and are capped; the rest of the night glow is emissive.
  No people, no real brands.

Photoreal pass (job 535, pass_par_splash_pads): every pad keeps its block, footprint and
pieces where they stood; the detail is what changes:
- The pad top is pale paving with a stone border band, not turf, and the kerb is a low
  edge instead of a 25 cm wall.
- The wet deck sits 2 cm proud of the paving (no two tops at the same height), with a
  perimeter drain grate and the foam seams on the water edge, where they belong.
- Parasols are shallow cone canopies with a hanging valance, eight ribs and a finial;
  the shade sail is a taut canvas whose four corners sit exactly on its pole tops;
  benches use the real kit slat meshes on steel frames when the kit is present; palms
  stand in the lathe-turned stone planter.
- The mushroom fountain's solid water drum is a falling water curtain round the cap
  rim; the kiosk counter is a real slab on its serving wall with the glow strip under
  the lip and a lit glass display case; the entrance path and threshold are level with
  the pad.
- Terracotta (a brown) is gone: the accents are awning red, sage and navy.
Every reused asset already exists on main; an optional kit mesh that is missing is
logged and the engine shape it replaces is used, so the pads still build.

Small moves (the only placements that changed): the wet deck and every water piece rise
2 cm (they were flush with the pad top), the entrance path runs to the kerb gap (it
stopped 85 cm short) and its threshold drops to 1 cm above the pad (it was 9 cm), the
two festoon poles on the apron drop 3 cm onto the grass (they floated), and the kerb
drops from 25 cm to 5 cm above the pad. The spot check now covers 14 m of height so it
holds the palms (it covered 9 m).

Run in the live editor (PC session only):
    py "Scripts/par_splash_pads.py"
Log: par_splash_pads.txt next to this script. Safe to re-run: it destroys every pspdx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same pads on the same blocks.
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
except Exception:  # noqa: E402
    RWK = None

P = "pspdx_"
FOLDER = "City/Paradise/SplashPads"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first, same order as the other paradise jobs.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil"],
    "sand": [BAY + "M_Bay_Sand"],
    "rock": [BAY + "MI_Bay_Rock"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Water"],
    "water": [PLZ + "M_PLZ_Water"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "awning_red": [LX + "M_Lifex_AwningRed"],
    "paver": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "paver_border": [LX + "M_Lifex_PaverBorder", PLZ + "M_PLZ_Stone"],
    "benchslat": [PD + "M_ParkX_BenchSlat"],
    "benchmetal": [PD + "M_ParkX_BlackMetal"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_BulbWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
# Photoreal pass: existing kit meshes, optional. A missing one is logged and the engine shape
# it replaces is used, so the pads still build.
REAL = {
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",       # 180 long y, 9 deep x, 4 thick z
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",       # 180 long y, 3 deep x, 8 tall z
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",             # 100 x 100 x 100, centred
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",  # foot z 0, rim z 50, r 61
}
REAL_MESH = {}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PAD_NAMES = ["CORAL SPLASH", "TIDEPOOL PLAY", "SPRAY LAGOON"]
ACCENTS = ["awning_red", "fabric_sage", "fabric_navy"]
RING2_ORDER = ["gardens", "wellness", "sports", "techpark", "oldtown"]
RING3_ORDER = ["resort", "lakeside", "campus", "market", "music", "cinema",
               "fashion", "estates"]

SITE_W, SITE_D = 3600.0, 2800.0    # one pad's site, 36 x 28 m (pad body, apron past it)
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PADS = 3
MAX_PER_RING = 2
MAX_LIGHTS = 24
DECK_W, DECK_D = 2600.0, 1800.0    # the wet play deck, centred at local (0, 300)
DECK_CY = 300.0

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
    """Existing materials and meshes only. A key with nothing loadable stops the run before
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    for key, path in REAL.items():
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            REAL_MESH[key] = path
        else:
            log(f"pass mesh {key} ({path}) is missing: the engine-shape fallback is used")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created; "
        f"{len(REAL_MESH)} of {len(REAL)} pass meshes loaded")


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
    a.set_actor_label(P + label)      # first, so a failure below still leaves a pspdx_ actor to clean next run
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "water", "jet", "bloom", "flower", "foam", "paver")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A pad builds into its own Batch, merged only
    when the whole pad succeeds."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        """The engine cone: base radius r at zc - h/2, apex at zc + h/2."""
        if h < 0.5 or r < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, h / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of an existing project mesh at (x, y, z), turned yaw. sx is uniform unless
        sy/sz override it; mk overrides the mesh's stand-in material."""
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

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        """A cone with its base radius r at z0 and its apex at z1."""
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, r, z1 - z0, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, MESHES[key], None, x, y, self.oz + z, self.yaw + yaw, 0.0, 0.0, scale)

    def real(self, label, key, lx, ly, zc, yaw=0.0, sx=1.0, sy=None, sz=None, mk=None):
        """An instance of the optional kit mesh `key` at (lx, ly, zc), turned yaw; zc is the
        mesh origin's height (the foot for the planter, the centre for the slats). False when
        the mesh is not in the project, so the caller can fall back to its engine shape."""
        path = REAL_MESH.get(key)
        if path is None:
            return False
        x, y = self.world(lx, ly)
        self.b.mesh(label, path, mk, x, y, self.oz + zc, self.yaw + yaw, 0.0, 0.0, sx, sy, sz)
        return True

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
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lantern(f, lx, ly, z0):
    """A garden lantern: black post, warm glass globe, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lant_post", "black", lx, ly, z0 + 6.0, z0 + 170.0, 3.0)
    f.ell("lant_globe", "bulb_warm", lx, ly, z0 + 182.0, 11.0, 11.0, 12.0)
    f.cyl("lant_cap", "black", lx, ly, z0 + 192.0, z0 + 205.0, 15.0)
    bump("lanterns")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a turned stone planter (a plain ring where the kit mesh is missing), with a
    shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    if f.real("palm_pot", "round_planter", lx, ly, z0, rng.uniform(0.0, 360.0),
              sx=78.0 / 61.0, mk="planter"):
        rim = 50.0 * 78.0 / 61.0                      # the lathe-turned pot's lip
    else:
        f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
        rim = 16.0
    f.cyl("palm_soil", "soil", lx, ly, z0 + rim - 2.0, z0 + rim, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + rim - 1.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_box(f, rng, lx, ly, z0):
    """A stone planter with soil and three shrubs, flanking the entrance path."""
    f.box("plant_body", "planter", lx, ly, z0, z0 + 40.0, 64.0, 180.0)
    f.box("plant_cap", "stonewhite", lx, ly, z0 + 40.0, z0 + 42.0, 72.0, 188.0)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 46.0, 52.0, 168.0)
    for v in (-55.0, 0.0, 55.0):
        f.mesh("shrub", "shrub", lx, ly + v, z0 + 46.0, rng.uniform(0.0, 360.0),
               rng.uniform(1.1, 1.35))
    bump("planters")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench: slats on steel end frames, backrest on the -ly side. The real kit slats
    and bar when they load, otherwise pale stone slats on dark steel boxes."""
    bf = f.sub(lx, ly, yaw, z0)
    if bf.real("bench_slat", "bench_seat", 0.0, -21.0, 46.0, 90.0, sy=200.0 / 180.0,
               mk="benchslat"):
        for k in range(1, 5):                      # seat slats, 9 cm wide, 1.5 cm gaps
            bf.real("bench_slat", "bench_seat", 0.0, -21.0 + k * 10.5, 46.0, 90.0,
                    sy=200.0 / 180.0, mk="benchslat")
        for k in range(2):                        # back slats
            bf.real("bench_slat_back", "bench_back", -36.0, 0.0, 64.0 + k * 11.0, 90.0,
                    sy=200.0 / 180.0, mk="benchslat")
        for sx in (-88.0, 88.0):
            bf.real("bench_frame", "bench_bar", sx, 0.0, 22.0, 0.0, sx=0.05, sy=0.04, sz=0.44,
                    mk="benchmetal")
            bf.real("bench_frame", "bench_bar", sx, -36.0, 43.0, 0.0, sx=0.05, sy=0.04, sz=0.86,
                    mk="benchmetal")
        bf.real("bench_frame", "bench_bar", 0.0, -2.0, 42.0, 0.0, sx=1.76, sy=0.04, sz=0.04,
                mk="benchmetal")
    else:
        for sy in (-24.0, 0.0, 24.0):
            bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
        for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
            bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
        for sx in (-88.0, 88.0):
            bf.box("bench_leg", "benchmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
            bf.box("bench_backpost", "benchmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, a shallow cone canopy with a hanging valance, eight
    under-canopy ribs and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 252.0, 2.5)
    f.cone("par_canopy", mk, lx, ly, z0 + 238.0, z0 + 264.0, 195.0)
    for i in range(12):                            # the hanging valance round the rim
        a = i * 30.0 + 15.0
        px, py = rel(lx, ly, a, 191.0, 0.0)
        f.box("par_valance", mk, px, py, z0 + 224.0, z0 + 239.0, 98.5, 4.0, yaw=a + 90.0)
    for i in range(8):                            # under-canopy ribs from the hub to the rim
        a = i * 45.0
        px, py = rel(lx, ly, a, 97.5, 0.0)
        f.box("par_rib", "steel", px, py, z0 + 249.4, z0 + 250.6, 196.0, 1.4, yaw=a, pitch=-7.6)
    f.cyl("par_finial", "brass", lx, ly, z0 + 264.0, z0 + 278.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk):
    """A round cafe table with two stools and a parasol."""
    f.cyl("cafe_base", "black", lx, ly, z0, z0 + 3.0, 24.0)
    f.cyl("cafe_post", "black", lx, ly, z0 + 3.0, z0 + 72.0, 3.0)
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 38.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 78.0, ly, dyaw, z0)
        cf.box("stool_seat", mk, 0.0, 0.0, 62.0, 70.0, 44.0, 44.0)
        cf.cyl("stool_post", "steel", 0.0, 0.0, 4.0, 62.0, 3.5)
        cf.cyl("stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    parasol(f, lx, ly, z0 + 76.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_glass", "glass", cx, cy, z0 + 76.0, z0 + 88.0, 3.4)
    bump("cafe tables")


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
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def shade_sail(f, lx, ly, dyaw, mk, w=700.0, d=560.0, h=300.0):
    """Four steel poles and a taut canvas shade sail: the canvas is the tilted plane through
    all four pole tops (rising 20 cm across the width and 40 cm across the depth), with a
    corner pocket at each pole."""
    sf = f.sub(lx, ly, dyaw)
    hw, hd = w / 2.0, d / 2.0
    tops = []
    for u, v in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)):
        ph = h + 60.0 + 20.0 * (u / hw) + 40.0 * (v / hd)
        sf.cyl("sail_pole", "steel", u, v, 0.0, ph, 5.0)
        sf.cyl("sail_collar", "darkmetal", u, v, ph - 52.0, ph - 4.0, 7.0)
        tops.append((u, v, ph))
    pitch = math.degrees(math.atan2(20.0, hw))
    roll = -math.degrees(math.atan2(40.0, hd))     # UE roll: +roll lowers +Y, so raise it with -
    sf.box("sail_canvas", mk, 0.0, 0.0, h + 56.0, h + 64.0, w, d, pitch=pitch, roll=roll)
    for u, v, ph in tops:                          # a corner pocket where the canvas meets the pole
        sf.box("sail_pocket", "darkmetal", u, v, ph - 3.0, ph + 6.0, 18.0, 18.0)
    bump("shade sails")


# ------------------------------------------------------------------ water play
def ground_jet(f, lx, ly, z0, height, rng):
    """A ground jet: steel nozzle with a brass lip, a rising water column and a soft spray
    head over a foam collar."""
    f.cyl("jet_nozzle", "steel", lx, ly, z0, z0 + 26.0, 14.0)
    f.cyl("jet_lip", "brass", lx, ly, z0 + 26.0, z0 + 31.0, 9.0)
    f.cyl("jet_throat", "jet", lx, ly, z0 + 31.0, z0 + 38.0, 6.0)
    f.cyl("jet_column", "water", lx, ly, z0 + 38.0, z0 + 38.0 + height, 4.0)
    f.ell("jet_spray", "water", lx, ly, z0 + 42.0 + height, 11.0, 11.0, 16.0)
    f.cyl("jet_foam", "white", lx, ly, z0, z0 + 4.0, 22.0)
    bump("ground jets")


def water_arch(f, lx0, lx1, ly, z0, apex, rng):
    """A walk-through water arch between two steel posts: an arched water tube of butted
    segments springing from brass nozzles on the post tops, with foam collars at the feet."""
    for lx in (lx0, lx1):
        f.cyl("arch_post", "steel", lx, ly, z0, z0 + 120.0, 9.0)
        f.cyl("arch_collar", "darkmetal", lx, ly, z0 + 104.0, z0 + 122.0, 12.0)
        f.cone("arch_nozzle", "brass", lx, ly, z0 + 120.0, z0 + 132.0, 7.0)
        f.cyl("arch_foam", "white", lx, ly, z0, z0 + 5.0, 20.0)
    n = 11
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((lx0 + (lx1 - lx0) * t, ly, z0 + 118.0 + (apex - 118.0) * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz) + 14.0
        if hl < 0.5:
            continue
        f.b.box("arch_stream", "water", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
                (a[2] + c[2]) / 2.0, ln, 7.0, 7.0,
                math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, hl)))
    bump("water arches")


def mushroom(f, rng, lx, ly, z0, cap_mk):
    """A mushroom fountain: steel stem, a domed cap, a falling water curtain round its rim
    (not a solid water drum) and a foam pool at the foot."""
    f.cyl("mush_stem", "steel", lx, ly, z0, z0 + 220.0, 26.0)
    f.cyl("mush_stem_collar", "darkmetal", lx, ly, z0 + 200.0, z0 + 228.0, 32.0)
    f.cyl("mush_cap", cap_mk, lx, ly, z0 + 220.0, z0 + 246.0, 150.0)
    f.ell("mush_cap_top", "white", lx, ly, z0 + 246.0, 150.0, 150.0, 16.0)
    f.cyl("mush_lip", "white", lx, ly, z0 + 244.0, z0 + 246.0, 156.0)
    n = 20
    seg = 2.0 * 151.0 * math.sin(math.pi / n) - 0.2   # the chord, a hair short: no overlap
    for i in range(n):                            # the water curtain, one panel per segment
        a = i * 360.0 / n
        px, py = rel(lx, ly, a, 151.0, 0.0)
        f.box("mush_sheet", "water", px, py, z0 + 5.0, z0 + 245.0, seg, 4.0, yaw=a + 90.0)
    f.cyl("mush_foam", "white", lx, ly, z0, z0 + 5.0, 190.0)
    bump("mushroom fountains")


def tipping_bucket(f, lx, ly, z0, bucket_mk):
    """A tipping bucket on a steel A-frame with a pivot axle, spilling into a foam disc."""
    leg_len = math.hypot(120.0, 320.0) + 12.0
    ang = math.degrees(math.atan2(320.0, 120.0))
    f.box("bucket_leg_l", "steel", lx - 60.0, ly, z0, z0 + 320.0, leg_len, 10.0, 10.0,
          pitch=ang)
    f.box("bucket_leg_r", "steel", lx + 60.0, ly, z0, z0 + 320.0, leg_len, 10.0, 10.0,
          pitch=-ang)
    f.box("bucket_bar", "steel", lx, ly, z0 + 314.0, z0 + 326.0, 160.0, 10.0)
    f.box("bucket_axle", "darkmetal", lx, ly, z0 + 317.0, z0 + 323.0, 124.0, 4.0)
    f.boxc("bucket_body", bucket_mk, lx, ly, z0 + 268.0, 110.0, 110.0, 120.0, roll=18.0)
    f.boxc("bucket_rim", "darkmetal", lx, ly, z0 + 322.0, 118.0, 118.0, 8.0, roll=18.0)
    f.cyl("bucket_spill", "water", lx, ly + 60.0, z0, z0 + 210.0, 7.0)
    f.ell("bucket_foam", "white", lx, ly + 60.0, z0 + 4.0, 46.0, 46.0, 5.0)
    bump("tipping buckets")


# ------------------------------------------------------------------ kiosk
def kiosk(f, rng, name, accent):
    """The cafe kiosk: a stone hut with a real counter slab on its serving wall, a lit glass
    display case, a back bar with lit bottles, a menu board, a sloping awning and a lit name
    sign."""
    # hut: side walls, back wall, serving wall with a counter slab and a brass foot rail
    f.box("ksk_side_w", "stone", -230.0, 0.0, 0.0, 260.0, 24.0, 340.0)
    f.box("ksk_side_e", "stone", 230.0, 0.0, 0.0, 260.0, 24.0, 340.0)
    f.box("ksk_back", "stone", 0.0, -158.0, 0.0, 260.0, 436.0, 24.0)
    f.box("ksk_serve_wall", "stone", 0.0, 140.0, 0.0, 100.0, 436.0, 40.0)
    f.box("ksk_counter", "stonewhite", 0.0, 150.0, 100.0, 106.0, 480.0, 108.0)
    f.box("ksk_counter_edge", "steel", 0.0, 206.0, 100.0, 106.0, 480.0, 4.0)
    f.box("ksk_led", "counter_glow", 0.0, 196.0, 96.0, 100.0, 440.0, 4.0)
    f.box("ksk_rail", "brass", 0.0, 224.0, 24.0, 28.0, 440.0, 4.0)
    for sx in (-200.0, 200.0):
        f.cyl("ksk_rail_post", "steel", sx, 224.0, 0.0, 24.0, 2.5)
    # a lit glass pastry case on the counter
    f.box("ksk_case_base", "stonewhite", 0.0, 130.0, 106.0, 112.0, 360.0, 64.0)
    f.box("ksk_case_glass", "glass", 0.0, 160.0, 112.0, 148.0, 360.0, 3.0)
    f.box("ksk_case_glass", "glass", 0.0, 100.0, 112.0, 148.0, 360.0, 3.0)
    for sx in (-178.5, 178.5):
        f.box("ksk_case_end", "glass", sx, 130.0, 112.0, 148.0, 3.0, 60.0)
    f.box("ksk_case_top", "steel", 0.0, 130.0, 148.0, 152.0, 372.0, 70.0)
    f.box("ksk_case_glow", "counter_glow", 0.0, 130.0, 112.0, 114.0, 330.0, 40.0)
    f.box("ksk_case_tray", "stonewhite", 0.0, 130.0, 114.0, 116.0, 330.0, 40.0)
    # roof slab on the walls with a dark fascia band, a shadow reveal and a warm ceiling strip
    f.box("ksk_roof", "concrete", 0.0, -9.0, 260.0, 282.0, 520.0, 400.0)
    f.box("ksk_soffit", "black", 0.0, -9.0, 256.0, 260.0, 480.0, 380.0)
    f.box("ksk_fascia", "black", 0.0, 186.0, 234.0, 282.0, 520.0, 14.0)
    f.box("ksk_ceiling_led", "counter_glow", 0.0, 0.0, 252.0, 256.0, 400.0, 4.0)
    # lit fascia sign facing the deck (+y), panel butted to the fascia face
    f.box("ksk_sign", "black", 0.0, 198.0, 196.0, 244.0, 420.0, 10.0)
    f.text("ksk_name", name, 0.0, 204.5, 220.0, 24.0, (255, 236, 205), yaw=90.0)
    # back bar: shelves with bottles and a warm glow strip under the top shelf
    for zi in (120.0, 175.0, 230.0):
        f.box("ksk_shelf", "darkmetal", 0.0, -140.0, zi, zi + 6.0, 380.0, 30.0)
        for i in range(7):
            bx = -150.0 + i * 50.0 + (12.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            f.cyl("ksk_bottle", mk, bx, -140.0, zi + 6.0, zi + 31.0, 4.6)
    f.box("ksk_backled", "shelf_glow", 0.0, -124.0, 211.0, 216.0, 380.0, 4.0)
    # menu board beside the hatch, glowing face with the pad's short menu
    f.box("ksk_menu_post", "black", 340.0, 120.0, 0.0, 190.0, 10.0, 10.0)
    f.box("ksk_menu", "glow_warm", 340.0, 120.0, 120.0, 200.0, 170.0, 6.0)
    f.text("ksk_menu_text", "DRINKS ICE CREAM", 340.0, 124.0, 160.0, 12.0, (60, 38, 20), yaw=90.0)
    # awning over the counter, sloping away from the hut, with a valance
    f.box("ksk_awning", accent, 0.0, 250.0, 244.0, 250.0, 480.0, 200.0, roll=8.0)
    f.box("ksk_awning_val", accent, 0.0, 348.0, 220.0, 234.0, 480.0, 4.0)
    for sx in (-200.0, 200.0):
        f.cyl("ksk_arm", "steel", sx, 200.0, 106.0, 254.0, 3.0)
    # stools along the serving wall
    for i in range(4):
        sx = -165.0 + i * 110.0
        f.cyl("ksk_stool_seat", accent, sx, 250.0, 74.0, 82.0, 22.0)
        f.cyl("ksk_stool_post", "steel", sx, 250.0, 4.0, 74.0, 3.5)
        f.cyl("ksk_stool_foot", "steel", sx, 250.0, 0.0, 4.0, 15.0)
    # a bin by the hatch
    f.cyl("ksk_bin", "black", 320.0, 240.0, 0.0, 80.0, 24.0)
    f.cyl("ksk_bin_lid", "darkmetal", 320.0, 240.0, 80.0, 88.0, 26.0)
    f.light("ksk_light", 0.0, 100.0, 250.0, 55.0, 950.0)
    bump("cafe kiosks")


# ------------------------------------------------------------------ one pad
def build_pad(b, cx, cy, pz, name, variant, rng):
    """The whole splash pad on its frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    # the wet deck: pale non-slip slab 2 cm proud of the paving, a shallow water sheet, a
    # perimeter drain grate and foam seams on the water edge (not 30 cm away from it)
    dw, dd = DECK_W - 80.0, DECK_D - 80.0
    f.box("deck_slab", "white", 0.0, DECK_CY, -8.0, 2.0, DECK_W, DECK_D)
    f.box("deck_water", "water", 0.0, DECK_CY, 2.0, 4.5, dw, dd)
    for (ex, ey, esx, esy) in ((0.0, DECK_CY - dd / 2.0, dw, 16.0),
                               (0.0, DECK_CY + dd / 2.0, dw, 16.0),
                               (-dw / 2.0, DECK_CY, 16.0, dd),
                               (dw / 2.0, DECK_CY, 16.0, dd)):
        f.box("deck_foam", "white", ex, ey, 4.5, 6.0, esx, esy)
    for (ex, ey, esx, esy) in ((0.0, DECK_CY - DECK_D / 2.0 + 8.0, DECK_W - 32.0, 16.0),
                               (0.0, DECK_CY + DECK_D / 2.0 - 8.0, DECK_W - 32.0, 16.0),
                               (-DECK_W / 2.0 + 8.0, DECK_CY, 16.0, DECK_D - 32.0),
                               (DECK_W / 2.0 - 8.0, DECK_CY, 16.0, DECK_D - 32.0)):
        f.box("deck_drain", "darkmetal", ex, ey, 2.0, 2.5, esx, esy)
    # coloured rubber inlay bands on the dry paving round the wet deck (butted, edge to edge)
    f.box("deck_band", "awning_red", 0.0, -755.0, 0.0, 1.2, 3000.0, 90.0)
    f.box("deck_band", "fabric_navy", -1455.0, 245.0, 0.0, 1.2, 90.0, 1910.0)
    f.box("deck_band", "fabric_sage", 1455.0, 245.0, 0.0, 1.2, 90.0, 1910.0)
    f.box("deck_band_line", accent, 0.0, -755.0, 1.2, 1.6, 3000.0, 20.0)
    # ground jets in three columns, kept clear of the arch lanes and the mushroom
    jets = []
    for gx in (-1050.0, 0.0, 1050.0):
        for gy in (-350.0, 150.0, 650.0, 1150.0):
            if abs(abs(gx) - 550.0) < 360.0:
                continue      # inside an arch lane (posts at +-290/+-810)
            if math.hypot(gx - 950.0, gy - 950.0) < 300.0:
                continue      # the mushroom
            jets.append((gx, gy))
    for (gx, gy) in jets:
        ground_jet(f, gx, gy, 4.5, rng.uniform(120.0, 190.0), rng)
    for k in range(3):        # a low fan of bubblers round the mushroom
        bx, by = rel(950.0, 950.0, 180.0 + k * 45.0, 320.0, 0.0)
        ground_jet(f, bx, by, 4.5, rng.uniform(60.0, 90.0), rng)
    # two walk-through water arches over the deck lanes
    water_arch(f, 290.0, 810.0, DECK_CY, 4.5, 260.0, rng)
    water_arch(f, -810.0, -290.0, DECK_CY, 4.5, 260.0, rng)
    # mushroom fountain in the deck's north-east corner, tipping bucket south of the deck
    mushroom(f, rng, 950.0, 950.0, 4.5, accent)
    tipping_bucket(f, -950.0, -450.0, 4.5, "fabric_navy")
    bump("splash pads")
    f.light("deck_light", 0.0, DECK_CY, 320.0, 45.0, 1200.0, (190, 225, 255))
    # south terrace: kiosk, cafe tables under a shade sail, benches clear of the deck
    kiosk(f.sub(-950.0, -1050.0, 0.0, 0.0), rng, name, accent)
    cafe_table(f, 150.0, -1050.0, 0.0, "fabric_cream")
    cafe_table(f, 750.0, -1050.0, 0.0, accent)
    shade_sail(f, 450.0, -1050.0, 0.0, "fabric_cream", w=1400.0, d=700.0, h=320.0)
    bench(f, -200.0, -1250.0, 0.0, yaw=0.0)
    bench(f, 1330.0, -200.0, 0.0, yaw=90.0)
    bench(f, -1330.0, 600.0, 0.0, yaw=270.0)
    f.light("terrace_light", 450.0, -1050.0, 300.0, 40.0, 900.0)
    # festoon poles over the south lawn, clear of the shade sail, post to post (the two on
    # the apron stand 3 cm lower, on the grass, not floating above it)
    for (px, py) in ((-750.0, -1450.0), (950.0, -1450.0), (-750.0, -650.0), (950.0, -650.0)):
        pz0 = -3.0 if abs(py) > 1400.0 else 0.0
        f.cyl("fest_pole", "black", px, py, pz0, pz0 + 340.0, 4.0)
        f.cyl("fest_foot", "black", px, py, pz0, pz0 + 5.0, 12.0)
    wx0, wy0 = f.world(-750.0, -1450.0)
    wx1, wy1 = f.world(950.0, -1450.0)
    festoon(f.b, wx0, wy0, f.oz + 334.0, wx1, wy1, f.oz + 334.0)
    vx0, vy0 = f.world(-750.0, -650.0)
    vx1, vy1 = f.world(950.0, -650.0)
    festoon(f.b, vx0, vy0, f.oz + 334.0, vx1, vy1, f.oz + 334.0)
    # north planting bed: mulch, shrubs, flower dots, lanterns at its ends
    f.box("bed_mulch", "mulch", 0.0, 1300.0, -6.0, 4.0, 2760.0, 160.0)
    for sx in (-1200.0, -600.0, 0.0, 600.0, 1200.0):
        shrub_at(f, rng, sx, 1300.0, 4.0, scale=rng.uniform(0.7, 1.0))
        if (int(abs(sx)) // 100) % 2 == 0:
            flower_dot(f, rng, sx + 90.0, 1360.0, 4.0)
    lantern(f, -1350.0, 1150.0, 0.0)
    lantern(f, 1350.0, 1150.0, 0.0)
    # bollards: two flanking the deck east and west, two along the entrance path
    for (bx, by, bz) in ((-1350.0, 300.0, 0.0), (1350.0, 300.0, 0.0),
                         (-400.0, -1650.0, -3.0), (400.0, -1650.0, -3.0)):
        bollard(f, bx, by, bz)
    # corner palms and rock clusters
    for (px, py) in ((-1600.0, 1150.0), (1600.0, 1150.0), (-1600.0, -1250.0), (1600.0, -1250.0)):
        palm_at(f, rng, px, py, 0.0, scale=rng.uniform(1.0, 1.3))
    for (px, py) in ((-1550.0, 200.0), (-1500.0, -1000.0)):
        f.ell("rock_cluster", "rock", px, py, 38.0, 95.0, 75.0, 55.0, yaw=rng.uniform(0.0, 180.0))
        f.ell("rock_cluster_b", "rock", px + 115.0, py + 30.0, 24.0, 62.0, 50.0, 34.0,
              yaw=rng.uniform(0.0, 180.0))
        f.ell("rock_cluster_c", "rock", px - 90.0, py - 45.0, 18.0, 48.0, 40.0, 26.0,
              yaw=rng.uniform(0.0, 180.0))
        bump("boulders", 3)
    # entrance path from the south kerb gap, level with the pad, lit sign at the gate
    # (the path now runs all the way to the kerb gap instead of stopping 85 cm short)
    f.box("path_gate", "pave", 0.0, -1607.5, -3.0, 0.0, 560.0, 385.0)
    f.box("gate_step", "stone", 0.0, -1525.0, -3.0, 1.0, 540.0, 30.0)
    gf = f.sub(0.0, -1525.0, 0.0, 1.0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 153.0, 0.0, 0.0, 210.0, 34.0, 34.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 210.0, 232.0, 60.0 + 340.0, 16.0)
    gf.box("gate_sign", "black", 0.0, -6.0, 232.0, 282.0, 340.0, 10.0)
    gf.text("gate_name", name, 0.0, -14.0, 257.0, 22.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", name, 0.0, 2.0, 257.0, 22.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 203.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, 0.0, 240.0, 35.0, 750.0)
    bump("entrance signs", 1)
    # planters flanking the entrance path on the apron
    planter_box(f, rng, -500.0, -1600.0, -3.0)
    planter_box(f, rng, 500.0, -1600.0, -3.0)


def pad_base(b, cx, cy, gz, foot, hw, hd):
    """The pad ground: grass apron, paved pad top with a stone border, low kerb ring with a
    south entrance gap. Returns the pad top the pad stands on."""
    y0 = cy - hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # the pad top is pale paving with a 1 m stone border, not turf: a splash pad plaza
    b.box("pad_paving", "paver", cx, cy, gz + 12.0, gz + 14.0, 2 * hw - 200.0, 2 * hd - 200.0)
    b.box("pad_border_n", "paver_border", cx, cy + hd - 50.0, gz + 12.0, gz + 14.0, 2 * hw, 100.0)
    b.box("pad_border_s", "paver_border", cx, cy - hd + 50.0, gz + 12.0, gz + 14.0, 2 * hw, 100.0)
    b.box("pad_border_w", "paver_border", cx - hw + 50.0, cy, gz + 12.0, gz + 14.0, 100.0, 2 * hd - 200.0)
    b.box("pad_border_e", "paver_border", cx + hw - 50.0, cy, gz + 12.0, gz + 14.0, 100.0, 2 * hd - 200.0)
    pz = gz + 14.0
    # a low kerb on the pad edge (a 5 cm lip, not a 25 cm wall); the south kerb leaves the
    # entrance gap (x -280..+280 local)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        b.box("kerb", "kerb", cx + lx, cy + ly, foot, pz + 5.0, sx, sy)
    b.box("kerb_s_w", "kerb", cx + (-hw - 280.0) / 2.0, y0 + 15.0, foot, pz + 5.0,
          hw - 280.0, 30.0)
    b.box("kerb_s_e", "kerb", cx + (280.0 + hw) / 2.0, y0 + 15.0, foot, pz + 5.0,
          hw - 280.0, 30.0)
    return pz


def try_block(b, clear, block, district, name, variant, rng):
    """Try the block's centre as a splash pad site. Returns the pad centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                    (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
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
    foot = min(zs) - 100.0
    # 14 m tall: the clearance box must hold the tallest pieces (the palms reach ~13 m)
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0,
                           what=f"splash pad {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad_base(local, cx, cy, gz, foot, hw, hd)
        build_pad(local, cx, cy, pz, name, variant, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"pad FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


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

    for order in (RING2_ORDER, RING3_ORDER):
        have = sum(1 for d, _, _, _ in built if d in order)
        for district in order:
            if have >= MAX_PER_RING or len(built) >= MAX_PADS:
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed_here = False
            for block in sorted(blocks, key=OP.seed):
                rng = random.Random(OP.seed("pspdx-" + block))
                name = PAD_NAMES[len(built) % len(PAD_NAMES)]
                try:
                    at = try_block(batch, clear, block, district, name, len(built), rng)
                except Exception as e:  # noqa: BLE001
                    log(f"skip {block} ({district}): {e}")
                    at = None
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    have += 1
                    placed_here = True
                    break
            if not placed_here:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for a splash pad")
            else:
                log(f"{district}: pad placed ({len(built)}/{MAX_PADS})")

    batch.flush()
    log(f"pads built: {len(built)}/{MAX_PADS} " +
        (", ".join(f"{PAD_NAMES[i % len(PAD_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    rings = {("ring 2" if d in RING2_ORDER else "ring 3") for d, _, _, _ in built}
    if len(built) < 2:
        log(f"ERROR: only {len(built)} pad(s) built; job 403 asks for splash pads in ring 2 "
            "and ring 3 parks (every district was tried; see the skip lines above)")
    elif rings != {"ring 2", "ring 3"}:
        log(f"NOTE: pads only in {sorted(rings)}; the other ring had no fitting block "
            "(every district was tried; see the skip lines above)")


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
