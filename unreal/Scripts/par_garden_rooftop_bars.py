"""par_garden_rooftop_bars: garden rooftop bars on the mid-rise blocks (job 864 of the office swarm).

SWARM.md job table, row 864, word for word:
"| 864 | `par_garden_rooftop_bars` | Garden rooftop bars on the mid-rise blocks: lawns, planters, fairy lights, a container-style bar in grey | `pgrbx_` | `City/Paradise/GardenRooftopBars` |  | open |"

SWARM.md, "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)" (the section that governs this job),
word for word: "838-860 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or
Quinn take them, never a Muse worker. 861-880 are add-only hangouts for every family, with the same rules as
739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
and log where that finds nothing, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces. ... Anything in the bay stays clear of every boat lane.
Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pgrbx_, folder City/Paradise/GardenRooftopBars; engine shapes and existing
project materials only, no new assets): up to 3 garden rooftop bars, one per mid-rise block from
city_plan.REAL_BUILDINGS (B-S3 KILN COURT midrise 9 floors, C-S3 THE HALCYON residential 16 floors, C-S2
SAFFRON ARCADE retail 3 floors). Each is a lawn garden on the building's own roof slab: jointed pale paver
deck with a dark border, lawn quarters with shrub tufts round a stone cross path, a grey corrugated
container bar (serving hatch with fold-down counter leaf, stools, stocked back bar with lit bottles,
menu board, lit invented-name sign on the fascia, double doors at the back), stone planter troughs with
soil and shrubs, tree planters, lounge sofas and dining sets, and fairy-light poles with sagging lit wires
round the deck (tall enough to clear the bar roof), plus three warm shadowless night lights. Full size is
22x15 m (two sofas, two dining sets, three troughs, two trees); the 18x12 m compact fallback has one
sofa, one trough, one tree and stools at the bar.

Where (found at run time, nothing guessed in advance):
- Only the blocks in CP.REAL_BUILDINGS whose kind is midrise, retail or residential (job 23's blocks).
  A 5 m lattice over each block (inset 5 m from the block line) is traced down the way city_rooftops.py
  does (past HLOD stand-ins and hidden actors); a sample counts only when the hit actor's label is that
  job's own roof-slab actor (bldk_ + _rooftop, city_rooftops.py's rule). The median of those samples is the
  roof height; samples past 80 cm off it are dropped and the bounding rect of the rest, shrunk 5 m, is the
  usable roof. Roofs under 8 m over street datum G are refused.
- A garden rect (22x15 m, fallback 18x12 m compact) is searched step by step inside the usable roof and must
  pass city_clear.Clearance.is_clear over its footprint before anything is placed for that site, then it is
  claimed. A blocked roof (job 23's own terrace plant, rtopx_ plant, an hrtx_/amdtx_/prgx_ dressed spot or
  anything else) is skipped and logged; a block with no free rect logs that and ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pgrbx_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it
  hides nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced roof heights only, never a guessed height.
  No people, no real brands, invented names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_garden_rooftop_bars.py"
Log: par_garden_rooftop_bars.txt next to this script.
Model: Muse Spark 1.3
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "pgrbx_"
FOLDER = "City/Paradise/GardenRooftopBars"

KINDS = ("midrise", "retail", "residential")
HOST_PREFIX = "bldk_"
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")

SCAN_STEP = 500.0
SCAN_INSET = 500.0
FLAT_TOL = 80.0
ROOF_MARGIN = 500.0
ROOF_MIN_ABOVE_G = 800.0
CHECK_H = 800.0
MAX_LIGHTS = 12

SIZES = ((2200.0, 1500.0, False), (1800.0, 1200.0, True))

NAMES = {
    "B-S3": "THE KILN ROOF",
    "C-S2": "SAFFRON SKY BAR",
    "C-S3": "HALCYON LAWN BAR",
}

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "lawn": ["/Game/City/RealBuildings/M_RBT_Lawn"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "black": ["/Game/City/Plazas/M_PLZ_Black"],
    "grey": ["/Game/City/RealBuildings/M_RB_LightMetal"],
    "trim": ["/Game/City/RealBuildings/M_RBT_TrimDark"],
    "warm": ["/Game/City/RealBuildings/M_RB_LitWarm"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "brushed": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "glow": ["/Game/City/Shops/M_SHOP_Glow"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

M = {}
LOG = []
COUNT = {}
LIGHTS = [0]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    if not eal.does_asset_exist(SHRUB):
        raise RuntimeError(f"required asset missing: {SHRUB}")
    log(f"materials: {len(M)} existing assets loaded, none created; text and shrub meshes present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgrbx_ actor to clean up next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "warm", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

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
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def shrub(self, label, x, y, z, s=1.0, yaw=0.0):
        if s <= 0.0:
            return
        self._put(label, SHRUB, None, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgrbx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgrbx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the view), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def shrub(self, label, lx, ly, zc, s=1.0):
        x, y = self.world(lx, ly)
        self.b.shrub(label, x, y, zc, s, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ roof finding
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and
    hidden actors (city_rooftops.py's method)."""
    ignore = list(_IGN)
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


