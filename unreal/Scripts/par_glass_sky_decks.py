"""par_glass_sky_decks: glass-floor sky decks off tall downtown towers (job 943).

SWARM.md job table, row 943, word for word:
"| 943 | `par_glass_sky_decks` | Glass-floor sky decks: cantilevered glass decks off tall towers with lounge chairs, rails and a small bar | `pgsdx_` | `City/Paradise/GlassSkyDecks` |  | open |"

SWARM.md, "### Passes on 825-917 and paradise layer 11 (918-958, Dec 14)", word for word
(the part that governs this job): "918-940 are photoreal passes on done scripts by a
different AI family from the author; each pass also brings the script up to the merge
gate rules at the top of this file (assets only under /Game/Jobs/<job>/, no
tower/office paths, own prefix only), or the gate sends it back. 941-958 are add-only
hangouts for every family: own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces and every boat lane. The rideable ones (par_lagoon_zipline,
par_lazy_river_loop) must be usable by the user. Every merge gate and RULES.md rule
holds. No final pass."

What it builds (label prefix pgsdx_, folder City/Paradise/GlassSkyDecks, existing
project materials and meshes only, no new assets): up to three cantilevered
glass-floor sky decks, one per tall downtown tower, each jutting off a flat facade
high up with a big glass floor at the tip, glass rails, lounge chairs facing the
view, a small bar against the wall and a lit invented name on the tip fascia.
- Tower search: the same downtown blocks job 393 (par_observation_decks) dresses --
  towx_ generated towers first, then hqk_/bldk_/entx_ real buildings -- grouped by
  city_plan block. Ryan's tower is never a candidate (Clearance's protected area
  covers it) and the landmark supertall on district_plan.OBS_TOWER_BLOCK is skipped
  (job 62 crowned it). One deck per tower, at most three decks.
- Each face is tried bay side (+x) first, at 72-88% of the tower height and at least
  80 m up. The wall is found with horizontal traces from outside the tower at five
  heights through the deck section and five points across the deck width (for real
  buildings whose skin has no collision, the outermost part present at that height,
  as wonder_skybridges does). A spot qualifies only when every probe hits that
  tower's own actors and the wall spread over all twenty-five probes is at most
  60 cm, so the deck meets one flat piece of facade. The slab and canopy run back
  into the wall face (the tower is metres thick, so nothing pokes through) and every
  outward trace beyond the tip is clear air.
- The whole deck corridor (from 130 cm off the wall face to the tip, strut foot to
  canopy top) is checked with city_clear.Clearance(own_prefix="pgsdx_") before
  anything is queued, so a wall segment another job already dressed (a skybridge
  tube, a sky pool deck, an observation deck) or a neighbour tower in the way
  rejects the spot, logged. Decks stand clear of every earlier job's pieces.
- Each deck (12 m wide along the facade, projecting 8 m, floor at least 80 m up):
  * structure: pavers on a dark sub-slab over the rear half, deep dark fascia with
    a warm glow line, diagonal steel struts from the wall (on dark mounting plates)
    to the slab underside, longitudinal beams and a glass floor at the tip (four
    panes over steel cross beams, no slab under it) with warm pucks under the frame;
  * a full-height glass balustrade on steel posts all round the tip and sides, its
    side rails embedded into the wall so there is no gap at the ends;
  * a small bar against the wall under a slatted shade screen: dark counter with a
    recessed kick and pale stone top, back bar with a black panel, two lit bottle
    shelves and a warm strip, three stools; a glazed entry portal into the tower at
    one end of the wall and a tall lit window panel at the other;
  * two chaise loungers facing the view with a side table between them, two lounge
    chairs in a side group, long stone planters with the pack shrub
    (SM_ext_shrub) along the side rails, and the deck's invented name in lit
    letters on the tip fascia.
- Additions only. Destroys only its own pgsdx_ actors at the start (re-running is
  safe). Removes: nothing. Hides: nothing. Instanced: one ISM actor per part and
  material. No people, no real brands, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_glass_sky_decks.py"
Log: par_glass_sky_decks.txt next to this script.
Model: Muse Spark 1.3
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "pgsdx_"
FOLDER = "City/Paradise/GlassSkyDecks"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # lit storefront text material (job 18)

G = CP.G

# ------------------------------------------------------------------ deck size (cm, local: +x out from the wall, +y along it)
PROTRUDE = 800.0         # wall face to the tip
EMBED = 100.0            # slab runs this far back into the wall face
HW = 600.0               # half width (12 m decks)
GLASS_X0 = 380.0         # the glass floor starts here ...
GLASS_X1 = 786.0         # ... and butts the front fascia
RAIL_H = 110.0
SHADE_Z0, SHADE_Z1 = 288.0, 304.0
MIN_TOWER_H = 12000.0    # both tower and deck floor well up: tall business towers only
MIN_DECK_H = 8000.0
MAX_DECKS = 3
MIN_DECKS = 2
SPREAD_MAX = 60.0        # wall probes must agree within this (one flat facade piece)
PROBE_DZ = (-320.0, -120.0, 0.0, 120.0, 310.0)   # strut foot .. shade top
PROBE_LAT = (-500.0, -260.0, 0.0, 260.0, 500.0)
FRACS = (0.80, 0.76, 0.84, 0.72, 0.88)
FACES = ((1, 0), (0, 1), (0, -1), (-1, 0))        # bay side first
MAX_LIGHTS = 8

NAMES = ("GLASSWING", "VERTIGO", "CLEARVIEW")

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")

# Existing project materials only (all verified under unreal/Content on this branch); no new materials made.
MAT_PATHS = {
    "glass": "/Game/City/Enterable/M_Enterable_Glass",
    "glass_dark": "/Game/City/Enterable/M_Enterable_LobbyGlass",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "glow_white": "/Game/City/Signage/M_SGN_GlowWhite",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "leaf": "/Game/City/Plazas/M_PLZ_LeafA",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
}

L = []
COUNT = {}
LIGHTS = [0]
SHRUB_OK = [False]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ instancing
_sds = [None]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():                                  # flag ISM use, or Map Check warns
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material); flush turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self._add(key, sm, mat, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if abs(sx) < 0.4 or abs(sy) < 0.4 or abs(sz) < 0.4:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (key, x, y, z, sx, sy, sz))
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.4 or r < 0.4:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.4 or ry < 0.4 or rz < 0.4:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        used = set()
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            safe = re.sub(r"[^A-Za-z0-9_]", "_", mname)
            label = key if names[key] == 1 else "%s_%s" % (key, safe)
            base, n = label, 2
            while label in used:
                label = "%s_%d" % (base, n)
                n += 1
            used.add(label)
            ism_actor(label, mesh, mat, ts, shadow=("Glow" not in mesh and "glow" not in mname.lower()))
        n = sum(len(ts) for _m, ts in self.q.values())
        log("instanced %d pieces in %d ISM actors" % (n, len(self.q)))
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x out from the tower wall, +y along the facade, z up from the deck floor (oz)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, lz0, lz1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (lz0 + lz1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(lz1 - lz0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)


# ------------------------------------------------------------------ towers already in the level
def block_patterns():
    out = {}
    for b in CP.blocks():
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])") for f in forms]
    return out


def scan_towers():
    """One entry per city_plan block carrying a tower: every part's world bounds, the union box and the labels."""
    pats = block_patterns()
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(TOWER_PREFIXES):
            continue
        low = label.lower()
        block = None
        for b, ps in pats.items():
            if any(p.search(low) for p in ps):
                block = b
                break
        if block is None:
            continue
        try:
            org, ext = a.get_actor_bounds(False)
        except Exception as ex:      # noqa: BLE001
            log("tower scan: bounds failed for %s: %s" % (label, ex))
            continue
        box = (org.x - ext.x, org.x + ext.x, org.y - ext.y, org.y + ext.y, org.z - ext.z, org.z + ext.z)
        g = groups.setdefault(block, {"parts": [], "labels": set()})
        g["parts"].append((label, box))
        g["labels"].add(label)
    towers = []
    for block in sorted(groups):
        g = groups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "box": box, "labels": g["labels"], "parts": g["parts"],
                       "trust_traces": any(lab.startswith("towx_") for lab in g["labels"])})
    towers.sort(key=lambda t: (-(t["box"][5] - G), t["block"]))
    return towers


