"""coast_houses: the far-coast villages made real (job 51 of the office swarm).

SWARM.md job 51, word for word:
"The far-coast villages across the water (`promx_house_*`, `promx_garage_*`, `promx_basement_*`,
`bay_coast_coast_house_*`): build real houses in their place (white render and glass, flat or low roofs, terraces, pools,
garden walls, real window sizes and storey heights), then hide the old ones (the second exception to "additions only",
same rule as 42: hide, never delete). They're seen from 300 m and more, so spend the detail on silhouette and windows,
not on small parts."

What it does (label prefix coastx_, folder Bay/CoastHouses):
- Destroys only its own coastx_* actors at the start, then builds again (safe to re-run).
- Reads every old house instance from the four source prefixes above (their positions, turns, scales and platform
  heights), then HIDES those actors: every component's visibility off, hidden in game and hidden in the editor. They
  are never destroyed or moved; their collision is switched off too, so a hidden house is not an invisible wall.
- At each old house spot (de-duplicated at 20 m, spots inside the downtown city grid skipped), builds a modern coast
  villa from engine shapes, instanced (one ISM actor per part):
  * a stone plinth down to the traced ground, a white-render two-storey block whose upper floor cantilevers out on
    its own slab, or a single-storey villa with a roof terrace, pergola (posts, beams, slats), roof planter and a deep
    flat canopy over its glass front with downlights (some two-storey ones get a stair tower);
  * full-height glass fronts (seaward): dark, warm-lit or blue-glass bays between black metal mullions, with a
    transom, sill and head rails; brise-soleil fins on about a third of the upper floors; a light-grey slab band;
  * real windows on every other face: 1.1 x 2.1 m on the flanks, 1.2 m wide on the back, each with a black frame
    round 1.5 cm-proud glass and a grey sill; a back door with frame, flat canopy, downlight and a wall lamp;
    warm uplights at the front piers;
  * flat roofs behind a white parapet with a brushed steel coping, a grey membrane deck, a skylight, and on two
    storeys a roof plant behind a steel louvre screen and a slim flue; where the upper floor leaves the lower roof
    open at a side, a paved first-floor deck behind glass (80 cm+ wide) or a low coped parapet;
  * a seaward terrace on a white podium with frameless glass balustrades (black shoe and handrail) on three sides
    and a recessed pool (tiled basin, water 9 cm down, white coping) where the plot has room; on plots with no
    promenade garden, a white garden wall with a dark cap in front and returns back along both sides.
- Heights: the villa floor is the old promenade house's own platform (its mesh origin is its floor) or, for the old
  bay cubes, their traced terrain top. The plinth base is the lowest ground traced round the plot.
- Every villa, terrace and garden wall is checked with city_clear.Clearance first (two-storey height, then single-storey).
  A villa whose plot has no clear footprint is built single-storey inside the old house's own walls (its wall footprint
  from out_promenade's ARCH table, not the mesh bounds, which add eaves, gutters and the front steps) and under its roof
  line instead, and that volume goes through the same Clearance check (the old house is hidden, so only what stands
  round it, like the front-bed shrubs, can block it); a spot with no old house volume, or whose in-place volume is still
  blocked, is skipped and logged. Clearance is created with allow_water=True because the far coast is dry land inside
  the bay water plane's coarse plan rectangle; every spot must still trace ground at least 120 cm over the water line
  (checked and logged), so nothing is ever built in the water.
- Look: white render, light grey slab bands, a grey stone plinth, dark glass, black metal, brushed steel, a grey
  roof membrane, warm lit glass, pool blue.
  No browns. Plain render, not the bay's office facade instances (they print an office window grid on every face).
- Ground samples that land on the bay's water plane count as water, not ground; a plot with water on most sides is
  skipped. The terrace and garden walls trace the ground under them too: none is built over the water, a garden wall
  never crosses a road, lane, drive or path, and a terrace never covers a lane or parking pad (it may cover the old
  house's 1.2 m gate path, which led to the old front door). Those pieces stand on podiums down past the lowest
  ground traced under them.
- Everything that can stop the run (materials, the old houses and their instances) is read before the destroy, so a
  failed run leaves the last build standing. Each villa's boxes are claimed one by one (not one box round them all).

Run in the live editor (PC session only):
    py "Scripts/coast_houses.py"
Log: coast_houses.txt next to this script.

Needs tower_city_bay.py and out_promenade.py to have run in the level (the villages are theirs); it raises if none of
their house actors are there.
"""
import ast
import collections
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "coastx_"
FOLDER = "Bay/CoastHouses"
LOG = os.path.splitext(__file__)[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"

WZ = CP.WATER_Z                 # bay water surface, -3750
CITY_BOX = (CP.AXIS[0], CP.PASEO_FRONT_X, CP.PASEO_ROAD[2], CP.PASEO_ROAD[3])   # the downtown grid
HIDE_PREFIXES = ("promx_house_", "promx_garage_", "promx_basement_", "bay_coast_coast_house_")
MIN_SPACING = 2000.0             # cm between villa anchors (the promenade houses are >= 21 m apart)
TERRACE_TOP_MAX = 10.0           # the seaward terrace may rise to F + this (5 cm under the plinth top) over the ground
DRY_MARGIN = 120.0               # lowest ground under a villa must be this far over the water line

# Existing project materials only (every path checked under unreal/Content); new materials are not needed.
# Not MI_Bay_ConcreteWhite / MI_Bay_Concrete / MI_Bay_StoneWhite: those are tower_city_bay's office facade instances, a
# world-aligned texture of punched office windows every 1.5 m x 4 m (and beige for the stone one), so every wall, slab and
# plinth would carry a fake office window grid. Plain render, grey stone and dark stone from city_plazas instead.
MATS = {
    "white": "/Game/City/Plazas/M_PLZ_White",       # white render, 0.82, rough 0.55
    "grey": "/Game/City/Plazas/M_PLZ_Stone",        # light grey slab bands, 0.72
    "stone": "/Game/City/Plazas/M_PLZ_StoneDark",   # grey stone plinth, 0.42
    "pave": "/Game/Bay/MI_Bay_PaveLight",
    "glass": "/Game/Bay/MI_Bay_DarkGlass",
    "glass2": "/Game/Bay/MI_Bay_GlassBlue",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "intdark": "/Game/City/Storefronts/M_SF_IntDark",
    "warm": "/Game/City/Shops/M_SHOP_Glow",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "rail": "/Game/City/Furniture/M_Furn_Glass",
    "roof": "/Game/City/Rooftops/M_Roof_Grey",      # mid-grey roof membrane, 0.36
    "steel": "/Game/City/Plazas/M_PLZ_Steel",       # brushed steel copings, flue and plant screen
    "shrub": "/Game/City/Plazas/M_PLZ_Shrub",
}

L = []
# counters the summary lines report on their own (the "pieces" line lists the rest, one per part key)
SUMMARY_KEYS = ("villas", "two_storey", "one_storey", "tower", "skipped", "in_place", "in_place_blocked",
                "terrace_built", "terrace_tried", "terrace_skipped", "pools", "garden_wall_built",
                "garden_wall_skipped", "garden_side_built", "garden_side_skipped", "windows", "doors", "canopies",
                "balconies", "lower_parapets", "fins_villas", "rail_runs", "on_road", "on_water", "on_none",
                "terrace_raised", "terrace_ground_high", "pool_raised", "pool_ground_high")


class CoastError(Exception):
    pass


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by part (key, mesh and material) and turns each queue into one ISM actor, so a key used with
    two materials keeps both (the label gets the material's name when a key has more than one)."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault((key, sm, mat), ([], shadow))[0].append(t)

    def flush(self):
        n = 0
        per_key = collections.Counter(k for k, _, _ in self.q)
        for (key, sm, mat), (ts, shadow) in self.q.items():
            label = key if per_key[key] == 1 else f"{key}_{mat.get_name()}"
            ism_actor(label, sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ the old houses
def hide_actor(a):
    """Hide an old actor: visibility off, hidden in game and in the editor. Never destroyed."""
    lab = a.get_actor_label()
    try:
        a.set_actor_hidden_in_game(True)
    except Exception as e:  # noqa: BLE001
        log(f"hide {lab}: hidden in game failed: {e}")
    try:
        a.set_is_temporarily_hidden_in_editor(True)
    except Exception as e:  # noqa: BLE001
        log(f"hide {lab}: hidden in editor failed: {e}")
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        try:
            c.set_visibility(False)
            c.set_hidden_in_game(True)
        except Exception as e:  # noqa: BLE001
            log(f"hide {lab}: component visibility failed: {e}")
    try:
        # a hidden house must not stay an invisible wall, and the ground traces round the new villa must not land on
        # its roof (Clearance.ground only skips what its own scan saw, and it never sees a hidden component)
        a.set_actor_enable_collision(False)
    except Exception as e:  # noqa: BLE001
        log(f"hide {lab}: collision off failed: {e}")


def promenade_walls():
    """Wall width and depth (cm, unscaled) of each out_promenade house archetype, read from its ARCH table with ast so
    the module is never run (it builds on import). The house mesh bounds are bigger than the walls: 60 cm eaves and the
    gutters each side, and front steps reaching 150 cm past the front wall."""
    try:
        with open(os.path.join(HERE, "out_promenade.py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ARCH" for t in node.targets):
                return {a[0]: (float(a[1]), float(a[2])) for a in ast.literal_eval(node.value)}
    except Exception as e:      # noqa: BLE001 - a missing or changed table only turns the in-place fallback off
        log(f"out_promenade.py ARCH table not read ({e}); no in-place fallback villas")
        return {}
    log("out_promenade.py has no ARCH table; no in-place fallback villas")
    return {}


def read_anchors(acts):
    """Every old house instance as an anchor: x, y, yaw, floor z, footprint and whether a promenade garden is round it."""
    out = []
    walls = promenade_walls()
    for a in acts:
        lab = a.get_actor_label()
        if lab.startswith("promx_house_"):
            kind = "house"
        elif lab.startswith(("promx_garage_", "promx_basement_")):
            kind = "annex"
        else:
            kind = "baycoast"
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if not comps:
            log(f"old house actor {lab}: no instanced mesh component, its instances are not read")
            continue
        for c in comps:
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            ex, ey = (bb.max.x - bb.min.x) / 2.0, (bb.max.y - bb.min.y) / 2.0
            ztop = bb.max.z
            # the promenade house's own walls (SM_Prom_House_<arch>[_hip][_plain]), centred on its origin
            m = re.match(r"SM_Prom_House_(a\d+)", sm.get_name()) if kind == "house" else None
            wall = walls.get(m.group(1)) if m else None
            if kind == "house" and wall is None:
                log(f"old house {lab}: wall footprint of mesh {sm.get_name()} unknown; no in-place fallback there")
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                sx, sy, sz = t.scale3d.x, t.scale3d.y, t.scale3d.z
                x, y, z = t.translation.x, t.translation.y, t.translation.z
                yaw = t.rotation.rotator().yaw
                if kind == "baycoast":
                    r = math.hypot(x, y) or 1.0
                    yaw = math.degrees(math.atan2(-x / r, y / r))      # front (-y) faces the tower / the bay
                    floor = z - 50.0 * sz + 120.0                     # tower_city_bay: cube centre = terrain + h/2 - 120
                else:
                    floor = z                                       # the promenade house mesh origin is its floor
                out.append({"x": x, "y": y, "z": z, "yaw": yaw, "w": 2.0 * ex * sx, "d": 2.0 * ey * sy,
                            "floor": floor, "garden": kind == "house", "kind": kind, "label": lab,
                            # top of the old house (its mesh is centred on its floor for the promenade houses), the
                            # height the in-place fallback villa must stay under
                            "top": z + ztop * sz if kind == "house" else None,
                            # its wall footprint (scaled), what the in-place fallback villa must stay inside
                            "wall_w": wall[0] * abs(sx) if wall else None,
                            "wall_d": wall[1] * abs(sy) if wall else None})
    return out


# ------------------------------------------------------------------ ground and clearance
def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def ring_ground(clear, x, y, rad0, rad1, n=12):
    """Ground z at n points on two rings round a plot (Clearance.ground skips the sky and the terrain-sized meshes)."""
    zs = []
    for r in (rad0, rad1):
        for i in range(n):
            th = 2.0 * math.pi * i / n + 0.37
            z = clear.ground(x + r * math.cos(th), y + r * math.sin(th))
            if z is not None:
                zs.append(z)
    return zs


def local_rect_clear(clear, x, y, yaw, lx0, lx1, ly0, ly1, z0, z1, what, n=3, margin=15.0):
    """The rotated local rectangle, split into n slices so each axis-aligned test is tight, all clear or False."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for i in range(n):
        ax0 = lx0 + (lx1 - lx0) * i / n
        ax1 = lx0 + (lx1 - lx0) * (i + 1) / n
        cx, cy = (ax0 + ax1) / 2.0, (ly0 + ly1) / 2.0
        wx, wy = x + ca * cx - sa * cy, y + sa * cx + ca * cy
        ex = (ax1 - ax0) / 2.0 * abs(ca) + (ly1 - ly0) / 2.0 * abs(sa)
        ey = (ax1 - ax0) / 2.0 * abs(sa) + (ly1 - ly0) / 2.0 * abs(ca)
        if not clear.is_clear(wx - ex, wx + ex, wy - ey, wy + ey, z0, z1, margin, what):
            return False
    return True


def local_rect_aabb(x, y, yaw, lx0, lx1, ly0, ly1):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            xs.append(x + ca * lx - sa * ly)
            ys.append(y + sa * lx + ca * ly)
    return min(xs), max(xs), min(ys), max(ys)


# a road, lane, drive, path or pavement under a sample point: by its actor label, component or mesh name.
ROAD_WORDS = re.compile(r"(?<![a-z])(road|street|lane|asphalt|drive|crosswalk|sidewalk|kerb|curb)", re.I)
# out_promenade lays every flat surface in ONE mesh (promx_ground_surfaces, SM_Prom_Ground, one material slot; the
# surface kind is only a part id in its uv): the lanes, drives and outer gate paths, and also each garden's lawn, bark
# mulch, forecourt, door apron and inner gate path. Its build_plot keeps that garden surface inside the plot round the
# house (house frame, front -y: x within the wall half width + 150 on the narrower side, y from -(half depth + 420) to
# half depth + 260) and lays the lanes and drives outside it, so a hit on the mesh counts as a road only outside every
# old promenade house's garden (see gardens_of).
PROM_GROUND = re.compile(r"ground_surfaces|prom_ground(?!_?banks)", re.I)


def gardens_of(anchors):
    """A test (x, y) -> True inside any old promenade house's garden rectangle (out_promenade's build_plot), each from
    the house's wall footprint, or from its mesh bounds less the 60 cm eaves when the archetype is unknown."""
    rects = []
    for a in anchors:
        if not a.get("garden"):
            continue
        hx = (a["wall_w"] / 2.0) if a.get("wall_w") else (a["w"] / 2.0 - 60.0)
        hy = (a["wall_d"] / 2.0) if a.get("wall_d") else (a["d"] / 2.0 - 60.0)
        yr = math.radians(a["yaw"])
        rects.append((a["x"], a["y"], math.cos(yr), math.sin(yr), hx + 150.0, -(hy + 420.0), hy + 260.0,
                      math.hypot(hx + 150.0, hy + 420.0)))

    def inside(x, y):
        for x0, y0, ca, sa, gx, gy0, gy1, reach in rects:
            dx, dy = x - x0, y - y0
            if abs(dx) > reach or abs(dy) > reach:
                continue
            lx, ly = ca * dx + sa * dy, -sa * dx + ca * dy
            if abs(lx) <= gx and gy0 <= ly <= gy1:
                return True
        return False
    return inside


def named_road(clear, x, y, z, garden=None):
    """True when the surface at x, y, z (Clearance.ground's height there) is named as a road, lane, drive or path. The
    promenade's ground mesh counts only outside garden (a test from gardens_of), where it is lanes, drives and
    paths."""
    try:
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z + 12.0),
                                                   unreal.Vector(x, y, z - 12.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        t = h.to_tuple() if h is not None else None
    except Exception:  # noqa: BLE001 - a failed look-up only means the surface stays unnamed
        return False
    if not t or not t[0]:
        return False
    names = []
    act = t[9] if len(t) > 9 else None
    comp = t[10] if len(t) > 10 else None
    if act is not None:
        names.append(act.get_actor_label())
    if comp is not None:
        names.append(comp.get_name())
        sm = getattr(comp, "static_mesh", None)
        if sm is not None:
            names.append(sm.get_name())
    text = " ".join(names)
    if PROM_GROUND.search(text):
        return not (garden is not None and garden(x, y))
    return bool(ROAD_WORDS.search(text))


def ground_kind(clear, x, y, roads="any", garden=None):
    """(z, kind) of what stands at x, y: kind "water" (the bay's water plane), "road", "ground", or "none" (no hit).
    roads: "any" counts every named road, lane, drive or gate path; "wide" only paving that also runs 120 cm out on all
    four sides (a 4.5 m lane, a turning head or a parking pad, not a 1.2 m gate path); "off" never looks. garden: see
    named_road."""
    z = clear.ground(x, y)
    if z is None:
        return None, "none"
    if abs(z - WZ) <= 3.0:
        return z, "water"
    if roads == "off" or not named_road(clear, x, y, z, garden):
        return z, "ground"
    if roads == "wide":
        for dx, dy in ((120.0, 0.0), (-120.0, 0.0), (0.0, 120.0), (0.0, -120.0)):
            zn = clear.ground(x + dx, y + dy)
            if zn is None or not named_road(clear, x + dx, y + dy, zn, garden):
                return z, "ground"
    return z, "road"


def rect_ground(clear, x, y, yaw, lx0, lx1, ly0, ly1, n=3, roads="any", garden=None):
    """Ground under an n x n grid on a rotated local rectangle: (heights, first bad kind or None)."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    zs = []
    for i in range(n):
        for j in range(n):
            lx = lx0 + (lx1 - lx0) * i / (n - 1)
            ly = ly0 + (ly1 - ly0) * j / (n - 1)
            z, kind = ground_kind(clear, x + ca * lx - sa * ly, y + sa * lx + ca * ly, roads, garden)
            if kind != "ground":
                return zs, kind
            zs.append(z)
    return zs, None


# ------------------------------------------------------------------ the villa
def build_villa(bt, clear, a, rng, stats, mats, garden=None):
    x, y, yaw = a["x"], a["y"], a["yaw"]
    F, base = a["floor"], a["base"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    here = f"{x:.0f},{y:.0f}"

    def w(lx, ly):
        return x + ca * lx - sa * ly, y + sa * lx + ca * ly

    def lbox(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        z0, z1 = sorted((z0, z1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, yaw,
                                    (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        stats[key] += 1

    def ground_ok(lx0, lx1, ly0, ly1, what, n=3, need=True, roads="any"):
        """Ground under a local rectangle: the traced heights, or None (logged) when a sample is the bay's water, a
        road (see ground_kind's roads), or (with need) has no ground at all."""
        zs, why = rect_ground(clear, x, y, yaw, lx0, lx1, ly0, ly1, n, roads, garden)
        if why == "none" and not need:
            why = None
        if why:
            stats["on_" + why] += 1
            log(f"skip {what} at {here}: {why} under it")
            return None
        return zs

    # --- footprint: a step bigger than the old house, shrunk until Clearance agrees and no sample is the bay's water
    # (roads are not looked for here: the old house's own front path starts at its steps, inside this footprint).
    # The box runs 60 cm out at the front (the upper floor's cantilever, slab and fins) and 55 cm out at the back (the
    # door canopy); Clearance adds its 15 cm margin.
    W0 = max(700.0, min(1300.0, a["w"] + 80.0))
    D0 = max(600.0, min(950.0, a["d"] + 60.0))
    # Each size is tried at two-storey height first, then single-storey (a tree canopy over the plot often blocks the
    # tall box only). The old house is hidden whatever happens, so a spot should not end up empty: if no size fits, the
    # villa is built single-storey inside the old house's own walls and under its own roof line, once Clearance agrees
    # that nothing round the old house (front-bed shrubs, planters) reaches into that volume.
    fit = None
    for sh in (0.0, 60.0, 120.0, 200.0, 300.0):
        w2, d2 = W0 - sh, D0 - sh * 0.7
        if w2 < 620.0 or d2 < 520.0:
            break
        if ground_ok(-w2 / 2.0 - 35.0, w2 / 2.0 + 35.0, -d2 / 2.0 - 60.0, d2 / 2.0 + 55.0,
                     f"villa footprint {w2:.0f} x {d2:.0f}", need=False, roads="off") is None:
            continue
        for top, tall in ((F + 1050.0, True), (F + 700.0, False)):
            if local_rect_clear(clear, x, y, yaw, -w2 / 2.0 - 20.0, w2 / 2.0 + 20.0, -d2 / 2.0 - 60.0, d2 / 2.0 + 55.0,
                                F - 150.0, top, f"villa at {here}" + ("" if tall else " (single storey)")):
                fit = (w2, d2, tall, False)
                break
        if fit:
            break
    if fit is None and a.get("top") is not None and a.get("wall_w"):
        # 70 cm under the old WALL footprint each way (not the mesh bounds: they add eaves, gutters and front steps), as
        # the plinth, slab and parapets stand up to 35 cm proud of the new walls. Clearance skips the hidden old house,
        # so the check only meets what stands round it (front-bed shrubs, planters); if that still blocks, skip.
        w2, d2 = min(a["wall_w"], 1300.0) - 70.0, min(a["wall_d"], 950.0) - 70.0
        if w2 >= 500.0 and d2 >= 450.0 and a["top"] >= F + 440.0:
            # up to F + 475: the single-storey coping tops out at F + 436 and the roof planter shrub at F + 472
            if local_rect_clear(clear, x, y, yaw, -w2 / 2.0 - 35.0, w2 / 2.0 + 35.0, -d2 / 2.0 - 35.0, d2 / 2.0 + 35.0,
                                F - 150.0, F + 475.0, f"villa at {here} (in place, single storey)"):
                fit = (w2, d2, False, True)
                stats["in_place"] += 1
                log(f"villa at {here}: no clear footprint round the plot; built single-storey inside the old "
                    f"house's own walls ({w2:.0f} x {d2:.0f}) and under its roof line ({a['top'] - F:.0f} cm)")
            else:
                stats["skipped"] += 1
                stats["in_place_blocked"] += 1
                log(f"skip villa at {here}: no clear footprint round the plot, and the in-place volume inside "
                    f"the old walls ({w2:.0f} x {d2:.0f}) is blocked too (old house hidden, spot left empty)")
                return False
    if fit is None:
        stats["skipped"] += 1
        log(f"skip villa at {here}: no clear footprint and no old house volume to build in (old house hidden, "
            f"spot left empty)")
        return False
    W, D, tall, in_place = fit
    hw, hd = W / 2.0, D / 2.0
    stats["villas"] += 1
    r = rng.random()
    two = tall and r < 0.64
    tower = two and hw >= 450.0 and rng.random() < 0.30
    stats["two_storey" if two else "one_storey"] += 1
    if tower:
        stats["tower"] += 1
    h1 = 330.0 if two else 350.0
    WALL, PIER = 22.0, 70.0
    # (lx0, lx1, ly0, ly1, z0, z1) boxes this villa takes; each is claimed on its own at the end
    if in_place:
        claims = [(-hw - 35.0, hw + 35.0, -hd - 35.0, hd + 35.0, base, F + 475.0)]
    else:
        claims = [(-hw - 35.0, hw + 35.0, -hd - 60.0, hd + 55.0, base, F + (1050.0 if tall else 700.0))]

    # --- tower: a stair core at the back left of some two-storey villas, rising past the roof
    tx0, tx1 = -hw + 60.0, -hw + 380.0
    ty0_, ty1_ = hd - 380.0, hd - 60.0

    def in_tower(axis, f, c0, c1):
        """True when a window on a face crosses the stair tower (the upper floor's left wall can run through it)."""
        if not tower:
            return False
        if axis == "x":
            return tx0 <= f <= tx1 and c0 < ty1_ and ty0_ < c1
        return ty0_ <= f <= ty1_ and c0 < tx1 and tx0 < c1

    # --- facade helpers -------------------------------------------------------------------------------------------
    def face_box(key, axis, f, sgn, a0, a1, n0, n1, z0, z1, mat, shadow=True):
        """A box on a wall face: along-face a0..a1, n0..n1 out from the face (outward positive), z0..z1."""
        p0, p1 = f + sgn * n0, f + sgn * n1
        if axis == "x":
            lbox(key, p0, p1, a0, a1, z0, z1, mat, shadow)
        else:
            lbox(key, a0, a1, p0, p1, z0, z1, mat, shadow)

    def window(axis, f, sgn, c, half, z0, z1, lit_p=0.25):
        """A punched window: glass 1.5 cm proud of the render, a black metal frame round it (and a centre mullion on a
        wide one), a light-grey sill under it. Lit warm at night on some."""
        if in_tower(axis, f, c - half - 12.0, c + half + 12.0):
            return
        rr = rng.random()
        gk, gm = (("win_warm", mats["warm"]) if rr < lit_p else ("win_glass", mats["glass"]))
        face_box(gk, axis, f, sgn, c - half, c + half, -3.0, 1.5, z0, z1, gm, False)
        face_box("frame", axis, f, sgn, c - half - 5.0, c + half + 5.0, -1.0, 4.0, z1, z1 + 5.0, mats["dark"])
        face_box("frame", axis, f, sgn, c - half - 5.0, c + half + 5.0, -1.0, 4.0, z0 - 5.0, z0, mats["dark"])
        face_box("frame", axis, f, sgn, c - half - 5.0, c - half, -1.0, 4.0, z0, z1, mats["dark"])
        face_box("frame", axis, f, sgn, c + half, c + half + 5.0, -1.0, 4.0, z0, z1, mats["dark"])
        if half >= 75.0:
            face_box("frame", axis, f, sgn, c - 2.5, c + 2.5, -1.0, 3.5, z0, z1, mats["dark"])
        face_box("sill", axis, f, sgn, c - half - 10.0, c + half + 10.0, -1.0, 7.0, z0 - 9.0, z0 - 5.0, mats["grey"])
        stats["windows"] += 1

    def window_row(axis, f, sgn, a0, a1, half, z0, z1, avoid=(), lit_p=0.25):
        """Windows evenly along a face from a0 to a1 (about 2.8 m apart), none within 130 cm of an avoided centre."""
        span = a1 - a0
        n = max(1, int(span // 280.0))
        for k in range(n):
            c = a0 + span * (k + 0.5) / n
            if any(abs(c - v) < 130.0 + half for v in avoid):
                continue
            window(axis, f, sgn, c, half, z0, z1, lit_p)

    def curtain(x0, x1, yf, z0, z1, lit_p, top, fins=False):
        """Bays of dark (or lit) glass 2 cm behind the wall face, black metal mullions in front, a transom, a sill rail
        and a head rail up to the slab (top). With fins, white brise-soleil fins at each inner mullion, out to the
        slab edge."""
        span = x1 - x0
        n = max(2, int(round(span / 175.0)))
        bw = span / n
        for k in range(n):
            bx0, bx1 = x0 + k * bw + 6.0, x0 + (k + 1) * bw - 6.0
            rr = rng.random()
            if rr < lit_p:
                lbox("win_warm", bx0, bx1, yf + 2.0, yf + 8.0, z0, z1, mats["warm"], False)
            elif rr < lit_p + 0.12:
                lbox("win_blue", bx0, bx1, yf + 2.0, yf + 8.0, z0, z1, mats["glass2"], False)
            else:
                lbox("win_glass", bx0, bx1, yf + 2.0, yf + 8.0, z0, z1, mats["glass"], False)
        for k in range(0, n + 1):
            mx = x0 + k * bw
            lbox("frame", mx - 5.0, mx + 5.0, yf - 4.0, yf + 2.0, z0, z1, mats["dark"])
            if fins and 0 < k < n:
                lbox("fin", mx - 4.0, mx + 4.0, yf - 22.0, yf - 4.0, z0, top, mats["white"])
        zm = z0 + (z1 - z0) * 0.54
        lbox("frame", x0, x1, yf - 3.0, yf + 1.0, zm, zm + 8.0, mats["dark"])
        lbox("frame", x0, x1, yf - 3.0, yf + 1.0, z0, z0 + 8.0, mats["dark"])
        lbox("frame", x0, x1, yf - 3.0, yf + 1.0, z1, top, mats["dark"])

    def parapet_ring(x0, x1, y0, y1, z0, h):
        """A white parapet h tall round x0..x1, y0..y1 (12 cm walls, outer faces on the rectangle), each with a brushed
        steel coping 2 cm over both faces. The side copings butt the front and back ones (no overlap)."""
        for (px0, px1, py0, py1, side) in ((x0, x1, y0, y0 + 12.0, False), (x0, x1, y1 - 12.0, y1, False),
                                           (x0, x0 + 12.0, y0 + 12.0, y1 - 12.0, True),
                                           (x1 - 12.0, x1, y0 + 12.0, y1 - 12.0, True)):
            lbox("parapet", px0, px1, py0, py1, z0, z0 + h, mats["white"])
            if side:
                lbox("coping", px0 - 2.0, px1 + 2.0, py0 + 2.0, py1 - 2.0, z0 + h, z0 + h + 4.0, mats["steel"])
            else:
                lbox("coping", px0 - 2.0, px1 + 2.0, py0 - 2.0, py1 + 2.0, z0 + h, z0 + h + 4.0, mats["steel"])

    def rail_run(axis, a0, a1, f, zb):
        """A frameless glass balustrade 106 cm tall on a line (axis "x": along local x at y = f; "y": along local y at
        x = f): a black base shoe, the glass, a slim black handrail."""
        def rb(key, n0, n1, z0, z1, mat, shadow=True):
            if axis == "x":
                lbox(key, a0, a1, f + n0, f + n1, z0, z1, mat, shadow)
            else:
                lbox(key, f + n0, f + n1, a0, a1, z0, z1, mat, shadow)
        rb("rail_shoe", -4.0, 4.0, zb, zb + 8.0, mats["dark"])
        rb("rail_glass", -1.2, 1.2, zb + 8.0, zb + 102.0, mats["rail"], False)
        rb("rail_top", -3.0, 3.0, zb + 102.0, zb + 106.0, mats["dark"])
        stats["rail_runs"] += 1

    def skylight(x0, x1, y0, y1, zb):
        lbox("sky_curb", x0 - 6.0, x1 + 6.0, y0 - 6.0, y1 + 6.0, zb, zb + 18.0, mats["dark"])
        lbox("sky_glass", x0, x1, y0, y1, zb + 18.0, zb + 26.0, mats["glass"], False)

    # --- plinth: stone, from under the ground up to the floor
    lbox("plinth", -hw - 35, hw + 35, -hd - 35, hd + 35, base, F + 15.0, mats["stone"])

    # --- ground floor: back and side walls, front piers, curtain wall between
    lbox("wall_white", -hw, hw, hd - WALL, hd, F, F + h1, mats["white"])
    lbox("wall_white", -hw, -hw + WALL, -hd, hd - WALL, F, F + h1, mats["white"])
    lbox("wall_white", hw - WALL, hw, -hd, hd - WALL, F, F + h1, mats["white"])
    lbox("wall_white", -hw, -hw + PIER, -hd, -hd + WALL, F, F + h1, mats["white"])
    lbox("wall_white", hw - PIER, hw, -hd, -hd + WALL, F, F + h1, mats["white"])
    lbox("int_dark", -hw + PIER, hw - PIER, -hd + 8.0, -hd + 130.0, F + 2.0, F + h1 - 2.0, mats["intdark"])
    # the curtain wall starts on the plinth top (F + 15), so its sill rail shows
    curtain(-hw + PIER, hw - PIER, -hd, F + 15.0, F + h1 - 6.0, 0.18, F + h1)
    zslab = F + h1
    lbox("slab", -hw - 20, hw + 20, -hd - 20, hd + 20, zslab, zslab + 30.0, mats["grey"])
    # warm uplights at the foot of the two front piers
    for px in (-hw + PIER / 2.0, hw - PIER / 2.0):
        lbox("light_warm", px - 7.0, px + 7.0, -hd - 30.0, -hd - 16.0, F + 15.0, F + 21.0, mats["warm"], False)

    # side windows (two a floor, 1.1 m x 2.1 m), back windows and the back door, so no face is a blank wall
    for sgn in (-1.0, 1.0):
        for k in (0.3, 0.7):
            window("x", sgn * hw, sgn, -hd + 80.0 + (2.0 * hd - 160.0) * k, 55.0, F + 90.0, F + h1 - 50.0)
    door_c = hw - 190.0
    window_row("y", hd, 1.0, -hw + 60.0, hw - 60.0, 60.0, F + 95.0, F + h1 - 45.0, avoid=(door_c,))
    face_box("door", "y", hd, 1.0, door_c - 50.0, door_c + 50.0, -2.0, 2.5, F + 15.0, F + 250.0, mats["dark"])
    face_box("frame", "y", hd, 1.0, door_c - 56.0, door_c + 56.0, -1.0, 4.0, F + 250.0, F + 256.0, mats["dark"])
    face_box("frame", "y", hd, 1.0, door_c - 56.0, door_c - 50.0, -1.0, 4.0, F + 15.0, F + 250.0, mats["dark"])
    face_box("frame", "y", hd, 1.0, door_c + 50.0, door_c + 56.0, -1.0, 4.0, F + 15.0, F + 250.0, mats["dark"])
    face_box("light_warm", "y", hd, 1.0, door_c + 76.0, door_c + 88.0, 0.0, 9.0, F + 195.0, F + 225.0,
             mats["warm"], False)
    if not in_place:
        # a flat white door canopy, 55 cm deep, with a downlight in its soffit
        face_box("canopy", "y", hd, 1.0, door_c - 110.0, door_c + 110.0, 0.0, 55.0, F + 270.0, F + 290.0, mats["white"])
        face_box("light_warm", "y", hd, 1.0, door_c - 8.0, door_c + 8.0, 22.0, 38.0, F + 269.0, F + 271.0,
                 mats["warm"], False)
    stats["doors"] += 1

    if two:
        zt = zslab + 30.0
        h2 = 300.0
        off = rng.choice((-60.0, 0.0, 60.0))
        ux0, ux1 = max(-hw, -hw + 40.0 + off), min(hw, hw - 5.0 + off)
        uy0, uy1 = -hd - rng.choice((14.0, 22.0, 30.0)), hd - 5.0
        umat, ukey = (mats["white"], "wall_white") if rng.random() < 0.80 else (mats["grey"], "wall_grey")
        fins = rng.random() < 0.35
        # the cantilevered part of the upper floor gets its own floor slab, flush with the lower slab band and 2 cm
        # proud of the curtain wall's frames, so the upper glass never hangs past the slab edge
        if uy0 - 6.0 < -hd - 20.0:
            lbox("slab", ux0, ux1, uy0 - 6.0, -hd - 20.0, zslab, zt, mats["grey"])
        lbox(ukey, ux0, ux1, uy1 - WALL, uy1, zt, zt + h2, umat)
        lbox(ukey, ux0, ux0 + WALL, uy0, uy1 - WALL, zt, zt + h2, umat)
        lbox(ukey, ux1 - WALL, ux1, uy0, uy1 - WALL, zt, zt + h2, umat)
        lbox(ukey, ux0, ux0 + 55.0, uy0, uy0 + WALL, zt, zt + h2, umat)
        lbox(ukey, ux1 - 55.0, ux1, uy0, uy0 + WALL, zt, zt + h2, umat)
        for sgn, xf in ((-1.0, ux0), (1.0, ux1)):
            for k in (0.3, 0.7):
                window("x", xf, sgn, uy0 + 80.0 + (uy1 - uy0 - 160.0) * k, 55.0, zt + 80.0, zt + h2 - 40.0)
        window_row("y", uy1, 1.0, ux0 + 60.0, ux1 - 60.0, 60.0, zt + 80.0, zt + h2 - 40.0)
        lbox("int_dark", ux0 + 55.0, ux1 - 55.0, uy0 + 8.0, uy0 + 120.0, zt, zt + h2 - 2.0, mats["intdark"])
        zr = zt + h2
        curtain(ux0 + 55.0, ux1 - 55.0, uy0, zt, zr - 6.0, 0.22, zr, fins)
        if fins:
            stats["fins_villas"] += 1
        lbox("slab", ux0 - 22.0, ux1 + 22.0, uy0 - 22.0, uy1 + 22.0, zr, zr + 30.0, mats["grey"])
        zp = zr + 30.0
        parapet_ring(ux0 - 22.0, ux1 + 22.0, uy0 - 22.0, uy1 + 22.0, zp, 52.0)
        lbox("roof_deck", ux0 - 8.0, ux1 + 8.0, uy0 - 8.0, uy1 + 8.0, zp, zp + 2.0, mats["roof"])
        # roof plant behind a steel louvre screen, a skylight over the stair and a slim flue
        lbox("roof_plant", ux1 - 280.0, ux1 - 60.0, uy1 - 260.0, uy1 - 60.0, zp + 2.0, zp + 132.0, mats["steel"])
        lbox("roof_cap", ux1 - 290.0, ux1 - 50.0, uy1 - 270.0, uy1 - 50.0, zp + 132.0, zp + 142.0, mats["dark"])
        for k in range(1, 5):
            zl = zp + 2.0 + k * 26.0
            lbox("louvre", ux1 - 276.0, ux1 - 64.0, uy1 - 263.0, uy1 - 258.0, zl, zl + 5.0, mats["dark"])
            lbox("louvre", ux1 - 276.0, ux1 - 64.0, uy1 - 62.0, uy1 - 57.0, zl, zl + 5.0, mats["dark"])
        skylight(ux1 - 300.0, ux1 - 160.0, uy0 + 80.0, uy0 + 200.0, zp + 2.0)
        lbox("flue", ux1 - 340.0, ux1 - 316.0, uy1 - 90.0, uy1 - 66.0, zp + 2.0, zp + 190.0, mats["steel"])
        lbox("roof_cap", ux1 - 346.0, ux1 - 310.0, uy1 - 96.0, uy1 - 60.0, zp + 190.0, zp + 196.0, mats["dark"])

        # the lower roof the upper floor leaves open at either side: a deck with a glass balustrade where it is wide
        # enough to walk on (80 cm+), else a low parapet so the roof edge reads finished
        def lower_strip(sx0, sx1, outer_x):
            wdt = sx1 - sx0
            if wdt < 30.0:
                return
            y0, y1 = -hd - 20.0, hd + 20.0
            if wdt >= 80.0:
                stats["balconies"] += 1
                # the deck runs flush to the slab edge (so the balustrade shoe stands on it) and stops 0.5 cm short
                # of the upper wall
                inner = sx1 - 0.5 if outer_x < 0 else sx0 + 0.5
                lbox("deck", outer_x, inner, y0, y1, zt, zt + 3.0, mats["pave"])
                ox = outer_x + 8.0 if outer_x < 0 else outer_x - 8.0
                rail_run("y", y0 + 8.0, y1 - 8.0, ox, zt + 3.0)
                a0, a1 = (outer_x + 12.0, sx1) if outer_x < 0 else (sx0, outer_x - 12.0)
                rail_run("x", a0, a1, y0 + 8.0, zt + 3.0)
                rail_run("x", a0, a1, y1 - 8.0, zt + 3.0)
            else:
                stats["lower_parapets"] += 1
                px0, px1 = (outer_x, outer_x + 12.0) if outer_x < 0 else (outer_x - 12.0, outer_x)
                lbox("parapet", px0, px1, y0, y1, zt, zt + 40.0, mats["white"])
                lbox("coping", px0 - 2.0, px1 + 2.0, y0 - 2.0, y1 + 2.0, zt + 40.0, zt + 44.0, mats["steel"])
                a0, a1 = (outer_x + 12.0, sx1) if outer_x < 0 else (sx0, outer_x - 12.0)
                for yy0, yy1 in ((y0, y0 + 12.0), (y1 - 12.0, y1)):
                    lbox("parapet", a0, a1, yy0, yy1, zt, zt + 40.0, mats["white"])
                    ca0, ca1 = (a0 + 2.0, a1) if outer_x < 0 else (a0, a1 - 2.0)
                    lbox("coping", ca0, ca1, yy0 - 2.0, yy1 + 2.0, zt + 40.0, zt + 44.0, mats["steel"])

        lower_strip(-hw - 20.0, ux0, -hw - 20.0)
        lower_strip(ux1, hw + 20.0, hw + 20.0)
        if tower:
            ztt = zp + 52.0
            lbox("wall_white", tx0, tx1, ty0_, ty1_, F + 10.0, ztt + 240.0, mats["white"])
            lbox("win_glass", tx0 + 40.0, tx1 - 40.0, ty0_ - 4.0, ty0_ + 2.0, ztt + 60.0, ztt + 200.0, mats["glass"],
                 False)
            lbox("roof_cap", tx0 - 10.0, tx1 + 10.0, ty0_ - 10.0, ty1_ + 10.0, ztt + 240.0, ztt + 252.0, mats["dark"])
    else:
        zp = zslab + 30.0
        # flush with the slab's edges (the parapet used to hang 2 cm past them); the deck stops 2 cm inside it
        parapet_ring(-hw - 20.0, hw + 20.0, -hd - 20.0, hd + 20.0, zp, 52.0)
        lbox("roof_deck", -hw - 6.0, hw + 6.0, -hd - 6.0, hd + 6.0, zp, zp + 2.0, mats["roof"])
        # pergola on the roof terrace (never on an in-place villa: it would rise past the volume checked under the old
        # roof line)
        for px in (() if in_place else (-hw + 150.0, hw - 150.0)):
            for py in (hd - 500.0, hd - 150.0):
                lbox("pergola", px - 8.0, px + 8.0, py - 8.0, py + 8.0, zp + 2.0, zp + 232.0, mats["dark"])
        for px in (() if in_place else (-hw + 150.0, hw - 150.0)):
            # a beam along each post line carries the slats between the end posts
            lbox("pergola", px - 8.0, px + 8.0, hd - 508.0, hd - 142.0, zp + 220.0, zp + 232.0, mats["dark"])
        for i in (() if in_place else range(6)):
            py = hd - 500.0 + i * 70.0
            lbox("pergola", -hw + 130.0, hw - 130.0, py - 4.0, py + 4.0, zp + 232.0, zp + 244.0, mats["dark"])
        lbox("wall_white", -hw + 100.0, -hw + 280.0, -hd + 100.0, -hd + 190.0, zp + 2.0, zp + 52.0, mats["white"])
        lbox("planter_shrub", -hw + 108.0, -hw + 272.0, -hd + 108.0, -hd + 182.0, zp + 52.0, zp + 92.0, mats["shrub"])
        # between the right pergola post line (x hw - 158..hw - 142) and the parapet, clear of the posts at any depth
        skylight(hw - 135.0, hw - 35.0, -hd + 80.0, -hd + 240.0, zp + 2.0)
        # a deep flat canopy over the glass front at door-head height, downlights in its soffit
        cz0, cz1 = F + h1 - 80.0, F + h1 - 58.0
        if local_rect_clear(clear, x, y, yaw, -hw - 10.0, hw + 10.0, -hd - 140.0, -hd - 5.0, cz0 - 20.0, cz1 + 10.0,
                            f"front canopy at {here}", n=2, margin=10.0):
            stats["canopies"] += 1
            claims.append((-hw - 10.0, hw + 10.0, -hd - 140.0, -hd - 5.0, cz0 - 20.0, cz1 + 10.0))
            lbox("canopy", -hw - 10.0, hw + 10.0, -hd - 135.0, -hd - 5.0, cz0, cz1, mats["white"])
            nl = max(2, int((2.0 * hw) // 220.0))
            for k in range(nl):
                lx = -hw + 2.0 * hw * (k + 0.5) / nl
                lbox("light_warm", lx - 8.0, lx + 8.0, -hd - 78.0, -hd - 62.0, cz0 - 1.0, cz0 + 1.0,
                     mats["warm"], False)

    # --- seaward terrace on a white podium, a recessed pool and glass balustrades (only where Clearance says the plot
    # has room and the ground under it is neither water nor a road)
    T = 420.0
    ty0, ty1 = -hd - T, -hd
    tF = F - 20.0
    stats["terrace_tried"] += 1
    terr = local_rect_clear(clear, x, y, yaw, -hw, hw, ty0, ty1, base, F + 140.0, f"terrace at {here}")
    # a terrace may cover the old house's gate path (it led to the old front door), never the lane or a parking pad
    tzs = ground_ok(-hw, hw, ty0, ty1, "terrace", roads="wide") if terr else None
    # Nothing here digs the terrain or hides out_promenade's garden surface, so every top this terrace shows must clear
    # the ground under it: the paving by 3 cm, and the recessed pool's water (9 cm under the paving) by 2 cm over a
    # finer grid on the basin. The terrace may rise from F-20 up to F+10 (5 cm under the plinth's top at F+15, so the
    # two tops never share a plane) for that; past it the pool is left out, and past it for the paving the terrace is.
    # out_promenade fills its garden towards the old floor, so on its plots the terrace mostly ends up near F.
    if terr and tzs and max(tzs) + 3.0 > tF:
        if max(tzs) + 3.0 > F + TERRACE_TOP_MAX:
            stats["terrace_ground_high"] += 1
            log(f"skip terrace at {here}: ground under it reaches z {max(tzs):.0f}, too high for paving at most "
                f"{TERRACE_TOP_MAX:.0f} cm over the floor (z {F:.0f})")
            tzs = None
        else:
            tF = max(tzs) + 3.0
            stats["terrace_raised"] += 1
    pw = min(2.0 * hw - 240.0, 520.0)
    px0, px1 = -pw / 2.0, pw / 2.0
    py0 = ty0 + 100.0
    py1 = py0 + min(250.0, T - 170.0)
    if terr and tzs and pw >= 260.0:
        # the basin's ground, sampled 4 x 4 from coping edge to coping edge (no road or need test: done above)
        bzs = ground_ok(px0 - 25.0, px1 + 25.0, py0 - 25.0, py1 + 25.0, "pool basin", n=4, need=False,
                        roads="off") or []
        bz = max(bzs or tzs)
        if bz + 11.0 > tF:
            if bz + 11.0 <= F + TERRACE_TOP_MAX:
                tF = bz + 11.0
                stats["pool_raised"] += 1
            else:
                pw = 0.0
                stats["pool_ground_high"] += 1
                log(f"no pool at {here}: ground under the basin reaches z {bz:.0f}, above where the recessed water "
                    f"could stand (at most z {F + TERRACE_TOP_MAX - 9.0:.0f}); plain terrace")
    if terr and tzs:
        stats["terrace_built"] += 1
        tbase = min(base - 10.0, min(tzs) - 60.0)     # 10 cm under the plinth's bottom, so the two never share a face
        claims.append((-hw, hw, ty0 - 20.0, ty1, tbase, F + 140.0))
        if pw >= 260.0:
            stats["pools"] += 1
            lbox("terrace_wall", -hw, hw, ty0, ty1, tbase, tF - 150.0, mats["white"])
            # four slabs round the pool hole (podium below, paving on top)
            for rx0, rx1, ry0, ry1 in ((-hw, hw, ty0, py0), (-hw, hw, py1, ty1),
                                       (-hw, px0, py0, py1), (px1, hw, py0, py1)):
                lbox("terrace_wall", rx0, rx1, ry0, ry1, tF - 150.0, tF - 25.0, mats["white"])
                lbox("terrace", rx0, rx1, ry0, ry1, tF - 25.0, tF, mats["pave"])
            # the basin: a tiled floor and lining, the water 9 cm under the terrace, a 30 cm white coping
            lbox("pool_tile", px0, px1, py0, py1, tF - 150.0, tF - 128.0, mats["grey"])
            lbox("pool_tile", px0, px0 + 3.0, py0, py1, tF - 128.0, tF - 2.0, mats["grey"])
            lbox("pool_tile", px1 - 3.0, px1, py0, py1, tF - 128.0, tF - 2.0, mats["grey"])
            lbox("pool_tile", px0 + 3.0, px1 - 3.0, py0, py0 + 3.0, tF - 128.0, tF - 2.0, mats["grey"])
            lbox("pool_tile", px0 + 3.0, px1 - 3.0, py1 - 3.0, py1, tF - 128.0, tF - 2.0, mats["grey"])
            lbox("pool_water", px0 + 3.0, px1 - 3.0, py0 + 3.0, py1 - 3.0, tF - 128.0, tF - 9.0, mats["water"], False)
            for cx0, cx1, cy0, cy1 in ((px0 - 25.0, px1 + 25.0, py0 - 25.0, py0 + 5.0),
                                       (px0 - 25.0, px1 + 25.0, py1 - 5.0, py1 + 25.0),
                                       (px0 - 25.0, px0 + 5.0, py0 + 5.0, py1 - 5.0),
                                       (px1 - 5.0, px1 + 25.0, py0 + 5.0, py1 - 5.0)):
                lbox("pool_cope", cx0, cx1, cy0, cy1, tF - 2.0, tF + 4.0, mats["white"])
        else:
            lbox("terrace_wall", -hw, hw, ty0, ty1, tbase, tF - 25.0, mats["white"])
            lbox("terrace", -hw, hw, ty0, ty1, tF - 25.0, tF, mats["pave"])
        rail_run("x", -hw, hw, ty0 + 4.0, tF)
        rail_run("y", ty0 + 8.0, ty1 - 40.0, -hw + 4.0, tF)
        rail_run("y", ty0 + 8.0, ty1 - 40.0, hw - 4.0, tF)
    else:
        terr = False
        stats["terrace_skipped"] += 1

    # --- garden walls on plots with no promenade garden: a front wall with returns back along both sides
    if not a["garden"]:
        gy = (ty0 - 230.0) if terr else (-hd - 230.0)
        gzs = None
        if local_rect_clear(clear, x, y, yaw, -hw - 175.0, hw + 175.0, gy - 25.0, gy + 25.0, base, F + 70.0,
                            f"garden wall at {here}"):
            gzs = ground_ok(-hw - 170.0, hw + 170.0, gy - 22.0, gy + 22.0, "garden wall", n=5)
        if gzs:
            stats["garden_wall_built"] += 1
            gbase = min(base, min(gzs) - 60.0)
            claims.append((-hw - 175.0, hw + 175.0, gy - 25.0, gy + 25.0, gbase, F + 70.0))
            lbox("garden_wall", -hw - 160.0, hw + 160.0, gy - 15.0, gy + 15.0, gbase, F + 55.0, mats["white"])
            lbox("garden_cap", -hw - 167.0, hw + 167.0, gy - 22.0, gy + 22.0, F + 55.0, F + 65.0, mats["dark"])
            for sgn in (-1.0, 1.0):
                # flush with the front wall's ends, so the corner is closed
                xw = sgn * (hw + 145.0)
                rx0, rx1 = xw - 15.0, xw + 15.0
                if not local_rect_clear(clear, x, y, yaw, rx0 - 10.0, rx1 + 10.0, gy + 25.0, hd + 25.0, base, F + 70.0,
                                        f"garden side wall at {here}"):
                    stats["garden_side_skipped"] += 1
                    continue
                szs = ground_ok(rx0, rx1, gy + 22.0, hd, "garden side wall", n=4)
                if not szs:
                    stats["garden_side_skipped"] += 1
                    continue
                stats["garden_side_built"] += 1
                sbase = min(base, min(szs) - 60.0)
                claims.append((rx0 - 10.0, rx1 + 10.0, gy + 22.0, hd + 25.0, sbase, F + 70.0))
                lbox("garden_wall", rx0, rx1, gy + 15.0, hd, sbase, F + 55.0, mats["white"])
                lbox("garden_cap", rx0 - 7.0, rx1 + 7.0, gy + 22.0, hd + 7.0, F + 55.0, F + 65.0, mats["dark"])
        else:
            stats["garden_wall_skipped"] += 1

    # --- claim this villa's boxes, each on its own, so the next villa never lands on them
    for lx0, lx1, ly0, ly1, z0, z1 in claims:
        bx0, bx1, by0, by1 = local_rect_aabb(x, y, yaw, lx0, lx1, ly0, ly1)
        clear.claim(bx0, bx1, by0, by1, z0, z1)
    return True


# ------------------------------------------------------------------ run
def load_materials():
    out = {}
    for k, path in MATS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise CoastError(f"material missing: {path} (expected under unreal/Content)")
        out[k] = m
    return out


def run():
    # everything that can stop the run comes before the destroy, so a failed run leaves the last good build standing
    mats = load_materials()
    log(f"materials: {len(mats)} loaded from /Game")
    src = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(HIDE_PREFIXES)]
    if not src:
        raise CoastError("no old coast house actors found (promx_house_*, promx_garage_*, promx_basement_*, "
                         "bay_coast_coast_house_*): run tower_city_bay.py and out_promenade.py first")
    anchors = read_anchors(src)
    garden = gardens_of(anchors)     # out_promenade's ground mesh is lawn inside these, a lane, drive or path outside
    log(f"old coast houses: {len(src)} actors, {len(anchors)} instances read")
    if not anchors:
        raise CoastError("the old coast house actors have no read-able instances (nothing to build on)")

    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"destroyed {len(mine)} earlier {P}* actors")
    for a in src:
        hide_actor(a)
    log("hidden (not destroyed): " + ", ".join(sorted(a.get_actor_label() for a in src)))

    # Clearance skips the hidden old houses. allow_water: the far coast is dry land inside the bay water plane's
    # coarse plan rectangle; the dry-land check below (ground over the water line) is what keeps us out of the water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    anchors.sort(key=lambda a: (0 if a["kind"] == "house" else (1 if a["kind"] == "annex" else 2),
                                a["label"], a["x"], a["y"]))
    taken = []
    stats = collections.defaultdict(int)
    bt = Batch()
    in_city = close = low = noground = 0
    for a in anchors:
        x, y = a["x"], a["y"]
        if CITY_BOX[0] <= x <= CITY_BOX[1] and CITY_BOX[2] <= y <= CITY_BOX[3]:
            in_city += 1
            continue
        if any(math.hypot(x - kx, y - ky) < MIN_SPACING for kx, ky in taken):
            close += 1
            continue
        taken.append((x, y))
        rad0 = math.hypot(a["w"], a["d"]) / 2.0 + 250.0
        zs = ring_ground(clear, x, y, rad0, rad0 + 350.0)
        if not zs:
            noground += 1
            log(f"skip villa at {x:.0f},{y:.0f}: no ground traced round the plot")
            continue
        # a ring point past the shore lands on the bay's water plane (z -3750): that is the water, not the plot's ground
        dry = [z for z in zs if abs(z - WZ) > 3.0]
        if len(dry) < len(zs) / 2.0:
            low += 1
            log(f"skip villa at {x:.0f},{y:.0f}: {len(zs) - len(dry)} of {len(zs)} ground samples round it are water")
            continue
        zs = sorted(dry)
        zmin = zs[0]
        # samples that hit a hedge, wall or hidden roof sit well above the terrain: keep the ground band round the low
        near = [z for z in zs if z <= zmin + 500.0] or zs
        zmed = median(near)
        if zmin < WZ + DRY_MARGIN:
            low += 1
            log(f"skip villa at {x:.0f},{y:.0f}: ground {zmin:.0f} is not over the water line {WZ:.0f}")
            continue
        a["zmin"] = zmin
        if a["kind"] == "annex":
            a["floor"] = zmed                  # a garage / basement origin is not a house floor: use the ground
        if abs(a["floor"] - zmed) > 700.0:
            log(f"villa at {x:.0f},{y:.0f}: floor {a['floor']:.0f} vs traced ground {zmed:.0f} (kept the source height)")
        a["base"] = min(zmin, a["floor"]) - 350.0
        rng = random.Random((int(round(x)) * 73856093 ^ int(round(y)) * 19349663) & 0x7FFFFFFF)
        build_villa(bt, clear, a, rng, stats, mats, garden)

    k, n = bt.flush()
    log(f"built {n} instanced pieces in {k} {P}* ISM actors")
    log(f"anchors: {len(anchors)} read; {stats['villas']} villas built ({stats['two_storey']} two-storey, "
        f"{stats['one_storey']} one-storey, {stats['tower']} with a tower, {stats['in_place']} of them in place in the old house's own volume); "
        f"{stats['skipped']} skipped (old house hidden, spot left empty; {stats['in_place_blocked']} of them because "
        f"even the in-place volume was blocked); "
        f"{in_city} inside the city grid; {close} within {MIN_SPACING:.0f} cm of another; {low} under the water line; "
        f"{noground} with no ground")
    log(f"terraces: {stats['terrace_built']} of {stats['terrace_tried']} tried ({stats['terrace_skipped']} skipped); "
        f"{stats['pools']} pools; raised for the ground: {stats['terrace_raised']} terraces, {stats['pool_raised']} pools; "
        f"ground too high: {stats['terrace_ground_high']} terraces, {stats['pool_ground_high']} pools; "
        f"{stats['garden_wall_built']} garden walls ({stats['garden_wall_skipped']} skipped), "
        f"{stats['garden_side_built']} garden side walls ({stats['garden_side_skipped']} skipped)")
    log(f"details: {stats['windows']} framed windows, {stats['doors']} back doors, {stats['canopies']} front canopies, "
        f"{stats['balconies']} first-floor decks, {stats['lower_parapets']} low parapets, {stats['fins_villas']} villas "
        f"with fins, {stats['rail_runs']} balustrade runs")
    log(f"ground checks that turned a piece away: {stats['on_road']} road, lane or path; {stats['on_water']} water; "
        f"{stats['on_none']} no ground")
    log("pieces: " + ", ".join(f"{k_}={stats[k_]}" for k_ in sorted(stats) if stats[k_] and k_ not in SUMMARY_KEYS))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("MCPCOAST " + " | ".join(L))
else:
    unreal.log("MCPCOAST " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"MCPCOAST could not write {LOG}: {e}")