def is_host_roof(label):
    """A roof-slab hit on one of job 23's mid-rise buildings (city_rooftops.py's rule)."""
    return label.startswith(HOST_PREFIX) and ROOF_SURFACE.search(label) is not None


def find_roof(clear, block):
    """Usable roof rect on a mid-rise block: (cx, cy, rz, w, d) or None (the reason is logged)."""
    x0, x1, y0, y1 = CP.block(block)
    hits = []
    nx = int((x1 - x0 - 2 * SCAN_INSET) // SCAN_STEP) + 1
    ny = int((y1 - y0 - 2 * SCAN_INSET) // SCAN_STEP) + 1
    for i in range(nx):
        for j in range(ny):
            x = x0 + SCAN_INSET + i * SCAN_STEP
            y = y0 + SCAN_INSET + j * SCAN_STEP
            z, who = roof_at(clear, x, y)
            if z is not None and is_host_roof(who):
                hits.append((x, y, z))
    log(f"{block}: {len(hits)} roof-slab samples of {nx * ny} traces")
    if len(hits) < 6:
        log(f"skip {block}: no host roof slab found (only {len(hits)} samples)")
        return None
    zs = sorted(z for _, _, z in hits)
    rz = zs[len(zs) // 2]
    if rz - CP.G < ROOF_MIN_ABOVE_G:
        log(f"skip {block}: roof at {rz:.0f} is only {rz - CP.G:.0f} cm over street datum")
        return None
    kept = [(x, y) for x, y, z in hits if abs(z - rz) <= FLAT_TOL]
    if len(kept) < 6:
        log(f"skip {block}: roof samples not flat round {rz:.0f} ({len(kept)} kept)")
        return None
    kx0 = min(x for x, _ in kept) - ROOF_MARGIN
    kx1 = max(x for x, _ in kept) + ROOF_MARGIN
    ky0 = min(y for _, y in kept) - ROOF_MARGIN
    ky1 = max(y for _, y in kept) + ROOF_MARGIN
    # stay inside the block's own roof: clamp to the scan inset rect, not the neighbour's airspace
    kx0 = max(kx0, x0 + SCAN_INSET)
    kx1 = min(kx1, x1 - SCAN_INSET)
    ky0 = max(ky0, y0 + SCAN_INSET)
    ky1 = min(ky1, y1 - SCAN_INSET)
    if kx1 - kx0 < SIZES[-1][0] or ky1 - ky0 < SIZES[-1][1]:
        log(f"skip {block}: usable roof only {kx1 - kx0:.0f} x {ky1 - ky0:.0f} cm")
        return None
    log(f"{block}: roof {rz:.0f} ({rz - CP.G:.0f} cm over street), usable {(kx0 + kx1) / 2:.0f}, "
        f"{(ky0 + ky1) / 2:.0f} size {kx1 - kx0:.0f} x {ky1 - ky0:.0f}")
    return ((kx0 + kx1) / 2.0, (ky0 + ky1) / 2.0, rz, kx1 - kx0, ky1 - ky0)


# ------------------------------------------------------------------ small builders
def shrub_row(f, tag, lx0, lx1, ly, z0, n, seed):
    """A stone planter trough with soil and a shrub cluster every ~180 cm."""
    f.box(f"{tag}_pot", "planter", (lx0 + lx1) / 2.0, ly, z0, z0 + 55.0, abs(lx1 - lx0), 130.0)
    f.box(f"{tag}_soil", "soil", (lx0 + lx1) / 2.0, ly, z0 + 41.0, z0 + 58.0, abs(lx1 - lx0) - 16.0, 114.0)
    rng = random.Random(seed)
    for k in range(n):
        lx = lx0 + (lx1 - lx0) * (k + 0.5) / n + rng.uniform(-20.0, 20.0)
        f.ell(f"{tag}_bush_a", "leaf", lx, ly - 18.0, z0 + 96.0, 58.0, 52.0, 40.0, yaw=rng.uniform(0.0, 90.0))
        f.ell(f"{tag}_bush_b", "leafb", lx + 30.0, ly + 22.0, z0 + 86.0, 44.0, 40.0, 30.0,
              yaw=rng.uniform(0.0, 90.0))
        if k % 2 == 0:
            f.shrub(f"{tag}_shrub", lx - 34.0, ly + 8.0, z0 + 58.0, s=0.9)
    bump("planters")


def tree_planter(f, tag, lx, ly, z0, seed):
    """One square stone planter with a small crown tree (trunk, two limbs, three crowns)."""
    rng = random.Random(seed)
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 70.0, 220.0, 220.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 56.0, z0 + 73.0, 204.0, 204.0)
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0 + 60.0, z0 + 380.0, 14.0)
    f.rod(f"{tag}_limb_a", "bark", lx, ly, z0 + 400.0, 130.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly, z0 + 400.0, 130.0, 8.0, roll=-38.0)
    for i, (dx, dy, dz, sc) in enumerate(((-70.0, 0.0, 470.0, 120.0), (60.0, 50.0, 430.0, 100.0),
                                          (0.0, -60.0, 510.0, 90.0))):
        f.ell(f"{tag}_crown", "leaf" if i % 2 == 0 else "leafb", lx + dx, ly + dy, z0 + dz,
              sc, sc * 0.9, sc * 0.55, yaw=rng.uniform(0.0, 180.0))
    f.shrub(f"{tag}_shrub", lx - 60.0, ly + 60.0, z0 + 73.0, s=0.8)
    f.shrub(f"{tag}_shrub", lx + 60.0, ly - 60.0, z0 + 73.0, s=0.8)
    bump("trees")


def sofa_set(f, tag, lx, ly, z0, yaw):
    """Two facing two-seat sofas with cushions and a stone coffee table between them."""
    g = f.sub(lx, ly, yaw)
    for s in (1.0, -1.0):
        g.box(f"{tag}_base", "navy", 0.0, s * 85.0, z0, z0 + 42.0, 220.0, 70.0)
        g.box(f"{tag}_cush", "cream", 0.0, s * 85.0, z0 + 42.0, z0 + 58.0, 210.0, 62.0)
        g.box(f"{tag}_back", "navy", 0.0, s * 122.0, z0, z0 + 88.0, 220.0, 8.0)
        for sx in (-80.0, 80.0):
            g.box(f"{tag}_arm", "navy", sx, s * 85.0, z0 + 42.0, z0 + 72.0, 10.0, 70.0)
    g.box(f"{tag}_table", "stone", 0.0, 0.0, z0 + 36.0, z0 + 44.0, 120.0, 60.0)
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            g.box(f"{tag}_tleg", "black", sx, sy, z0, z0 + 36.0, 6.0, 6.0)
    g.cyl(f"{tag}_bowl", "steel", 20.0, 0.0, z0 + 44.0, z0 + 52.0, 12.0)
    bump("sofas")


def dining_set(f, tag, lx, ly, z0):
    """A round stone table with four navy chairs, plates and a candle."""
    f.cyl(f"{tag}_top", "stone", lx, ly, z0 + 70.0, z0 + 77.0, 70.0)
    f.cyl(f"{tag}_ped", "black", lx, ly, z0, z0 + 70.0, 8.0)
    f.cyl(f"{tag}_foot", "black", lx, ly, z0, z0 + 7.0, 34.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "navy", 118.0, 0.0, z0 + 44.0, z0 + 52.0, 48.0, 48.0)
        g.box(f"{tag}_back", "navy", 140.0, 0.0, z0 + 52.0, z0 + 100.0, 6.0, 48.0)
        for sx in (100.0, 136.0):
            for sy in (-18.0, 18.0):
                g.box(f"{tag}_cleg", "black", sx, sy, z0, z0 + 44.0, 4.0, 4.0)
    for (px, py) in ((40.0, 0.0), (-40.0, 0.0), (0.0, 40.0), (0.0, -40.0)):
        f.cyl(f"{tag}_plate", "white", lx + px, ly + py, z0 + 77.0, z0 + 79.5, 12.0)
    f.box(f"{tag}_candle", "bulb", lx, ly, z0 + 79.5, z0 + 89.0, 9.0, 9.0)
    bump("dining_sets")


def festoon(f, tag, corners, ztop):
    """Fairy-light poles at corners with sagging lit wires between consecutive pairs (a closed loop).

    Poles are 360 tall so the wire mid-sag (304) clears the container bar roof (274) where a wire
    crosses over it."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "black", lx, ly, ztop, ztop + 360.0, 5.0)
        f.cyl(f"{tag}_collar", "brushed", lx, ly, ztop + 120.0, ztop + 132.0, 7.0)
        f.ell(f"{tag}_cap", "bulb", lx, ly, ztop + 366.0, 6.0, 6.0, 7.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 48.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 352.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[1] - prev[1], p[0] - prev[0])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "black", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_fairy", "bulb", p[0], p[1], p[2] - 9.0, 4.5, 4.5, 5.5)
                bump("fairy_bulbs")
    bump("festoon_runs")


def container_bar(f, tag, deck, name):
    """Grey container bar 610 (lx) x 250 (ly), 260 tall: corrugated walls round a serving hatch,
    corner castings, double doors at the back, counter leaf, stocked back bar, stools and lit sign."""
    w, d, h = 610.0, 250.0, 260.0
    # corner posts and top/bottom rails (the container frame)
    for sx in (-w / 2.0, w / 2.0):
        for sy in (-d / 2.0, d / 2.0):
            f.box(f"{tag}_corner", "darkmetal", sx, sy, deck, deck + h, 14.0, 14.0)
    for z0, z1 in ((deck, deck + 12.0), (deck + h - 12.0, deck + h)):
        f.box(f"{tag}_rail_e", "grey", w / 2.0, 0.0, z0, z1, 12.0, d - 14.0)
        f.box(f"{tag}_rail_w", "grey", -w / 2.0, 0.0, z0, z1, 12.0, d - 14.0)
        f.box(f"{tag}_rail_n", "grey", 0.0, d / 2.0, z0, z1, w - 14.0, 12.0)
        f.box(f"{tag}_rail_s", "grey", 0.0, -d / 2.0, z0, z1, w - 14.0, 12.0)
    # corrugated side walls: vertical fins proud of inset panels (front wall leaves the hatch open)
    for sy, face in ((d / 2.0, 1.0), (-d / 2.0, -1.0)):
        # panels between the rails (front +ly face: two runs butted to the hatch frame at lx +-160)
        runs = [(-w / 2.0 + 7.0, w / 2.0 - 7.0)] if face < 0 else \
            [(-w / 2.0 + 7.0, -166.0), (-154.0, 154.0), (166.0, w / 2.0 - 7.0)]
        for (a, b) in runs:
            if b - a < 8.0:
                continue
            # hatch sill/counter band under the middle opening on the serving face
            if face > 0 and a < 0.0 < b:
                f.box(f"{tag}_hatchsill", "grey", 0.0, sy, deck + 12.0, deck + 100.0, 308.0, 6.0)
                f.box(f"{tag}_hatchhead", "grey", 0.0, sy, deck + 210.0, deck + h - 12.0, 308.0, 6.0)
                for px in (-160.0, 160.0):                        # hatch frame posts butted to the side runs
                    f.box(f"{tag}_hatchpost", "grey", px, sy, deck + 12.0, deck + h - 12.0, 12.0, 6.0)
                f.box(f"{tag}_hatchleaf", "steel", 0.0, sy + 42.0, deck + 96.0, deck + 104.0, 320.0, 90.0)
                for px in (-120.0, 120.0):
                    f.box(f"{tag}_leafbrk", "darkmetal", px, sy + 20.0, deck + 12.0, deck + 96.0, 5.0, 42.0)
            else:
                f.box(f"{tag}_wall", "grey", (a + b) / 2.0, sy, deck + 12.0, deck + h - 12.0, b - a, 6.0)
        x = -w / 2.0 + 16.0
        while x <= w / 2.0 - 16.0:
            if not (face > 0 and -170.0 < x < 170.0):
                f.box(f"{tag}_fin", "grey", x, sy + face * 4.5, deck + 12.0, deck + h - 12.0, 7.0, 3.0)
            x += 22.0
    # end walls with fins; west end solid, east end solid
    for sx in (-w / 2.0, w / 2.0):
        f.box(f"{tag}_end", "grey", sx, 0.0, deck + 12.0, deck + h - 12.0, 6.0, d - 14.0)
        y = -d / 2.0 + 16.0
        while y <= d / 2.0 - 16.0:
            f.box(f"{tag}_endfin", "grey", sx + (6.0 if sx > 0 else -6.0), y,
                  deck + 12.0, deck + h - 12.0, 3.0, 7.0)
            y += 22.0
    # back (-ly) double doors: dark recessed seams, bars and doors butted proud of the wall face
    for s in (1.0, -1.0):
        f.box(f"{tag}_door", "trim", s * 62.0, -d / 2.0 - 4.5, deck + 12.0, deck + h - 12.0, 118.0, 3.0)
        for zo in (40.0, 120.0, 190.0):
            f.box(f"{tag}_doorbar", "darkmetal", s * 62.0, -d / 2.0 - 7.0, deck + zo, deck + zo + 6.0,
                  100.0, 2.0)
    # roof slab with trim fascia carrying the lit name; fascia stops under the roof slab, never inside it
    f.box(f"{tag}_roof", "grey", 0.0, 0.0, deck + h, deck + h + 14.0, w + 16.0, d + 16.0)
    f.box(f"{tag}_fascia", "trim", 0.0, d / 2.0 + 4.0, deck + h - 44.0, deck + h, w - 40.0, 8.0)
    f.text(f"{tag}_sign", name, 0.0, d / 2.0 + 10.0, deck + h - 22.0, 30.0, (255, 214, 160), yaw=90.0)
    # interior seen through the hatch: counter, warm back panel, shelves with lit bottles, pendants
    f.box(f"{tag}_counter", "darkmetal", 0.0, 40.0, deck, deck + 96.0, 300.0, 60.0)
    f.box(f"{tag}_ctop", "stone", 0.0, 40.0, deck + 96.0, deck + 103.0, 316.0, 76.0)
    f.box(f"{tag}_backpanel", "warm", 0.0, -d / 2.0 + 18.0, deck + 103.0, deck + 220.0, 280.0, 4.0)
    for z in (deck + 140.0, deck + 180.0):
        f.box(f"{tag}_shelf", "steel", 0.0, -d / 2.0 + 34.0, z, z + 5.0, 280.0, 30.0)
        for j in range(7):
            mk = ("warm", "glass", "bulb")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -120.0 + j * 40.0, -d / 2.0 + 34.0, z + 5.0, z + 32.0, 8.0)
    for bx in (-100.0, 0.0, 100.0):
        f.cyl(f"{tag}_pendrod", "black", bx, 40.0, deck + 210.0, deck + h - 12.0, 1.8)
        f.ell(f"{tag}_pendbulb", "bulb", bx, 40.0, deck + 203.0, 6.0, 6.0, 7.0)
    # menu board by the hatch with a glow strip, and four stools at the counter leaf
    f.box(f"{tag}_menu", "black", w / 2.0 - 80.0, d / 2.0 + 4.0, deck + 60.0, deck + 190.0, 90.0, 5.0)
    f.box(f"{tag}_menustrip", "glow", w / 2.0 - 80.0, d / 2.0 + 7.0, deck + 184.0, deck + 190.0, 90.0, 1.5)
    f.text(f"{tag}_menutext", "ROOF MENU", w / 2.0 - 80.0, d / 2.0 + 8.0, deck + 125.0, 12.0,
           (255, 220, 170), yaw=90.0)
    for sx in (-135.0, -45.0, 45.0, 135.0):
        f.cyl(f"{tag}_stool_seat", "navy", sx, d / 2.0 + 120.0, deck + 68.0, deck + 76.0, 20.0)
        f.cyl(f"{tag}_stool_post", "black", sx, d / 2.0 + 120.0, deck, deck + 68.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "black", sx, d / 2.0 + 120.0, deck, deck + 8.0, 19.0)
    bump("container_bars")


def lawn_quarters(f, tag, centres, lw, ld, deck, seed):
    """Soil beds with lawn tops in quarters, each with a shrub cluster at two corners."""
    rng = random.Random(seed)
    for k, (qx, qy) in enumerate(centres):
        f.box(f"{tag}_lawnbed{k}", "soil", qx, qy, deck, deck + 3.0, lw, ld)
        f.box(f"{tag}_lawn{k}", "lawn", qx, qy, deck + 3.0, deck + 5.0, lw - 12.0, ld - 12.0)
        for (ox, oy) in ((-1.0, -1.0), (1.0, 1.0)):
            f.ell(f"{tag}_tuft{k}", "leaf" if (k % 2 == 0) == (ox > 0) else "leafb",
                  qx + ox * (lw / 2.0 - 60.0), qy + oy * (ld / 2.0 - 60.0), deck + 34.0,
                  52.0, 46.0, 32.0, yaw=rng.uniform(0.0, 180.0))
        bump("lawns")


def build_garden(b, tag, cx, cy, yaw, w, d, deck, name, seed, compact):
    """Queue one whole garden bar for a validated site. deck is the paver top height.

    Full (22x15 m): lawn quarters north and south of a stone cross path, container bar on the
    north edge with stools on pavers south of its hatch, two dining sets west, two lounge sofas
    east, planter troughs north and south, tree planters in the south corners. Compact (18x12 m):
    smaller quarters, one trough south, one tree north-east, one sofa west facing the lawn, stools
    at the bar. Every zone below was measured so nothing shares a volume with another."""
    f = Frame(b, cx, cy, yaw)
    hw, hd = w / 2.0, d / 2.0
    # paver deck: jointed pale pavers on a dark bed (bed bottom 0.5 over the roof slab, never
    # coplanar), dark border course, all tops distinct
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}_paver", "stone", -hw + (i + 0.5) * w / nx, -hd + (j + 0.5) * d / ny,
                  deck - 5.5, deck, w / nx - 2.0, d / ny - 2.0)
    f.box(f"{tag}_bed", "stone_dark", 0.0, 0.0, deck - 6.0, deck - 5.5, w, d)
    bw = 24.0
    f.box(f"{tag}_bord_n", "stone_dark", 0.0, hd - bw / 2.0, deck, deck + 1.5, w, bw)
    f.box(f"{tag}_bord_s", "stone_dark", 0.0, -hd + bw / 2.0, deck, deck + 1.5, w, bw)
    f.box(f"{tag}_bord_e", "stone_dark", hw - bw / 2.0, 0.0, deck, deck + 1.5, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "stone_dark", -hw + bw / 2.0, 0.0, deck, deck + 1.5, bw, d - 2 * bw)
    # container bar along the north edge, hatch facing the lawn (+ly is the serving face: turn it south)
    bar = f.sub(0.0, hd - 170.0, 180.0)
    container_bar(bar, tag, deck, name)
    if not compact:
        # lawn quarters (640x280) north and south of the cross path
        lawn_quarters(f, tag, [(-380.0, 160.0), (380.0, 160.0), (-380.0, -300.0), (380.0, -300.0)],
                      640.0, 280.0, deck, seed + 5)
        f.box(f"{tag}_path_x", "concrete", 0.0, -100.0, deck, deck + 6.0, 1520.0, 120.0)
        f.box(f"{tag}_path_y", "concrete", 0.0, -70.0, deck, deck + 6.0, 120.0, 740.0)
        # planter troughs north (short runs clear of the bar) and south (one long run)
        shrub_row(f, f"{tag}_shr_nw", -950.0, -400.0, 640.0, deck, 3, seed + 11)
        shrub_row(f, f"{tag}_shr_ne", 400.0, 950.0, 640.0, deck, 3, seed + 12)
        shrub_row(f, f"{tag}_shr_s", -640.0, 640.0, -600.0, deck, 7, seed + 13)
        tree_planter(f, f"{tag}_treew", -830.0, -560.0, deck, seed + 21)
        tree_planter(f, f"{tag}_treee", 830.0, -560.0, deck, seed + 22)
        # lounge sofas on the east pavers, dining sets on the west pavers
        sofa_set(f, f"{tag}_sofa", 930.0, -250.0, deck, 270.0)
        sofa_set(f, f"{tag}_sofa2", 930.0, 80.0, deck, 270.0)
        dining_set(f, f"{tag}_dine", -930.0, 370.0, deck)
        dining_set(f, f"{tag}_dine2", -930.0, -270.0, deck)
    else:
        # lawn quarters (420x240); one trough south, one tree north-east, one sofa west
        lawn_quarters(f, tag, [(-330.0, 30.0), (330.0, 30.0), (-330.0, -270.0), (330.0, -270.0)],
                      420.0, 240.0, deck, seed + 5)
        f.box(f"{tag}_path_x", "concrete", 0.0, -150.0, deck, deck + 6.0, 1320.0, 120.0)
        f.box(f"{tag}_path_y", "concrete", 0.0, -120.0, deck, deck + 6.0, 120.0, 540.0)
        shrub_row(f, f"{tag}_shr_s", -400.0, 400.0, -480.0, deck, 5, seed + 13)
        tree_planter(f, f"{tag}_treee", 680.0, 380.0, deck, seed + 22)
        sofa_set(f, f"{tag}_sofa", -680.0, 180.0, deck, 90.0)
    # fairy lights round the deck edge, warm night lights over bar / lounge / lawn
    festoon(f, f"{tag}_fest", [(-hw + 60.0, -hd + 60.0), (-hw + 60.0, hd - 60.0),
                               (hw - 60.0, hd - 60.0), (hw - 60.0, -hd + 60.0)], deck)
    if not compact:
        f.light(f"{tag}_bar_light", 0.0, hd - 120.0, deck + 330.0, 1500.0, 2400.0)
        f.light(f"{tag}_lounge_light", 930.0, -160.0, deck + 300.0, 1200.0, 2000.0)
        f.light(f"{tag}_lawn_light", 0.0, -100.0, deck + 300.0, 1000.0, 2600.0)
    else:
        f.light(f"{tag}_bar_light", 0.0, hd - 120.0, deck + 330.0, 1500.0, 2400.0)
        f.light(f"{tag}_lounge_light", -680.0, 180.0, deck + 300.0, 1200.0, 2000.0)
        f.light(f"{tag}_lawn_light", 0.0, -100.0, deck + 300.0, 1000.0, 2600.0)
    bump("gardens")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    global _IGN
    _IGN = hidden_actors()
    log(f"roof traces look past {len(_IGN)} hidden actors")

    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") in KINDS]
    log(f"mid-rise blocks: {[(b, e['kind'], e['floors']) for b, e in entries]}")

    b = Batch()
    built = 0
    for block, _entry in entries:
        roof = find_roof(clear, block)
        if roof is None:
            continue
        cx, cy, rz, _rw, _rd = roof
        deck = rz + 6.5
        placed_here = False
        for (w, d, compact) in SIZES:
            # search the usable roof centre-out for a free garden rect
            cands = [(cx, cy)]
            step = 500.0
            r = step
            while r <= max(_rw, _rd) / 2.0:
                for ox in (-r, 0.0, r):
                    for oy in (-r, 0.0, r):
                        if ox == 0.0 and oy == 0.0:
                            continue
                        cands.append((cx + ox, cy + oy))
                r += step
            found = None
            for (gx, gy) in cands:
                if abs(gx - cx) + w / 2.0 > _rw / 2.0 or abs(gy - cy) + d / 2.0 > _rd / 2.0:
                    continue
                if clear.is_clear(gx - w / 2.0, gx + w / 2.0, gy - d / 2.0, gy + d / 2.0,
                                  rz, rz + CHECK_H, 50.0, what=f"{block} garden {w:.0f}x{d:.0f}"):
                    found = (gx, gy)
                    break
            if found is None:
                log(f"{block}: no free {w:.0f}x{d:.0f} rect on the roof, trying smaller")
                continue
            gx, gy = found
            tag = f"{block.replace('-', '').lower()}_"
            name = NAMES.get(block, f"{block} ROOF BAR")
            seed = CP.seed(block)
            build_garden(b, tag, gx, gy, 0.0, w, d, deck, name, seed, compact)
            clear.claim(gx - w / 2.0, gx + w / 2.0, gy - d / 2.0, gy + d / 2.0, rz, rz + CHECK_H)
            built += 1
            placed_here = True
            log(f"built {name} on {block} at ({gx:.0f}, {gy:.0f}) roof {rz:.0f} "
                f"({rz - CP.G:.0f} cm over street), deck {deck:.0f}, size {w:.0f}x{d:.0f}")
            break
        if not placed_here:
            log(f"WARNING: {block} roof has no free garden rect; nothing built there")

    b.flush()
    log(f"done: {built} garden rooftop bars, {COUNT}")
    if not built:
        log("WARNING: no mid-rise roof passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_GARDEN_ROOFTOP_BARS DONE")
