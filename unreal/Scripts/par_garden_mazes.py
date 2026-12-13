"""par_garden_mazes: Hedge mazes in the estates and parks (SWARM.md job 640 of the office swarm).

SWARM.md job table, row 640, word for word:
"| 640 | `par_garden_mazes` | Hedge mazes in the estates and parks: tall clipped hedges, a fountain at the centre, gravel paths, benches, a viewing tower at the edge | `pgmzx_` | `City/Paradise/GardenMazes` |  | open |"

SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", the intro that governs this job, word for word:
"593-629 are photoreal passes on the 550-592 scripts. Every one was written by a Muse model (Muse Spark 1.3 or Muse
Ember 1.1, one family), so no Muse worker takes them: they go to SubQ Savant or Quinn. A pass edits only that script,
keeps its prefix, folder and placements, fixes P1s first, then raises the look. Name your model in the claim.
630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. 637 wave pools must be rideable: a walkable sand slope into the water and a wave house, inside the apartment
podiums next to the amenity decks without moving them. 638 and 649 stay clear of every boat lane. 642 bridges only
towers that stand as a pair already; build the bridge, never a tower. 645 goes on the Strip's open ground only. Every
RULES.md pass holds. No final pass."

What it builds (label prefix pgmzx_, folder City/Paradise/GardenMazes; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three hedge mazes on empty flat block interiors, one per district at most, tried in order:
  estates, gardens, resort, campus. A site is 68 x 50 m (plus a 3 m grass apron), at least
  5 m inside the block line (so never on asphalt), on dry traced land varying at most 250 cm,
  fully clear of every existing actor, and clear of the River Walk keep-out where it applies.
  A district with no fitting block is logged and the next is tried; a maze that cannot be
  built is skipped whole, never half-built. Only block interiors from `outskirts_plan.py`
  are tried.
- Each maze: a grass apron, a gravel maze floor with a stone kerb ring and a gated south
  entrance with a lit invented-name sign; tall clipped hedges (dark core, two-tone leaf
  faces, pale clipped top, staggered gaps so the rings form a real labyrinth with one
  winding route to the middle); a round stone fountain at the centre (rim ring with cap,
  dark basin, still water, pedestal with an upper bowl, a jet column, foam, warm light);
  stone benches on the apron; corner trees and planter beds outside
  the hedges; a steel viewing tower at the north-east edge (four posts, stone deck, glass
  rails with a steel handrail, a straight steel stair running in from the west, a white
  shade roof, a small sign); bollard path lights along the entry walk and warm uplights at the fountain.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the night glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_garden_mazes.py"
Log: par_garden_mazes.txt next to this script. Safe to re-run: it destroys every pgmzx_ actor first (after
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

P = "pgmzx_"
FOLDER = "City/Paradise/GardenMazes"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "lawn": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "MI_Bay_Gravel", BAY + "M_Bay_Sand"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "hedgecore": [PD + "M_ParkX_HedgeCore", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "leaf2": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk", PD + "M_ParkX_Bark"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

MAZE_NAMES = ["THE BOXWOOD MAZE", "VERDANT LABYRINTH", "THE ESTATE MAZE"]
DISTRICT_ORDER = ["estates", "gardens", "resort", "campus"]
SITE_W, SITE_D = 6800.0, 5000.0   # one maze site, 68 x 50 m
FLAT_TOL = 250.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_MAZES = 3
MAX_LIGHTS = 18
HEDGE_H = 210.0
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
    """One clipped hedge wall from (x0, y0) to (x1, y1): dark soil bed, dark core sunk 5 cm
    into the gravel, two-tone leaf faces in ~2 m segments, and a pale clipped top with a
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
        f.b.box("hedge_top", "leaf", mx, my, z0 + h + 2.0, seg + 2.0, HEDGE_T - 8.0, 10.0, yaw=yaw)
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


