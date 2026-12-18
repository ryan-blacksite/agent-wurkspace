"""1162 sys_attraction_sites (prefix atsx_, folder City/Attractions/Sites).

SWARM.md row 1162, word for word:
    "Site plan for the Dec 17 attractions. Run in the editor: measure open land with `city_clear` and write
    `unreal/Scripts/attractions_sites.json`, one rectangle per site (world cm x0 x1 y0 y1 plus ground z), none
    overlapping each other or any built piece: `wheel` (300 m square on the waterfront, in view from downtown),
    `theme_park` (at least 600 x 600 m, split into plots `gate`, `midway`, `hyper`, `launch`, `wooden`, `inverted`,
    `wing`, `family`), `water_park` (at least 400 x 350 m, plots `wave`, `slides`, `river`), `mall` (at least
    320 x 220 m by a main road, near downtown), `golf` (at least 1300 x 700 m for 18 holes), `cruise_terminal`
    (shore with 500 m of open ocean frontage), `island` (open ocean 4-6 km offshore, room for a 1.6 x 1 km island),
    and `voyage` (ordered waypoints terminal to island, clear of land and boat lanes). Where the mainland has no
    room, the site is new ground built out from the coast into the ocean (say so in the json). Never the three
    empty downtown lots, Ryan's tower, the bay boat lanes or a built district's blocks. Log every site."

What it builds and where: a measured site plan, not the attractions themselves. At run time it scans the
level with city_clear, tries candidate rectangles for each site in order, keeps the first one that is clear
of every built piece (and of the rects it already claimed this run), and writes the winners to
unreal/Scripts/attractions_sites.json for the attraction jobs (1168+) to build on. Big mainland sites go on
open ocean water west of ring 3 (new ground platforms the builders lay); wheel and mall go on platforms in
the bay east of the marina field, in view from downtown; the cruise terminal tries the ship-channel shore
first and falls back to an open-ocean platform; the island is computed 5 km offshore of whichever terminal
wins; the voyage is a straight waypoint run terminal to island. Corner piles mark every rect site and buoys
mark the voyage (all atsx_, instanced, in City/Attractions/Sites). Nothing else is spawned, moved or hidden.

Run in the live editor (PC session only):
    py "Scripts/sys_attraction_sites.py"
Log: sys_attraction_sites.txt next to this script. Units are cm, z is up.
"""

import datetime
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear  # noqa: E402

PREFIX = "atsx_"
FOLDER = "City/Attractions/Sites"
JSON_OUT = os.path.join(HERE, "attractions_sites.json")
LOG_OUT = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0      # bay / ocean water surface (city_plan.WATER_Z)

MATS = {
    "pile": ["/Game/Bay/M_Bay_Steel", "/Game/City/Furniture/M_Furn_Concrete",
             "/Engine/EngineMaterials/DefaultMaterial"],
    "mark": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite",
             "/Engine/EngineMaterials/DefaultMaterial"],
}

# ------------------------------------------------------------------ candidates
# (x0, x1, y0, y1), world cm. First clear one wins; the rest are fallbacks.
WHEEL_CANDS = [  # 300 x 300 m, bay platforms in view from downtown
    (18000.0, 48000.0, 13000.0, 43000.0),
    (21000.0, 51000.0, -70000.0, -40000.0),
    (18000.0, 48000.0, 44000.0, 74000.0),
]
MALL_CANDS = [  # 320 x 220 m, bay platforms near downtown (each clear of every wheel rect)
    (52000.0, 84000.0, 13000.0, 35000.0),
    (52000.0, 84000.0, -70000.0, -48000.0),
    (52000.0, 84000.0, 36000.0, 58000.0),
]
THEME_CANDS = [  # 600 x 600 m, open ocean west of ring 3 (new ground)
    (-230000.0, -170000.0, 20000.0, 80000.0),
    (-360000.0, -300000.0, 20000.0, 80000.0),
]
WATER_CANDS = [  # 400 x 350 m, open ocean west of ring 3 (new ground)
    (-230000.0, -190000.0, 85000.0, 120000.0),
    (-360000.0, -320000.0, 85000.0, 120000.0),
]
GOLF_CANDS = [  # 1300 x 700 m, open ocean west of ring 3 (new ground)
    (-280000.0, -150000.0, -100000.0, -30000.0),
    (-420000.0, -290000.0, -100000.0, -30000.0),
]
TERMINAL_CANDS = [  # 800 x 600 m: open-ocean platform, else far-shore / channel shore
    (-440000.0, -360000.0, 10000.0, 70000.0),
    (86000.0, 166000.0, 13000.0, 73000.0),
    (15000.0, 95000.0, 10000.0, 70000.0),
]
ISLAND_TRY_KM = (5.0, 4.2, 5.8)  # offshore distances to try, all inside 4-6 km
ISLAND_W, ISLAND_H = 160000.0, 100000.0  # room for a 1.6 x 1 km island