def own_actors():
    return [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]


def trace_in(clear, x, y, z, dx, dy, dist, ignore):
    """First hit from (x, y, z) along (dx, dy): (point, actor label) or None."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z),
                                               unreal.Vector(x + dx * dist, y + dy * dist, z),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    if a is not None and not isinstance(a, unreal.Actor):
        a = next((v for v in t if isinstance(v, unreal.Actor)), None)
    return t[5], (a.get_actor_label() if a is not None else "")


def lateral_range(tower, z, axisdx):
    """The tower's lateral extent (across the face) at height z, from the parts present there."""
    li = 2 if axisdx != 0 else 0
    lo = hi = None
    for _lab, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            lo = box[li] if lo is None else min(lo, box[li])
            hi = box[li + 1] if hi is None else max(hi, box[li + 1])
    if lo is None:
        lo, hi = tower["box"][li], tower["box"][li + 1]
        return lo, hi, False
    return lo, hi, True


def wall_coord_bounds(tower, z, lat, dx, dy):
    """Outermost facade coordinate along the face axis from the parts present at (z, lat), or None."""
    ai = 0 if dx != 0 else 2
    li = 2 if dx != 0 else 0
    best = None
    for _lab, box in tower["parts"]:
        if box[4] <= z <= box[5] and box[li] - 1.0 <= lat <= box[li + 1] + 1.0:
            v = box[ai + 1] if (dx > 0 or dy > 0) else box[ai]
            if best is None or (v > best if (dx > 0 or dy > 0) else v < best):
                best = v
    return best


