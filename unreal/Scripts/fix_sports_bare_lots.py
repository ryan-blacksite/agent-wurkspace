"""fix_sports_bare_lots: job 1150 of the office swarm. Sports Quarter (medium).

SWARM.md row 1150, word for word:
"| 1150 | `fix_sports_bare_lots` | Sports Quarter (medium). Where: the empty lots of the Sports Quarter,
x -100000..-75000, y -97000..-70000. Wrong: most lots are bare ochre ground with one small box building. Do: fill
the clear part of each lot with things to do: tennis and padel courts, a five-a-side pitch, a skate bowl, a running
loop, lawns with shade trees, and a sports bar terrace on each block corner. Done: from (-86000, -68000, 8000)
looking -y no lot is more than a third bare ground. Add-only, own prefix (RULES.md): never delete, move, hide or
edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. |
`fsblx_` | `City/Fix/Sports/Lots` |  | open |"

What it builds (label prefix fsblx_, folder City/Fix/Sports/Lots; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own
prefix): on each Sports Quarter block (ring 2, outskirts_plan DISTRICTS_RING2["sports"])
that overlaps the job rect with room to build (G-S7, G-S8, H-S7, H-S8), it fills every
clear part with a running-loop oval, a five-a-side pitch, a tennis court, two padel
courts, a skate bowl, a sports bar terrace on each block corner that is clear, lawns
with shade trees in the gaps, and a block entry marker. Each facility gets its own
ground-following pad, painted lines, nets and goals, fencing, floodlight masts
(emissive heads; only the terrace poles carry a real light, capped), benches, planting
and a lit invented-name sign. Anything blocked (an existing building, another job's
pieces, water, missing land, too steep) is skipped and logged; a facility that cannot
be placed whole is skipped whole, never half.

Rules kept (RULES.md, City build-out rules): additions only, own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground()`, claim each
footprint so later pieces cannot overlap it. Existing materials only (every path below
is used by a merged script on main); a missing asset stops the run before anything is
destroyed.

Run in the live editor (PC session only):
    py "Scripts/fix_sports_bare_lots.py"
Log: fix_sports_bare_lots.txt next to this script. Safe to re-run: it destroys every
fsblx_ actor first, then rebuilds the same facilities on the same blocks.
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

P = "fsblx_"
FOLDER = "City/Fix/Sports/Lots"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# Job rect (cm, x0, x1, y0, y1): the empty lots of the Sports Quarter.
RECT = (-100000.0, -75000.0, -97000.0, -70000.0)
MIN_OVERLAP = 4000.0  # a block must overlap the rect by this much each way to be built on
INSET = 600.0         # facilities stay this far inside the block line

FLAT_COURT = 350.0    # max ground spread under courts, pitch, bowl, terraces (cm)
FLAT_LAWN = 600.0     # max ground spread under lawns and the running loop
WATER_TOL = 5.0
MAX_LIGHTS = 8

# Existing materials only, first choice first. Every path is loaded by a merged
# script on main (par_pickleball.py, cl_sports_boxes.py).
MATS = {
    "grass": ["/Game/Bay/ParkDetail/MI_ParkX_Grass"],
    "soil": ["/Game/City/Plazas/M_PLZ_Soil", "/Game/City/StreetLife/M_Lifex_Soil"],
    "mulch": ["/Game/Bay/ParkDetail/MI_ParkX_Mulch"],
    "pave": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", "/Game/City/StreetLife/M_Lifex_PaverField"],
    "court": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "track": ["/Game/City/Traffic/M_Traf_Paint_blue", "/Game/City/Traffic/M_Traf_Paint_notte"],
    "line": ["/Game/City/Signage/M_SGN_ReflWhite"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/MI/MI_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/RealBuildings/M_RB_Glass"],
    "glass_dark": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "bulb_warm": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "glow_cool": ["/Game/City/Signage/M_SGN_GlowCool"],
    "screen": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Shops/M_SHOP_Glow"],
    "fabric_cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "fabric_teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "fabric_navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone",
                "/Game/City/Storefronts/MI/MI_SF_Planter"],
    "bloom": ["/Game/Bay/ParkDetail/M_ParkX_Bloom"],
    "flower_white": ["/Game/City/StreetLife/M_Lifex_FlowerWhite"],
    "flower_red": ["/Game/City/StreetLife/M_Lifex_FlowerRed"],
    "flower_gold": ["/Game/City/StreetLife/M_Lifex_FlowerGold"],
    "ball": ["/Game/City/StreetLife/M_Lifex_FruitYellow"],
    "bench_wood": ["/Game/City/StreetLife/M_Lifex_BenchWood",
                   "/Game/City/RealBuildings/M_RB_LightMetal"],
    "rock": ["/Game/Bay/MI_Bay_Rock"],
    "neon_cyan": ["/Game/City/Storefronts/M_SF_NeonCyan"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAMES = {
    "tennis": ["HARBOUR LINE TENNIS", "THE BASELINE CLUB", "ROSMUND RACQUET PARK"],
    "padel": ["COPPER PADEL", "THE GLASS BOX", "MERROW PADEL CLUB"],
    "pitch": ["KESTREL FIVE-A-SIDE", "THE BULLPEN", "MERIDIAN LEAGUE PITCH"],
    "bowl": ["THE COPING STONE", "SOUTHBANK BOWL", "EIGHTH STREET BOWL"],
    "terrace": ["THE FINAL WHISTLE", "EXTRA TIME", "THE HOME END", "TOP BINS",
                "THE 12TH MAN", "STOPPAGE TIME", "THE AWAY END", "THE CLUBHOUSE"],
    "district": ["SPORTS QUARTER"],
}

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "line", "bloom", "flower", "neon", "screen", "ball")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A facility builds into its own Batch, merged
    only when the whole facility succeeds."""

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

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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