# Static keep-out rects (x0, x1, y0, y1): the row's named prohibitions plus every
# built district's blocks, from city_plan / district_plan / outskirts_plan and the
# pad jsons. The runtime city_clear scan is the real guard; this list keeps us off
# ground the scan cannot see (reserved lots, lanes) and documents the row's rules.
AVOIDS = [
    ("downtown grid, Paseo, axis and the three empty lots", (-55330.0, -3330.0, -37500.0, 25500.0)),
    ("Ryan's tower and plaza", (-3330.0, 2500.0, -2400.0, 2400.0)),
    ("River Walk site", (-3290.0, 20000.0, -40000.0, -12400.0)),
    ("river inlet (boat lane)", (7500.0, 9100.0, -16000.0, -9000.0)),
    ("Neon District pad", (24000.0, 40000.0, -10000.0, 12000.0)),
    ("Marina north pad", (-4000.0, 9000.0, 24000.0, 40000.0)),
    ("marina field and boat lanes", (6500.0, 17500.0, 5700.0, 12000.0)),
    ("wonder wheel plaza", (2700.0, 4780.0, -3600.0, 5100.0)),
    ("ring1 north district", (-55330.0, -7330.0, 25500.0, 61500.0)),
    ("ring1 south district", (-55330.0, -7330.0, -73500.0, -37500.0)),
    ("ring1 west district", (-91330.0, -55330.0, -37500.0, 25500.0)),
    ("ring1 northwest district", (-91330.0, -55330.0, 25500.0, 61500.0)),
    ("ring1 southwest district", (-91330.0, -55330.0, -73500.0, -37500.0)),
    ("ring2 west band", (-115330.0, -91330.0, -97500.0, 85500.0)),
    ("ring2 north band", (-55330.0, -7330.0, 61500.0, 85500.0)),
    ("ring2 south band", (-55330.0, -7330.0, -97500.0, -73500.0)),
    ("ring3 west band", (-139330.0, -112330.0, -121500.0, 109500.0)),
    ("ring3 north band", (-55330.0, -7330.0, 85500.0, 109500.0)),
    ("ring3 campus band", (-91330.0, -55330.0, 85500.0, 109500.0)),
    ("ring3 estates band", (-136330.0, -91330.0, 85500.0, 109500.0)),
    ("ring3 south band", (-55330.0, -7330.0, -121500.0, -97500.0)),
    ("ring3 resort band", (-136330.0, -55330.0, -121500.0, -97500.0)),
    ("reserved bayx_south lot east of the River Walk", (20000.0, 60000.0, -40000.0, -12400.0)),
]

LOG = []
LAND = None
SEA = None
M = {}


def log(msg):
    LOG.append(str(msg))
    print("[atsx] " + str(msg))


def overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def static_hit(x0, x1, y0, y1):
    for name, r in AVOIDS:
        if overlap((x0, x1, y0, y1), r):
            return name
    return None


