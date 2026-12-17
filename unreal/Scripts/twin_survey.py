"""twin_survey: READ-ONLY survey of the candidate lots for Ryan's twin towers. Changes nothing in the level.

For every downtown block of city_plan (and the three bay-side cells first guessed at), it logs the block's bounds
and what sits on it: one row per actor label with the number of pieces (mesh instances) inside the block, their
height range and their plan box. Blocks B-N1 and B-S1 (the two "enterable" lots inside the Meridian Belt walkway
loop, either side of the AXIS boulevard, next to the supertall on C-N1) get the detail the build needs: ground
traces on a lattice, the streets round them, and every piece of the elevated walkway (pbltx_) near the lots.

Output: C:/Projects/wurkit/_runner/twin_survey.json   Run:  py "Scripts/twin_survey.py"
"""
import json
import math
import os
import sys
import traceback

import unreal

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = os.path.join(unreal.Paths.project_dir(), "Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402

OUT = "C:/Projects/wurkit/_runner/twin_survey.json"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

CANDS = {}
for _b in CP.blocks():
    CANDS[_b] = CP.block(_b)
for _n, (_x, _y) in {"cell_480_-120": (48000.0, -12000.0), "cell_480_120": (48000.0, 12000.0),
                     "cell_360_240": (36000.0, 24000.0)}.items():
    CANDS[_n] = (_x - 4500.0, _x + 4500.0, _y - 4500.0, _y + 4500.0)
PRIMARY = ("B-N1", "B-S1")
# the two lots, the AXIS between them and half of every street round them
ZONE = (-30330.0, -16800.0, -12500.0, 12500.0)
BELT_NEAR = (-19400.0, -16800.0, -12500.0, 12500.0)     # the walkway's east leg and its AXIS junction
TERRAIN_SPAN = 20000.0


def hit_of(r):
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


def trace(x, y, z_top, z_bot=-20000.0):
    """[z, actor label, component name] of the first hit going down from z_top, or None."""
    try:
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                   unreal.DrawDebugTrace.NONE, True)
        h = hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        c = t[10] if len(t) > 10 else None
        return [round(t[5].z, 1), a.get_actor_label() if a else "", c.get_name() if c else ""]
    except Exception as e:  # noqa: BLE001
        return ["error", str(e), ""]


def inside(box, r):
    return box[0] < r[1] and r[0] < box[1] and box[2] < r[3] and r[2] < box[3]


def scan():
    """Every visible static mesh piece as (box, label, class, mesh, material, hidden actor?)."""
    out = []
    terrain = {}
    n_act = 0
    for a in eas.get_all_level_actors():
        try:
            label = a.get_actor_label()
            cls = a.get_class().get_name()
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
            if not comps:
                continue
            n_act += 1
            try:
                hidden = bool(a.is_temporarily_hidden_in_editor()) or bool(a.get_editor_property("hidden"))
            except Exception:  # noqa: BLE001
                hidden = False
            for c in comps:
                sm = c.static_mesh
                if sm is None:
                    continue
                vis = bool(c.is_visible())
                mname = sm.get_name()
                try:
                    m0 = c.get_material(0)
                    matname = m0.get_name() if m0 else ""
                except Exception:  # noqa: BLE001
                    matname = ""
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                        box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                               max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                        if box[1] - box[0] > TERRAIN_SPAN and box[3] - box[2] > TERRAIN_SPAN:
                            terrain[label] = [round(v) for v in box]
                            continue
                        out.append((box, label, cls, mname, matname, hidden or not vis, True))
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                    if 2 * e.x > TERRAIN_SPAN and 2 * e.y > TERRAIN_SPAN:
                        terrain[label] = [round(v) for v in box]
                        continue
                    out.append((box, label, cls, mname, matname, hidden or not vis, False))
        except Exception as ex:  # noqa: BLE001
            terrain["error:" + str(ex)[:80]] = []
    return out, terrain, n_act