# ------------------------------------------------------------------ fountain
def build_fountain(f, rng, cx, cy, pz):
    """Round stone fountain: two-course rim ring with caps, dark basin, still water,
    pedestal with an upper bowl, a jet column, foam and a warm light."""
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


# ------------------------------------------------------------------ viewing tower
def build_tower(f, rng, tx, ty, pz, maze_name):
    """Steel viewing tower at the site's edge: four posts on stone feet, a stone deck with
    glass rails and a steel handrail, a straight steel stair running in from the west on
    stringers with a handrail, and a white shade roof. Stands clear of every hedge."""
    tw = Frame(f.b, tx, ty, pz, 0.0)
    HW = 260.0
    DECK = 700.0
    # feet and posts
    for sx in (-HW, HW):
        for sy in (-HW, HW):
            tw.box("twr_foot", "stone", sx, sy, -40.0, 4.0, 90.0, 90.0)
            tw.box("twr_post", "darkmetal", sx, sy, 0.0, DECK + 320.0, 22.0, 22.0)
            tw.box("twr_collar", "steel", sx, sy, DECK - 6.0, DECK + 6.0, 30.0, 30.0)
    # deck: stone slab with a darker nosing, none of it coplanar with the gravel below
    tw.box("twr_deck", "stone", 0.0, 0.0, DECK - 24.0, DECK, 2 * HW + 120.0, 2 * HW + 120.0)
    tw.box("twr_nosing", "stonedark", 0.0, 0.0, DECK, DECK + 4.0, 2 * HW + 128.0, 2 * HW + 128.0)
    # glass rails with a steel handrail; the west rail leaves a gap where the stair lands
    for (gx, gy, sx, sy) in ((0.0, HW + 40.0, 2 * HW + 40.0, 4.0),
                             (0.0, -HW - 40.0, 2 * HW + 40.0, 4.0),
                             (HW + 40.0, 0.0, 4.0, 2 * HW + 40.0)):
        tw.box("twr_glass", "glass", gx, gy, DECK + 4.0, DECK + 104.0, sx, sy)
        if sx > sy:
            tw.box("twr_rail", "steel", gx, gy, DECK + 104.0, DECK + 112.0, sx + 8.0, 10.0)
        else:
            tw.box("twr_rail", "steel", gx, gy, DECK + 104.0, DECK + 112.0, 10.0, sy + 8.0)
    for (gy0, gy1) in ((80.0, HW + 40.0), (-HW - 40.0, -80.0)):
        gy = (gy0 + gy1) / 2.0
        tw.box("twr_glass", "glass", -HW - 40.0, gy, DECK + 4.0, DECK + 104.0, 4.0, gy1 - gy0)
        tw.box("twr_rail", "steel", -HW - 40.0, gy, DECK + 104.0, DECK + 112.0, 10.0, gy1 - gy0 + 8.0)
    # straight stair in from the west: 18 cm risers, ~27 cm treads, floating steel
    # treads on two sloped stringers with handrail posts and a rail on the south side
    rise, tread = 18.0, 27.0
    steps = int(round((DECK - 4.0) / rise))
    x_edge = -(HW + 60.0)
    x_bot = x_edge - steps * tread
    for i in range(steps):
        xc = x_edge - (steps - 1 - i) * tread - tread / 2.0
        top = (i + 1) * rise
        tw.box("twr_step", "steel", xc, 0.0, top - 8.0, top, tread + 3.0, 130.0)
    run_ln = steps * tread
    # stringers run from the ground west of the bottom step into the deck edge,
    # so both ends bear on something (no floating ends)
    x0s, x1s = x_bot - 60.0, x_edge + 40.0
    slen = math.hypot(x1s - x0s, DECK - 24.0)
    spitch = math.degrees(math.atan2(DECK - 24.0, x1s - x0s))
    mid_sx = tx + (x0s + x1s) / 2.0
    for sy in (-65.0, 65.0):
        f.b.box("twr_stringer", "darkmetal", mid_sx, ty + sy, pz + (DECK - 24.0) / 2.0,
                slen, 8.0, 30.0, yaw=0.0, pitch=spitch)
    for i in range(0, steps + 1, 6):
        top = i * rise
        tw.box("twr_railpost", "steel", x_edge - (steps - i) * tread, -72.0, top, top + 95.0, 6.0, 6.0)
    rail_ln = math.hypot(run_ln + 60.0, DECK - 4.0)
    rail_pitch = math.degrees(math.atan2(DECK - 4.0, run_ln + 60.0))
    mid_x = tx + (x_edge + x_bot) / 2.0
    f.b.box("twr_stair_rail", "steel", mid_x - 30.0, ty - 72.0, pz + (DECK - 4.0) / 2.0 + 95.0,
            rail_ln, 6.0, 6.0, yaw=0.0, pitch=rail_pitch)
    tw.box("twr_thresh", "stonedark", x_edge - 20.0, 0.0, DECK - 1.0, DECK + 3.0, 80.0, 170.0)
    # shade roof on the four posts, and the lookout sign hung between the south posts
    tw.box("twr_roof", "white", 0.0, 0.0, DECK + 320.0, DECK + 338.0, 2 * HW + 220.0, 2 * HW + 220.0)
    tw.box("twr_fascia", "darkmetal", 0.0, 0.0, DECK + 304.0, DECK + 320.0, 2 * HW + 200.0, 2 * HW + 200.0)
    tw.box("twr_sign", "black", 0.0, -HW, DECK + 220.0, DECK + 270.0, 2 * HW - 20.0, 8.0)
    tw.text("twr_name", "LOOKOUT", 0.0, -HW - 6.0, DECK + 245.0, 22.0, (255, 244, 224), yaw=-90.0)
    tw.light("twr_light", 0.0, 0.0, DECK + 290.0, 300.0, 900.0, (255, 205, 150))
    bump("viewing towers")


