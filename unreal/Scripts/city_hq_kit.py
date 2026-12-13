"""Job 22, city_hq_kit: our HQ tower copied to a few places in the city, as real, walk-in, empty office towers
(label prefix hqk_, folder City/RealBuildings, new assets in /Game/City/RealBuildings).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."

What it builds: for every entry of city_plan.REAL_BUILDINGS whose kind is "hq", one tower from building_kit.py (read its
docstring: our HQ's proportions and black grid, bronze fins, marble pilasters, deep canopy with an invented name on the
fascia and a roof parapet, on top of city_enterable's walk-in system: double-height lobby with a real open doorway,
four lifts with closed chrome doors, a walkable stair to the roof, slabs every 380 cm with collision and core holes,
ceiling lights, the one-sided double-skin curtain wall, an AVAILABLE plaque). The entrance faces the street on the
side of the block that points at the HQ / Paseo. Floors and look come from the entry:
    B-N2  "hq"      14 floors  BRIGHTWATER HOUSE   blue-grey glass, black grid, bronze fins (our look)
    B-S2  "silver"  22 floors  ARGENT COURT        silver glass, light-metal grid, setback terrace, louvre screen
    C-S1  "bronze"  30 floors  COPPERGATE TOWER    bronze glass, dark bronze fins, chamfered corners, lit crown
    C-N2  "dark"    38 floors  NORTHLIGHT TOWER    dark glass, stone bands, glowing glass lantern on the roof
Ground: each block may stand on a lot plinth from the city grid job (gridx_), so the ground top is measured with a
downward line trace at the block centre (our own hqk_ and the generated towx_ actors are ignored) and the tower is
built from there; the value is logged. Blocks in city_grid_terrain.json's needs_grading are skipped.

Swapping a downtown skyscraper for one of these: add ONE line to REAL_BUILDINGS in city_plan.py, for example
    "C-S2": {"kind": "hq", "variant": "bronze", "floors": 26, "name": "HARBOUR GATE"},
then re-run city_towers.py (it skips every block listed there) and this script. Remove the line and re-run both to put
the generated tower back. Do not list B-N1 / B-S1 (the empty towers of job 17, entx_) or the landmark C-N1 here.

After building it checks and logs: the lobby doorway is clear, every slab has its core holes, the stair reaches the roof,
the tower fits inside its block with the forecourt.

Photoreal pass (job 100, pass_city_hq_kit_r, Dec 13): edits this script in place (same prefix hqk_, same folder).
Nothing the base job places is moved, resized or re-materialled. On top of each tower it adds:
- lit office glass: per bay per floor, a seeded ~42% of bays get a warm or cool emissive interior pane set 40 cm
  inside the glass line (clear of the mullions at -6..+10, the blind boxes down to -31.5 and the slab faces);
- lobby cove: a warm emissive perimeter line just under the lobby ceiling, 18..30 cm inside the glass on every run;
- roof trim: a chrome guard railing (posts + top and mid rails) round the final-tier roof, plus two exhaust cowls on
  the lift overrun for every variant except "dark", whose glowing lantern is left alone.
Clearance: each tower's shaft-plus-forecourt box is checked with city_clear.Clearance before building. The generated
towx_ tower that stood on these blocks is replaced by design, so towx_ labels never block (logged); any other blocker
skips that tower (logged). Plaza surfacing under 40 cm is ground, not an obstacle, per city_clear.
No people, no real brands, no new lights that cast shadows (emissive only; the kit's own interior lights are kept).

Fix (job 159, fix_city_hq_kit, Dec 13): the roof railing follows the final tier's chamfered roof outline instead of a
plain rectangle. The bronze tower's roof corners are cut 250 cm, so the rectangle's corner posts stood past the slab
in mid-air; the railing now has a diagonal run across each chamfer, with the posts and both rails on the slab.

Removes: only actors labelled hqk_*. Safe to re-run. Never saves anything.
Run in the live editor:   py "Scripts/city_hq_kit.py"
Log: city_hq_kit.txt next to this script.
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
import city_clear as CC  # noqa: E402
importlib.reload(CC)

P = "hqk_"
FOLDER = "City/RealBuildings"
ASSETS = BK.ASSETS
G = CP.G
LOG = []
IGNORE_PREFIXES = ("hqk_", "towx_")      # our own pieces, and the generated tower that stood on the block
LIT_READY = False


def log(s):
    LOG.append(str(s))
    unreal.log("city_hq_kit: " + str(s))


def needs_grading():
    """Blocks job 15 marked needs_grading (same reading as city_towers.py); empty set if the file is missing."""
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
    """Top of the ground at x, y: a downward complex line trace from 60 m above the plaza level. Our own hqk_ and the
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