def probe_candidate(clear, tower, dx, dy, frac, ignore):
    """Wall probes for one deck spot: (cand, "") or (None, reason). Every probe must land on this tower's own
    actors (traced towers) and agree within SPREAD_MAX, and the air beyond the tip must be clear."""
    box = tower["box"]
    tower_h = box[5] - G
    deck_z = G + frac * tower_h
    if tower_h - frac * tower_h < 900.0:
        return None, "too close to the roof"
    ai = 0 if dx != 0 else 2
    extent = box[ai + 1] - box[ai]
    lo, hi, present = lateral_range(tower, deck_z, dx)
    if not present or hi - lo < 2 * HW + 400.0:
        return None, "no %.0f m facade at that height (%.0f m present)" % (2 * HW / 100, (hi - lo) / 100)
    lat_c = (lo + hi) / 2.0
    # start point 18 m outside the bbox face, tracing back in
    if dx > 0:
        sx, sy = box[1] + 1800.0, lat_c
    elif dx < 0:
        sx, sy = box[0] - 1800.0, lat_c
    elif dy > 0:
        sx, sy = lat_c, box[3] + 1800.0
    else:
        sx, sy = lat_c, box[2] - 1800.0
    dist = extent + 3600.0
    coords = []
    for dz in PROBE_DZ:
        z = deck_z + dz
        for dlat in PROBE_LAT:
            lat = lat_c + dlat
            if dx != 0:
                px, py = sx, lat
            else:
                px, py = lat, sy
            if tower["trust_traces"]:
                hit = trace_in(clear, px, py, z, -dx, -dy, dist, ignore)
                if hit is None:
                    return None, "no wall trace at z %.0f, lat %.0f" % (z, dlat)
                pt, lab = hit
                if lab not in tower["labels"]:
                    return None, "trace hit %s instead of this tower at z %.0f, lat %.0f" % (lab or "unnamed", z, dlat)
                coords.append(pt.x if dx != 0 else pt.y)
            else:
                v = wall_coord_bounds(tower, z, lat, dx, dy)
                if v is None:
                    return None, "no part bounds at z %.0f, lat %.0f" % (z, dlat)
                coords.append(v)
    spread = max(coords) - min(coords)
    if spread > SPREAD_MAX:
        return None, "wall spread %.0f cm over the deck section (not one flat facade)" % spread
    wall = max(coords) if (dx > 0 or dy > 0) else min(coords)
    # clear air beyond the tip: traces out from just off the wall face
    for dlat in (-450.0, 0.0, 450.0):
        for dz in (60.0, 220.0):
            z = deck_z + dz
            if dx > 0:
                px, py = wall + 80.0, lat_c + dlat
            elif dx < 0:
                px, py = wall - 80.0, lat_c + dlat
            elif dy > 0:
                px, py = lat_c + dlat, wall + 80.0
            else:
                px, py = lat_c + dlat, wall - 80.0
            hit = trace_in(clear, px, py, z, dx, dy, PROTRUDE + 500.0, ignore)
            if hit is not None:
                pt, lab = hit
                along = (pt.x - px) * dx + (pt.y - py) * dy
                if along < PROTRUDE + 300.0:
                    return None, "%s %.1f m in front of the wall" % (lab or "something", along / 100)
    yaw = math.degrees(math.atan2(dy, dx))
    if dx != 0:
        ox, oy = wall, lat_c
    else:
        ox, oy = lat_c, wall
    return {"block": tower["block"], "dx": dx, "dy": dy, "yaw": yaw, "ox": ox, "oy": oy,
            "deck_z": deck_z, "frac": frac, "wall": wall, "lat_c": lat_c, "spread": spread,
            "tower_h": tower_h, "trust": tower["trust_traces"]}, ""


