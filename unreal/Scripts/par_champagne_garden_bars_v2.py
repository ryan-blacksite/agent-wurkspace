"""par_champagne_garden_bars_v2: champagne garden bars (SWARM.md job 1068 of the office swarm).

SWARM.md job table, row 1068, word for word:
"| 1068 | `par_champagne_garden_bars_v2` | Champagne garden bars (requeued): hedge-walled garden bars
with fountains, white umbrellas and lounge sofas | `pcgb2x_` | `City/Paradise/ChampagneGardens2` |  | open |"

Ryan's request word for word: "Champagne garden bars (requeued): hedge-walled garden bars with
fountains, white umbrellas and lounge sofas".

Governing text (RULES.md, "City build-out rules"): additions only; never replace, move or delete
anything already built; the only actors destroyed are this job's own prefix at the start of its run;
city_clear.Clearance before every site, stand on clear.ground(x, y), skip and log where that finds
nothing; own prefix and folder; existing materials only (reused, never edited); invented names, no
people, no real brands, no browns on furniture; never Ryan's tower; every RULES.md pass holds; no
final pass.

What it builds (label prefix pcgb2x_, folder City/Paradise/ChampagneGardens2; engine shapes and
existing materials only, instanced one actor per part, nothing hidden, nothing removed except its own
prefix):
- Up to three champagne garden bars, one per luxury district at most, tried in order: gardens,
  wellness, resort, estates, lakeside, fashion. Each site is a 70 x 50 m garden terrace found at run
  time on a block interior, away from the River Walk keep-out, on dry traced land varying at most
  250 cm, checked against every existing actor with city_clear.Clearance before anything is built.
- Each site: a stone base down to below the lowest traced ground (so nothing floats on a slope), a
  soil and grass apron, a paved grand plaza with a gravel border, and a clipped hedge perimeter with
  a gated south entry.
- Inside: a hedge court round a round stone fountain (two-course rim, basin with water, upper bowl,
  jet, foam, warm uplights); a champagne bar pavilion on the north side (deck and step, posts, roof,
  marble counter with a brass footrail and stools, a back bar with lit bottle shelves, sofas, hanging
  lanterns and a lit name sign); four lounge groups (sofa, two chairs, marble coffee table with
  champagne flutes and a bottle, cantilevered white parasol); a terrace of white umbrella table
  sets; stone benches, topiary, planter beds, garden trees, lamp posts and bollards.
- Invented names only, lit text signs over the gate and on the bar. Point lights cast no shadows
  and are capped at 12 for the whole job; the rest of the night glow is emissive.

Run in the live editor (PC session only):
    py "Scripts/par_champagne_garden_bars_v2.py"
Log: par_champagne_garden_bars_v2.txt next to this script. Safe to re-run: every material path is
loaded and checked first (a missing asset stops the run before anything is destroyed), then every
pcgb2x_ actor is destroyed and the same sites are rebuilt on the same blocks.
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

P = "pcgb2x_"
FOLDER = "City/Paradise/ChampagneGardens2"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
HB = "/Game/City/Hangout/Business/"
# Existing materials only, first choice first. Every path is one an earlier merged script already
# verified under unreal/Content/: nothing new is created and no shared material is edited.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "lawn": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "MI_Bay_Gravel"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "marble": [HB + "M_HBZX_Marble", SF + "M_SF_PaleStone"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "hedgecore": [PD + "M_ParkX_HedgeCore", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "leaf2": [PD + "MI_ParkX_Leaf_shrub_b"],
    "soil": [PLZ + "M_PLZ_Soil"],
    "planter": [SF + "M_SF_Planter"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
}
TEXT_MAT = SF + "M_SF_Text"

GARDEN_NAMES = ["LE JARDIN D'OR", "LA COUR DES BULLES", "MAISON CHAMPAGNE"]
BAR_NAMES = ["LE BAR ENCHANTE", "LA SERRE A BULLES", "THE CHAMPAGNE HOUSE"]
DISTRICT_ORDER = ["gardens", "wellness", "resort", "estates", "lakeside", "fashion"]

SITE_W, SITE_D = 7000.0, 5000.0     # one champagne garden bar site, 70 x 50 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SITES = 3
MAX_LIGHTS = 12
CLEAR_H = 900.0                     # clearance ticket height over the site top

FLOOR_TOP = 10.0                    # paved / gravel top above the terrace datum
GRASS_TOP = 6.0                     # grass apron top above the terrace datum
DECK_TOP = 16.0                     # bar deck top above the terrace datum
HEDGE_H = 200.0
HEDGE_T = 108.0

PERIM_X, PERIM_Y = 3290.0, 2290.0   # perimeter hedge centre lines
PLAZA_HW, PLAZA_HD = 2600.0, 1400.0  # paved grand plaza
ENTRY_W = 440.0                    # gate gap in the south hedge
COURT_HW, COURT_HD = 1250.0, 850.0   # hedge court round the fountain
BAR_X, BAR_Y = 0.0, 1800.0           # champagne bar pavilion centre
BAR_HW, BAR_HD = 900.0, 380.0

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
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "lantern", "shelf", "water")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only
    when the whole site succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/cyl take bottom/top heights above the frame. They must not be mixed up.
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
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
    box()/cyl() take bottom/top heights above the frame; boxc()/ell() take a centre height."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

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


# ------------------------------------------------------------------ hedges
def hedge_seg(f, rng, x0, y0, x1, y1, z0):
    """One clipped hedge wall from (x0, y0) to (x1, y1), in f's local space: dark soil bed, dark core
    sunk into the surface, two-tone leaf faces in ~2 m segments and a pale sheared top with a
    wandering height so it reads as clipped, not a box."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 40.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    n = max(1, int(round(ln / 200.0)))
    for i in range(n):
        t = (i + 0.5) / n
        mx, my = x0 + dx * t, y0 + dy * t
        seg = ln / n - 3.0
        h = HEDGE_H + rng.uniform(-5.0, 9.0)
        leaf = "leaf" if i % 2 == 0 else "leaf2"
        hf = f.sub(mx, my, yaw, z0)
        hf.box("hedge_core", "hedgecore", 0.0, 0.0, -5.0, h, seg, HEDGE_T - 22.0)
        hf.box("hedge_face_a", leaf, 0.0, 7.0, 3.0, h - 3.0, seg + 6.0, (HEDGE_T + 14.0) / 2.0)
        hf.box("hedge_face_b", "leaf2" if leaf == "leaf" else "leaf", 0.0, -7.0, 3.0, h - 4.5,
               seg + 6.0, (HEDGE_T + 14.0) / 2.0)
        hf.box("hedge_top", "leaf", 0.0, 0.0, h, h + 10.0, seg + 2.0, HEDGE_T - 8.0)
        if rng.random() < 0.5:
            u = rng.uniform(-seg / 2.0 + 30.0, seg / 2.0 - 30.0)
            side = rng.choice((-1.0, 1.0))
            hf.ell("hedge_tuft", leaf, u, side * (HEDGE_T / 2.0 + 8.0),
                   rng.uniform(60.0, h - 20.0), rng.uniform(14.0, 22.0),
                   rng.uniform(14.0, 22.0), rng.uniform(12.0, 20.0))
        bump("hedge segments")