def lit_materials():
    """Warm and cool emissive interior panes for the lit bays (pass addition, in this job's asset folder)."""
    global LIT_READY
    if LIT_READY:
        return
    BK.K.mats["litwarm"] = BK.flat("M_RB_LitWarm", (1.0, 0.70, 0.40), 0.55, glow=5.0)
    BK.K.mats["litcool"] = BK.flat("M_RB_LitCool", (0.70, 0.82, 1.0), 0.45, glow=3.5)
    LIT_READY = True
    log("lit glass materials ready: M_RB_LitWarm, M_RB_LitCool in /Game/City/RealBuildings")


def spot_ok(clear, x0, x1, y0, y1, z0, z1, what):
    """Clearance verdict for one tower box. towx_ (the generated tower replaced by design) never blocks; anything
    else does, and the tower is skipped."""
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


def detail_lit_glass(t):
    """An emissive interior pane in a seeded ~42% of office bays (warm 70 / cool 30), 40 cm inside the glass line so
    it sits behind the mullions (-6..+10), the blind boxes (down to -31.5) and the inner glass (-2), clear of every
    slab face by 4 cm. Returns the pane count."""
    m, rng = t.m, t.rng
    n = 0
    for tier in t.tiers:
        for sg in t.segs(tier):
            nb = max(1, int(round(sg.L / BK.UBAY)))
            bw = sg.L / nb
            for j in range(max(1, tier.i0), tier.i1):
                z = t.levels[j]
                g0, g1 = z + 60.0, z + BK.STOREY - BK.SLAB
                for i in range(nb):
                    r = rng.random()
                    if r > 0.42:
                        continue
                    warm = r < 0.30
                    sx, sy = sg.at((i + 0.5) * bw, -40.0)
                    t.pt.quad("litwarm" if warm else "litcool", m["litwarm"] if warm else m["litcool"],
                              sx, sy, g0 + 4.0, g1 - 4.0, bw - 10.0, sg.yaw)
                    n += 1
    return n


def detail_lobby_cove(t):
    """A warm emissive line round the lobby just under its ceiling, 18..30 cm inside the glass on every run: clear
    of the mullions (inner face -6) and the transom band far below."""
    m = t.m
    z1 = t.lobby_top
    for sg in t.segs(t.tiers[0]):
        t.pt.sbox(sg, "lobbycove", m["warm"], 0.0, sg.L, z1 - 12.0, z1 - 6.0, -18.0, 30.0,
                  collide=False, shadow=False)


def roof_outline(ft, inset):
    """The final tier's roof edge inset by `inset`, following the chamfered corners: a closed polygon of (u, v)
    points in the tower frame (4 points for a square tier, 8 when the corners are chamfered). The diagonal runs are
    offset perpendicular to the chamfer, so every vertex stands on the roof slab."""
    u0, u1 = ft.u0 + inset, ft.u1 - inset
    v0, v1 = ft.v0 + inset, ft.v1 - inset
    g = inset * (math.sqrt(2.0) - 1.0)          # how far an inset diagonal meets the inset side from the corner
    if ft.c < inset - g:                        # square, or a chamfer the inset swallows whole
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return [(ft.u0 + ft.c + g, v0), (ft.u1 - ft.c - g, v0),
            (u1, ft.v0 + ft.c + g), (u1, ft.v1 - ft.c - g),
            (ft.u1 - ft.c - g, v1), (ft.u0 + ft.c + g, v1),
            (u0, ft.v1 - ft.c - g), (u0, ft.v0 + ft.c + g)]


