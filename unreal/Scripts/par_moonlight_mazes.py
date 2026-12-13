"""par_moonlight_mazes: Moonlight hedge mazes with lit paths (SWARM.md job 880 of the office swarm).

SWARM.md job table, row 880, word for word:
"| 880 | `par_moonlight_mazes` | Moonlight hedge mazes with lit paths: tall hedges, glowing path lights, a fountain court in the centre with a bar | `pmlmx_` | `City/Paradise/MoonlightMazes` |  | open |"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", the intro that governs
this job, word for word (the "model rule, look, layers, rules" part):
"1. **District buildings (80-86):** fill what the district jobs left empty. Find empty blocks at run time: a block
where `city_clear.Clearance` finds no building is empty; never guess. ... 2. **Streets and blocks (87-93):**
street life, parks and buses on top of the buildings. Stand everything on `clear.ground(x, y)`, stay off the
asphalt except parked and moving cars, and keep kerbs and crossings clear. 3. **Detail and props (94-111):**
photoreal passes ... these jobs ... keep the same rules as 35-39 ... Needs here is the PC's run order, not a
reason to wait: write the script now. Every job keeps the usual rules: additions only, never save, destroy
only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands ..."

Ryan's model rule: same look and rules as the district jobs (35-39): follow the ground,
plinth from the lowest ground, EDGE_KEEP-style margins, `outskirts_plan.seed(block)`,
additions only, no people, no real brands, invented names.

Ryan's utopia rule (Dec 13, top of SWARM.md), word for word: "We need to remember this needs to
be utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of
that place while talking to others. This is a virtual world!"

What it builds (label prefix pmlmx_, folder City/Paradise/MoonlightMazes; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two hedge mazes on empty flat block interiors, one per district at most, tried in order:
  wellness, gardens, campus, lakeside, techpark, oldtown. A site is 60 x 44 m (plus a 3 m grass
  apron), at least 5 m inside the block line (so never on asphalt), on dry traced land varying
  at most 250 cm, fully clear of every existing actor, and clear of the River Walk keep-out where
  it applies. A district with no room is logged and the next is tried; a maze that cannot be
  built is skipped whole, never half-built. Only block interiors from `outskirts_plan.py`
  are tried.
- Each maze: a grass apron, a gravel maze floor with a stone kerb ring and a gated south
  entrance with a lit invented-name sign; tall clipped hedges (dark core, two-tone leaf
  faces, clipped top, staggered gaps so the rings form a real labyrinth with one
  winding route to the middle); glowing path lights (warm globe bollards flanking the entry
  walk and every gap on the winding route, plus two cool moon globes); a round stone fountain
  court at the centre (rim ring with cap, dark basin, still water, pedestal with an upper bowl,
  a jet column, foam, warm and cool light); a moonlight bar on the court's north side facing
  the fountain (stone counter with a pale top and brass foot rail, stools, a back shelf with
  lit bottles, pendant glows, a warm light, an invented bar name sign); stone benches on the
  apron; corner trees and planter beds outside the hedges. Repeated parts are instanced
  (one ISM actor per part); point lights cast no shadows and are capped, the rest of the night
  glow is emissive. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_moonlight_mazes.py"
Log: par_moonlight_mazes.txt next to this script. Safe to re-run: it destroys every pmlmx_ actor first (after
every reused asset path has been loaded, so a missing asset stops the run before anything is destroyed)
and then rebuilds the same mazes on the same blocks.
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

P = "pmlmx_"
FOLDER = "City/Paradise/MoonlightMazes"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "MI_Bay_Gravel", BAY + "M_Bay_Sand"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "palestone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "coolglow": [SG + "M_SGN_GlowCool"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "hedgecore": [PD + "M_ParkX_HedgeCore", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "leaf2": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk", PD + "M_ParkX_Bark"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

MAZE_NAMES = ["THE MOONLIGHT MAZE", "LUNAR LABYRINTH"]
BAR_NAMES = ["MOONBAR", "LUNA BAR"]
DISTRICT_ORDER = ["wellness", "gardens", "campus", "lakeside", "techpark", "oldtown"]
SITE_W, SITE_D = 6000.0, 4400.0   # one maze site, 60 x 44 m
FLAT_TOL = 250.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_MAZES = 2
MAX_LIGHTS = 16
HEDGE_H = 230.0                   # tall hedges you cannot see over
HEDGE_T = 120.0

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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "leaf")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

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

    def cyl(self, label, mk, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, roll,
                                        r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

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


_text_mat = [None, False]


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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz."""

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
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc - length / 2.0, self.oz + zc + length / 2.0,
                   r, self.yaw + yaw, pitch, roll)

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
    """One tall clipped hedge wall from (x0, y0) to (x1, y1): dark soil bed, dark core sunk
    5 cm into the gravel, two-tone leaf faces in ~2 m segments, and a clipped top with a
    slightly wandering height so it reads as sheared, not a box."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 30.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    n = max(1, int(round(ln / 210.0)))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        mx = x0 + dx * (t0 + t1) / 2.0
        my = y0 + dy * (t0 + t1) / 2.0
        seg = ln / n - 4.0
        h = HEDGE_H + rng.uniform(-6.0, 8.0)
        leaf = "leaf" if (i % 2 == 0) else "leaf2"
        f.b.box("hedge_bed", "soil", mx, my, z0 + 4.0, seg + 30.0, HEDGE_T + 30.0, 6.0, yaw=yaw)
        f.b.box("hedge_core", "hedgecore", mx, my, z0 - 5.0 + h / 2.0, seg, HEDGE_T - 24.0, h, yaw=yaw)
        f.b.box("hedge_leaf", leaf, mx + nx * 8.0, my + ny * 8.0, z0 + h / 2.0,
                seg + 6.0, (HEDGE_T + 16.0) / 2.0, h - 8.0, yaw=yaw)
        f.b.box("hedge_leaf_b", "leaf2" if leaf == "leaf" else "leaf", mx - nx * 8.0, my - ny * 8.0,
                z0 + h / 2.0, seg + 6.0, (HEDGE_T + 16.0) / 2.0, h - 8.0, yaw=yaw)
        f.b.box("hedge_top", leaf, mx, my, z0 + h + 2.0, seg + 2.0, HEDGE_T - 8.0, 10.0, yaw=yaw)
        if rng.random() < 0.5:
            # a small leaf tuft on a random face so the shear has a handmade edge
            s = rng.uniform(-seg / 2.0 + 30.0, seg / 2.0 - 30.0)
            side = rng.choice((-1.0, 1.0))
            px = mx + ux * s + nx * side * (HEDGE_T / 2.0 + 8.0)
            py = my + uy * s + ny * side * (HEDGE_T / 2.0 + 8.0)
            f.b.ell("hedge_tuft", leaf, px, py, z0 + rng.uniform(60.0, h - 20.0),
                    rng.uniform(14.0, 22.0), rng.uniform(14.0, 22.0), rng.uniform(12.0, 20.0))
        bump("hedge segs")


def wall_rect(f, rng, cx, cy, hw, hd, gaps, z0):
    """A broken hedge rectangle centred on (cx, cy): gaps is a list of
    (side, centre, width) with side N (y=+hd), S, E (x=+hw), W. Corners butt: the N/S
    runs span the full width, the E/W runs sit between them so no two overlap."""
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

    # N/S runs along x at y = cy +- hd, full width cx +- hw
    for side, yy in (("N", cy + hd), ("S", cy - hd)):
        for a, b in spans(cx - hw, cx + hw, runs[side]):
            hedge_seg(f, rng, a, yy, b, yy, z0)
    # E/W runs along y at x = cx +- hw, butted to the inner faces of the N/S walls
    # so the corners close with no overlap and no see-through notch
    for side, xx in (("E", cx + hw), ("W", cx - hw)):
        for a, b in spans(cy - hd + HEDGE_T / 2.0, cy + hd - HEDGE_T / 2.0, runs[side]):
            hedge_seg(f, rng, xx, a, xx, b, z0)


# ------------------------------------------------------------------ small parts
def path_bollard(f, lx, ly, z0, cool=False):
    """A slim glowing path light: dark foot and post, a glowing globe under a cap.
    Warm globes mark the entry walk, cool moon-white globes mark the winding route."""
    globe = "coolglow" if cool else "bulb"
    f.cyl("path_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("path_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("path_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("path_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("path_glass", globe, lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("path_collar", "darkmetal", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("path_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("path_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("path lights")


def moon_globe(f, lx, ly, z0):
    """A glowing white moon sphere on a dark pole with cool uplights: the night marker."""
    f.cyl("moon_pole", "black", lx, ly, z0, z0 + 300.0, 9.0)
    f.cyl("moon_collar", "brass", lx, ly, z0 + 300.0, z0 + 312.0, 14.0)
    f.ell("moon_ball", "coolglow", lx, ly, z0 + 372.0, 60.0, 60.0, 60.0)
    for dx, dy in ((110.0, 0.0), (0.0, 110.0), (-110.0, 0.0), (0.0, -110.0)):
        f.boxc("moon_uplight", "coolglow", lx + dx, ly + dy, z0 + 3.0, 24.0, 24.0, 6.0)
    bump("moon globes")


def stone_bench(f, lx, ly, z0, yaw=0.0):
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "white", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bf.box("bench_back", "white", 0.0, -92.0, z0 + 54.0, z0 + 100.0, 12.0, 190.0)
    for sx in (-80.0, 80.0):
        bf.box("bench_post", "stonedark", sx, -92.0, z0 + 42.0, z0 + 100.0, 8.0, 8.0)
    bump("benches")


def leaf_tree(f, rng, lx, ly, z0, s=1.0):
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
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
    f.cyl("stool_base", "darkmetal", lx, ly, z0, z0 + 4.0, 20.0)
    f.cyl("stool_post", "darkmetal", lx, ly, z0 + 4.0, z0 + 62.0, 4.0)
    f.cyl("stool_seat", "black", lx, ly, z0 + 62.0, z0 + 72.0, 22.0)
    bump("stools")


# ------------------------------------------------------------------ fountain
def build_fountain(f, rng, cx, cy, pz):
    """Round stone fountain: two-course rim ring with caps, dark basin, still water,
    pedestal with an upper bowl, a jet column, foam and warm plus cool light."""
    n = 22
    r = 330.0
    for k in range(n):
        a0 = math.radians(k * 360.0 / n)
        a1 = math.radians((k + 1) * 360.0 / n)
        mx = cx + math.cos((a0 + a1) / 2.0) * r
        my = cy + math.sin((a0 + a1) / 2.0) * r
        yaw = math.degrees((a0 + a1) / 2.0) + 90.0
        seg = 2.0 * r * math.sin(math.pi / n)
        f.b.box("fount_rim", "stone", mx, my, pz + 17.0, seg + 4.0, 56.0, 34.0, yaw=yaw)
        # cap course offset half a segment so joints never line up
        b0 = math.radians((k + 0.5) * 360.0 / n)
        b1 = math.radians((k + 1.5) * 360.0 / n)
        nx = cx + math.cos((b0 + b1) / 2.0) * r
        ny = cy + math.sin((b0 + b1) / 2.0) * r
        nyaw = math.degrees((b0 + b1) / 2.0) + 90.0
        f.b.box("fount_cap", "white", nx, ny, pz + 40.0, seg + 4.0, 66.0, 12.0, yaw=nyaw)
    f.b.cyl("fount_basin", "stonedark", cx, cy, pz + 10.0, pz + 24.0, r - 20.0)
    f.b.cyl("fount_water", "water", cx, cy, pz + 24.0, pz + 28.0, r - 30.0)
    f.b.cyl("fount_ped", "stone", cx, cy, pz + 14.0, pz + 112.0, 46.0)
    f.b.cyl("fount_collar", "stonedark", cx, cy, pz + 110.0, pz + 120.0, 60.0)
    f.b.cyl("fount_bowl", "white", cx, cy, pz + 120.0, pz + 136.0, 130.0)
    f.b.cyl("fount_bowl_water", "water", cx, cy, pz + 136.0, pz + 140.0, 112.0)
    f.b.cyl("fount_finial", "stonedark", cx, cy, pz + 136.0, pz + 192.0, 16.0)
    f.b.box("fount_jet", "jet", cx, cy, pz + 227.0, 10.0, 10.0, 70.0)
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(40.0, 200.0)
        f.b.ell("fount_foam", "white", cx + math.cos(math.radians(a)) * rr,
                cy + math.sin(math.radians(a)) * rr, pz + 30.0,
                rng.uniform(8.0, 16.0), rng.uniform(8.0, 14.0), 3.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        ux = cx + math.cos(math.radians(a)) * (r + 120.0)
        uy = cy + math.sin(math.radians(a)) * (r + 120.0)
        f.b.cyl("fount_uplight", "darkmetal", ux, uy, pz, pz + 26.0, 9.0)
        f.b.ell("fount_lens", "bulb", ux, uy, pz + 28.0, 7.0, 7.0, 4.0)
    f.light("fount_light", cx, cy, pz + 260.0, 320.0, 950.0, (190, 220, 255))
    bump("fountains")


# ------------------------------------------------------------------ centre bar
def build_bar(f, rng, cx, cy, bz, bar_name):
    """The moonlight bar on the fountain court's north side, facing the fountain (south):
    a stone counter with a pale top and brass foot rail, stools, a back shelf with lit
    bottles, a pendant bar on two posts with pendant glows, and the bar's lit name sign.
    bz is the top of the bar terrace it stands on. All boxes use centre heights."""
    # recessed dark plinth, three stone panels with open joints, a pale top
    f.b.box("bar_plinth", "black", cx, cy, bz - 17.0, 540.0, 66.0, 46.0)
    for ox in (-160.0, 0.0, 160.0):
        f.b.box("bar_body", "stone", cx + ox, cy, bz + 55.0, 156.0, 70.0, 98.0)
    f.b.box("bar_top", "palestone", cx, cy, bz + 108.0, 564.0, 104.0, 8.0)
    # lit strip butted to the fountain-side edge of the counter top (no gap, no float)
    f.b.box("bar_top_glow", "shelfglow", cx, cy - 55.0, bz + 107.0, 520.0, 6.0, 6.0)
    # brass foot rail on the fountain (south) face of the counter
    f.b.box("bar_rail", "brass", cx, cy - 39.0, bz + 21.0, 440.0, 8.0, 6.0)
    for ox in (-210.0, 210.0):
        f.b.box("bar_rail_arm", "brass", cx + ox, cy - 20.0, bz + 21.0, 8.0, 60.0, 6.0)
    # four stools facing the counter from the fountain side
    for ox in (-165.0, -55.0, 55.0, 165.0):
        bar_stool(f, cx + ox, cy - 105.0, bz)
    # back shelf: two posts, a back panel, three shelves of lit bottles
    f.b.box("bar_post_l", "darkmetal", cx - 260.0, cy + 130.0, bz + 165.0, 14.0, 14.0, 330.0)
    f.b.box("bar_post_r", "darkmetal", cx + 260.0, cy + 130.0, bz + 165.0, 14.0, 14.0, 330.0)
    f.b.box("bar_back", "black", cx, cy + 150.0, bz + 170.0, 560.0, 10.0, 340.0)
    f.b.box("bar_back_cap", "palestone", cx, cy + 150.0, bz + 344.0, 572.0, 22.0, 8.0)
    for s in range(3):
        z = bz + 60.0 + s * 90.0
        f.b.box("bar_shelf", "palestone", cx, cy + 122.0, z + 4.0, 540.0, 46.0, 8.0)
        f.b.box("bar_glow", "shelfglow", cx, cy + 102.0, z + 11.0, 520.0, 6.0, 6.0)
        for k in range(9):
            ox = -240.0 + k * 60.0 + rng.uniform(-6.0, 6.0)
            h = rng.uniform(22.0, 40.0)
            f.b.box("bar_bottle", "bottle", cx + ox, cy + 122.0, z + 8.0 + h / 2.0,
                    12.0, 12.0, h)
    # pendant bar over the counter on two posts, so the pendant wires hang from
    # something real instead of the sky
    f.b.box("bar_pendant_l", "darkmetal", cx - 260.0, cy, bz + 289.0, 14.0, 14.0, 362.0)
    f.b.box("bar_pendant_r", "darkmetal", cx + 260.0, cy, bz + 289.0, 14.0, 14.0, 362.0)
    f.b.box("bar_pendant_bar", "darkmetal", cx, cy, bz + 468.0, 534.0, 20.0, 8.0)
    for ox in (-150.0, 0.0, 150.0):
        f.b.cyl("bar_pendant_wire", "darkmetal", cx + ox, cy, bz + 305.0, bz + 470.0, 1.5)
        f.b.ell("bar_pendant", "bulb", cx + ox, cy, bz + 292.0, 10.0, 10.0, 13.0)
    f.light("bar_light", cx, cy - 60.0, bz + 330.0, 260.0, 1000.0, (255, 205, 150))
    # the bar's name on the back panel, facing the fountain court (south)
    f.b.text("bar_name", bar_name, cx, cy + 143.0, bz + 292.0, -90.0, 26.0, (255, 240, 210))
    bump("bars")


# ------------------------------------------------------------------ one maze on one block
def build_maze(f, rng, cx, cy, pz, maze_name, bar_name):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    # grass apron, gravel floor and kerb ring (south side leaves the entry walk gap).
    # Boxes take centre heights: soil skirt sunk into the ground, grass on top of it,
    # gravel on top of the grass, so no two tops are coplanar.
    f.b.box("apron_soil", "soil", cx, cy, pz - 134.0, 2 * (hw + 300.0), 2 * (hd + 300.0), 272.0)
    f.b.box("apron_grass", "grass", cx, cy, pz + 5.0, 2 * (hw + 300.0), 2 * (hd + 300.0), 6.0)
    f.b.box("maze_gravel", "gravel", cx, cy, pz + 11.0, 2 * hw, 2 * hd, 6.0)
    gz = pz + 14.0
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        f.b.box("maze_kerb", "kerb", cx + lx, cy + ly, gz + 11.0, sx, sy, 22.0)
    # south kerb in two runs, leaving the 300 cm entry walk
    for gx0, gx1 in ((-hw, -150.0), (150.0, hw)):
        gx = (gx0 + gx1) / 2.0
        f.b.box("maze_kerb_s", "kerb", cx + gx, cy - hd + 15.0, gz + 11.0, gx1 - gx0, 30.0, 22.0)
    # entry walk south of the site edge, fully on the apron (300 cm wide, like the gap)
    f.b.box("entry_walk", "pave", cx, cy - hd - 140.0, gz, 300.0, 280.0, 4.0)
    # gate pillars and the lit maze sign facing arriving visitors (south)
    for gx in (-210.0, 210.0):
        f.b.box("gate_pillar", "stone", cx + gx, cy - hd + 60.0, gz + 130.0, 56.0, 56.0, 260.0)
        f.b.box("gate_cap", "stonedark", cx + gx, cy - hd + 60.0, gz + 269.0, 76.0, 76.0, 18.0)
    f.b.box("gate_beam", "darkmetal", cx, cy - hd + 60.0, gz + 268.0, 480.0, 20.0, 20.0)
    f.b.box("gate_sign", "black", cx, cy - hd + 60.0, gz + 233.0, 340.0, 10.0, 50.0)
    for hx in (-120.0, 120.0):
        f.b.box("gate_hanger", "darkmetal", cx + hx, cy - hd + 60.0, gz + 260.0, 6.0, 6.0, 4.0)
    f.b.text("gate_name", maze_name, cx, cy - hd + 53.0, gz + 233.0, -90.0, 22.0, (255, 244, 224))
    # hedges: outer ring plus three staggered broken rings plus two baffles.
    # The gaps zigzag (S entry -> R1 south-west -> R2 south-centre -> R3 west) with side
    # loops (R1 north-east, R2 east, R3 north), so there is a winding route to the court.
    hz = gz - 5.0
    wall_rect(f, rng, cx, cy, 2500.0, 1600.0, [("S", 0.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 2100.0, 1300.0, [("N", 700.0, 300.0), ("S", -1400.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 1400.0, 950.0, [("S", 0.0, 300.0), ("E", 0.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 950.0, 750.0, [("N", 0.0, 300.0), ("W", 0.0, 300.0)], hz)
    hedge_seg(f, rng, cx + 1150.0, cy - 700.0, cx + 1150.0, cy + 700.0, hz)
    hedge_seg(f, rng, cx - 1150.0, cy - 700.0, cx - 1150.0, cy + 700.0, hz)
    # fountain court: a round stone disc with a coping ring, the fountain in the middle
    cz = gz + 10.0
    f.b.cyl("court_disc", "stone", cx, cy, gz, cz, 660.0)
    nring = 26
    for i in range(nring):
        a = math.radians(360.0 * i / nring)
        r = 660.0
        lx = cx + math.cos(a) * r
        ly = cy + math.sin(a) * r
        seg = 2.0 * math.pi * r / nring - 2.0
        f.b.box("court_cope", "palestone", lx, ly, cz + 5.0, 40.0, seg,
                yaw=math.degrees(a) + 90.0)
    build_fountain(f, rng, cx, cy, cz)
    # bar terrace: a stone pad on the court's north side, its top 2 cm above the disc
    # so the bar deck reads as a raised terrace and no two tops are coplanar
    bz = cz + 2.0
    f.b.box("bar_pad", "stone", cx, cy + 515.0, (gz + bz) / 2.0, 700.0, 290.0, bz - gz)
    build_bar(f, rng, cx, cy + 515.0, bz, bar_name)
    # glowing path lights: warm globes flanking the entry walk, cool moon-white globes
    # flanking every gap on the winding route, each stood 130 cm out from its wall so no
    # globe is buried in a hedge
    for (bx, by) in ((-260.0, -hd - 140.0), (260.0, -hd - 140.0)):
        path_bollard(f, cx + bx, cy + by, pz + 8.0, cool=False)
    for (bx, by) in ((-260.0, -1730.0), (260.0, -1730.0),
                     (-1660.0, -1430.0), (-1140.0, -1430.0),
                     (440.0, 1170.0), (960.0, 1170.0),
                     (-260.0, -1080.0), (260.0, -1080.0),
                     (1270.0, -260.0), (1270.0, 260.0),
                     (-330.0, 668.0), (330.0, 668.0),
                     (-820.0, -260.0), (-820.0, 260.0)):
        path_bollard(f, cx + bx, cy + by, gz, cool=True)
    # two moon globes on the court's rim, clear of the hedges, the bar and the route
    moon_globe(f, cx - 380.0, cy - 280.0, cz)
    moon_globe(f, cx + 380.0, cy - 280.0, cz)
    # benches: two on the apron flanking the entry walk, two on the north apron
    stone_bench(f, cx - 900.0, cy - hd - 120.0, pz + 8.0, 0.0)
    stone_bench(f, cx + 900.0, cy - hd - 120.0, pz + 8.0, 0.0)
    stone_bench(f, cx - 900.0, cy + hd + 120.0, pz + 8.0, 180.0)
    stone_bench(f, cx + 900.0, cy + hd + 120.0, pz + 8.0, 180.0)
    # planting outside the hedges: corner trees and planter beds on the apron
    for (tx, ty, s) in ((-hw + 420.0, -hd + 420.0, 1.0), (hw - 420.0, -hd + 420.0, 0.9),
                        (-hw + 420.0, hd - 420.0, 0.95), (hw - 420.0, hd - 420.0, 1.05)):
        leaf_tree(f, rng, cx + tx, cy + ty, gz, s)
    planter_bed(f, rng, cx - 1500.0, cy - hd - 120.0, pz + 8.0, 500.0, 120.0)
    planter_bed(f, rng, cx + 1500.0, cy - hd - 120.0, pz + 8.0, 500.0, 120.0)
    # lights: entry glow, fountain cool glow, the bar's warm light
    f.light("maze_entry", cx, cy - hd - 140.0, gz + 320.0, 260.0, 900.0, (255, 205, 150))
    bump("mazes")


def try_block(b, clear, block, district, maze_name, bar_name, rng):
    """Try the block's centre as a maze site. Returns the centre or None."""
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0,
                          what=f"moonlight maze {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        build_maze(f, rng, cx, cy, gz, maze_name, bar_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"maze FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0)
    b.merge(local)
    log(f"built {maze_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})")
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

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_MAZES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pmlmx-" + block))
            idx = len(built)
            at = try_block(batch, clear, block, district, MAZE_NAMES[idx % len(MAZE_NAMES)],
                           BAR_NAMES[idx % len(BAR_NAMES)], rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a maze")
        else:
            log(f"{district}: maze placed ({len(built)}/{MAX_MAZES})")

    batch.flush()
    log(f"mazes built: {len(built)}/{MAX_MAZES} " +
        (", ".join(f"{MAZE_NAMES[i % len(MAZE_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 1:
        log("ERROR: no moonlight maze built; every district was tried (see the skip lines above)")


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