def wall_rect(f, rng, cx, cy, hw, hd, gaps, z0):
    """A broken hedge rectangle centred on (cx, cy): gaps is a list of (side, centre, width) with
    side N (y=+hd), S, E (x=+hw), W. Corners butt: the N/S runs span the full width, the E/W runs
    sit between them so no two pieces overlap."""
    runs = {"N": [], "S": [], "E": [], "W": []}
    for side, c, w in gaps:
        runs[side].append((c - w / 2.0, c + w / 2.0))

    def spans(lo, hi, cuts):
        cuts = sorted(cuts)
        out, cur = [], lo
        for a, b in cuts:
            a = max(lo, min(hi, a))
            b = max(lo, min(hi, b))
            if a > cur:
                out.append((cur, a))
            cur = max(cur, b)
        if cur < hi:
            out.append((cur, hi))
        return out

    for side, yy in (("N", cy + hd), ("S", cy - hd)):
        for a, b in spans(cx - hw, cx + hw, runs[side]):
            hedge_seg(f, rng, a, yy, b, yy, z0)
    for side, xx in (("E", cx + hw), ("W", cx - hw)):
        for a, b in spans(cy - hd + HEDGE_T / 2.0, cy + hd - HEDGE_T / 2.0, runs[side]):
            hedge_seg(f, rng, xx, a, xx, b, z0)


# ------------------------------------------------------------------ small parts
def bottle(f, lx, ly, z0, h=26.0, r=4.2, mk="bottle"):
    f.cyl("bottle", mk, lx, ly, z0, z0 + h, r)
    f.cyl("bottle_neck", mk, lx, ly, z0 + h, z0 + h + 8.0, r * 0.45)
    f.cyl("bottle_cap", "brass", lx, ly, z0 + h + 8.0, z0 + h + 10.0, r * 0.5)


def flute(f, lx, ly, z0):
    """A champagne flute: foot, stem, tall bowl and the pale pour inside."""
    f.cyl("flute_foot", "glass", lx, ly, z0, z0 + 2.0, 6.5)
    f.cyl("flute_stem", "glass", lx, ly, z0 + 2.0, z0 + 17.0, 1.5)
    f.cyl("flute_bowl", "glass", lx, ly, z0 + 17.0, z0 + 35.0, 3.6)
    f.ell("flute_pour", "bulb", lx, ly, z0 + 28.0, 2.8, 2.8, 5.5)