def corridor_box(cand, back):
    """World box of the deck corridor. back=True claims from the wall face; False checks from 130 cm off it
    (the host tower's own bounds end at the wall, so the check starts clear of them)."""
    yaw = cand["yaw"]
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)

    def pt(lx, ly):
        return cand["ox"] + c * lx - s * ly, cand["oy"] + s * lx + c * ly

    x0 = -EMBED if back else 130.0
    pts = [pt(x0, -HW - 80.0), pt(x0, HW + 80.0), pt(PROTRUDE + 80.0, -HW - 80.0), pt(PROTRUDE + 80.0, HW + 80.0)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), cand["deck_z"] - 340.0, cand["deck_z"] + 330.0)


# ------------------------------------------------------------------ furniture (local deck frame)
def stool(f, M, lx, ly):
    """Bar stool: the sitter faces -x, toward the bar and the wall; low back on the +x side."""
    f.cyl("stool_base", M["steel"], lx, ly, 0.0, 4.0, 22.0)
    f.cyl("stool_stem", M["steel"], lx, ly, 4.0, 74.0, 3.0)
    f.cyl("stool_ring", M["steel"], lx, ly, 29.0, 31.5, 17.0)
    f.cyl("stool_seat", M["black"], lx, ly, 74.0, 82.0, 21.0)
    f.box("stool_back", M["black"], lx + 20.0, ly, 96.0, 5.0, 40.0, 24.0)
    for sy in (-14.0, 14.0):
        f.box("stool_backpost", M["steel"], lx + 20.0, ly + sy, 80.0, 4.0, 4.0, 8.0)


def side_table(f, M, lx, ly):
    f.cyl("stable_base", M["dark"], lx, ly, 0.0, 5.0, 20.0)
    f.cyl("stable_stem", M["dark"], lx, ly, 5.0, 50.0, 3.5)
    f.cyl("stable_top", M["stone"], lx, ly, 50.0, 55.0, 30.0)
    f.cyl("stable_candle", M["glow"], lx, ly, 55.0, 58.0, 2.2)


def lounger(f, M, lx, ly):
    """Chaise lounger facing +x (out over the view): frame, two mattress cushions with a seam,
    a pitched head cushion, a pillow on its face and a folded throw at the foot."""
    g = f.sub(lx, ly, 0.0)
    g.box("lounge_frame", M["white"], 0.0, 0.0, 24.0, 184.0, 64.0, 8.0)
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            g.box("lounge_leg", M["steel"], sx, sy, 10.0, 8.0, 8.0, 20.0)
    g.box("lounge_mattress", M["white"], -56.0, 0.0, 32.5, 56.0, 58.0, 9.0)
    g.box("lounge_mattress", M["white"], 33.0, 0.0, 32.5, 118.0, 58.0, 9.0)
    g.box("lounge_head", M["white"], -62.0, 0.0, 54.0, 62.0, 54.0, 9.0, pitch=-30.0)
    g.box("lounge_pillow", M["black"], -76.0, 0.0, 66.0, 26.0, 34.0, 8.0, pitch=-30.0)
    g.box("lounge_throw", M["black"], 55.0, 4.0, 39.5, 52.0, 38.0, 5.0)


def lounge_chair(f, M, lx, ly):
    """Upholstered lounge chair facing +x, back tall on the -x side."""
    g = f.sub(lx, ly, 0.0)
    g.box("chair_plinth", M["dark"], -2.0, 0.0, 5.0, 68.0, 64.0, 10.0)
    g.box("chair_seat", M["white"], 4.0, 0.0, 26.0, 68.0, 72.0, 32.0)
    g.box("chair_back", M["white"], -36.0, 0.0, 49.0, 16.0, 76.0, 78.0)
    g.box("chair_cushion", M["black"], -22.0, 0.0, 61.0, 8.0, 56.0, 38.0)
    for s in (-1.0, 1.0):
        g.box("chair_arm", M["white"], -4.0, s * 40.0, 35.0, 78.0, 16.0, 50.0)