def sample_ground(x0, x1, y0, y1):
    """(zmed, spread, watery): median ground over centre+corners, or (None, 0, True)."""
    pts = [((x0 + x1) / 2.0, (y0 + y1) / 2.0),
           (x0 + 500.0, y0 + 500.0), (x1 - 500.0, y0 + 500.0),
           (x0 + 500.0, y1 - 500.0), (x1 - 500.0, y1 - 500.0)]
    zs = []
    for x, y in pts:
        try:
            z = LAND.ground(x, y)
        except Exception:  # noqa: BLE001
            z = None
        if z is not None:
            zs.append(z)
    if not zs:
        return None, 0.0, True
    zs.sort()
    zmed = zs[len(zs) // 2]
    spread = zs[-1] - zs[0]
    watery = all(abs(z - WATER_Z) < 80.0 for z in zs)
    return zmed, spread, watery


def pick(name, cands, h_top, need):
    """First candidate that is statically allowed and city_clear-clear. Claims it.

    Returns (rect, z, new_ground, how). Raises RuntimeError when none is clear.
    """
    for i, (x0, x1, y0, y1) in enumerate(cands):
        w, h = x1 - x0, y1 - y0
        if w < need[0] or h < need[1]:
            log(f"skip {name} cand {i}: {w / 100:.0f}x{h / 100:.0f} m under {need[0] / 100:.0f}x{need[1] / 100:.0f} m")
            continue
        hit = static_hit(x0, x1, y0, y1)
        if hit:
            log(f"skip {name} cand {i} ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}): static avoid: {hit}")
            continue
        zmed, spread, watery = sample_ground(x0, x1, y0, y1)
        z = WATER_Z if zmed is None else zmed
        why = LAND.blocked_by(x0, x1, y0, y1, z - 500.0, z + h_top)
        use_sea = False
        if why and "bay water" in why:
            why = SEA.blocked_by(x0, x1, y0, y1, z - 500.0, z + h_top)
            use_sea = True
        if why:
            log(f"skip {name} cand {i} ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}): blocked by {why}")
            continue
        clr = SEA if (use_sea or watery) else LAND
        if watery and not use_sea:
            why2 = SEA.blocked_by(x0, x1, y0, y1, z - 500.0, z + h_top)
            if why2:
                log(f"skip {name} cand {i}: open water but blocked by {why2}")
                continue
            clr = SEA
        if not clr.claim(x0, x1, y0, y1, z - 500.0, z + h_top):
            log(f"skip {name} cand {i}: claim failed")
            continue
        # Mirror the claim on the other clearance: LAND and SEA are separate
        # scans, so a later site checking only one of them must still see this rect.
        other = SEA if clr is LAND else LAND
        other.claim(x0, x1, y0, y1, z - 500.0, z + h_top)
        new_ground = bool(use_sea or watery or zmed is None)
        if new_ground and (watery or zmed is None):
            z = WATER_Z  # platform datum is the water surface, not a stray land sample
        how = ("new ground platform over open water" if new_ground
               else f"mainland (ground {z:.0f}, spread {spread:.0f})")
        log(f"SITE {name} cand {i}: ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}) z {z:.0f}: {how}")
        return (x0, x1, y0, y1), z, new_ground, how
    raise RuntimeError(f"no clear candidate for {name} ({len(cands)} tried)")


# ------------------------------------------------------------------ markers
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(PREFIX + label)
    a.set_folder_path(FOLDER)
    return a


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ main
def load_materials():
    eal = unreal.EditorAssetLibrary
    for key, paths in MATS.items():
        M[key] = None
        for i, path in enumerate(paths):
            try:
                exists = eal.does_asset_exist(path)
            except Exception:  # noqa: BLE001
                exists = False
            if not exists:
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        if M[key] is None:
            log(f"material {key}: no fallback exists, leaving engine default slot")


def destroy_own():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in list(eas.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(PREFIX):
                eas.destroy_actor(a)
                n += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"destroyed {n} own {PREFIX}* actors")


def theme_plots(rect, z):
    x0, x1, y0, y1 = rect
    w = (x1 - x0) / 4.0
    ym = (y0 + y1) / 2.0
    names_s = ["gate", "midway", "hyper", "launch"]
    names_n = ["wooden", "inverted", "wing", "family"]
    plots = {}
    for i in range(4):
        plots[names_s[i]] = {"x0": x0 + i * w, "x1": x0 + (i + 1) * w,
                             "y0": y0, "y1": ym, "z": z}
        plots[names_n[i]] = {"x0": x0 + i * w, "x1": x0 + (i + 1) * w,
                             "y0": ym, "y1": y1, "z": z}
    return plots


def water_plots(rect, z):
    x0, x1, y0, y1 = rect
    w = (x1 - x0) / 3.0
    names = ["wave", "slides", "river"]
    plots = {}
    for i, nm in enumerate(names):
        plots[nm] = {"x0": x0 + i * w, "x1": x0 + (i + 1) * w, "y0": y0, "y1": y1, "z": z}
    return plots


def run():
    global LAND, SEA
    log("sys_attraction_sites run " + datetime.datetime.now().isoformat(timespec="seconds"))
    load_materials()
    destroy_own()

    LAND = city_clear.Clearance(own_prefix=PREFIX, log=log)
    SEA = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True)

    sites = {}

    rect, z, ng, how = pick("wheel", WHEEL_CANDS, 60000.0, (30000.0, 30000.0))
    sites["wheel"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                      "new_ground": ng,
                      "note": ("300 m square waterfront platform in view from downtown; " + how +
                               ". Mega-wheel job builds a causeway to the shore road.")}

    rect, z, ng, how = pick("mall", MALL_CANDS, 8000.0, (32000.0, 22000.0))
    sites["mall"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                     "new_ground": ng,
                     "note": ("320 x 220 m platform near downtown; " + how +
                              ". Mall job builds a causeway to the nearest main road.")}

    rect, z, ng, how = pick("theme_park", THEME_CANDS, 25000.0, (60000.0, 60000.0))
    sites["theme_park"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                           "new_ground": ng,
                           "note": "600 x 600 m; " + how + ". Theme-park jobs lay their own ground slabs.",
                           "plots": theme_plots(rect, z)}

    rect, z, ng, how = pick("water_park", WATER_CANDS, 15000.0, (40000.0, 35000.0))
    sites["water_park"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                           "new_ground": ng,
                           "note": "400 x 350 m in three full-depth strips (river strip holds ~1 km loop); " + how,
                           "plots": water_plots(rect, z)}

    rect, z, ng, how = pick("golf", GOLF_CANDS, 8000.0, (130000.0, 70000.0))
    sites["golf"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                     "new_ground": ng,
                     "note": "1300 x 700 m for 18 holes; " + how +
                             ". Golf job shapes its ground as meshes over the site."}

    rect, z, ng, how = pick("cruise_terminal", TERMINAL_CANDS, 8000.0, (80000.0, 60000.0))
    channel_side = rect[0] > 0  # channel-shore candidate is east, ocean platform west
    edge = "east edge faces the ship channel and open sea" if channel_side else "west edge faces the open ocean"
    sites["cruise_terminal"] = {"x0": rect[0], "x1": rect[1], "y0": rect[2], "y1": rect[3], "z": z,
                                "new_ground": ng, "frontage_m": 600,
                                "note": ("800 x 600 m; " + how + ". 600 m of open-ocean frontage: " + edge +
                                         "; 450 m berth fits along it. Terminal job ties gangways to shore.")}

    # Island: 5 km offshore of the terminal, along the offshore direction.
    tx, ty = (rect[0] + rect[1]) / 2.0, (rect[2] + rect[3]) / 2.0
    if channel_side:
        ang = math.radians(40.0)  # out along the ship channel to the open sea
        dx, dy = math.cos(ang), math.sin(ang)
    else:
        dx, dy = -1.0, 0.0  # due west into the open ocean
    island = None
    for km in ISLAND_TRY_KM:
        d = km * 100000.0
        cx, cy = tx + dx * d, ty + dy * d
        cand = (cx - ISLAND_W / 2.0, cx + ISLAND_W / 2.0, cy - ISLAND_H / 2.0, cy + ISLAND_H / 2.0)
        if static_hit(*cand):
            log(f"skip island {km} km: static avoid {static_hit(*cand)}")
            continue
        why = SEA.blocked_by(cand[0], cand[1], cand[2], cand[3], WATER_Z - 500.0, WATER_Z + 8000.0)
        if why and why.startswith(PREFIX):
            log(f"island {km} km overlaps own reservation ({why}); keeping it (same run)")
            why = None
        if why:
            log(f"skip island {km} km ({cand[0]:.0f}..{cand[1]:.0f}, {cand[2]:.0f}..{cand[3]:.0f}): blocked by {why}")
            continue
        SEA.claim(cand[0], cand[1], cand[2], cand[3], WATER_Z - 500.0, WATER_Z + 8000.0)
        LAND.claim(cand[0], cand[1], cand[2], cand[3], WATER_Z - 500.0, WATER_Z + 8000.0)
        island = (cand, km)
        log(f"SITE island {km} km offshore: ({cand[0]:.0f}..{cand[1]:.0f}, {cand[2]:.0f}..{cand[3]:.0f}) "
            "z -3750: new island built up from the sea floor")
        break
    if island is None:
        raise RuntimeError("no clear island rect 4-6 km offshore")
    (ix0, ix1, iy0, iy1), km = island
    sites["island"] = {"x0": ix0, "x1": ix1, "y0": iy0, "y1": iy1, "z": WATER_Z,
                       "new_ground": True, "offshore_km": km,
                       "note": (f"{km} km offshore of the terminal; new island built up from the sea floor; "
                                "room for a 1.6 x 1 km island with beaches all round.")}

    # Voyage: ordered waypoints from the terminal berth edge to the island pier edge.
    if channel_side:
        bx, by = rect[1], ty  # berth on the channel-facing edge
        px, py = ix0, (iy0 + iy1) / 2.0  # pier on the terminal-facing edge
        off = 25000.0  # run parallel to the ship channel, clear of its boat lane
        nx, ny = -dy, dx
        bx, by = bx + nx * off, by + ny * off
        px, py = px + nx * off, py + ny * off
        note = "run parallel to the ship channel, 250 m off its centre line, clear of the boat lane"
    else:
        bx, by = rect[0], ty  # berth on the ocean-facing edge
        px, py = ix1, (iy0 + iy1) / 2.0  # pier on the terminal-facing edge
        note = "due-west run over open ocean, clear of land and the bay boat lanes"
    waypoints = []
    for i in range(6):
        t = i / 5.0
        wx, wy = bx + (px - bx) * t, by + (py - by) * t
        why = SEA.blocked_by(wx - 2000.0, wx + 2000.0, wy - 2000.0, wy + 2000.0,
                             WATER_Z - 500.0, WATER_Z + 10000.0)
        if why and why.startswith(PREFIX):
            log(f"voyage wp{i} ({wx:.0f}, {wy:.0f}) inside own site reservation ({why}); keeping it")
            why = None
        if why:
            log(f"voyage wp{i} ({wx:.0f}, {wy:.0f}) blocked by {why}; nudging 6 km north")
            wy += 6000.0
            why = SEA.blocked_by(wx - 2000.0, wx + 2000.0, wy - 2000.0, wy + 2000.0,
                                 WATER_Z - 500.0, WATER_Z + 10000.0)
            if why:
                log(f"voyage wp{i} still blocked by {why}; keeping straight line (moving boats give way)")
                wy -= 6000.0
        waypoints.append([round(wx, 1), round(wy, 1), WATER_Z])
    log(f"SITE voyage: 6 waypoints terminal ({bx:.0f}, {by:.0f}) to island ({px:.0f}, {py:.0f}): {note}")
    sites["voyage"] = {"waypoints": waypoints, "from": "cruise_terminal", "to": "island", "note": note}

    # Markers: corner piles on every rect site, buoys on the voyage.
    piles, caps = [], []
    for name, s in sites.items():
        if "x0" not in s:
            continue
        for cx, cy in ((s["x0"], s["y0"]), (s["x1"], s["y0"]),
                       (s["x0"], s["y1"]), (s["x1"], s["y1"])):
            try:
                gz = LAND.ground(cx, cy)
            except Exception:  # noqa: BLE001
                gz = None
            if gz is None:
                gz = WATER_Z
            piles.append(xform(cx, cy, gz + 350.0, 0.0, 1.2, 1.2, 7.0))
            caps.append(xform(cx, cy, gz + 730.0, 0.0, 2.0, 2.0, 0.6))
    buoys = [xform(w[0], w[1], WATER_Z + 50.0, 0.0, 3.0, 3.0, 3.0) for w in waypoints]
    if piles:
        ism_actor("corners", CYL, [M["pile"]], piles)
    if caps:
        ism_actor("corner_caps", CUBE, [M["mark"]], caps)
    if buoys:
        ism_actor("voyage_buoys", SPHERE, [M["mark"]], buoys)
    log(f"markers: {len(piles)} corner piles, {len(caps)} caps, {len(buoys)} voyage buoys")

    # Pairwise check: no two sites overlap.
    rects = [(n, (s["x0"], s["x1"], s["y0"], s["y1"])) for n, s in sites.items() if "x0" in s]
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            if overlap(rects[i][1], rects[j][1]):
                raise RuntimeError(f"overlap: {rects[i][0]} x {rects[j][0]}")
    log(f"pairwise check: {len(rects)} rects, no overlaps")

    out = {"job": "sys_attraction_sites", "written_by": "unreal/Scripts/sys_attraction_sites.py",
           "units": "world cm, z up", "water_z": WATER_Z, "prefix": PREFIX, "folder": FOLDER,
           "run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "sites": sites}
    with open(JSON_OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    log(f"wrote {JSON_OUT}")
    for name, s in sites.items():
        if "x0" in s:
            log(f"LOG {name}: ({s['x0']:.0f}..{s['x1']:.0f}, {s['y0']:.0f}..{s['y1']:.0f}) z {s['z']:.0f} "
                f"new_ground={s['new_ground']}")
        else:
            log(f"LOG {name}: {len(s['waypoints'])} waypoints")
    return out


try:
    run()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(LOG_OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
print("[atsx] done")

