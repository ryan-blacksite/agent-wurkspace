"""Job 23, city_bldg_types: more real, walk-in building types for the city (label prefix bldk_, folder City/RealBuildings,
new assets in /Game/City/RealBuildings, names M_RBT_* / MI_RBT_*).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."
Job 22 (city_hq_kit.py) did the first part (our HQ tower, four looks, any number of floors). This job is "other real
building options": three more kinds of enterable, empty, lit building, built with building_kit.py / building_types.py:
    "midrise"      6..12 floors, 50 x 35 m. Stone grid facade with deep-set windows (not all glass), a
                   stone base, a double-height glazed entrance with a real open doorway and a deep name canopy, lift
                   core + stair, empty lit floors, rooftop terrace with planters and a pergola (or a glazed pavilion).
    "retail"       2-3 storeys (floors 3..4: the ground storey is 7.6 m), 70 x 50 m. A ring of 16 shop units on the
                   ground floor (front, both sides, back), each with its own glass shopfront and an open doorway, a lit
                   sign band with an invented shop name, a neutral awning, an empty lit interior (floor, ceiling,
                   white walls). A central entrance hall with a name canopy opens into a lit concourse with the lift
                   core and stair up to an upper floor of 5 larger units (open doorways, TO LET). Roof: plant and a
                   terrace (deck, planters, pergola, tables).
    "residential"  10..20 floors, 44 x 28 m. Pale render or light stone, a projecting balcony with a glass balustrade
                   and a dark metal soffit for every apartment on every floor, a residents' lobby with a dark canopy,
                   lift core + stair, each floor split by a corridor into apartments with open doorways, a roof garden
                   (lawn, planters, trees, pergola).
Walk-in standard (the kit's): a real open doorway (checked with line traces), slabs every 380 cm with collision and core
holes, a walkable stair that reaches the roof, panes with collision behind the glass, lit ceilings, an AVAILABLE / TO LET
plaque. Counts stay low: every repeated piece is an instance of one actor per part.

Where: every city_plan.REAL_BUILDINGS entry whose kind is midrise / retail / residential (kind hq is job 22's, logged and
skipped). Entries added by this job:
    B-S3  midrise      "terracotta"  9 floors   KILN COURT
    C-S3  residential  "linen"       16 floors  THE HALCYON
    C-S2  retail       "limestone"   3 floors   SAFFRON ARCADE
Entrances face the street on the side toward the HQ / Paseo (building_kit.facing_toward; override with "facing").
Ground: measured per block with a downward line trace at the block centre (our own bldk_ and the generated towx_ actors
and HLOD proxies are ignored), so a lot plinth from the city grid job is respected; the value is logged. Blocks that
city_grid_terrain.json lists as needs_grading are skipped.

Swapping a downtown block to one of these types: add ONE line to REAL_BUILDINGS in city_plan.py, e.g.
    "B-S2": {"kind": "residential", "variant": "oak", "floors": 14, "name": "ASHGROVE HOUSE"},
    "C-S1": {"kind": "midrise", "variant": "limestone", "floors": 8, "name": "STONEGATE HOUSE"},
    "D-N1": {"kind": "retail", "variant": "brick", "floors": 4, "name": "LANTERN ARCADE"},
(the same key names as kind hq: variant, floors, name, optional facing). Run city_towers.py (skips listed blocks) and
this script (and city_hq_kit.py for kind hq entries). Remove the line and re-run to get the generated tower back.
Do not list B-N1 / B-S1 (job 17, entx_) or the landmark C-N1.

After building each one it checks and logs: it fits in its block with the forecourt, every slab has its core holes, the
stair reaches the roof, every doorway is wide enough and clear by line traces (retail: every shop door and the
entrance hall, 17 doorways).

Photoreal pass (job 101, pass_city_bldg_types_r, Dec 13): edits this script in place (same prefix bldk_, same folder).
Nothing the base job places is moved, resized or re-materialled in place. On top of each building it adds:
- neutral city palette: the inherited warm masonry / timber / bronze colours are rendered as pale stone, cool greys
  and dark metal at this script's boundary (same M_RBT_* asset names); building_kit.py / building_types.py untouched.
- lit glass: per bay per floor, a seeded ~42% of bays get a warm or cool emissive interior pane set behind the glass
  (clear of every pane, mullion, frame and slab face), so the facades read lit at dusk.
- lobby cove: a warm emissive line across the entrance glazing just under the lobby ceiling, inside the glass
  (retail: across the entrance hall front); the stone base bands would bury a perimeter run, so it stays on glass.
- roof trim: a dark-metal guard railing (posts + top and mid rails) round the roof edge, plus two exhaust cowls
  standing on the lift overrun.
- retail blade signs: a small lit projecting sign panel at every other shopfront boundary on the front run.
Clearance: each building's shaft-plus-forecourt box is checked with city_clear.Clearance before building. The generated
towx_ tower that stood on these blocks is replaced by design, so towx_ labels never block (logged); any other blocker
skips that building (logged). Plaza surfacing under 40 cm is ground, not an obstacle, per city_clear.
No people, no real brands, no new lights that cast shadows (emissive only; the kit's own interior lights are kept).

Removes: only actors labelled bldk_*. Safe to re-run. Never saves anything.
Run in the live editor:   py "Scripts/city_bldg_types.py"
Log: city_bldg_types.txt next to this script.
"""
import importlib
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
importlib.reload(CP)
import building_kit as BK  # noqa: E402
importlib.reload(BK)
import building_types as BT  # noqa: E402
importlib.reload(BT)
import city_clear as CC  # noqa: E402
importlib.reload(CC)