def summarise(pieces, rect, samples=4):
    rows = {}
    for box, label, cls, mname, matname, hidden, inst in pieces:
        if not inside(box, rect):
            continue
        r = rows.get(label)
        if r is None:
            r = rows[label] = {"label": label, "class": cls, "pieces": 0, "instanced": inst, "hidden": hidden,
                               "mesh": mname, "mat": matname,
                               "box": [box[0], box[1], box[2], box[3], box[4], box[5]], "whole_inside": True,
                               "samples": []}
        r["pieces"] += 1
        b = r["box"]
        b[0], b[1] = min(b[0], box[0]), max(b[1], box[1])
        b[2], b[3] = min(b[2], box[2]), max(b[3], box[3])
        b[4], b[5] = min(b[4], box[4]), max(b[5], box[5])
        if len(r["samples"]) < samples:
            r["samples"].append([round(v) for v in box])
    # is every piece of that label inside the rect? (a label wholly inside a lot is safe to call the lot's own)
    total = {}
    for box, label, *_ in pieces:
        total[label] = total.get(label, 0) + 1
    res = []
    for label, r in rows.items():
        r["box"] = [round(v) for v in r["box"]]
        r["pieces_in_level"] = total.get(label, 0)
        b = r["box"]
        r["whole_inside"] = (r["pieces"] == r["pieces_in_level"] and b[0] >= rect[0] and b[1] <= rect[1]
                             and b[2] >= rect[2] and b[3] <= rect[3])
        r["tall"] = (b[5] - b[4]) >= 40
        res.append(r)
    res.sort(key=lambda r: (-(r["box"][5]), r["label"]))
    return res


def lattice(rect, n, z_top):
    x0, x1, y0, y1 = rect
    rows = []
    for i in range(n):
        for j in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            y = y0 + (y1 - y0) * (j + 0.5) / n
            rows.append([round(x), round(y), trace(x, y, z_top)])
    return rows