# ------------------------------------------------------------------ one maze on one block
def build_maze(f, rng, cx, cy, pz, maze_name):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    # grass apron, gravel floor and kerb ring (south side leaves the entry walk gap)
    f.b.box("apron_soil", "soil", cx, cy, pz - 110.0, pz + 2.0, 2 * (hw + 300.0), 2 * (hd + 300.0))
    f.b.box("apron_grass", "grass", cx, cy, pz + 2.0, pz + 8.0, 2 * (hw + 300.0), 2 * (hd + 300.0))
    f.b.box("maze_gravel", "gravel", cx, cy, pz + 8.0, pz + 14.0, 2 * hw, 2 * hd)
    gz = pz + 14.0
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        f.b.box("maze_kerb", "kerb", cx + lx, cy + ly, gz, gz + 22.0, sx, sy)
    # south kerb in two runs, leaving the 300 cm entry walk
    for gx0, gx1 in ((-hw, -150.0), (150.0, hw)):
        gx = (gx0 + gx1) / 2.0
        f.b.box("maze_kerb_s", "kerb", cx + gx, cy - hd + 15.0, gz, gz + 22.0, gx1 - gx0, 30.0)
    # entry walk south of the site edge, fully on the apron
    f.b.box("entry_walk", "pave", cx, cy - hd - 140.0, gz - 2.0, gz + 2.0, 340.0, 280.0)
    # gate pillars and the lit maze sign facing arriving visitors (south)
    for gx in (-210.0, 210.0):
        f.b.box("gate_pillar", "stone", cx + gx, cy - hd + 20.0, gz, gz + 260.0, 56.0, 56.0)
        f.b.box("gate_cap", "stonedark", cx + gx, cy - hd + 20.0, gz + 260.0, gz + 278.0, 76.0, 76.0)
    f.b.box("gate_beam", "darkmetal", cx, cy - hd + 20.0, gz + 258.0, gz + 278.0, 480.0, 20.0)
    f.b.box("gate_sign", "black", cx, cy - hd + 20.0, gz + 208.0, gz + 258.0, 340.0, 10.0)
    for hx in (-120.0, 120.0):
        f.b.box("gate_hanger", "darkmetal", cx + hx, cy - hd + 20.0, gz + 258.0, gz + 262.0, 6.0, 6.0)
    f.b.text("gate_name", maze_name, cx, cy - hd + 13.0, gz + 233.0, -90.0, 22.0, (255, 244, 224))
    # hedges: outer ring plus three staggered broken rings plus two baffles.
    # The gaps zigzag (S entry -> R1 south-west -> R1 north-centre -> R2 south-centre ->
    # R2 east -> R3 west -> R3 north) so there is one winding route to the fountain.
    hz = gz - 5.0
    wall_rect(f, rng, cx, cy, 2600.0, 1600.0, [("S", 0.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 2200.0, 1300.0, [("N", 0.0, 300.0), ("S", -1500.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 1500.0, 950.0, [("S", 0.0, 300.0), ("E", 0.0, 300.0)], hz)
    wall_rect(f, rng, cx, cy, 950.0, 600.0, [("N", 0.0, 300.0), ("W", 0.0, 300.0)], hz)
    hedge_seg(f, rng, cx + 700.0, cy + 500.0, cx + 700.0, cy + 1300.0, hz)
    hedge_seg(f, rng, cx - 700.0, cy - 1300.0, cx - 700.0, cy - 500.0, hz)
    build_fountain(f, rng, cx, cy, gz)
    # benches: two on the apron flanking the entry walk, two on the north apron
    stone_bench(f, cx - 900.0, cy - hd - 120.0, pz + 8.0, 0.0)
    stone_bench(f, cx + 900.0, cy - hd - 120.0, pz + 8.0, 0.0)
    stone_bench(f, cx - hw + 260.0, cy + hd + 120.0, pz + 8.0, 180.0)
    stone_bench(f, cx + 900.0, cy + hd + 120.0, pz + 8.0, 180.0)
    # planting outside the hedges: corner trees and planter beds on the apron
    for (tx, ty, s) in ((-hw + 420.0, -hd + 420.0, 1.0), (hw - 420.0, -hd + 420.0, 0.9),
                        (-hw + 420.0, hd - 420.0, 0.95), (hw - 420.0, hd - 420.0, 1.05)):
        # trees stand on the gravel inside the site corners, clear of the outer hedge
        leaf_tree(f, rng, cx + tx, cy + ty, gz, s)
    planter_bed(f, rng, cx - 1500.0, cy - hd - 120.0, pz + 8.0, 500.0, 120.0)
    planter_bed(f, rng, cx + 1500.0, cy - hd - 120.0, pz + 8.0, 500.0, 120.0)
    # viewing tower at the north-east edge, clear of the outer hedge (outer hd is 1600)
    build_tower(f, rng, cx + 2400.0, cy + 2120.0, gz, maze_name)
    # lights: entry bollards, fountain glow, tower light
    for (bx, by) in ((-260.0, -hd - 140.0), (260.0, -hd - 140.0),
                     (-260.0, -hd + 600.0), (260.0, -hd + 600.0)):
        bollard(f, cx + bx, cy + by, gz + 2.0)
    f.light("maze_entry", cx, cy - hd - 140.0, gz + 320.0, 260.0, 900.0, (255, 205, 150))
    bump("mazes")


def try_block(b, clear, block, district, maze_name, rng):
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
                          what=f"garden maze {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        build_maze(f, rng, cx, cy, gz, maze_name)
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
            rng = random.Random(OP.seed("pgmzx-" + block))
            maze_name = MAZE_NAMES[len(built) % len(MAZE_NAMES)]
            at = try_block(batch, clear, block, district, maze_name, rng)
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
    if len(built) < 2:
        log(f"ERROR: only {len(built)} maze(s) built; job 640 asks for mazes in the estates and parks "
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