P = "bldk_"
FOLDER = "City/RealBuildings"
G = CP.G
KINDS = ("midrise", "retail", "residential")
LOG = []
IGNORE_PREFIXES = ("bldk_", "towx_")     # our own pieces, and the generated tower that stood on the block
LIT_READY = False


def log(s):
    LOG.append(str(s))
    unreal.log("city_bldg_types: " + str(s))


def needs_grading():
    """Blocks job 15 marked needs_grading (same reading as city_towers.py / city_hq_kit.py); empty set if the file is missing."""
    skip = set()
    jp = os.path.join(HERE, "city_grid_terrain.json")
    if not os.path.exists(jp):
        log("city_grid_terrain.json not found (job 15 has not run); building every listed block")
        return skip
    try:
        with open(jp, "r", encoding="utf-8") as f:
            d = json.load(f)
        d = d.get("blocks", d) if isinstance(d, dict) else d
        if isinstance(d, dict):
            for k, v in d.items():
                if k == "needs_grading" and isinstance(v, list):
                    skip.update(str(x) for x in v)
                elif (isinstance(v, dict) and v.get("needs_grading")) or v == "needs_grading":
                    skip.add(k)
        elif isinstance(d, list):
            for it in d:
                if isinstance(it, str):
                    skip.add(it)
                elif isinstance(it, dict) and it.get("needs_grading"):
                    skip.add(str(it.get("block") or it.get("name") or it.get("id")))
        log(f"city_grid_terrain.json: needs_grading = {sorted(skip)}")
    except Exception as e:   # noqa: BLE001
        log(f"city_grid_terrain.json unreadable ({e}); building every listed block")
    return skip


def hit_of(r):
    """The HitResult inside a line_trace_single result (a HitResult, or a tuple holding one)."""
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