def planter_long(f, M, lx, ly, seed):
    """Stone planter (four walls, soil, coping) 320 long along local x, with pack shrubs on the soil."""
    x0, x1, y0, y1 = lx - 160.0, lx + 160.0, ly - 29.0, ly + 29.0
    f.slab("planter_wall", M["stone"], x0, x1, y0, y0 + 6.0, 0.0, 52.0)
    f.slab("planter_wall", M["stone"], x0, x1, y1 - 6.0, y1, 0.0, 52.0)
    f.slab("planter_wall", M["stone"], x0, x0 + 6.0, y0 + 6.0, y1 - 6.0, 0.0, 52.0)
    f.slab("planter_wall", M["stone"], x1 - 6.0, x1, y0 + 6.0, y1 - 6.0, 0.0, 52.0)
    f.slab("planter_soil", M["soil"], x0 + 6.0, x1 - 6.0, y0 + 6.0, y1 - 6.0, 46.0, 53.0)
    f.slab("planter_cope", M["concrete"], x0 - 3.0, x1 + 3.0, y0 - 3.0, y0 + 3.0, 52.0, 58.0)
    f.slab("planter_cope", M["concrete"], x0 - 3.0, x1 + 3.0, y1 - 3.0, y1 + 3.0, 52.0, 58.0)
    f.slab("planter_cope", M["concrete"], x0 - 3.0, x0 + 3.0, y0 + 3.0, y1 + 3.0, 52.0, 58.0)
    f.slab("planter_cope", M["concrete"], x1 - 3.0, x1 + 3.0, y0 + 3.0, y1 + 3.0, 52.0, 58.0)
    for k, dx in enumerate((-110.0, -55.0, 0.0, 55.0, 110.0)):
        wx, wy = f.w(lx + dx, ly)
        if SHRUB_OK[0]:
            s = 0.42 + 0.04 * ((seed + k * 3) % 3)
            f.b.mesh("shrub", SHRUB, None, wx, wy, f.oz + 53.0, float((seed * 37 + k * 83) % 360), s)
            count("shrub")
        else:
            f.ell("planter_shrub", M["leaf"], lx + dx, ly, 66.0, 28.0, 17.0, 14.0)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget used up: %s skipped" % label)
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log("  light %s not made: %s" % (label, e))


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit lettering just off a face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=222, b=178, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log("  text %s not made: %s" % (label, e))


