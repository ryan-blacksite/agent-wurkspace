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
  * a stone plinth down to the traced ground, a white-render two-storey block with cantilevered upper floor, or a
    single-storey villa with a roof terrace, pergola and roof planter (some two-storey ones get a stair tower);
  * full-height dark-glass curtain walls with white mullions and a transom, warm lit windows and a few blue-glass
    ones, a light-grey slab band between floors;
  * a flat parapet roof with dark deck, roof plant and cap;
  * a seaward terrace on a podium wall, glass balustrade with dark posts, and an infinity pool with white coping
    where the plot has room; a white garden wall with a dark coping on plots that have no promenade garden.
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
- Look: white render, light grey slab bands, a grey stone plinth, dark glass, black metal, warm lit glass, pool blue.
  No browns. Plain render, not the bay's office facade instances (they print an office window grid on every face).
- Ground samples that land on the bay's water plane count as water, not ground; a plot with water on most sides is
  skipped.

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
    "roof": "/Game/City/Rooftops/M_Roof_DarkMetal",
    "shrub": "/Game/City/Plazas/M_PLZ_Shrub",
}

L = []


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
    """Queues instances by part (mesh + material) and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, mat, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat, ts, shadow)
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


# ------------------------------------------------------------------ the villa
def build_villa(bt, clear, a, rng, stats, mats):
    x, y, yaw = a["x"], a["y"], a["yaw"]
    F, base = a["floor"], a["base"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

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

    # --- footprint: a step bigger than the old house, shrunk until Clearance agrees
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
        for top, tall in ((F + 1050.0, True), (F + 700.0, False)):
            if local_rect_clear(clear, x, y, yaw, -w2 / 2.0 - 20.0, w2 / 2.0 + 20.0, -d2 / 2.0 - 30.0, d2 / 2.0 + 30.0,
                                F - 150.0, top, f"villa at {x:.0f},{y:.0f}" + ("" if tall else " (single storey)")):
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
            # up to F + 475: the single-storey parapet tops out at F + 432 and the roof planter shrub at F + 472
            if local_rect_clear(clear, x, y, yaw, -w2 / 2.0 - 35.0, w2 / 2.0 + 35.0, -d2 / 2.0 - 35.0, d2 / 2.0 + 35.0,
                                F - 150.0, F + 475.0, f"villa at {x:.0f},{y:.0f} (in place, single storey)"):
                fit = (w2, d2, False, True)
                stats["in_place"] += 1
                log(f"villa at {x:.0f},{y:.0f}: no clear footprint round the plot; built single-storey inside the old "
                    f"house's own walls ({w2:.0f} x {d2:.0f}) and under its roof line ({a['top'] - F:.0f} cm)")
            else:
                stats["skipped"] += 1
                stats["in_place_blocked"] += 1
                log(f"skip villa at {x:.0f},{y:.0f}: no clear footprint round the plot, and the in-place volume inside "
                    f"the old walls ({w2:.0f} x {d2:.0f}) is blocked too (old house hidden, spot left empty)")
                return False
    if fit is None:
        stats["skipped"] += 1
        log(f"skip villa at {x:.0f},{y:.0f}: no clear footprint and no old house volume to build in (old house hidden, "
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

    # --- plinth: stone, from under the ground up to the floor
    lbox("plinth", -hw - 35, hw + 35, -hd - 35, hd + 35, base, F + 15.0, mats["stone"])

    # --- ground floor: back and side walls, front piers, curtain wall between
    lbox("wall_white", -hw, hw, hd - WALL, hd, F, F + h1, mats["white"])
    lbox("wall_white", -hw, -hw + WALL, -hd, hd - WALL, F, F + h1, mats["white"])
    lbox("wall_white", hw - WALL, hw, -hd, hd - WALL, F, F + h1, mats["white"])
    lbox("wall_white", -hw, -hw + PIER, -hd, -hd + WALL, F, F + h1, mats["white"])
    lbox("wall_white", hw - PIER, hw, -hd, -hd + WALL, F, F + h1, mats["white"])
    lbox("int_dark", -hw + PIER, hw - PIER, -hd + 8.0, -hd + 130.0, F + 2.0, F + h1 - 2.0, mats["intdark"])

    def curtain(x0, x1, yf, z0, z1, lit_p):
        """Bays of dark (or lit) glass 2 cm behind the wall face, white mullions in front, one transom."""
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
        for k in range(1, n):
            mx = x0 + k * bw
            lbox("mullion", mx - 5.0, mx + 5.0, yf - 4.0, yf + 2.0, z0, z1, mats["white"])
        zm = z0 + (z1 - z0) * 0.54
        lbox("mullion", x0, x1, yf - 3.0, yf + 1.0, zm, zm + 8.0, mats["white"])

    curtain(-hw + PIER, hw - PIER, -hd, F + 6.0, F + h1 - 6.0, 0.18)
    zslab = F + h1
    lbox("slab", -hw - 20, hw + 20, -hd - 20, hd + 20, zslab, zslab + 30.0, mats["grey"])

    # --- side windows: shallow dark-glass panels, so the flanks are not blank walls
    def side_windows(xf, zz0, zz1, yy0, yy1):
        span = yy1 - yy0
        for k in (0.3, 0.7):
            wy = yy0 + span * k
            lbox("win_glass", xf - 2.0, xf + 2.0, wy - 55.0, wy + 55.0, zz0, zz1, mats["glass"], False)

    side_windows(hw, F + 40.0, F + h1 - 40.0, -hd + 80.0, hd - 80.0)
    side_windows(-hw, F + 40.0, F + h1 - 40.0, -hd + 80.0, hd - 80.0)

    if two:
        zt = zslab + 30.0
        h2 = 300.0
        off = rng.choice((-60.0, 0.0, 60.0))
        ux0, ux1 = max(-hw, -hw + 40.0 + off), min(hw, hw - 5.0 + off)
        uy0, uy1 = -hd - rng.choice((14.0, 22.0, 30.0)), hd - 5.0
        umat, ukey = (mats["white"], "wall_white") if rng.random() < 0.80 else (mats["grey"], "wall_grey")
        lbox(ukey, ux0, ux1, uy1 - WALL, uy1, zt, zt + h2, umat)
        lbox(ukey, ux0, ux0 + WALL, uy0, uy1 - WALL, zt, zt + h2, umat)
        lbox(ukey, ux1 - WALL, ux1, uy0, uy1 - WALL, zt, zt + h2, umat)
        lbox(ukey, ux0, ux0 + 55.0, uy0, uy0 + WALL, zt, zt + h2, umat)
        lbox(ukey, ux1 - 55.0, ux1, uy0, uy0 + WALL, zt, zt + h2, umat)
        side_windows(ux1, zt + 40.0, zt + h2 - 40.0, uy0 + 80.0, uy1 - 80.0)
        side_windows(ux0, zt + 40.0, zt + h2 - 40.0, uy0 + 80.0, uy1 - 80.0)
        lbox("int_dark", ux0 + 55.0, ux1 - 55.0, uy0 + 8.0, uy0 + 120.0, zt + 2.0, zt + h2 - 2.0, mats["intdark"])
        curtain(ux0 + 55.0, ux1 - 55.0, uy0, zt + 6.0, zt + h2 - 6.0, 0.22)
        zr = zt + h2
        lbox("slab", ux0 - 22.0, ux1 + 22.0, uy0 - 22.0, uy1 + 22.0, zr, zr + 30.0, mats["grey"])
        zp = zr + 30.0
        lbox("parapet", ux0 - 22.0, ux1 + 22.0, uy0 - 22.0, uy0 - 10.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", ux0 - 22.0, ux1 + 22.0, uy1 + 10.0, uy1 + 22.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", ux0 - 22.0, ux0 - 10.0, uy0 - 10.0, uy1 + 10.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", ux1 + 10.0, ux1 + 22.0, uy0 - 10.0, uy1 + 10.0, zp, zp + 52.0, mats["white"])
        lbox("roof_deck", ux0 - 8.0, ux1 + 8.0, uy0 - 8.0, uy1 + 8.0, zp, zp + 2.0, mats["roof"])
        lbox("roof_plant", ux1 - 280.0, ux1 - 60.0, uy1 - 260.0, uy1 - 60.0, zp + 2.0, zp + 132.0, mats["white"])
        lbox("roof_cap", ux1 - 290.0, ux1 - 50.0, uy1 - 270.0, uy1 - 50.0, zp + 132.0, zp + 142.0, mats["dark"])
        if tower:
            tx0, tx1 = -hw + 60.0, -hw + 380.0
            ty0, ty1 = hd - 380.0, hd - 60.0
            ztt = zp + 52.0
            lbox("wall_white", tx0, tx1, ty0, ty1, F + 10.0, ztt + 240.0, mats["white"])
            lbox("win_glass", tx0 + 40.0, tx1 - 40.0, ty0 - 4.0, ty0 + 2.0, ztt + 60.0, ztt + 200.0, mats["glass"], False)
            lbox("roof_cap", tx0 - 10.0, tx1 + 10.0, ty0 - 10.0, ty1 + 10.0, ztt + 240.0, ztt + 252.0, mats["dark"])
    else:
        zp = zslab + 30.0
        lbox("parapet", -hw - 22.0, hw + 22.0, -hd - 22.0, -hd - 10.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", -hw - 22.0, hw + 22.0, hd + 10.0, hd + 22.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", -hw - 22.0, -hw - 10.0, -hd - 10.0, hd + 10.0, zp, zp + 52.0, mats["white"])
        lbox("parapet", hw + 10.0, hw + 22.0, -hd - 10.0, hd + 10.0, zp, zp + 52.0, mats["white"])
        lbox("roof_deck", -hw + 8.0, hw - 8.0, -hd + 8.0, hd - 8.0, zp, zp + 2.0, mats["roof"])
        # pergola on the roof terrace (not on an in-place villa: it must stay under the old roof line)
        for px in (() if in_place and a["top"] < zp + 250.0 else (-hw + 150.0, hw - 150.0)):
            for py in (hd - 500.0, hd - 150.0):
                lbox("pergola", px - 8.0, px + 8.0, py - 8.0, py + 8.0, zp + 2.0, zp + 232.0, mats["dark"])
        for i in (range(6) if not (in_place and a["top"] < zp + 250.0) else ()):
            py = hd - 500.0 + i * 70.0
            lbox("pergola", -hw + 130.0, hw - 130.0, py - 4.0, py + 4.0, zp + 232.0, zp + 244.0, mats["dark"])
        lbox("wall_white", -hw + 100.0, -hw + 280.0, -hd + 100.0, -hd + 190.0, zp + 2.0, zp + 52.0, mats["white"])
        lbox("planter_shrub", -hw + 108.0, -hw + 272.0, -hd + 108.0, -hd + 182.0, zp + 52.0, zp + 92.0, mats["shrub"])

    # --- seaward terrace, pool and balustrade (only where Clearance says the plot has room)
    rects = [(-hw - 40.0, hw + 40.0, -hd - 60.0, hd + 40.0)]
    T = 420.0
    ty0, ty1 = -hd - T, -hd
    tF = F - 20.0
    stats["terrace_tried"] += 1
    terr = local_rect_clear(clear, x, y, yaw, -hw, hw, ty0, ty1, base, F + 140.0,
                            f"terrace at {x:.0f},{y:.0f}")
    if terr:
        stats["terrace_built"] += 1
        rects.append((-hw, hw, ty0 - 20.0, ty1))
        lbox("terrace", -hw, hw, ty0, ty1, tF - 25.0, tF, mats["pave"])
        # a solid white podium under the whole terrace, so the slab never floats over falling ground at its sides
        lbox("terrace_wall", -hw, hw, ty0, ty1, base, tF - 25.0, mats["white"])
        lbox("rail_glass", -hw + 40.0, hw - 40.0, ty0 + 2.0, ty0 + 5.0, tF, tF + 105.0, mats["rail"], False)
        npst = max(1, int((2.0 * hw - 80.0) / 200.0))
        for k in range(npst + 1):
            px = -hw + 40.0 + k * (2.0 * hw - 80.0) / npst
            lbox("rail_post", px - 4.0, px + 4.0, ty0 + 1.0, ty0 + 7.0, tF, tF + 113.0, mats["dark"], False)
        pw = min(2.0 * hw - 240.0, 520.0)
        if pw >= 260.0:
            stats["pools"] += 1
            px0, px1 = -pw / 2.0, pw / 2.0
            py0 = ty0 + 100.0
            py1 = py0 + min(260.0, T - 170.0)
            lbox("pool_cope", px0 - 18.0, px1 + 18.0, py0 - 18.0, py0, tF + 1.0, tF + 11.0, mats["white"])
            lbox("pool_cope", px0 - 18.0, px1 + 18.0, py1, py1 + 18.0, tF + 1.0, tF + 11.0, mats["white"])
            lbox("pool_cope", px0 - 18.0, px0, py0, py1, tF + 1.0, tF + 11.0, mats["white"])
            lbox("pool_cope", px1, px1 + 18.0, py0, py1, tF + 1.0, tF + 11.0, mats["white"])
            lbox("pool_water", px0 - 10.0, px1 + 10.0, py0 - 10.0, py1 + 10.0, tF + 2.0, tF + 6.0, mats["water"], False)
    else:
        stats["terrace_skipped"] += 1

    # --- garden wall on plots with no promenade garden
    if not a["garden"]:
        gy = (ty0 - 230.0) if terr else (-hd - 230.0)
        if local_rect_clear(clear, x, y, yaw, -hw - 175.0, hw + 175.0, gy - 25.0, gy + 25.0, base, F + 70.0,
                            f"garden wall at {x:.0f},{y:.0f}"):
            stats["garden_wall_built"] += 1
            rects.append((-hw - 170.0, hw + 170.0, gy - 22.0, gy + 22.0))
            lbox("garden_wall", -hw - 160.0, hw + 160.0, gy - 15.0, gy + 15.0, base, F + 55.0, mats["white"])
            lbox("garden_cap", -hw - 170.0, hw + 170.0, gy - 22.0, gy + 22.0, F + 55.0, F + 65.0, mats["dark"])
        else:
            stats["garden_wall_skipped"] += 1

    # --- claim this run's boxes so the next villa never lands on them
    ax0 = ay0 = 1e18
    ax1 = ay1 = -1e18
    for rx0, rx1, ry0, ry1 in rects:
        bx0, bx1, by0, by1 = local_rect_aabb(x, y, yaw, rx0, rx1, ry0, ry1)
        ax0, ax1, ay0, ay1 = min(ax0, bx0), max(ax1, bx1), min(ay0, by0), max(ay1, by1)
    clear.claim(ax0, ax1, ay0, ay1, base, F + (1050.0 if tall else 700.0))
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
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"destroyed {len(mine)} earlier {P}* actors")

    src = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(HIDE_PREFIXES)]
    if not src:
        raise CoastError("no old coast house actors found (promx_house_*, promx_garage_*, promx_basement_*, "
                         "bay_coast_coast_house_*): run tower_city_bay.py and out_promenade.py first")
    anchors = read_anchors(src)
    log(f"old coast houses: {len(src)} actors, {len(anchors)} instances read")
    if not anchors:
        raise CoastError("the old coast house actors have no read-able instances (nothing to build on)")
    mats = load_materials()
    log(f"materials: {len(mats)} loaded from /Game")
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
        build_villa(bt, clear, a, rng, stats, mats)

    k, n = bt.flush()
    log(f"built {n} instanced pieces in {k} {P}* ISM actors")
    log(f"anchors: {len(anchors)} read; {stats['villas']} villas built ({stats['two_storey']} two-storey, "
        f"{stats['one_storey']} one-storey, {stats['tower']} with a tower, {stats['in_place']} of them in place in the old house's own volume); "
        f"{stats['skipped']} skipped (old house hidden, spot left empty; {stats['in_place_blocked']} of them because "
        f"even the in-place volume was blocked); "
        f"{in_city} inside the city grid; {close} within {MIN_SPACING:.0f} cm of another; {low} under the water line; "
        f"{noground} with no ground")
    log(f"terraces: {stats['terrace_built']} of {stats['terrace_tried']} tried ({stats['terrace_skipped']} skipped); "
        f"{stats['pools']} pools; {stats['garden_wall_built']} garden walls ({stats['garden_wall_skipped']} skipped)")
    log("pieces: " + ", ".join(f"{k_}={stats[k_]}" for k_ in sorted(stats) if stats[k_] and k_ not in
                               ("villas", "two_storey", "one_storey", "tower", "skipped", "in_place",
                                "in_place_blocked", "terrace_built",
                                "terrace_tried", "terrace_skipped", "pools", "garden_wall_built",
                                "garden_wall_skipped")))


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