def ground_top(x, y):
    """Top of the ground at x, y: a downward complex line trace from 60 m above the plaza level. Our own bldk_ and the
    generated towx_ actors are ignored (they are replaced); returns (z, what) with what = the actor hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if a.get_actor_label().startswith(IGNORE_PREFIXES)
              or "HLOD" in a.get_actor_label() or "HLOD" in a.get_class().get_name()]   # HLOD proxies are not ground
    r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, G + 6000.0), unreal.Vector(x, y, G - 600.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = hit_of(r)
    if h is None:
        return None, "no hit result"
    t = h.to_tuple()
    if not t[0]:
        return None, "no hit"
    act = t[9]
    return t[5].z, (act.get_actor_label() if act else "?")


def neutral_city_materials():
    """This pass keeps the white/grey/glass/dark-metal city palette: the inherited warm masonry and timber colours
    come out as pale stone and cool greys (same M_RBT_* asset names, so re-runs overwrite the same assets)."""
    f = BK.flat
    t = {
        "terracotta": f("M_RBT_Terracotta", (0.72, 0.74, 0.76), 0.72),
        "terracotta_dark": f("M_RBT_TerracottaDark", (0.24, 0.26, 0.29), 0.66),
        "limestone": f("M_RBT_Limestone", (0.78, 0.80, 0.82), 0.82),
        "sandstone": f("M_RBT_Sandstone", (0.53, 0.56, 0.59), 0.8),
        "render": f("M_RBT_Render", (0.70, 0.73, 0.76), 0.92),
        "timber": f("M_RBT_Timber", (0.20, 0.22, 0.24), 0.55),
        "timber_light": f("M_RBT_TimberLight", (0.43, 0.46, 0.49), 0.6),
        "deck": f("M_RBT_Deck", (0.40, 0.43, 0.46), 0.7),
        "lawn": f("M_RBT_Lawn", (0.08, 0.22, 0.05), 0.9),
        "trunk": f("M_RBT_Trunk", (0.20, 0.22, 0.24), 0.8),
        "pavilion_glow": f("M_RBT_PavilionGlow", (1.0, 0.9, 0.7), 0.5, glow=3.0),
    }
    awn = [(0.82, 0.84, 0.86), (0.19, 0.24, 0.29), (0.32, 0.40, 0.47),
           (0.69, 0.72, 0.75), (0.07, 0.08, 0.10), (0.58, 0.61, 0.64)]
    t["awnings"] = [f(f"M_RBT_Awning{i}", c, 0.85) for i, c in enumerate(awn)]
    sign = [(1.0, 0.90, 0.72), (0.80, 0.90, 1.0), (0.82, 1.0, 0.86), (1.0, 0.78, 0.65)]
    t["signs"] = [f(f"M_RBT_SignBox{i}", c, 0.5, glow=2.2) for i, c in enumerate(sign)]
    return t


def lit_materials():
    """Warm and cool emissive interior panes for the lit bays (pass addition, in this job's asset folder)."""
    global LIT_READY
    if LIT_READY:
        return
    BK.K.mats["litwarm"] = BK.flat("M_RBT_LitWarm", (1.0, 0.70, 0.40), 0.55, glow=5.0)
    BK.K.mats["litcool"] = BK.flat("M_RBT_LitCool", (0.70, 0.82, 1.0), 0.45, glow=3.5)
    # the kit's brown carry-overs this pass does not use: dark metal under new names, so the kit's own
    # buildings (job 22) keep their assets untouched
    BK.K.mats["wood"] = BK.flat("M_RBT_TrimDark", (0.10, 0.105, 0.11), 0.5)
    BK.K.mats["darkbronze"] = BK.flat("M_RBT_FrameDark", (0.05, 0.055, 0.06), 0.35, metal=0.9)
    LIT_READY = True
    log("pass materials ready: M_RBT_LitWarm, M_RBT_LitCool, M_RBT_TrimDark, M_RBT_FrameDark")


def spot_ok(clear, x0, x1, y0, y1, z0, z1, what):
    """Clearance verdict for one building box. towx_ (the generated tower replaced by design) never blocks;
    anything else does, and the building is skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    labels = set()
    for i in clear._hits(q, 50.0):   # noqa: SLF001  (same shared module; blocked_by only reports the first hit)
        b = clear.boxes[i][0]
        if b is None:
            continue
        labels.add(clear.boxes[i][1])
    real = sorted(l for l in labels if not l.startswith(IGNORE_PREFIXES))
    gen = sorted(l for l in labels if l.startswith("towx_"))
    if real:
        extra = f" (+{len(real) - 1} more)" if len(real) > 1 else ""
        log(f"{what}: skipped, box blocked by {real[0]}{extra}")
        return False
    if gen:
        log(f"{what}: generated tower {gen[0]} on the block is replaced by design; building anyway")
    return True


def lit_quad(b, sg, a, off, g0, g1, w):
    """One seeded emissive interior pane behind the glass (one-sided, facing out: invisible from inside)."""
    r = b.rng.random()
    if r > 0.42:
        return 0
    m = b.m
    key, mat = ("litwarm", m["litwarm"]) if r < 0.30 else ("litcool", m["litcool"])
    sx, sy = sg.at(a, off)
    b.pt.quad(key, mat, sx, sy, g0, g1, w, sg.yaw)
    return 1


def detail_lit_glass(b, kind):
    """Emissive interior panes in a seeded ~42% of bays (warm 30 / cool 12), set behind the glass line: clear of
    every pane, mullion, frame and slab face. Returns the pane count."""
    s, L = b.spec, b.levels
    n = 0
    if kind == "midrise":
        for name in ("front", "right", "back", "left"):
            sg = b.S[name]
            nb = max(2, int(round(sg.L / s["bay"])))
            if name == "front":
                nb += nb % 2
            bw = sg.L / nb
            skip = set(range(nb // 2 - 2, nb // 2 + 2)) if name == "front" else set()
            for j in range(0, b.top):
                zf = L[j]
                if j == 0:
                    g0, g1 = zf + 84.0, zf + 556.0     # ground-ring tall windows (F1+80..F1+560)
                    w = s["win"] - 12.0
                else:
                    g0, g1 = zf + 94.0, zf + 316.0     # upper punched windows (zf+90..zf+320)
                    w = s["win"] - 12.0
                for i in range(nb):
                    if i in skip:
                        continue
                    n += lit_quad(b, sg, (i + 0.5) * bw, -70.0, g0 + 4.0, g1 - 4.0, w)
    elif kind == "retail":
        for name in ("front", "right", "back", "left"):
            sg = b.S[name]
            cnt = max(2, int(round(sg.L / 300.0)))
            bw = sg.L / cnt
            for j in range(1, b.top):
                g0, g1 = L[j] + 94.0, L[j + 1] - BT.SLAB - 14.0
                if g1 - g0 < 40.0:
                    continue
                for i in range(cnt):
                    n += lit_quad(b, sg, (i + 0.5) * bw, -60.0, g0, g1, bw - 10.0)
    elif kind == "residential":
        for j in range(0, b.top):
            zf, zn = L[j], L[j + 1]
            if j == 0:
                for name in ("front", "right", "back", "left"):
                    sg = b.S[name]
                    nb = max(2, int(round(sg.L / s["bay"])))
                    if name == "front":
                        nb += nb % 2
                    bw = sg.L / nb
                    skip = set(range(nb // 2 - 2, nb // 2 + 2)) if name == "front" else set()
                    for i in range(nb):
                        if i in skip:
                            continue
                        n += lit_quad(b, sg, (i + 0.5) * bw, -70.0, zf + 84.0, zf + 516.0, s["win"] - 12.0)
            else:
                fr = b.S["front"]
                for i in range(b.na):
                    a0, a1 = i * b.aw, (i + 1) * b.aw
                    n += lit_quad(b, fr, (a0 + a1) / 2.0, -60.0, zf + 7.0, zn - BT.SLAB - 5.0, (a1 - a0) - 60.0)
                bk = b.S["back"]
                nb_b = max(2, int(round(bk.L / s["bay"])))
                bw_b = bk.L / nb_b
                wb = b.HW - 1412.0
                skip_b = {i for i in range(nb_b) if (i + 0.5) * bw_b < wb or (i + 0.5) * bw_b > bk.L - wb}
                for a0, a1 in BT.Bld.ranges(nb_b, bw_b, set(range(nb_b)) - skip_b):
                    n += lit_quad(b, bk, (a0 + a1) / 2.0, -60.0, zf + 7.0, zn - BT.SLAB - 5.0, (a1 - a0) - 60.0)
                for name in ("left", "right"):
                    sg = b.S[name]
                    nb = max(2, int(round(sg.L / s["bay"])))
                    bw = sg.L / nb
                    for i in range(nb):
                        n += lit_quad(b, sg, (i + 0.5) * bw, -70.0, zf + 94.0, zf + 296.0, s["win"] - 12.0)
    return n


def detail_lobby_cove(b, runs):
    """A warm emissive line across the entrance glazing just under the lobby ceiling, inside the glass: clear of
    the panes (face -2), the mullions (inner face -6) and the portal head above. (The stone base bands behind the
    tall side windows would bury a perimeter run, so the cove stays on the open entrance glass.)"""
    m = b.m
    z1 = b.lobby_top
    for sg, a0, a1 in runs:
        if a1 - a0 < 20.0:
            continue
        b.pt.sbox(sg, "lobbycove", m["warm"], a0, a1, z1 - 12.0, z1 - 6.0, -27.0, 33.0,
                  collide=False, shadow=False)


def portal_span(b):
    """The entrance storefront glass span on the front run (midrise / residential ground ring): centre c, half
    2*bw - pw/2 either side. The cove stays 20 cm inside each jamb-side end."""
    sg = b.S["front"]
    s = b.spec
    nb = max(2, int(round(sg.L / s["bay"])))
    nb += nb % 2
    bw = sg.L / nb
    c = sg.L / 2.0
    half = 1.5 * bw - 20.0
    return [(sg, c - half, c + half)]


def detail_roof_trim(b):
    """Dark-metal guard railing round the roof edge (posts through both rails, tops above the top rail so no two
    faces are coplanar) and two exhaust cowls standing on the lift overrun. Returns (posts, rails, cowls)."""
    pt, m, FR = b.pt, b.m, b.FR
    u0, u1 = -b.HW + 60.0, b.HW - 60.0
    v0, v1 = 160.0, b.D - 60.0
    posts = rails = cowls = 0
    sides = [(u0, v0, u1, v0), (u1, v0, u1, v1), (u1, v1, u0, v1), (u0, v1, u0, v0)]
    for (au, av, bu, bv) in sides:
        length = abs(bu - au) + abs(bv - av)
        k = max(1, int(round(length / 150.0)))
        for i in range(k):                       # span posts; corners are added once below
            u = au + (bu - au) * i / k
            v = av + (bv - av) * i / k
            pt.box("railpost", m["black"], u - 3, u + 3, v - 3, v + 3, FR, FR + 110.0)
            posts += 1
        if au == bu:
            pt.box("rail", m["black"], au - 4, au + 4, min(av, bv), max(av, bv), FR + 96.0, FR + 104.0)
            pt.box("rail", m["black"], au - 2.5, au + 2.5, min(av, bv), max(av, bv), FR + 52.0, FR + 56.0)
        else:
            pt.box("rail", m["black"], min(au, bu), max(au, bu), av - 4, av + 4, FR + 96.0, FR + 104.0)
            pt.box("rail", m["black"], min(au, bu), max(au, bu), av - 2.5, av + 2.5, FR + 52.0, FR + 56.0)
        rails += 2
    for (cu, cv) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        pt.box("railpost", m["black"], cu - 3, cu + 3, cv - 3, cv + 3, FR, FR + 110.0)
        posts += 1
    lu0, lu1, lv0, lv1 = b.lift
    uc, vc = (lu0 + lu1) / 2.0, (lv0 + lv1) / 2.0
    base = b.core_top + 119.0                     # 1 cm into the overrun rail cap: no coplanar faces
    for du in (-600.0, 600.0):
        pt.box("vent", m["metal"], uc + du - 30, uc + du + 30, vc - 30, vc + 30, base, base + 80.0)
        pt.box("ventcap", m["black"], uc + du - 36, uc + du + 36, vc - 36, vc + 36,
               base + 79.0, base + 85.0)
        cowls += 1
    return posts, rails, cowls


def detail_blades(b):
    """Small lit projecting sign panels at the front shopfront boundaries clear of the entrance hall."""
    s, m = b.spec, b.m
    sg = b.S["front"]
    W, F1 = b.W, b.F1
    bounds = [i * (W / 2.0 - 700.0) / 3.0 for i in range(4)]
    bounds += [W / 2.0 + 700.0 + i * (W / 2.0 - 700.0) / 3.0 for i in range(4)]
    n = 0
    for k, a in enumerate(bounds[1:-1]):
        if abs(a - W / 2.0) < 800.0:              # the entrance hall bay: no blade
            continue
        b.pt.sbox(sg, "bladeframe", m[s["frame"]], a - 7, a + 7, F1 + 426.0, F1 + 514.0, 60.0, 2.0,
                  collide=False, shadow=False)
        b.pt.sbox(sg, "blade", m["signs"][k % len(m["signs"])], a - 5, a + 5, F1 + 430.0, F1 + 510.0,
                  64.0, 6.0, collide=False, shadow=False)
        n += 1
    return n


def build_kind(kind, tag, block, origin, yaw, floors, look, z, name):
    """Build one building exactly as building_types.build does (same pieces, same places), plus this pass's
    detail work before the instanced parts flush. Returns the base report plus detail counts."""
    cls = BT.CLASSES[kind]
    spec = BT.LOOKS[kind][look]
    name = name or look.upper()
    b = cls(tag, block, origin, yaw, floors - 2, look, z, name, spec)
    BK._log(f"{block}: {kind}/{look} '{name}', {floors} floors, facing yaw {b.yaw:.0f}, ground z {z:.1f}, "
            f"roof z {b.FR:.0f} ({b.FR - z:.0f} cm above ground), plan {b.W:.0f} x {b.D:.0f}")
    if kind == "midrise":
        b.forecourt_gen(BT.FORECOURT["midrise"], b.HW + 600.0, spec["plaza"], 400.0)
        b.slabs()
        b.lights()
        b.ground_ring()
        b.upper()
        b.entrance()
        b.core()
        BK.Tower.lobby_fittings(b)
        b.roof()
        b.plaque_gen("AVAILABLE", "OFFICES TO LET", -(b.dh + 250.0))
        cove = portal_span(b)
    elif kind == "retail":
        b.layout()
        b.forecourt_gen(BT.FORECOURT["retail"], b.HW + 800.0, "pavers", 350.0, palms=True, bollards=False,
                        ring=(800.0, 600.0))
        b.slabs()
        b.lights()
        b.ground_ring()
        b.upper()
        b.core()
        b.interior()
        b.roof()
        b.plaque_gen("AVAILABLE", "SHOPS TO LET", -(350.0 + 250.0))
        sg = b.S["front"]
        c = sg.L / 2.0
        cove = [(sg, c - 700.0, c + 700.0)]
    else:
        b.forecourt_gen(BT.FORECOURT["residential"], b.HW + 600.0, spec["plaza"], 400.0)
        b.slabs()
        b.lights()
        b.ground_ring()
        b.upper()
        b.entrance()
        b.core()
        b.apartments()
        b.lobby()
        b.roof()
        b.plaque_gen("AVAILABLE", "APARTMENTS TO LET", -(b.dh + 250.0))
        cove = portal_span(b)
    nlit = detail_lit_glass(b, kind)
    detail_lobby_cove(b, cove)
    posts, rails, cowls = detail_roof_trim(b)
    nblade = detail_blades(b) if kind == "retail" else 0
    kinds, n = b.wrap_up()
    checks = b.check()
    for nm, ok, detail in checks:
        BK._log(f"  check {'OK  ' if ok else 'FAIL'} {nm}: {detail}")
    rep = dict(actors=0, instanced=kinds, instances=n, height=b.FR - z,
               checks=checks, ok=all(c[1] for c in checks),
               lit=nlit, posts=posts, rails=rails, cowls=cowls, blades=nblade)
    if kind == "residential":
        rep["balconies"] = b.nbalc
    if kind == "retail":
        rep["shops"] = len(b.units)
        rep["awnings"] = b.n_awning
    return b, rep


def footprint(block, origin, yaw, W, D, fc):
    """World AABB of the tower frame plus forecourt (u half-width HW+1000, v from -fc-200 to D+700),
    clamped to the block so the neighbours' street furniture can't veto a reserved block."""
    x0, x1, y0, y1 = CP.block(block)
    o = (round(math.cos(math.radians(yaw)), 9), round(math.sin(math.radians(yaw)), 9))
    u, w = (-o[1], o[0]), (-o[0], -o[1])
    pts = [(origin[0] + u[0] * su + w[0] * sv, origin[1] + u[1] * su + w[1] * sv)
           for su in (-W / 2.0 - 1000.0, W / 2.0 + 1000.0) for sv in (-fc - 200.0, D + 700.0)]
    return (max(min(p[0] for p in pts), min(x0, x1)), min(max(p[0] for p in pts), max(x0, x1)),
            max(min(p[1] for p in pts), min(y0, y1)), min(max(p[1] for p in pts), max(y0, y1)))



def blocks_with_ours():
    """Blocks that already carry one of this job's buildings (from the actors' bounds, before they are cleared). A
    re-run must not lose a building because a later job dressed the street round it: on these blocks a clearance
    veto is logged and the building goes back up anyway."""
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = set()
    for a in ea.get_all_level_actors():
        if not a.get_actor_label().startswith(P):
            continue
        try:
            c = a.get_actor_bounds(False)[0]
        except Exception:   # noqa: BLE001
            continue
        for b in CP.blocks():
            x0, x1, y0, y1 = CP.block(b)
            if min(x0, x1) <= c.x <= max(x0, x1) and min(y0, y1) <= c.y <= max(y0, y1):
                out.add(b)
                break
    return out


def run():
    had = blocks_with_ours()
    if had:
        log(f"blocks that had our building before this run: {sorted(had)}")
    log(f"cleared {BK.clear_prefix(P)} {P} actors")
    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") in KINDS]
    others = [(b, e.get("kind")) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") not in KINDS]
    if others:
        log(f"REAL_BUILDINGS blocks of another kind (not this job, skipped): {others}")
    log(f"REAL_BUILDINGS kinds {KINDS}: {[(b, e['kind']) for b, e in entries]}")
    skip = needs_grading()
    BT.type_materials = neutral_city_materials     # neutral palette at the script boundary; the kit stays untouched
    BT.begin(P, FOLDER, log)
    lit_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    built = failed = 0
    for block, e in entries:
        try:
            kind = e["kind"]
            zone = CP.ZONE.get(block)
            if block not in CP.blocks():
                raise ValueError(f"{block} is not a city_plan block")
            if zone in ("enterable", "landmark", "growth"):
                log(f"{block}: skipped, zone {zone} is not for this job (job 17 / landmark / growth)")
                continue
            if block in skip:
                log(f"{block}: skipped (needs_grading)")
                continue
            lo, hi = BT.FLOORS[kind]
            floors = int(e.get("floors", (lo + hi) // 2))
            if not lo <= floors <= hi:
                raise ValueError(f"{block}: {kind} floors {floors} outside {lo}..{hi}")
            look = e.get("variant") or sorted(BT.LOOKS[kind])[0]
            if look not in BT.LOOKS[kind]:
                raise ValueError(f"{block}: {kind} look {look!r}: one of {sorted(BT.LOOKS[kind])}")
            facing = e.get("facing") or BK.facing_toward(block)
            fc = BT.forecourt_for(kind)
            origin, yaw = BK.block_origin(block, facing, fc)
            x0, x1, y0, y1 = CP.block(block)
            z, what = ground_top((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if z is None or not (G - 100.0 <= z <= G + 300.0):
                log(f"{block}: ground trace gave {z} ({what}); using the plan ground z {G:.0f}")
                z = G
            else:
                log(f"{block}: ground top z {z:.1f} ({z - G:+.1f} cm from plan ground) from a trace that hit {what}")
            log(f"{block}: {kind} '{look}' faces {facing} (yaw {yaw:.0f}), forecourt {fc:.0f}, origin {origin[0]:.0f}, {origin[1]:.0f}")
            spec = BT.LOOKS[kind][look]
            qx0, qx1, qy0, qy1 = footprint(block, origin, yaw, spec["W"], spec["D"], fc)
            top = z + floors * CP.STOREY + 2000.0   # roof + mast + aviation ball, with margin
            if not spot_ok(clear, qx0, qx1, qy0, qy1, z - 50.0, top, f"{block} {kind}"):
                if block not in had:
                    continue
                log(f"{block}: our building stood here before this run; rebuilding it anyway")
            before = len(BK.K.made)
            b, rep = build_kind(kind, block.replace("-", "").lower(), block, origin, yaw, floors,
                                look, z, e.get("name"))
            rep["actors"] = len(BK.K.made) - before
            clear.claim(qx0, qx1, qy0, qy1, z - 50.0, top)
            built += 1
            extra = "".join(f", {k} {v}" for k, v in rep.items() if k in ("shops", "awnings", "balconies"))
            extra += f", lit {rep['lit']}, rails {rep['posts']}p/{rep['rails']}r, cowls {rep['cowls']}"
            if rep.get("blades"):
                extra += f", blades {rep['blades']}"
            log(f"{block}: built {rep['actors']} actors ({rep['instanced']} instanced, {rep['instances']} instances{extra}), "
                f"{rep['height'] / 100:.0f} m high, checks {'all OK' if rep['ok'] else 'FAILED, see above'}")
        except Exception as ex:   # noqa: BLE001
            failed += 1
            log(f"{block}: FAILED {ex}\n{traceback.format_exc()}")
    log(f"done: {built} buildings built, {failed} failed, {len(BK.K.made)} actors in {FOLDER}")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
except Exception:   # noqa: BLE001
    pass
unreal.log("CITYBLDGTYPES " + " | ".join(LOG)[-1500:])