# ------------------------------------------------------------------ one deck
def build_deck(b, M, cand, idx, name):
    f = Frame(b, cand["ox"], cand["oy"], cand["deck_z"], cand["yaw"])
    seed = idx * 131 + 7

    # ---- structure: sub-slab (rear only; nothing under the glass floor), fascia, beams
    f.slab("sub_slab", M["dark"], -EMBED, GLASS_X0, -HW, HW, -26.0, -12.0)
    for s in (-1.0, 1.0):
        f.slab("fascia_side", M["dark"], -EMBED, GLASS_X1, s * HW - 14.0, s * HW, -58.0, -6.0)
        gy0, gy1 = (s * HW, s * HW + 3.0) if s > 0 else (s * HW - 3.0, s * HW)
        f.slab("fascia_glow", M["glow"], -EMBED + 30.0, GLASS_X1 - 20.0, gy0, gy1, -46.0, -38.0)
    f.slab("fascia_front", M["dark"], GLASS_X1, PROTRUDE, -HW, HW, -92.0, -6.0)
    f.slab("fascia_glow", M["glow"], PROTRUDE, PROTRUDE + 3.0, -HW + 50.0, HW - 50.0, -80.0, -72.0)
    # longitudinal beams under the slab and the glass floor
    for yy in (-400.0, 0.0, 400.0):
        f.slab("beam_long", M["steel"], -20.0, GLASS_X0, yy - 8.0, yy + 8.0, -70.0, -26.0)
    beam_ys = (-588.0, -294.0, 0.0, 294.0, 588.0)
    for yy in beam_ys:
        f.slab("beam_glass", M["steel"], GLASS_X0, GLASS_X1, yy - 6.0, yy + 6.0, -24.0, -4.0)
    for xx in (GLASS_X0 + 8.0, 583.0, GLASS_X1 - 8.0):
        f.slab("beam_cross", M["steel"], xx - 5.0, xx + 5.0, -588.0, 588.0, -24.0, -4.0)
    for yy in (-400.0, -130.0, 130.0, 400.0):
        for xx in (GLASS_X0 + 100.0, 583.0):
            f.box("glass_puck", M["glow"], xx, yy, -26.0, 22.0, 22.0, 4.0)
    # diagonal struts from the wall up to the slab, on mounting plates mostly embedded in the wall face
    for yy in (-420.0, 0.0, 420.0):
        f.slab("strut_plate", M["dark"], -95.0, 7.0, yy - 42.0, yy + 42.0, -340.0, -270.0)
        dxr, dzr = 660.0, 276.0
        ln = math.hypot(dxr, dzr) + 24.0        # ends embed in plate and beam instead of just touching them
        f.box("strut_diag", M["steel"], 247.0, yy, -162.0, ln, 14.0, 14.0,
              pitch=math.degrees(math.atan2(dzr, dxr)))
    for yy in (-420.0, 0.0, 420.0):
        f.slab("strut_plate_glow", M["glow"], 7.0, 10.0, yy - 42.0, yy + 42.0, -312.0, -306.0)

    # ---- rear floor: border course (0.5 cm proud of the pavers) and running-bond pavers with open joints
    f.slab("border", M["stone"], -20.0, -2.0, -HW, HW, -0.7, 0.5)
    for s in (-1.0, 1.0):
        f.slab("border", M["stone"], -20.0, GLASS_X0, s * HW - 18.0 if s > 0 else -HW,
               s * HW if s > 0 else -HW + 18.0, -0.7, 0.5)
    f.slab("border", M["stone"], GLASS_X0 - 18.0, GLASS_X0, -HW + 18.0, HW - 18.0, -0.7, 0.5)
    row = 0
    y = -HW + 18.0
    while y < HW - 18.0:
        y1 = min(HW - 18.0, y + 60.0)
        x = -2.0 - (61.0 if row % 2 else 0.0)
        while x < GLASS_X0 - 18.0:
            x0 = max(-2.0, x)
            x1 = min(GLASS_X0 - 18.0, x + 120.0)
            if x1 - x0 > 10.0 and y1 - y > 10.0:
                f.slab("paver", M["concrete"], x0 + 1.0, x1 - 1.0, y + 1.0, y1 - 1.0, -6.0, 0.0)
            x += 122.0
        y += 62.0
        row += 1
    count("paver_row", row)

    # ---- glass floor tip: four panes, butting the beams below and the fascia and the border
    for i in range(len(beam_ys) - 1):
        f.slab("glass_floor", M["glass"], GLASS_X0 + 2.0, GLASS_X1, beam_ys[i] + 8.0, beam_ys[i + 1] - 8.0,
               -4.0, -0.6)
    count("glass_pane", len(beam_ys) - 1)

    # ---- glass balustrade: side rails embedded into the wall, front rail butted between them
    rail_y = HW - 14.0
    for s in (-1.0, 1.0):
        yy = s * rail_y
        xs = [-50.0]
        n = 6
        for i in range(1, n):
            xs.append(-50.0 + (GLASS_X1 - 14.0 + 50.0) * i / n)
        xs.append(GLASS_X1 - 14.0)
        for px in xs:
            f.box("rail_post", M["steel"], px, yy, (RAIL_H - 8.0) / 2.0, 6.0, 6.0, RAIL_H + 8.0)
        f.slab("rail_shoe", M["dark"], xs[0], xs[-1] + 3.0, yy - 4.0, yy + 4.0, -8.0, 12.0)
        f.slab("rail_top", M["steel"], xs[0] - 3.0, xs[-1] + 3.0, yy - 4.0, yy + 4.0, RAIL_H - 8.0, RAIL_H)
        for a, bnd in zip(xs[:-1], xs[1:]):
            f.slab("rail_glass", M["glass"], a + 3.2, bnd - 3.2, yy - 0.7, yy + 0.7, 12.0, RAIL_H - 8.0)
    fx = GLASS_X1 - 14.0
    ys = []
    n = 8
    for i in range(n + 1):
        ys.append(-rail_y + 2.0 * rail_y * i / n)
    for py in ys[1:-1]:
        f.box("rail_post", M["steel"], fx, py, (RAIL_H - 3.0) / 2.0, 6.0, 6.0, RAIL_H + 3.0)
    f.slab("rail_shoe", M["dark"], fx - 4.0, fx + 4.0, -rail_y + 4.0, rail_y - 4.0, -3.0, 12.0)
    f.slab("rail_top", M["steel"], fx - 4.0, fx + 4.0, -rail_y + 4.0, rail_y - 4.0, RAIL_H - 8.0, RAIL_H)
    for a, bnd in zip(ys[:-1], ys[1:]):
        f.slab("rail_glass", M["glass"], fx - 0.7, fx + 0.7, a + 3.2, bnd - 3.2, 12.0, RAIL_H - 8.0)

    # ---- small bar against the wall, under the slatted shade screen
    # back bar: cabinet, stone top, black panel, lit shelves with necked bottles, glow strip
    f.slab("backbar_cabinet", M["dark"], 12.0, 64.0, -400.0, 400.0, 0.0, 92.0)
    f.slab("backbar_top", M["stone"], 6.0, 76.0, -412.0, 412.0, 92.0, 99.0)
    f.slab("backbar_panel", M["black"], 8.0, 13.0, -400.0, 400.0, 99.0, 190.0)
    for si, zs in enumerate((126.0, 164.0)):
        f.slab("backbar_shelf", M["glow_white"], 16.0, 44.0, -380.0, 380.0, zs, zs + 3.0)
        nb = 18
        for k in range(nb):
            by = -340.0 + k * (680.0 / (nb - 1))
            f.cyl("bottle", M["bottle"], 30.0, by, zs + 3.0, zs + 27.0, 3.4)
            f.cyl("bottle_neck", M["bottle"], 30.0, by, zs + 27.0, zs + 34.0, 1.3)
            count("bottle")
    f.slab("backbar_strip", M["glow"], 40.0, 48.0, -380.0, 380.0, 184.0, 187.0)
    # counter: body on a recessed kick, stone top, finned front, footrail with brackets
    f.slab("bar_kick", M["black"], 215.0, 268.0, -280.0, 280.0, 0.0, 8.0)
    f.slab("bar_body", M["dark"], 205.0, 275.0, -292.0, 292.0, 8.0, 104.0)
    f.slab("bar_top", M["stone"], 192.0, 288.0, -306.0, 306.0, 104.0, 111.0)
    f.slab("bar_front_glow", M["glow"], 275.0, 278.0, -270.0, 270.0, 36.0, 90.0)
    yy = -270.0
    while yy <= 270.0:
        f.box("bar_fin", M["steel"], 278.0, yy, 56.0, 6.0, 6.0, 88.0)
        yy += 36.0
    f.box("bar_footrail", M["steel"], 302.0, 0.0, 26.0, 5.0, 560.0, 4.0)
    for k in range(4):
        f.box("bar_footrail_bracket", M["steel"], 291.0, -220.0 + k * 147.0, 25.0, 22.0, 4.0, 4.0)
    for k in range(3):
        sy = -176.0 + k * 176.0
        stool(f, M, 350.0, sy)
    count("bar_stool", 3)
    # slatted shade screen over the bar: steel frame, open slats, warm strip under the front beam
    f.slab("shade_frame_f", M["dark"], 350.0, 362.0, -330.0, 330.0, 296.0, SHADE_Z1)
    f.slab("shade_frame_b", M["dark"], -40.0, -28.0, -330.0, 330.0, 296.0, SHADE_Z1)
    for sy in (-330.0, 330.0):
        f.slab("shade_frame_s", M["dark"], -40.0, 362.0, sy - 6.0 if sy < 0 else sy,
               sy if sy < 0 else sy + 6.0, 296.0, SHADE_Z1)
    yy = -310.0
    while yy <= 310.0:
        f.slab("shade_slat", M["steel"], -30.0, 350.0, yy - 3.0, yy + 3.0, SHADE_Z0 - 10.0, SHADE_Z0)
        yy += 80.0
    f.slab("shade_glow", M["glow"], 200.0, 350.0, -300.0, 300.0, 292.0, 296.0)
    count("shade")
    # lit name on the tip fascia face, facing out over the view (fascia front is at lx PROTRUDE)
    tx, ty = f.w(PROTRUDE + 6.0, 0.0)
    spawn_text("sign%d" % idx, name, tx, ty, cand["deck_z"] - 49.0, cand["yaw"], 26.0)

    # ---- glazed entry portal into the tower (+y end of the wall) and a window panel (-y end)
    f.slab("portal_post", M["dark"], 0.0, 14.0, 448.0, 466.0, 0.0, 232.0)
    f.slab("portal_post", M["dark"], 0.0, 14.0, 576.0, 594.0, 0.0, 232.0)
    f.slab("portal_head", M["dark"], 0.0, 14.0, 448.0, 594.0, 218.0, 232.0)
    f.slab("portal_door", M["glass_dark"], 9.0, 13.0, 466.0, 576.0, 12.0, 218.0)
    f.slab("portal_door_rail", M["dark"], 9.0, 14.0, 466.0, 576.0, 12.0, 20.0)
    f.box("portal_handle", M["steel"], 17.0, 522.0, 105.0, 5.0, 5.0, 56.0)
    for hz in (82.0, 128.0):
        f.box("portal_handle_post", M["steel"], 14.5, 522.0, hz, 7.0, 4.0, 4.0)
    f.slab("portal_threshold", M["dark"], 0.0, 120.0, 448.0, 594.0, 0.0, 2.0)
    f.slab("window_glow", M["glow"], 0.0, 1.6, -594.0, -448.0, 24.0, 264.0)
    f.slab("window_panel", M["glass_dark"], 2.0, 8.0, -594.0, -448.0, 24.0, 264.0)
    f.slab("window_sill", M["dark"], 0.0, 12.0, -594.0, -448.0, 12.0, 24.0)
    f.slab("window_head", M["dark"], 0.0, 12.0, -594.0, -448.0, 264.0, 276.0)
    for wy in (-562.0, -532.0, -502.0):
        f.slab("window_mullion", M["steel"], 6.0, 12.0, wy - 3.0, wy + 3.0, 24.0, 264.0)

    # ---- loungers facing the view, lounge chairs behind them, planters along the rails
    f.slab("lounge_rug", M["black"], 560.0, 740.0, -365.0, 365.0, 0.3, 1.5)
    for ly in (-215.0, 215.0):
        lounger(f, M, 650.0, ly)
        count("lounger")
    side_table(f, M, 650.0, 0.0)
    count("side_table")
    for ly in (-430.0, 430.0):
        lounge_chair(f, M, 430.0, ly)
        count("lounge_chair")
    side_table(f, M, 430.0, 0.0)
    count("side_table")
    for s in (-1.0, 1.0):
        planter_long(f, M, 560.0, s * 537.0, seed + (1 if s > 0 else 0))
        count("planter")

    # ---- warm light, no shadows
    lx, ly = f.w(270.0, 0.0)
    point_light("barlight%d" % idx, lx, ly, cand["deck_z"] + 240.0, 900.0, 950.0)
    lx, ly = f.w(700.0, 0.0)
    point_light("viewlight%d" % idx, lx, ly, cand["deck_z"] + 230.0, 700.0, 1050.0)

    count("deck")
    log("deck %s: block %s, out (%+d,%+d), floor z %.0f (%.0f%% of %.0f m tower), wall spread %.0f cm, "
        "traced=%s" % (name, cand["block"], cand["dx"], cand["dy"], cand["deck_z"],
                       cand["frac"] * 100, cand["tower_h"] / 100, cand["spread"], cand["trust"]))