def run():
    res = {"note": "read-only survey; units cm; boxes are [x0, x1, y0, y1, z0, z1]",
           "city_plan": {"G": CP.G, "STOREY": CP.STOREY, "blocks": {b: list(CP.block(b)) for b in CP.blocks()},
                         "zone": CP.ZONE, "real_buildings": CP.REAL_BUILDINGS}}
    pieces, terrain, n_act = scan()
    res["scan"] = {"mesh_actors": n_act, "pieces": len(pieces), "terrain_not_counted": terrain}

    cands = {}
    for name, rect in CANDS.items():
        rows = summarise(pieces, rect, samples=2 if name not in PRIMARY else 6)
        tall = [r for r in rows if r["tall"] and not r["hidden"]]
        top = max([r["box"][5] for r in tall], default=None)
        entry = {"bounds": list(rect), "labels": len(rows), "tall_labels": len(tall), "top_z": top,
                 "top_above_street_m": None if top is None else round((top - CP.G) / 100.0, 1),
                 "ground_centre": trace((rect[0] + rect[1]) / 2, (rect[2] + rect[3]) / 2, 60000.0),
                 "ground_low_centre": trace((rect[0] + rect[1]) / 2, (rect[2] + rect[3]) / 2, CP.G + 300.0)}
        if name in PRIMARY:
            entry["actors"] = rows
            entry["ground_from_sky_7x7"] = lattice(rect, 7, 60000.0)
            entry["ground_from_3m_7x7"] = lattice(rect, 7, CP.G + 300.0)
        else:
            entry["actors"] = [{"label": r["label"], "pieces": r["pieces"], "box": r["box"], "hidden": r["hidden"]}
                               for r in rows[:60]]
        cands[name] = entry
    res["candidates"] = cands

    # the streets and walkway round the two lots
    zone_rows = summarise(pieces, ZONE, samples=3)
    res["zone"] = {"bounds": list(ZONE), "actors": zone_rows}
    belt = []
    for box, label, cls, mname, matname, hidden, inst in pieces:
        if label.startswith("pbltx_") and inside(box, BELT_NEAR):
            belt.append([label, [round(v) for v in box], matname])
    res["belt_pieces_near_lots"] = {"bounds": list(BELT_NEAR), "count": len(belt), "pieces": belt[:6000]}

    # heights: streets, medians, the walkway deck, and the neighbours' roofs
    tr = {}
    for nm, (x, y) in {"axis_centre_east": (-21000.0, 0.0), "axis_centre_mid": (-23830.0, 0.0),
                       "axis_centre_west": (-27000.0, 0.0), "axis_n_lane": (-23830.0, 800.0),
                       "axis_s_lane": (-23830.0, -800.0), "axis_n_sidewalk": (-23830.0, 1300.0),
                       "axis_s_sidewalk": (-23830.0, -1300.0), "ave_AB_centre_n": (-17830.0, 6000.0),
                       "ave_AB_centre_s": (-17830.0, -6000.0), "ave_AB_west_sidewalk": (-19100.0, 6000.0),
                       "ave_BC_centre_n": (-29830.0, 6000.0), "ave_BC_centre_s": (-29830.0, -6000.0),
                       "cross_n_centre": (-23830.0, 12000.0), "cross_s_centre": (-23830.0, -12000.0),
                       "junction_J": (-17830.0, 0.0)}.items():
        tr[nm] = {"xy": [x, y], "from_sky": trace(x, y, 60000.0), "from_street_3m": trace(x, y, CP.G + 300.0),
                  "from_z-1000": trace(x, y, -1000.0)}
    res["traces"] = tr
    deck = []
    for y in range(-11000, 11001, 1000):
        deck.append([-17830, y, trace(-17830.0, float(y), -1000.0)])
    for x in range(-18600, -16900, 100):
        deck.append([x, 0, trace(float(x), 0.0, -1000.0)])
        deck.append([x, 3000, trace(float(x), 3000.0, -1000.0)])
    res["belt_deck_traces_from_z-1000"] = deck

    # anything left of the old walk-in towers, and the other landmarks' sizes
    fam = {}
    for box, label, cls, mname, matname, hidden, inst in pieces:
        for pre in ("entx_", "towx_C_N1", "towx_A_", "hqk_cs1", "hqk_bn2", "hqk_bs2", "TWIN_"):
            if label.startswith(pre):
                f = fam.setdefault(pre, {"pieces": 0, "hidden_pieces": 0, "box": list(box)})
                f["pieces"] += 1
                f["hidden_pieces"] += 1 if hidden else 0
                b = f["box"]
                b[0], b[1] = min(b[0], box[0]), max(b[1], box[1])
                b[2], b[3] = min(b[2], box[2]), max(b[3], box[3])
                b[4], b[5] = min(b[4], box[4]), max(b[5], box[5])
    for f in fam.values():
        f["box"] = [round(v) for v in f["box"]]
    res["families"] = fam

    # lights and signs standing in the zone (not meshes, so not in the piece scan)
    others = []
    for a in eas.get_all_level_actors():
        try:
            if a.get_components_by_class(unreal.StaticMeshComponent):
                continue
            loc = a.get_actor_location()
            if ZONE[0] <= loc.x <= ZONE[1] and ZONE[2] <= loc.y <= ZONE[3]:
                others.append([a.get_actor_label(), a.get_class().get_name(), round(loc.x), round(loc.y), round(loc.z)])
        except Exception:  # noqa: BLE001
            pass
    res["non_mesh_actors_in_zone"] = others[:800]

    # which of the materials and meshes the build wants exist in this project
    want = ["/Game/City/Storefronts/MI/MI_SF_Glass", "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
            "/Game/City/Storefronts/M_SF_Glass", "/Game/City/Storefronts/M_SF_BlackMetal",
            "/Game/City/Storefronts/M_SF_Text", "/Game/City/Plazas/M_PLZ_Stone", "/Game/City/Plazas/M_PLZ_StoneDark",
            "/Game/City/Plazas/M_PLZ_Black", "/Game/City/Plazas/M_PLZ_Water", "/Game/City/Plazas/M_PLZ_White",
            "/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Plazas/M_PLZ_DarkMetal", "/Game/City/Plazas/M_PLZ_Steel",
            "/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/Signage/M_SGN_Black",
            "/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/StreetLife/M_Lifex_BrushedSteel",
            "/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/StreetLife/M_Lifex_LeafA",
            "/Game/City/StreetLife/SM_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_Black",
            "/Game/Exterior/Props/SM_ext_palm", "/Game/Exterior/Props/SM_ext_shrub",
            "/Game/City/Enterable/MI_Enterable_Skin", "/Game/City/Enterable/M_Enterable_Glass"]
    res["assets_exist"] = {p: bool(unreal.EditorAssetLibrary.does_asset_exist(p)) for p in want}
    return res


try:
    _res = run()
except Exception:  # noqa: BLE001
    _res = {"error": traceback.format_exc()}
with open(OUT, "w", encoding="utf-8") as _f:
    json.dump(_res, _f, indent=1)
print("twin_survey: wrote " + OUT + (" WITH ERROR" if "error" in _res else ""))