def detail_roof_trim(t):
    """Chrome guard railing along the final-tier roof outline (posts through both rails, tops above the top rail so no
    two faces are coplanar) and, except on the lantern variant, two exhaust cowls standing on the lift overrun.
    Returns (posts, rails, cowls)."""
    pt, m = t.pt, t.m
    ft = t.final_tier()
    inset = 55.0 if t.spec["top"] == "lantern" else 70.0
    FR = t.FR
    posts = rails = cowls = 0
    outline = roof_outline(ft, inset)
    for k, p in enumerate(outline):
        q = outline[(k + 1) % len(outline)]
        du, dv = q[0] - p[0], q[1] - p[1]
        length = math.hypot(du, dv)
        n = max(1, int(round(length / 150.0)))
        for i in range(n):                       # one post per span start: a corner is the next run's start, added once
            u, v = p[0] + du * i / n, p[1] + dv * i / n
            pt.box("railpost", m["chrome"], u - 3, u + 3, v - 3, v + 3, FR, FR + 110.0)
            posts += 1
        mx, my = pt.wxy((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        yaw = pt.wdir_yaw(du, dv)
        pt.rbox("rail", m["chrome"], mx, my, FR + 96.0, FR + 104.0, length, 8.0, yaw)
        pt.rbox("rail", m["chrome"], mx, my, FR + 52.0, FR + 56.0, length, 4.0, yaw)
        rails += 2
    if t.spec["top"] != "lantern":
        lu0, lu1, lv0, lv1 = t.lift
        uc, vc = (lu0 + lu1) / 2.0, (lv0 + lv1) / 2.0
        base = t.core_top + 119.0            # 1 cm into the overrun cap: no coplanar faces
        for du in (-600.0, 600.0):
            pt.box("vent", m["metal"], uc + du - 30, uc + du + 30, vc - 30, vc + 30, base, base + 80.0)
            pt.box("ventcap", m["black"], uc + du - 36, uc + du + 36, vc - 36, vc + 36,
                   base + 80.0, base + 86.0)
            cowls += 1
    return posts, rails, cowls


def build_tower(block, entry, origin, yaw, floors, ground):
    """One tower exactly as BK.build_hq_tower builds it (same pieces, same places), plus this pass's detail work
    before the instanced parts flush. Returns the base report plus detail counts."""
    if BK.K.mats is None or BK.K.P != P:
        BK.begin(P, FOLDER, log)
    else:
        BK.K.log, BK.K.FOLDER = log, FOLDER
    lit_materials()
    before = len(BK.K.made)
    tag = block.replace("-", "").lower()
    name = entry.get("name") or entry.get("variant", "hq").upper()
    t = BK.Tower(tag, block, origin, yaw, floors, entry.get("variant", "hq"), ground, name)
    log(f"{block}: {entry.get('variant', 'hq')} '{name}', {floors} floors, facing yaw {t.yaw:.0f}, "
        f"ground z {ground:.1f}, roof z {t.FR:.0f} ({t.FR - ground:.0f} cm above ground), "
        f"{len(t.tiers)} tier(s), plan {t.W:.0f} x {t.D:.0f}")
    t.forecourt()
    t.slabs()
    t.lights()
    for tier in t.tiers:
        if tier.i0 == 0:
            t.lobby_facade(tier)
        t.office_facade(tier)
    t.entrance()
    t.core()
    t.lobby_fittings()
    t.roof()
    t.plaque()
    nlit = detail_lit_glass(t)
    detail_lobby_cove(t)
    posts, rails, cowls = detail_roof_trim(t)
    kinds, n = t.finish()
    checks = t.check()
    for nm, ok, detail in checks:
        log(f"  check {'OK  ' if ok else 'FAIL'} {nm}: {detail}")
    log(f"{block}: pass detail: {nlit} lit panes, lobby cove, {posts} railing posts, {rails} rails, {cowls} cowls")
    rep = dict(actors=len(BK.K.made) - before, instanced=kinds, instances=n, height=t.FR - ground,
               checks=checks, ok=all(c[1] for c in checks))
    rep.update(nlit=nlit, posts=posts, rails=rails, cowls=cowls)
    return rep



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
    clear = CC.Clearance(own_prefix=P, log=log)
    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") == "hq"]
    others = [b for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") != "hq"]
    if others:
        log(f"REAL_BUILDINGS blocks of another kind (not this job): {others}")
    log(f"REAL_BUILDINGS kind hq: {[b for b, _ in entries]}")
    skip = needs_grading()
    BK.begin(P, FOLDER, log)
    lit_materials()
    built = failed = 0
    reports = {}
    for block, e in entries:
        try:
            zone = CP.ZONE.get(block)
            if block not in CP.blocks():
                raise ValueError(f"{block} is not a city_plan block")
            if zone in ("enterable", "landmark", "growth"):
                log(f"{block}: skipped, zone {zone} is not for this job (job 17 / landmark / growth)")
                continue
            if block in skip:
                log(f"{block}: skipped (needs_grading)")
                continue
            floors = int(e.get("floors", 14))
            if not 8 <= floors <= 40:
                raise ValueError(f"{block}: floors {floors} outside 8..40")
            facing = e.get("facing") or BK.facing_toward(block)
            origin, yaw = BK.block_origin(block, facing)
            x0, x1, y0, y1 = CP.block(block)
            z, what = ground_top((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if z is None or not (G - 100.0 <= z <= G + 300.0):
                log(f"{block}: ground trace gave {z} ({what}); using the plan ground z {G:.0f}")
                z = G
            else:
                log(f"{block}: ground top z {z:.1f} ({z - G:+.1f} cm from plan ground) from a trace that hit {what}")
            log(f"{block}: entrance faces {facing} (yaw {yaw:.0f}), origin {origin[0]:.0f}, {origin[1]:.0f}")
            variant = e.get("variant", "hq")
            if variant not in BK.VARIANTS:
                raise ValueError(f"{block}: variant {variant!r}: one of {sorted(BK.VARIANTS)}")
            spec = BK.VARIANTS[variant]
            # Shaft plus the raised forecourt pieces (planters to +-3500, canopy, plaque): the tower frame's u
            # axis runs across the entrance, i.e. along the world axis perpendicular to the facing, and w points
            # into the building, so world = origin + u*su + w*sv. The box is clamped to the block so the
            # neighbours' street furniture can't veto a reserved block; surfacing under 40 cm is ground anyway.
            o = (round(math.cos(math.radians(yaw)), 9), round(math.sin(math.radians(yaw)), 9))
            u = (-o[1], o[0])
            w = (-o[0], -o[1])
            corners = [(origin[0] + u[0] * su + w[0] * sv, origin[1] + u[1] * su + w[1] * sv)
                       for su in (-3550.0, 3550.0) for sv in (-2700.0, spec["D"] + 50.0)]
            qx0 = max(min(c[0] for c in corners), min(x0, x1))
            qx1 = min(max(c[0] for c in corners), max(x0, x1))
            qy0 = max(min(c[1] for c in corners), min(y0, y1))
            qy1 = min(max(c[1] for c in corners), max(y0, y1))
            top = z + (floors * CP.STOREY) + 1250.0   # mast + aviation ball on the lantern tower
            if not spot_ok(clear, qx0, qx1, qy0, qy1, z + 50.0, top, f"{block} tower+forecourt"):
                if block not in had:
                    continue
                log(f"{block}: our building stood here before this run; rebuilding it anyway")
            clear.claim(qx0, qx1, qy0, qy1, z + 50.0, top)
            rep = build_tower(block, e, origin, yaw, floors, z)
            reports[block] = rep
            built += 1
            log(f"{block}: built {rep['actors']} actors ({rep['instanced']} instanced, {rep['instances']} instances), "
                f"{rep['height'] / 100:.0f} m high, checks {'all OK' if rep['ok'] else 'FAILED, see above'}")
        except Exception as ex:   # noqa: BLE001
            failed += 1
            log(f"{block}: FAILED {ex}\n{traceback.format_exc()}")
    log(f"done: {built} towers built, {failed} failed, {len(BK.K.made)} actors in {FOLDER}")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
except Exception:   # noqa: BLE001
    pass
unreal.log("CITYHQKIT " + " | ".join(LOG)[-1500:])