# ------------------------------------------------------------------ materials
def load_materials():
    out = {}
    for key, path in MAT_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("material %s does not exist" % path)
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("material %s did not load" % path)
        out[key] = mat
    SHRUB_OK[0] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log("%s not found: planters get leaf-coloured shrubs instead" % SHRUB)
    log("materials: %d existing project materials loaded, no new ones" % len(out))
    return out


# ------------------------------------------------------------------ run
def run():
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log("removed %d old %s* actors" % (gone, P))

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    skip_block = DP.OBS_TOWER_BLOCK
    tall = [t for t in towers if t["box"][5] - G >= MIN_TOWER_H]
    log("towers found: %d on downtown blocks (%d at least %.0f m tall); "
        "skipping the landmark block %s (job 62's crown)" % (len(towers), len(tall), MIN_TOWER_H / 100, skip_block))
    for t in tall[:16]:
        log("  tower %s: %.0f m, traces=%s" % (t["block"], (t["box"][5] - G) / 100,
                                               "yes" if t["trust_traces"] else "bounds"))

    M = load_materials()
    b = Batch()
    built = []          # (cand, idx)
    used = set()
    ignore = own_actors()

    def try_towers(pool, tier):
        for tower in pool:
            if len(built) >= MAX_DECKS:
                return
            if tower["block"] in used or tower["block"] == skip_block:
                continue
            done = False
            last_why = "no height tried clears the minimum deck height"
            for (dx, dy) in FACES:
                if done:
                    break
                for frac in FRACS:
                    if G + frac * (tower["box"][5] - G) - G < MIN_DECK_H:
                        continue
                    cand, why = probe_candidate(clear, tower, dx, dy, frac, ignore)
                    if cand is None:
                        last_why = "face (%+d,%+d) at %.0f%%: %s" % (dx, dy, frac * 100, why)
                        continue
                    cb = corridor_box(cand, back=False)
                    if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                                          what="sky deck on %s (%+d,%+d) at %.0f%%" % (cand["block"], dx, dy,
                                                                                       frac * 100)):
                        continue
                    idx = len(built)
                    build_deck(b, M, cand, idx, NAMES[idx % len(NAMES)])
                    ck = corridor_box(cand, back=True)
                    clear.claim(ck[0], ck[1], ck[2], ck[3], ck[4], ck[5])
                    built.append(cand)
                    used.add(tower["block"])
                    done = True
                    break
            if not done:
                log("  %s: no flat clear wall found on %s (%.0f m); last try %s"
                    % (tier, tower["block"], (tower["box"][5] - G) / 100, last_why))

    try_towers([t for t in tall if t["trust_traces"]], "traced towers")
    if len(built) < MIN_DECKS:
        log("traced-tower pass built %d: trying the real buildings (bounds walls) for the rest" % len(built))
        try_towers([t for t in tall if not t["trust_traces"]], "bounds towers")

    b.flush()
    log("built %d glass sky decks on %s, %d instanced pieces, %d lights, %d signs; skipped %d blocked corridor checks"
        % (len(built), [c["block"] for c in built], COUNT.get("instances", 0), COUNT.get("light", 0),
           COUNT.get("sign_text", 0), clear.skipped))
    if len(built) < MIN_DECKS:
        log("WARNING: only %d decks built (job wants %d to %d); see the skip lines above for why each candidate failed"
            % (len(built), MIN_DECKS, MAX_DECKS))


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()))
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("PARGLASSSKYDECKS " + " | ".join(L)[-1500:])


main()