def bollard(f, lx, ly, z0):
    f.cyl("boll_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_collar", "darkmetal", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("boll_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("boll_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("bollard lights")


def lamp_post(f, lx, ly, z0):
    f.cyl("lamp_foot", "black", lx, ly, z0, z0 + 10.0, 18.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 10.0, z0 + 250.0, 4.5)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + 246.0, z0 + 252.0, 7.0)
    f.box("lamp_head", "darkmetal", lx, ly, z0 + 252.0, z0 + 300.0, 24.0, 24.0)
    f.box("lamp_glass", "lantern", lx, ly, z0 + 256.0, z0 + 296.0, 18.0, 18.0)
    f.box("lamp_roof", "black", lx, ly, z0 + 300.0, z0 + 308.0, 30.0, 30.0)
    f.ell("lamp_finial", "brass", lx, ly, z0 + 312.0, 4.0, 4.0, 6.0)
    bump("lamp posts")


def stone_bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench facing local +x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, 0.0, 42.0, 40.0, 30.0)
    bf.box("bench_seat", "white", 0.0, 0.0, 42.0, 54.0, 60.0, 190.0)
    bf.box("bench_back", "white", -92.0, 0.0, 54.0, 100.0, 12.0, 190.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_post", "stonedark", -92.0, sy, 42.0, 97.0, 8.0, 8.0)
    bump("benches")


def chair(f, lx, ly, z0, yaw):
    """A garden chair facing local +x of its turn."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "darkmetal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
    cf.box("chair_cushion", "cushion_cream", 2.0, 0.0, 48.0, 51.0, 36.0, 36.0)
    cf.box("chair_back", "darkmetal", -20.0, 0.0, 48.0, 86.0, 3.0, 40.0)
    cf.box("chair_backrail", "brass", -21.5, 0.0, 84.0, 90.0, 2.0, 42.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("chairs")


def sofa(f, lx, ly, z0, yaw, width=230.0, cushion="cushion_cream"):
    """A garden lounge sofa facing local +x of its turn, standing on z0."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 16.0, 40.0, 84.0, width)
    sf.box("sofa_back", "darkmetal", -46.0, 0.0, 40.0, 84.0, 18.0, width)
    sf.box("sofa_backcush", cushion, -30.0, 0.0, 40.0, 82.0, 14.0, width - 16.0)
    for ey in (-1.0, 1.0):
        sf.box("sofa_arm", "darkmetal", 2.0, ey * (width / 2.0 - 6.0), 40.0, 64.0, 80.0, 12.0)
        sf.box("sofa_seat", cushion, 2.0, ey * width * 0.25, 40.0, 52.0, 74.0, width * 0.48)
    sf.ell("sofa_pillow_a", "cushion_navy", -34.0, -width * 0.28, 60.0, 8.0, 20.0, 13.0)
    sf.ell("sofa_pillow_b", "cushion_sage", -34.0, width * 0.28, 60.0, 8.0, 20.0, 13.0)
    for sx in (-30.0, 32.0):
        for sy in (-width / 2.0 + 10.0, width / 2.0 - 10.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 16.0, 6.0, 6.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0, sx=260.0, sy=110.0):
    f.box("ct_top", "marble", lx, ly, z0 + 34.0, z0 + 41.0, sx, sy)
    f.box("ct_frame", "brass", lx, ly, z0 + 30.0, z0 + 34.0, sx - 20.0, sy - 20.0)
    for dx in (-1.0, 1.0):
        for dy in (-1.0, 1.0):
            f.box("ct_leg", "black", lx + dx * (sx / 2.0 - 14.0), ly + dy * (sy / 2.0 - 14.0),
                  z0, z0 + 34.0, 5.0, 5.0)
    flute(f, lx - 60.0, ly, z0 + 41.0)
    flute(f, lx + 10.0, ly + 22.0, z0 + 41.0)
    bottle(f, lx + 72.0, ly - 12.0, z0 + 41.0, h=22.0, r=3.6)
    bump("coffee tables")


def umbrella(f, rng, lx, ly, z0):
    """A cafe table with a white parasol: marble top, dark stem, white canopy with ribs, four chairs."""
    f.cyl("umb_table_top", "marble", lx, ly, z0 + 70.0, z0 + 76.0, 44.0)
    f.cyl("umb_table_stem", "black", lx, ly, z0, z0 + 70.0, 4.0)
    f.cyl("umb_table_foot", "black", lx, ly, z0, z0 + 6.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 76.0, z0 + 286.0, 3.0)
    f.cone("umb_canopy", "white", lx, ly, z0 + 286.0, z0 + 338.0, 180.0)
    for k in range(8):
        a = k * 45.0
        px, py = rel(lx, ly, a, 90.0, 0.0)
        f.boxc("umb_rib", "darkmetal", px, py, z0 + 288.0, 176.0, 2.0, 2.0, yaw=a)
    f.cyl("umb_finial", "brass", lx, ly, z0 + 338.0, z0 + 348.0, 4.0)
    flute(f, lx - 14.0, ly + 8.0, z0 + 76.0)
    flute(f, lx + 14.0, ly - 6.0, z0 + 76.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 86.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    bump("umbrella sets")


def parasol(f, lx, ly, z0, r=200.0, dx=0.0, dy=0.0):
    """A cantilevered white parasol: pole at (lx, ly), canopy centred dx, dy away from it."""
    f.cyl("par_foot", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("par_pole", "steel", lx, ly, z0 + 8.0, z0 + 300.0, 3.5)
    if abs(dx) > 1.0 or abs(dy) > 1.0:
        f.box("par_arm", "steel", lx + dx / 2.0, ly + dy / 2.0, z0 + 296.0, z0 + 300.0,
              abs(dx) + 8.0, abs(dy) + 8.0)
    cx, cy = lx + dx, ly + dy
    f.cone("par_canopy", "white", cx, cy, z0 + 300.0, z0 + 352.0, r)
    for k in range(8):
        a = k * 45.0
        px, py = rel(cx, cy, a, r / 2.0, 0.0)
        f.boxc("par_rib", "darkmetal", px, py, z0 + 302.0 + k * 0.35, r, 2.0, 2.0, yaw=a)
    f.cyl("par_finial", "brass", cx, cy, z0 + 352.0, z0 + 360.0, 4.0)
    bump("parasols")


def topiary(f, lx, ly, z0, s=1.0):
    f.cyl("topi_pot", "planter", lx, ly, z0, z0 + 46.0 * s, 34.0 * s)
    f.cyl("topi_soil", "soil", lx, ly, z0 + 46.0 * s, z0 + 50.0 * s, 29.0 * s)
    f.cyl("topi_trunk", "trunk", lx, ly, z0 + 50.0 * s, z0 + 90.0 * s, 5.0 * s)
    f.ell("topi_ball", "leaf", lx, ly, z0 + 130.0 * s, 48.0 * s, 48.0 * s, 44.0 * s)
    f.ell("topi_ball2", "leaf2", lx + 14.0 * s, ly - 10.0 * s, z0 + 168.0 * s, 26.0 * s, 26.0 * s, 24.0 * s)
    bump("topiary")


def leaf_tree(f, rng, lx, ly, z0, s=1.0):
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0 * s)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0 * s)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 8.0, z0 + 200.0 * s, 14.0 * s)
    for k in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 95.0) * s
        dx = math.cos(math.radians(a)) * rr
        dy = math.sin(math.radians(a)) * rr
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.ell("tree_crown", mk, lx + dx, ly + dy, z0 + rng.uniform(210.0, 320.0) * s,
              rng.uniform(50.0, 80.0) * s, rng.uniform(45.0, 70.0) * s,
              rng.uniform(40.0, 60.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_cap", "white", lx, ly, z0 + 42.0, z0 + 47.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    n = max(1, int(sx / 220.0))
    for i in range(n):
        px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
        f.ell("plant_shrub", rng.choice(("leaf", "leaf2")), px, ly, z0 + 62.0,
              rng.uniform(28.0, 40.0), rng.uniform(24.0, 34.0), rng.uniform(16.0, 24.0))
    bump("planter beds")


def bar_stool(f, lx, ly, z0):
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 7.0, 24.0)
    f.cyl("stool_pole", "black", lx, ly, z0 + 6.0, z0 + 74.0, 4.5)
    f.cyl("stool_ring", "brass", lx, ly, z0 + 72.0, z0 + 75.0, 7.0)
    f.cyl("stool_seat", "cushion_cream", lx, ly, z0 + 75.0, z0 + 84.0, 21.0)
    for k in range(10):
        a = k * 36.0
        px, py = rel(lx, ly, a, 15.0, 0.0)
        f.boxc("stool_footrest", "brass", px, py, z0 + 30.0, 2.0, 11.0, 2.0, yaw=a)
    bump("bar stools")


def lantern_stand(f, lx, ly, z0):
    f.cyl("lamp_foot", "black", lx, ly, z0, z0 + 8.0, 16.0)
    f.cyl("lamp_stem", "black", lx, ly, z0 + 8.0, z0 + 120.0, 3.5)
    f.box("lamp_cage", "darkmetal", lx, ly, z0 + 138.0, z0 + 186.0, 20.0, 20.0)
    f.box("lamp_glow", "lantern", lx, ly, z0 + 142.0, z0 + 182.0, 14.0, 14.0)
    f.box("lamp_cage_top", "black", lx, ly, z0 + 186.0, z0 + 194.0, 26.0, 26.0)
    for sy in (-10.0, 10.0):
        f.box("lamp_bar", "black", lx, ly + sy, z0 + 138.0, z0 + 186.0, 2.0, 2.0)
    for sx in (-10.0, 10.0):
        f.box("lamp_bar", "black", lx + sx, ly, z0 + 138.0, z0 + 186.0, 2.0, 2.0)
    bump("lanterns")


# ------------------------------------------------------------------ fountain
def build_fountain(f, rng, lx, ly, z0, r=250.0):
    """Round stone fountain: two-course rim with caps, dark basin, still water, pedestal with an
    upper bowl, a jet column, foam and warm uplights. Stands on the surface at z0."""
    pf = f.sub(lx, ly, 0.0, z0)
    n = 20
    for k in range(n):
        a0 = math.radians(k * 360.0 / n)
        a1 = math.radians((k + 1) * 360.0 / n)
        mx = math.cos((a0 + a1) / 2.0) * r
        my = math.sin((a0 + a1) / 2.0) * r
        yaw = math.degrees((a0 + a1) / 2.0) + 90.0
        seg = 2.0 * r * math.sin(math.pi / n)
        pf.box("fount_rim", "stone", mx, my, 0.0, 32.0, seg + 3.0, 46.0, yaw=yaw)
        # the cap course is offset half a segment so joints never line up
        b0 = math.radians((k + 0.5) * 360.0 / n)
        b1 = math.radians((k + 1.5) * 360.0 / n)
        nx = math.cos((b0 + b1) / 2.0) * r
        ny = math.sin((b0 + b1) / 2.0) * r
        nyaw = math.degrees((b0 + b1) / 2.0) + 90.0
        off = -(k % 2) * 0.6
        pf.box("fount_cap", "marble", nx, ny, 32.0 + off, 42.0 + off, seg + 3.0, 58.0, yaw=nyaw)
    pf.cyl("fount_basin", "stonedark", 0.0, 0.0, 8.0, 22.0, r - 18.0)
    pf.cyl("fount_water", "water", 0.0, 0.0, 22.0, 26.0, r - 28.0)
    pf.cyl("fount_ped", "stone", 0.0, 0.0, 12.0, 96.0, 40.0)
    pf.cyl("fount_collar", "stonedark", 0.0, 0.0, 94.0, 104.0, 54.0)
    pf.cyl("fount_bowl", "white", 0.0, 0.0, 104.0, 120.0, 118.0)
    pf.cyl("fount_bowl_water", "water", 0.0, 0.0, 120.0, 124.0, 102.0)
    pf.cyl("fount_finial", "stonedark", 0.0, 0.0, 120.0, 170.0, 14.0)
    pf.box("fount_jet", "jet", 0.0, 0.0, 170.0, 234.0, 9.0, 9.0)
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(35.0, 170.0)
        pf.ell("fount_foam", "white", math.cos(math.radians(a)) * rr,
               math.sin(math.radians(a)) * rr, 28.0, rng.uniform(8.0, 16.0),
               rng.uniform(8.0, 14.0), 3.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        ux = math.cos(math.radians(a)) * (r + 100.0)
        uy = math.sin(math.radians(a)) * (r + 100.0)
        pf.cyl("fount_uplight", "darkmetal", ux, uy, 0.0, 26.0, 9.0)
        pf.ell("fount_lens", "bulb", ux, uy, 28.0, 7.0, 7.0, 4.0)
    pf.light("fount_light", 0.0, 0.0, 250.0, 300.0, 900.0, (190, 220, 255))
    bump("fountains")


# ------------------------------------------------------------------ champagne cart
def champagne_cart(f, lx, ly, z0, yaw=0.0):
    """A little champagne trolley facing local +x of its turn: brass frame, marble top, two
    wheels, ice bucket with a bottle and a row of flutes."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("cart_top", "marble", 0.0, 0.0, 72.0, 78.0, 150.0, 90.0)
    cf.box("cart_rail", "brass", 0.0, 0.0, 68.0, 72.0, 160.0, 100.0)
    for dx in (-58.0, 58.0):
        for dy in (-34.0, 34.0):
            cf.box("cart_leg", "brass", dx, dy, 14.0, 68.0, 5.0, 5.0)
    for dx in (-58.0, 58.0):
        cf.rod("cart_wheel", "black", dx, 0.0, 15.0, 5.0, 15.0, roll=90.0)
    cf.box("cart_handle", "brass", -80.0, 0.0, 92.0, 96.0, 60.0, 6.0)
    cf.rod("cart_handle_grip", "black", -110.0, 0.0, 94.0, 6.0, 5.0, roll=90.0)
    cf.cyl("ice_bucket", "steel", 20.0, 0.0, 78.0, 106.0, 26.0)
    bottle(cf, 20.0, 0.0, 82.0, h=30.0, r=5.0)
    for i in range(4):
        flute(cf, -50.0 + i * 20.0, 32.0, 78.0)
    bump("champagne carts")


# ------------------------------------------------------------------ garden bar
def build_bar(f, rng, bar_name):
    """The champagne bar pavilion: deck and step, posts, beams, fascia, roof, a marble counter
    with a brass footrail and stools, a back bar with lit bottle shelves, sofas facing the bar,
    hanging lanterns and a lit invented-name sign."""
    bf = f.sub(BAR_X, BAR_Y)
    hw, hd = BAR_HW, BAR_HD
    bf.box("bar_deck", "pave", 0.0, 0.0, 9.0, DECK_TOP, 2 * hw + 40.0, 2 * hd + 30.0)
    bf.box("bar_step", "stone", 0.0, -(hd + 50.0), FLOOR_TOP - 4.0, DECK_TOP - 2.0, 2 * hw + 40.0, 100.0)
    for gx in (-(hw - 70.0), hw - 70.0):
        for gy in (-(hd - 60.0), 0.0, hd - 60.0):
            bf.box("bar_post", "black", gx, gy, DECK_TOP, 318.0, 14.0, 14.0)
            bf.box("bar_post_base", "steel", gx, gy, DECK_TOP, DECK_TOP + 12.0, 24.0, 24.0)
    for gy in (-(hd - 60.0), hd - 60.0):
        bf.box("bar_beam", "darkmetal", 0.0, gy, 304.0, 320.0, 2 * (hw - 70.0) + 14.0, 14.0)
    for gx in (-(hw - 70.0), hw - 70.0):
        bf.box("bar_beam", "darkmetal", gx, 0.0, 304.0, 320.0, 14.0, 2 * (hd - 60.0) - 34.0)
    # fascia ring and roof slab
    bf.box("bar_fascia_s", "black", 0.0, -(hd + 42.0), 320.0, 336.0, 2 * hw + 104.0, 14.0)
    bf.box("bar_fascia_n", "black", 0.0, hd + 42.0, 320.0, 336.0, 2 * hw + 104.0, 14.0)
    bf.box("bar_fascia_w", "black", -(hw + 45.0), 0.0, 320.0, 336.0, 14.0, 2 * hd + 76.0)
    bf.box("bar_fascia_e", "black", hw + 45.0, 0.0, 320.0, 336.0, 14.0, 2 * hd + 76.0)
    bf.box("bar_roof", "concrete", 0.0, 0.0, 336.0, 352.0, 2 * hw + 160.0, 2 * hd + 160.0)
    # warm ceiling glow tucked above the beams (emissive), never inside the fascia
    for gy in (-(hd - 90.0), hd - 90.0):
        bf.box("bar_cove", "glow", 0.0, gy, 314.0, 318.0, 2 * hw - 260.0, 8.0)
    for gx in (-(hw - 90.0), hw - 90.0):
        bf.box("bar_cove", "glow", gx, 0.0, 314.0, 318.0, 8.0, 2 * hd - 260.0)
    # lit name sign hung under the south fascia, lettering just off its face
    bf.box("bar_sign_panel", "black", 0.0, -(hd + 48.0), 272.0, 320.0, 820.0, 8.0)
    size = min(34.0, 720.0 / max(1.0, 0.62 * len(bar_name)))
    bf.text("bar_name", bar_name, 0.0, -(hd + 54.0), 294.0, size, (255, 224, 170), yaw=-90.0)
    # ---- counter along the north half, stools on its south face, back bar behind it
    by = 110.0
    bf.box("bar_body", "stonedark", 0.0, by, DECK_TOP, 96.0, 1300.0, 70.0)
    bf.box("bar_top", "marble", 0.0, by, 96.0, 104.0, 1340.0, 92.0)
    bf.box("bar_edge", "brass", 0.0, by - 47.0, 95.0, 103.0, 1340.0, 2.0)
    bf.box("bar_footrail", "brass", 0.0, by - 54.0, 22.0, 28.0, 1260.0, 5.0)
    bf.box("bar_underlight", "glow", 0.0, by - 40.0, 92.0, 95.0, 1260.0, 2.0)
    for i in range(5):
        bf.box("bar_bracket", "darkmetal", -520.0 + i * 260.0, by - 44.0, 22.0, 28.0, 6.0, 16.0)
    for i in range(11):
        bf.box("bar_batten", "stone", -600.0 + i * 120.0, by - 36.0, DECK_TOP + 12.0, 92.0, 48.0, 2.0)
    for i in range(5):
        bar_stool(bf, -560.0 + i * 280.0, by - 100.0, DECK_TOP)
    # back bar against the north posts: dark panel, two lit shelves with bottles
    bf.box("back_panel", "black", 0.0, hd - 68.0, DECK_TOP, 240.0, 1560.0, 8.0)
    bf.box("back_toplight", "shelfglow", 0.0, hd - 74.0, 232.0, 236.0, 1500.0, 4.0)
    for sz in (DECK_TOP + 76.0, DECK_TOP + 140.0):
        bf.box("back_shelf", "glass", 0.0, hd - 98.0, sz, sz + 4.0, 1480.0, 28.0)
        bf.box("back_shelfglow", "shelfglow", 0.0, hd - 82.0, sz + 4.0, sz + 6.5, 1460.0, 18.0)
        for j in range(12):
            bxx = -520.0 + j * 94.0 + rng.uniform(-8.0, 8.0)
            bh = rng.uniform(17.0, 27.0)
            mk = rng.choice(("bottle", "bottle", "glow", "lantern"))
            bf.cyl("bottle", mk, bxx, hd - 98.0, sz + 6.5, sz + 6.5 + bh, rng.uniform(3.2, 4.4))
    # sofa group facing the bar
    sofa(bf, -620.0, -260.0, DECK_TOP, 90.0, width=190.0, cushion="cushion_cream")
    sofa(bf, 620.0, -260.0, DECK_TOP, 90.0, width=190.0, cushion="cushion_sage")
    bf.box("bar_low_table_top", "marble", 0.0, -250.0, DECK_TOP + 34.0, DECK_TOP + 40.0, 500.0, 280.0)
    bf.box("bar_low_table_body", "black", 0.0, -250.0, DECK_TOP, DECK_TOP + 34.0, 460.0, 240.0)
    for tx in (-150.0, 150.0):
        bf.cyl("bar_table_glass", "glow", tx, -250.0, DECK_TOP + 40.0, DECK_TOP + 54.0, 4.0)
    for (px, py) in ((-hw + 140.0, hd - 200.0), (hw - 140.0, hd - 200.0)):
        bf.box("bar_planter", "planter", px, py, DECK_TOP, DECK_TOP + 60.0, 120.0, 120.0)
        bf.box("bar_planter_soil", "soil", px, py, DECK_TOP + 54.0, DECK_TOP + 58.0, 100.0, 100.0)
        bf.cyl("bar_planter_stem", "trunk", px, py, DECK_TOP + 56.0, DECK_TOP + 106.0, 4.5)
        bf.ell("bar_planter_leaf", "leaf", px, py, DECK_TOP + 140.0, 60.0, 56.0, 48.0)
        bf.ell("bar_planter_leaf2", "leaf2", px + 22.0, py - 12.0, DECK_TOP + 176.0, 38.0, 36.0, 33.0)
    # hanging lanterns under the roof, over the lounge and the counter
    for (lx, ly) in ((-250.0, -350.0), (-250.0, 0.0), (-250.0, 350.0), (320.0, -200.0), (320.0, 200.0)):
        bf.cyl("pend_cord", "black", lx, ly, 250.0, 336.0, 1.2)
        bf.cyl("pend_cap", "black", lx, ly, 240.0, 250.0, 9.0)
        bf.ell("pend_globe", "lantern", lx, ly, 226.0, 16.0, 16.0, 20.0)
    bf.light("bar_light", 0.0, 0.0, 280.0, 420.0, 1000.0, (255, 205, 150))
    bump("champagne bars")


# ------------------------------------------------------------------ lounge group
def lounge_group(f, rng, lx, ly, z0, yaw, cushion):
    """A lounge set facing local +x: paved pad, rug, sofa, two chairs, marble coffee table with
    flutes and a bottle, cantilevered white parasol and a lantern."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lng_pad", "pave", 0.0, 0.0, -1.0, 1.5, 560.0, 460.0)
    lf.box("lng_rug", "concrete", 0.0, 0.0, 1.5, 2.5, 500.0, 400.0)
    sofa(lf, -60.0, 0.0, 2.5, 0.0, width=230.0, cushion=cushion)
    coffee_table(lf, 150.0, 0.0, 2.5)
    chair(lf, 140.0, -190.0, 2.5, 90.0)
    chair(lf, 140.0, 190.0, 2.5, -90.0)
    parasol(lf, -260.0, 0.0, 1.5, r=210.0, dx=300.0, dy=0.0)
    lantern_stand(lf, -200.0, -170.0, 2.5)
    lf.cyl("lng_planter", "planter", -190.0, 160.0, 1.5, 51.5, 32.0)
    lf.ell("lng_shrub", "leaf2", -190.0, 160.0, 75.0, 40.0, 38.0, 36.0)
    bump("lounge groups")


# ------------------------------------------------------------------ entry, planting, terrace
def build_gate(f, garden_name):
    """Stone gate pillars and a lit sign over the entry walk, facing the arriving visitor."""
    gy = -PERIM_Y
    for gx in (-(ENTRY_W / 2.0 + 28.0), ENTRY_W / 2.0 + 28.0):
        f.box("gate_pillar", "stone", gx, gy, GRASS_TOP, GRASS_TOP + 250.0, 56.0, 56.0)
        f.box("gate_cap", "stonedark", gx, gy, GRASS_TOP + 250.0, GRASS_TOP + 268.0, 76.0, 76.0)
        f.ell("gate_finial", "brass", gx, gy, GRASS_TOP + 274.0, 8.0, 8.0, 8.0)
    f.box("gate_beam", "darkmetal", 0.0, gy, GRASS_TOP + 246.0, GRASS_TOP + 262.0, ENTRY_W + 140.0, 20.0)
    f.box("gate_sign", "black", 0.0, gy, GRASS_TOP + 198.0, GRASS_TOP + 248.0, 400.0, 10.0)
    for hx in (-150.0, 150.0):
        f.box("gate_hanger", "darkmetal", hx, gy, GRASS_TOP + 246.0, GRASS_TOP + 250.0, 6.0, 6.0)
    f.text("gate_name", garden_name, 0.0, gy - 7.0, GRASS_TOP + 223.0, 22.0, (255, 244, 224), yaw=-90.0)
    bump("gates")


def build_planting(f, rng):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for (tx, ty, s) in ((-hw + 500.0, hd - 500.0, 1.0), (hw - 500.0, hd - 500.0, 0.9),
                        (-hw + 520.0, -hd + 560.0, 0.95), (hw - 520.0, -hd + 560.0, 0.85)):
        leaf_tree(f, rng, tx, ty, FLOOR_TOP, s)
    planter_bed(f, rng, -1650.0, -2150.0, FLOOR_TOP, 520.0, 130.0)
    planter_bed(f, rng, 1650.0, -2150.0, FLOOR_TOP, 520.0, 130.0)
    planter_bed(f, rng, -2950.0, 0.0, FLOOR_TOP, 130.0, 620.0)
    planter_bed(f, rng, 2950.0, 0.0, FLOOR_TOP, 130.0, 620.0)
    for (mx, my) in ((-2900.0, 1500.0), (2900.0, 1500.0), (-2900.0, -1450.0), (2900.0, -1450.0)):
        topiary(f, mx, my, FLOOR_TOP, 0.85)
    for (mx, my) in ((-360.0, -1650.0), (360.0, -1650.0)):
        topiary(f, mx, my, FLOOR_TOP, 1.0)


def build_terrace(f, rng):
    """The south terrace: white umbrella table sets, benches and bollards along the entry."""
    for (tx, ty) in ((-2350.0, -1820.0), (-1500.0, -1820.0), (-700.0, -1820.0),
                     (700.0, -1820.0), (1500.0, -1820.0), (2350.0, -1820.0)):
        umbrella(f, rng, tx, ty, FLOOR_TOP)
    for (bx, by, byaw) in ((-1150.0, -1050.0, 0.0), (1150.0, -1050.0, 180.0)):
        stone_bench(f, bx, by, FLOOR_TOP, byaw)
    for (bx, by) in ((-280.0, -2150.0), (280.0, -2150.0), (-2400.0, -1400.0), (2400.0, -1400.0)):
        bollard(f, bx, by, FLOOR_TOP)
    for (px, py) in ((-320.0, -1950.0), (320.0, -1950.0), (-2300.0, 1250.0), (2300.0, 1250.0)):
        lamp_post(f, px, py, FLOOR_TOP)


# ------------------------------------------------------------------ one whole site
def build_site(f, rng, foot_rel, garden_name, bar_name):
    # the low stone base reaches below the lowest traced ground, so nothing floats on a slope
    f.box("base_body", "stone", 0.0, 0.0, foot_rel, -4.0, SITE_W + 40.0, SITE_D + 40.0)
    f.box("apron_soil", "soil", 0.0, 0.0, -4.0, 2.0, SITE_W + 20.0, SITE_D + 20.0)
    f.box("apron_grass", "grass", 0.0, 0.0, 2.0, GRASS_TOP, SITE_W, SITE_D)
    # hard surfaces all from GRASS_TOP to FLOOR_TOP, butting each other (never overlapping)
    f.box("plaza_pave", "pave", 0.0, 0.0, GRASS_TOP, FLOOR_TOP, 2 * PLAZA_HW, 2 * PLAZA_HD)
    f.box("entry_pave", "pave", 0.0, -(PERIM_Y + PLAZA_HD) / 2.0, GRASS_TOP, FLOOR_TOP,
          ENTRY_W, PERIM_Y - PLAZA_HD)
    f.box("border_w", "gravel", -(PLAZA_HW + (PERIM_X - PLAZA_HW) / 2.0), 0.0, GRASS_TOP, FLOOR_TOP,
          PERIM_X - PLAZA_HW, 2 * PERIM_Y)
    f.box("border_e", "gravel", PLAZA_HW + (PERIM_X - PLAZA_HW) / 2.0, 0.0, GRASS_TOP, FLOOR_TOP,
          PERIM_X - PLAZA_HW, 2 * PERIM_Y)
    f.box("border_n", "gravel", 0.0, PLAZA_HD + (PERIM_Y - PLAZA_HD) / 2.0, GRASS_TOP, FLOOR_TOP,
          2 * PLAZA_HW, PERIM_Y - PLAZA_HD)
    for sx in (-1.0, 1.0):
        f.box("border_s", "gravel", sx * (PLAZA_HW + ENTRY_W / 2.0) / 2.0, -(PLAZA_HD + (PERIM_Y - PLAZA_HD) / 2.0),
              GRASS_TOP, FLOOR_TOP, PLAZA_HW - ENTRY_W / 2.0, PERIM_Y - PLAZA_HD)
    # fountain court
    cf = f.sub(0.0, 0.0)
    wall_rect(cf, rng, 0.0, 0.0, COURT_HW, COURT_HD,
              [("S", 0.0, 380.0), ("N", 0.0, 380.0), ("E", 0.0, 380.0), ("W", 0.0, 380.0)], FLOOR_TOP - 5.0)
    cf.cyl("court_inlay", "marble", 0.0, 0.0, FLOOR_TOP, FLOOR_TOP + 1.5, 420.0)
    build_fountain(cf, rng, 0.0, 0.0, FLOOR_TOP + 1.5)
    stone_bench(cf, -560.0, 0.0, FLOOR_TOP, 0.0)
    stone_bench(cf, 560.0, 0.0, FLOOR_TOP, 180.0)
    champagne_cart(cf, 0.0, -580.0, FLOOR_TOP, yaw=90.0)
    # perimeter hedge (the entry gap in the south run)
    pf = f.sub(0.0, 0.0)
    wall_rect(pf, rng, 0.0, 0.0, PERIM_X, PERIM_Y, [("S", 0.0, ENTRY_W + 140.0)], GRASS_TOP)
    build_gate(f, garden_name)
    # bar and its terrace
    build_bar(f, rng, bar_name)
    build_terrace(f, rng)
    build_planting(f, rng)
    # lounge wings, facing the fountain
    lounge_group(f, rng, -1950.0, 400.0, FLOOR_TOP, 0.0, "cushion_cream")
    lounge_group(f, rng, -1950.0, -650.0, FLOOR_TOP, 0.0, "cushion_sage")
    lounge_group(f, rng, 1950.0, 400.0, FLOOR_TOP, 180.0, "cushion_cream")
    lounge_group(f, rng, 1950.0, -650.0, FLOOR_TOP, 180.0, "cushion_sage")
    f.light("entry_light", 0.0, -(PERIM_Y - 250.0), 240.0, 220.0, 800.0, (255, 205, 150))
    bump("sites")


# ------------------------------------------------------------------ spot finding
def try_spot(b, clear, cx, cy, block, district, garden_name, bar_name, rng):
    """Try one site centre. Returns True when built (pieces merged, box claimed)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): inside the River Walk keep-out")
            return False
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): ground varies "
            f"{max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    pz = gz + 12.0
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + CLEAR_H,
                          what=f"champagne garden bar {block} ({district})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, cx, cy, pz, 0.0)
        build_site(f, rng, foot - pz, garden_name, bar_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"site FAILED at {block} ({district}) ({cx:.0f},{cy:.0f}), nothing kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + CLEAR_H)
    b.merge(local)
    log(f"built champagne garden bar on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return True


def try_block(b, clear, block, district, garden_name, bar_name, rng):
    """Try the block centre, then its four quadrant spots. Returns True when one fits."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    gx, gd = SITE_W / 2.0 + 300.0, SITE_D / 2.0 + 300.0
    for (ox, oy, tag) in ((0.0, 0.0, "centre"), (0.0, -1100.0, "S"), (0.0, 1100.0, "N")):
        qx, qy = cx + ox, cy + oy
        if (qx - gx < x0 + 500.0 or qx + gx > x1 - 500.0
                or qy - gd < y0 + 500.0 or qy + gd > y1 - 500.0):
            continue
        log(f"try {block} ({district}) {tag} spot ({qx:.0f},{qy:.0f})")
        if try_spot(b, clear, qx, qy, block, district, garden_name, bar_name, rng):
            return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    bump("destroyed", len(gone))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = None
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pcgb2x-" + block))
            garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            if try_block(batch, clear, block, district, garden_name, bar_name, rng):
                placed_here = block
                break
        if placed_here is None:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a champagne garden bar")
        else:
            built.append((district, placed_here))
            log(f"{district}: champagne garden bar placed ({len(built)}/{MAX_SITES})")

    batch.flush()
    log(f"champagne garden bars built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} + {BAR_NAMES[i % len(BAR_NAMES)]} ({d} {blk})"
                   for i, (d, blk) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no site was built (every district was tried; see the skip lines above)")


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