_text_mat = [None, False]  # (asset, tried): loaded once, then reused for every sign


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

    def tube(self, label, mk, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz)): rails read as real
        stainless tube instead of square bars."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.world((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(label, mk, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r,
                   self.yaw + yaw, pitch, 0.0)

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


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


# ------------------------------------------------------------------ shared small pieces
def palm_at(f, rng, lx, ly, z0, scale=None):
    """A shade palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 140.0, ly + 60.0, z0, rng.uniform(0.0, 360.0), rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_box(f, rng, lx, ly, z0, yaw=0.0):
    """A stone planter with soil and three shrubs."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_body", "planter", 0.0, 0.0, 0.0, 40.0, 64.0, 180.0)
    pf.box("plant_soil", "soil", 0.0, 0.0, 40.0, 44.0, 52.0, 168.0)
    for v in (-55.0, 0.0, 55.0):
        pf.mesh("shrub", "shrub", 0.0, v, 44.0, rng.uniform(0.0, 360.0), rng.uniform(1.1, 1.35))
    bump("planters")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, 0.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -42.0, 44.0, 100.0, 4.0, 2.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 232.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 240.0, z0 + 254.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk, para=True):
    """A round cafe table with two stools and (optionally) a parasol."""
    f.cyl("cafe_top", "white", lx, ly, z0 + 72.0, z0 + 76.0, 45.0)
    f.cyl("cafe_pole", "darkmetal", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_base", "darkmetal", lx, ly, z0, z0 + 6.0, 22.0)
    for a in (30.0, 210.0):
        sx, sy = rel(lx, ly, a, 85.0, 0.0)
        f.cyl("stool_seat", "bench_wood", sx, sy, z0 + 44.0, z0 + 50.0, 20.0)
        f.cyl("stool_leg", "darkmetal", sx, sy, z0, z0 + 44.0, 2.5)
    if para:
        parasol(f, lx, ly, z0, mk)
    bump("cafe tables")


def flood_mast(f, lx, ly, z0, h=900.0):
    """A dark floodlight mast with an emissive head bar (no real light: glow only)."""
    f.cyl("mast_foot", "concrete", lx, ly, z0, z0 + 30.0, 30.0)
    f.cyl("mast_pole", "darkmetal", lx, ly, z0 + 30.0, z0 + h, 9.0)
    f.box("mast_head", "black", lx, ly, z0 + h, z0 + h + 40.0, 150.0, 30.0)
    for sx in (-54.0, -18.0, 18.0, 54.0):
        f.box("mast_lamp", "glow_white", lx + sx, ly, z0 + h - 12.0, z0 + h + 6.0, 26.0, 6.0)
    bump("flood masts")


def court_fence(f, hw, hd, z0, h=300.0, step=400.0):
    """Dark posts and two rails round a court (local rect hw x hd), with a gate gap
    centred on the +ly side."""
    for x in frange(-hw, hw + 1.0, step):
        for y in (-hd, hd):
            if y > 0 and abs(x) < 120.0:
                continue
            f.box("fence_post", "darkmetal", x, y, z0, z0 + h, 10.0, 10.0)
            f.box("fence_foot", "concrete", x, y, z0 - 6.0, z0 + 6.0, 26.0, 26.0)
    for y in (-hd, hd):
        for zz in (z0 + h - 8.0, z0 + 120.0):
            for (xa, xb) in ((-hw, -120.0), (120.0, hw)) if y > 0 else ((-hw, hw),):
                f.boxc("fence_rail", "darkmetal", (xa + xb) / 2.0, y, zz, abs(xb - xa), 6.0, 6.0)
    for x in (-hw, hw):
        for zz in (z0 + h - 8.0, z0 + 120.0):
            f.boxc("fence_rail", "darkmetal", x, 0.0, zz, 6.0, 2.0 * hd, 6.0)
    bump("court fences")


def frange(a, b, step):
    v = a
    while v <= b + 0.01:
        yield v
        v += step


def screen_wall(f, lx, ly, z0, w, h, yaw=0.0, sign=None):
    """A freestanding big-screen wall: dark posts and frame, glowing face, lit name above."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-w / 2.0 - 20.0, w / 2.0 + 20.0):
        sf.box("screen_post", "darkmetal", sx, 0.0, 0.0, h + 60.0, 24.0, 24.0)
        sf.box("screen_foot", "concrete", sx, 0.0, -8.0, 8.0, 60.0, 60.0)
    sf.box("screen_back", "black", 0.0, -14.0, 60.0, h, w + 40.0, 12.0)
    sf.box("screen_face", "screen", 0.0, -6.0, 60.0, h, w, 2.0)
    sf.box("screen_frame_t", "darkmetal", 0.0, -8.0, h, h + 16.0, w + 48.0, 10.0)
    sf.box("screen_frame_b", "darkmetal", 0.0, -8.0, 52.0, 68.0, w + 48.0, 10.0)
    if sign:
        sf.text("screen_sign", sign, 0.0, -4.0, h + 90.0, 44.0, (235, 245, 255), yaw=90.0)
    bump("screen walls")


def site_pad(b, cx, cy, gz, foot, hw, hd, surf="pave", top=10.0):
    """A ground-following pad: soil from under the lowest ground, surface slab on top.
    Returns the slab-top z (oz for the facility frame)."""
    b.box("pad_soil", "soil", cx, cy, (foot + gz + 2.0) / 2.0, 2.0 * hw, 2.0 * hd, gz + 2.0 - foot)
    b.box("pad_slab", surf, cx, cy, gz + 2.0 + top / 2.0, 2.0 * hw, 2.0 * hd, top)
    b.box("pad_edge", "stonedark", cx, cy - hd + 10.0, gz + 2.0 + top + 0.3,
          2.0 * hw, 20.0, 0.6)
    b.box("pad_edge", "stonedark", cx, cy + hd - 10.0, gz + 2.0 + top + 0.3,
          2.0 * hw, 20.0, 0.6)
    return gz + 2.0 + top


# ------------------------------------------------------------------ facilities
def build_tennis(b, cx, cy, gz, foot, rng, name):
    """A tennis court: navy playing surface, full white lines, net, fencing, masts."""
    hw, hd = 1250.0, 600.0
    oz = site_pad(b, cx, cy, gz, foot, hw + 150.0, hd + 150.0, surf="pave")
    f = Frame(b, cx, cy, oz)
    f.box("tennis_court", "court", 0.0, 0.0, 0.0, 1.0, 2.0 * 1189.0, 2.0 * 548.0)
    lx, ly = 1189.0, 548.0
    for (x0, x1, y0, y1) in ((-lx, lx, -ly - 5.0, -ly + 5.0), (-lx, lx, ly - 5.0, ly + 5.0),
                             (-lx - 5.0, -lx + 5.0, -ly, ly), (lx - 5.0, lx + 5.0, -ly, ly),
                             (-lx, lx, -5.0, 5.0),
                             (-64.0, 64.0, -ly, -ly + 274.0), (-64.0, 64.0, ly - 274.0, ly)):
        f.box("tennis_line", "line", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 1.0, 2.0,
              x1 - x0, y1 - y0)
    for sx in (-411.0, 411.0):
        f.box("tennis_service", "line", sx, 0.0, 1.0, 2.0, 10.0, 2.0 * (ly - 137.0))
    f.box("tennis_net_tape", "white", 0.0, 0.0, 100.0, 108.0, 8.0, 2.0 * ly + 60.0)
    f.box("tennis_net", "black", 0.0, 0.0, 50.0, 100.0, 6.0, 2.0 * ly + 60.0)
    for sy in (-ly - 60.0, ly + 60.0):
        f.cyl("tennis_post", "darkmetal", 0.0, sy, 0.0, 107.0, 5.0)
    for px, py in ((-1330.0, -660.0), (1330.0, -660.0), (-1330.0, 660.0), (1330.0, 660.0)):
        flood_mast(f, px, py, 0.0)
    court_fence(f, hw, hd, 0.0)
    f.text("tennis_sign", name, 0.0, -hd - 60.0, 260.0, 40.0, (235, 245, 255), yaw=-90.0)
    bench(f, -hw + 200.0, hd + 100.0, 0.0, yaw=180.0)
    bump("tennis courts")


def build_padel(b, cx, cy, gz, foot, rng, name):
    """A padel court: navy surface, white lines, glass back and side walls, net, gate."""
    hw, hd = 1100.0, 650.0
    oz = site_pad(b, cx, cy, gz, foot, hw + 150.0, hd + 150.0, surf="pave")
    f = Frame(b, cx, cy, oz)
    f.box("padel_court", "court", 0.0, 0.0, 0.0, 1.0, 2000.0, 1000.0)
    lx, ly = 1000.0, 500.0
    for (x0, x1, y0, y1) in ((-lx, lx, -ly - 5.0, -ly + 5.0), (-lx, lx, ly - 5.0, ly + 5.0),
                             (-lx - 5.0, -lx + 5.0, -ly, ly), (lx - 5.0, lx + 5.0, -ly, ly),
                             (-lx, lx, -5.0, 5.0)):
        f.box("padel_line", "line", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 1.0, 2.0,
              x1 - x0, y1 - y0)
    for sx in (-335.0, 335.0):
        f.box("padel_service", "line", sx, 0.0, 1.0, 2.0, 10.0, 2.0 * ly)
    f.box("padel_net_tape", "white", 0.0, 0.0, 82.0, 90.0, 8.0, 2.0 * ly + 40.0)
    f.box("padel_net", "black", 0.0, 0.0, 41.0, 82.0, 6.0, 2.0 * ly + 40.0)
    # glass walls: full-height backs, stepped sides, dark posts every 2 m
    for x in frange(-1000.0, 1000.0, 200.0):
        for y in (-500.0, 500.0):
            f.box("padel_post", "darkmetal", x, y, 0.0, 300.0, 12.0, 12.0)
    for y in (-500.0, 500.0):
        f.box("padel_glass_back", "glass", 0.0, y, 0.0, 300.0, 2000.0, 3.0)
    for x in (-1000.0, 1000.0):
        for (ya, yb) in ((300.0, 500.0), (-500.0, -300.0)):
            f.box("padel_glass_side", "glass", x, (ya + yb) / 2.0, 0.0, 300.0, 3.0, abs(yb - ya))
    # gate gap on the +ly side
    f.box("padel_gate_lintel", "darkmetal", 0.0, 500.0, 220.0, 240.0, 400.0, 12.0)
    for px, py in ((-1180.0, -730.0), (1180.0, -730.0), (-1180.0, 730.0), (1180.0, 730.0)):
        flood_mast(f, px, py, 0.0, h=700.0)
    f.text("padel_sign", name, 0.0, -hd - 60.0, 240.0, 36.0, (200, 240, 255), yaw=-90.0)
    bump("padel courts")


def build_pitch(b, cx, cy, gz, foot, rng, name):
    """A five-a-side pitch: grass, full line marking, goals, masts, team benches."""
    hw, hd = 1450.0, 1100.0
    oz = site_pad(b, cx, cy, gz, foot, hw + 150.0, hd + 150.0, surf="grass")
    f = Frame(b, cx, cy, oz)
    lx, ly = 1350.0, 950.0
    for (x0, x1, y0, y1) in ((-lx, lx, -ly - 6.0, -ly + 6.0), (-lx, lx, ly - 6.0, ly + 6.0),
                             (-lx - 6.0, -lx + 6.0, -ly, ly), (lx - 6.0, lx + 6.0, -ly, ly),
                             (-lx, lx, -6.0, 6.0)):
        f.box("pitch_line", "line", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.0, 1.2,
              x1 - x0, y1 - y0)
    # centre circle: short straight pieces turned round the centre
    for k in range(16):
        a = math.radians(k * 22.5)
        f.box("pitch_circle", "line", math.cos(a) * 300.0, math.sin(a) * 300.0, 0.0, 1.2,
              120.0, 12.0, yaw=math.degrees(a) + 90.0)
    # penalty boxes
    for s in (-1.0, 1.0):
        f.box("pitch_box", "line", s * (lx - 250.0), 0.0, 0.0, 1.2, 500.0, 12.0)
        f.box("pitch_box", "line", s * (lx - 500.0), -200.0, 0.0, 1.2, 12.0, 400.0)
        f.box("pitch_box", "line", s * (lx - 500.0), 200.0, 0.0, 1.2, 12.0, 400.0)
    # goals: white posts, crossbar, back frame and dark netting
    for s in (-1.0, 1.0):
        gx = s * (lx + 60.0)
        for sy in (-183.0, 183.0):
            f.cyl("goal_post", "white", gx, sy, 0.0, 244.0, 6.0)
        f.tube("goal_bar", "white", (gx, -183.0, 244.0), (gx, 183.0, 244.0), 6.0)
        for sy in (-183.0, 183.0):
            f.tube("goal_frame", "darkmetal", (gx, sy, 244.0),
                   (gx + s * 120.0, sy, 60.0), 3.0)
        f.box("goal_net", "black", gx + s * 60.0, 0.0, 0.0, 200.0, 120.0, 366.0)
    for px, py in ((-hw - 100.0, -hd - 100.0), (hw + 100.0, -hd - 100.0),
                   (-hw - 100.0, hd + 100.0), (hw + 100.0, hd + 100.0)):
        flood_mast(f, px, py, 0.0)
    # team benches on the north side
    for sx in (-500.0, 500.0):
        bf = f.sub(sx, hd + 100.0, 180.0, 0.0)
        bf.box("team_shelter_roof", "fabric_navy", 0.0, 0.0, 240.0, 250.0, 500.0, 120.0)
        for px in (-240.0, 240.0):
            bf.box("team_shelter_post", "darkmetal", px, 0.0, 0.0, 240.0, 8.0, 8.0)
        bf.box("team_bench", "bench_wood", 0.0, 0.0, 44.0, 50.0, 440.0, 30.0)
    f.text("pitch_sign", name, 0.0, -hd - 320.0, 200.0, 40.0, (235, 245, 255), yaw=-90.0)
    bump("five-a-side pitches")


def build_bowl(b, cx, cy, gz, foot, rng, name):
    """A skate bowl plaza: concrete pad, a dark dish read as the sunken bowl inside a
    raised rim ring of short straight pieces, steel coping on the rim, rails, benches."""
    hw, hd = 1000.0, 700.0
    oz = site_pad(b, cx, cy, gz, foot, hw + 150.0, hd + 150.0, surf="concrete")
    f = Frame(b, cx, cy, oz)
    rx, ry = 480.0, 330.0
    # dark dish on the deck (its top sits below the rim top, so it reads sunken)
    f.ell("bowl_dish", "black", 0.0, 0.0, 3.0, rx - 30.0, ry - 30.0, 3.0)
    # rim ring: short straight concrete pieces turned round the ellipse
    for k in range(20):
        a = math.radians(k * 18.0 + 9.0)
        ln = 2.0 * math.pi * (rx + 30.0) / 20.0 + 12.0
        f.box("bowl_rim", "concrete", math.cos(a) * (rx + 30.0), math.sin(a) * (ry + 30.0),
              0.0, 60.0, ln, 70.0, yaw=math.degrees(a) + 90.0)
    # coping: short steel tube pieces turned round the rim top
    for k in range(20):
        a0 = math.radians(k * 18.0)
        a1 = math.radians((k + 1) * 18.0)
        f.tube("bowl_coping", "steel",
               (math.cos(a0) * rx, math.sin(a0) * ry, 60.0),
               (math.cos(a1) * rx, math.sin(a1) * ry, 60.0), 4.0)
    # deck rails on the south side and a drop-in rail on the east
    for sx in (-350.0, 350.0):
        f.tube("bowl_rail", "steel", (sx, -620.0, 0.0), (sx, -620.0, 90.0), 3.0)
        f.tube("bowl_rail", "steel", (sx, -620.0, 90.0), (sx + 200.0, -620.0, 90.0), 3.0)
        f.tube("bowl_rail", "steel", (sx + 200.0, -620.0, 90.0), (sx + 200.0, -620.0, 0.0), 3.0)
    f.tube("bowl_drop_rail", "steel", (640.0, 0.0, 0.0), (880.0, 0.0, 120.0), 3.0)
    bench(f, -hw + 150.0, hd + 80.0, 0.0, yaw=180.0)
    shrub_at(f, rng, hw - 150.0, hd + 60.0, 0.0)
    f.text("bowl_sign", name, 0.0, -hd - 220.0, 200.0, 36.0, (255, 220, 160), yaw=-90.0)
    bump("skate bowls")


def loop_segments(cx, cy, a, b, w, n=16):
    """Yield (seg_cx, seg_cy, yaw, length) for an elliptical running loop, plus the
    axis-aligned bbox of each segment grown by half the track width."""
    segs = []
    for k in range(n):
        a0 = math.radians(k * 360.0 / n)
        a1 = math.radians((k + 1) * 360.0 / n)
        x0, y0 = cx + math.cos(a0) * a, cy + math.sin(a0) * b
        x1, y1 = cx + math.cos(a1) * a, cy + math.sin(a1) * b
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ln = math.hypot(x1 - x0, y1 - y0) + w * 0.9
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        r = math.radians(yaw)
        ex = abs(math.cos(r)) * ln / 2.0 + abs(math.sin(r)) * w / 2.0
        ey = abs(math.sin(r)) * ln / 2.0 + abs(math.cos(r)) * w / 2.0
        segs.append((mx, my, yaw, ln, (mx - ex, mx + ex, my - ey, my + ey)))
    return segs


def build_loop(b, clear, cx, cy, la, lb, rng):
    """A running-loop oval: blue track band with white edges, start gantry, markers.
    All segments must be clear and on land, or the loop is skipped whole."""
    w = 320.0
    segs = loop_segments(cx, cy, la, lb, w)
    tops = []
    for (mx, my, yaw, ln, (x0, x1, y0, y1)) in segs:
        zs = []
        for fx, fy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), (mx, my)):
            z = land(clear, fx, fy)
            if z is None:
                log(f"  loop at ({cx:.0f}, {cy:.0f}): no land at ({fx:.0f}, {fy:.0f}), skipped")
                return False
            zs.append(z)
        if max(zs) - min(zs) > FLAT_LAWN:
            log(f"  loop at ({cx:.0f}, {cy:.0f}): ground varies "
                f"{max(zs) - min(zs):.0f} cm, skipped")
            return False
        tops.append((mx, my, yaw, ln, x0, x1, y0, y1, max(zs), min(zs)))
    for (mx, my, yaw, ln, x0, x1, y0, y1, gz, foot) in tops:
        if not clear.is_clear(x0, x1, y0, y1, foot - 100.0, gz + 600.0,
                              what=f"running loop ({cx:.0f}, {cy:.0f})"):
            return False
    for (mx, my, yaw, ln, x0, x1, y0, y1, gz, foot) in tops:
        oz = gz + 8.0
        # rotated band: centre box plus white edge strips
        r = math.radians(yaw)
        dx, dy = math.cos(r), math.sin(r)
        b.box("loop_track", "track", mx, my, oz - 4.0, ln, w, 8.0, yaw=yaw)
        for s in (-1.0, 1.0):
            ex = -dy * s * (w / 2.0 - 8.0)
            ey = dx * s * (w / 2.0 - 8.0)
            b.box("loop_edge", "line", mx + ex, my + ey, oz + 0.3, ln, 10.0, 0.6, yaw=yaw)
        clear.claim(x0, x1, y0, y1, foot - 100.0, gz + 600.0)
    # start/finish band across the southernmost segment
    sx = cx
    sy = cy - lb
    gz = land(clear, sx, sy + 200.0) or land(clear, sx, sy) or 0.0
    b.box("loop_start", "white", sx, sy, gz + 8.6, 400.0, w, 0.8)
    for s in (-1.0, 1.0):
        b.box("loop_gantry_post", "darkmetal", sx + s * (w / 2.0 + 40.0), sy, gz + 218.0,
              16.0, 16.0, 420.0)
    b.box("loop_gantry_beam", "darkmetal", sx, sy, gz + 400.0, w + 120.0, 16.0, 16.0)
    b.text("loop_sign", "RUNNING LOOP", sx, sy, gz + 480.0, 180.0, 36.0, (235, 245, 255))
    bump("running loops")
    return True


def build_terrace(b, cx, cy, gz, foot, yaw, rng, name, fabric):
    """A sports bar terrace: stone deck, bar counter with stools, tables with parasols,
    a big-screen wall, planters, a lit pole and a sign. Faces yaw."""
    hw, hd = 800.0, 550.0
    oz = site_pad(b, cx, cy, gz, foot, hw, hd, surf="pave")
    f = Frame(b, cx, cy, oz, yaw)
    # bar counter on the outer (-lx) edge, screen wall behind it
    f.box("bar_counter", "stone", -hw + 220.0, 0.0, 0.0, 110.0, 120.0, 500.0)
    f.box("bar_top", "bench_wood", -hw + 220.0, 0.0, 110.0, 118.0, 140.0, 520.0)
    f.box("bar_back", "black", -hw + 60.0, 0.0, 0.0, 260.0, 40.0, 560.0)
    for i in range(5):
        f.box("bar_bottle", "glow_warm", -hw + 60.0, -220.0 + i * 110.0, 260.0, 300.0,
              16.0, 16.0)
    for i in range(4):
        sy = -225.0 + i * 150.0
        f.cyl("bar_stool_seat", "bench_wood", -hw + 330.0, sy, 62.0, 70.0, 20.0)
        f.cyl("bar_stool_leg", "darkmetal", -hw + 330.0, sy, 0.0, 62.0, 2.5)
    screen_wall(f, -hw + 40.0, 0.0, 0.0, 560.0, 320.0, yaw=-90.0, sign=name)
    # tables with parasols in the middle
    for i, (tx, ty) in enumerate(((-100.0, -280.0), (-100.0, 280.0), (350.0, 0.0))):
        cafe_table(f, tx, ty, 0.0, fabric if i < 2 else "fabric_cream", para=True)
    # lit pole, planters, sign totem at the inner edge
    f.cyl("ter_pole", "darkmetal", hw - 100.0, -hd + 100.0, 0.0, 420.0, 7.0)
    f.ell("ter_bulb", "bulb_warm", hw - 100.0, -hd + 100.0, 430.0, 14.0, 14.0, 18.0)
    f.light("ter_light", hw - 100.0, -hd + 100.0, 400.0, 40.0, 900.0)
    planter_box(f, rng, hw - 100.0, hd - 120.0, 0.0)
    planter_box(f, rng, -hw + 100.0, hd - 120.0, 0.0)
    f.text("ter_sign", name, hw - 100.0, 0.0, 300.0, 30.0, (255, 220, 160), yaw=90.0)
    bump("sports bar terraces")


def build_lawn(b, cx, cy, gz, foot, rng, hw, hd):
    """A lawn quad: grass, shade palms, shrubs, flowers and a bench."""
    oz = site_pad(b, cx, cy, gz, foot, hw, hd, surf="grass")
    f = Frame(b, cx, cy, oz)
    palm_at(f, rng, -hw + 250.0, -hd + 250.0, 0.0)
    palm_at(f, rng, hw - 250.0, hd - 250.0, 0.0)
    shrub_at(f, rng, hw - 250.0, -hd + 220.0, 0.0, scale=1.0)
    shrub_at(f, rng, -hw + 250.0, hd - 220.0, 0.0, scale=1.0)
    for i in range(6):
        flower_dot(f, rng, -hw + 150.0 + i * 220.0, (hd - 150.0) * (1 if i % 2 else -1), 0.0)
    bench(f, 0.0, hd - 150.0, 0.0, yaw=180.0)
    bump("lawns")


def build_totem(b, cx, cy, gz, foot, block):
    """A block entry marker: two dark posts, a glowing district band and the block name."""
    b.box("totem_soil", "soil", cx, cy, (foot + gz) / 2.0, 700.0, 700.0, gz - foot)
    oz = gz + 2.0
    b.box("totem_plinth", "stone", cx, cy, oz + 20.0, 600.0, 600.0, 40.0)
    for s in (-1.0, 1.0):
        b.box("totem_post", "darkmetal", cx + s * 220.0, cy, oz + 190.0, 20.0, 20.0, 340.0)
    b.box("totem_band", "neon_cyan", cx, cy, oz + 300.0, 480.0, 24.0, 60.0)
    b.text("totem_sign", "SPORTS QUARTER", cx, cy, oz + 420.0, 0.0, 40.0, (235, 245, 255))
    b.text("totem_block", block, cx, cy, oz + 220.0, 0.0, 34.0, (200, 240, 255))
    bump("entry markers")


# ------------------------------------------------------------------ site search
def try_spot(clear, batch, cx, cy, hw, hd, flat_tol, height, what):
    """Ground over a candidate site: (gz, foot) when all nine samples hit land within
    the spread and the box is clear, else None (logged)."""
    zs = []
    for fx in (cx - hw, cx, cx + hw):
        for fy in (cy - hd, cy, cy + hd):
            z = land(clear, fx, fy)
            if z is None:
                log(f"  skip {what} at ({cx:.0f}, {cy:.0f}): no land at ({fx:.0f}, {fy:.0f})")
                return None
            zs.append(z)
    if max(zs) - min(zs) > flat_tol:
        log(f"  skip {what} at ({cx:.0f}, {cy:.0f}): ground varies "
            f"{max(zs) - min(zs):.0f} cm over limit {flat_tol:.0f}")
        return None
    gz, foot = max(zs), min(zs) - 100.0
    if not clear.is_clear(cx - hw, cx + hw, cy - hd, cy + hd, foot, gz + height, what=what):
        return None
    return gz, foot


def place(clear, batch, builder, args, cx, cy, hw, hd, flat_tol, height, what):
    """Try one facility: check the spot, build into a local batch, claim and merge."""
    got = try_spot(clear, batch, cx, cy, hw, hd, flat_tol, height, what)
    if got is None:
        return False
    gz, foot = got
    local = Batch()
    snap = dict(COUNT)
    seq = dict(SEQ)
    try:
        builder(local, cx, cy, gz, foot, *args)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(seq)
        log(f"  {what} FAILED, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - hw, cx + hw, cy - hd, cy + hd, foot, gz + height)
    batch.merge(local)
    log(f"  built {what} at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})")
    return True


def pick_name(rng, kind, key):
    lst = NAMES[kind]
    return lst[int(abs(OP.seed(kind + "-" + key))) % len(lst)]


# ------------------------------------------------------------------ one block
def build_block(clear, batch, block):
    """Fill the clear parts of one Sports Quarter block: loop, pitch, courts, bowl,
    corner terraces, lawns and an entry marker. Each facility is placed only where
    city_clear says the spot is free; anything blocked is skipped and logged."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    rng = random.Random(OP.seed(f"fsblx-{block}"))
    made = []
    fabric = rng.choice(("fabric_cream", "fabric_teal"))

    def ok(label):
        made.append(label)

    # running loop: an oval in the north half (skipped whole unless every arc is clear)
    if build_loop(batch, clear, bx + 300.0, by + 1900.0, 1800.0, 1100.0, rng):
        ok("running loop")
    else:
        log(f"  no running loop on {block} (a segment was blocked or had no land)")

    # five-a-side pitch, west of centre
    if place(clear, batch, build_pitch, (rng, pick_name(rng, "pitch", block)),
             bx - 550.0, by - 2050.0, 1600.0, 1250.0, FLAT_COURT, 1200.0,
             f"five-a-side pitch {block}"):
        ok("pitch")
    # tennis court, south-east
    if place(clear, batch, build_tennis, (rng, pick_name(rng, "tennis", block)),
             bx + 2500.0, by - 1650.0, 1400.0, 750.0, FLAT_COURT, 1200.0,
             f"tennis court {block}"):
        ok("tennis")
    # padel court, east above the tennis court
    if place(clear, batch, build_padel, (rng, pick_name(rng, "padel", block)),
             bx + 2350.0, by - 50.0, 1250.0, 800.0, FLAT_COURT, 1000.0,
             f"padel court {block}"):
        ok("padel")
    # skate bowl, west above the pitch
    if place(clear, batch, build_bowl, (rng, pick_name(rng, "bowl", block)),
             bx - 2600.0, by + 150.0, 1150.0, 850.0, FLAT_COURT, 600.0,
             f"skate bowl {block}"):
        ok("bowl")

    # a sports bar terrace on each block corner that is clear
    corners = ((bx - 3000.0, by - 3000.0, 0.0, "SW"), (bx + 3000.0, by - 3000.0, 180.0, "SE"),
               (bx - 3000.0, by + 3000.0, 0.0, "NW"), (bx + 3000.0, by + 3000.0, 180.0, "NE"))
    for i, (tx, ty, yaw, tag) in enumerate(corners):
        if place(clear, batch, build_terrace,
                 (yaw, rng, pick_name(rng, "terrace", f"{block}-{tag}"), fabric),
                 tx, ty, 800.0, 550.0, FLAT_COURT, 1000.0,
                 f"sports bar terrace {block} {tag}"):
            ok(f"terrace {tag}")

    # lawns with shade trees in the gaps
    lawns = ((bx - 200.0, by + 1700.0, 500.0, 350.0), (bx + 1100.0, by + 1950.0, 400.0, 300.0),
             (bx - 3100.0, by + 1800.0, 500.0, 450.0), (bx + 3100.0, by + 1800.0, 500.0, 450.0),
             (bx + 300.0, by - 3300.0, 500.0, 350.0))
    for i, (lx, ly, hw, hd) in enumerate(lawns):
        if place(clear, batch, build_lawn, (rng, hw, hd), lx, ly, hw + 150.0, hd + 150.0,
                 FLAT_LAWN, 1000.0, f"lawn {block} {i}"):
            ok(f"lawn {i}")

    # entry marker near the south edge
    if place(clear, batch, build_totem, (block,), bx + 1500.0, by - 3500.0,
             350.0, 350.0, FLAT_LAWN, 600.0, f"entry marker {block}"):
        ok("totem")

    log(f"{block}: {', '.join(made) if made else 'nothing fitted - block left as built'}")
    return made


# ------------------------------------------------------------------ run
def blocks_in_rect():
    """Sports Quarter blocks overlapping the job rect by at least MIN_OVERLAP each way."""
    out = []
    for block in OP.district_blocks("sports"):
        x0, x1, y0, y1 = OP.block(block)
        ox = min(x1, RECT[1]) - max(x0, RECT[0])
        oy = min(y1, RECT[3]) - max(y0, RECT[2])
        if ox >= MIN_OVERLAP and oy >= MIN_OVERLAP:
            out.append(block)
    return sorted(out)


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    blocks = blocks_in_rect()
    log(f"Sports Quarter blocks overlapping the job rect: {blocks or 'none'}")
    built = {}
    for block in blocks:
        try:
            made = build_block(clear, batch, block)
        except Exception as e:  # noqa: BLE001
            log(f"{block} FAILED: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if made:
            built[block] = made
        else:
            SKIPPED.append(f"{block} (nothing fitted)")

    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: nothing was built on any block; every lot stayed as it was "
            "(see the skip lines above)")
    else:
        log(f"blocks filled: {len(built)}/{len(blocks)} ({', '.join(sorted(built))})")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
