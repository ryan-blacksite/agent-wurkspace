"""Job 345, fix_kp_cl_bay_drive: Bay Drive cleanup planting: skip every spot inside the River Walk keep-out.

Ryan's request (SWARM.md row 345, word for word): "Bay Drive cleanup planting: skip
every spot inside the River Walk keep-out (hand in `fix_cl_bay_drive.py`)".

SWARM.md 342-347 (`fix_kp_<script>`, one per script), word for word: "Workers can only
add their own files, so 339 handed in the helper as `unreal/Scripts/rw_keepout.py`
(`RWK.rw_keepout(x, y)`, import-safe) and these six jobs apply it. Each hands in
`fix_<script>.py`: a copy of that script from main whose only change is, at every point
where it places a tree, palm, shrub or planting, `import rw_keepout as RWK` and skip the
spot when `RWK.rw_keepout(x, y)` is True, counting the skips and logging the total. Keep
the original's prefix, folder, seeds and everything else the same. Bridget moves each
over its original on merge. The scripts: bay_trees_detail.py (342), street_life.py (343),
cl_palms.py (344), cl_bay_drive.py (345), out_park.py (346), out_promenade.py (347)."

What this copy changes vs cl_bay_drive.py on main, and nothing else:
- `import rw_keepout as RWK` (import-safe: no Unreal calls and no build on import),
  and every road segment is gated on `RWK.rw_keepout(x, y)`: a segment part inside the
  keep-out is trimmed off (west end), a segment fully inside it is skipped, and a
  segment whose kept range still touches the keep-out is skipped whole. Skips and trims
  are counted (`keepout_skipped` / `keepout_trimmed`) and the totals logged.
- This script places no trees, palms, shrubs or any other planting (road slabs, kerbs,
  sidewalks and paint only), so there are no planting placement points to gate; the
  keep-out gate above on the road segments IS the spot-skipping for this script. It is
  what job 339's "nothing on Bay Drive where the road bridge lands" needs: the
  road-bridge keep-out box (rw_keepout ROAD_X/ROAD_Y plus the 3 m pad, east edge
  x 11200) covers the first 300 cm of the old build range (which started at the bridge
  ramp foot x 10900), so the first segment is trimmed to start at x 11200 and the lane
  dashes keep the bridge's global phase, continuing whole across the gap.
- Everything else is byte-for-byte the original: label prefix cl231x_, folder
  City/Cleanup/Bayfront, materials, cross-section, clearance gates, seeds (it uses no
  randomness). The start-of-run cleanup destroys only cl231x_* actors -- this script
  lineage's own pieces, the same set cl_bay_drive.py itself destroys every run -- and
  hides, moves, deletes or re-materials nothing else.

Where: Bay Drive x 10900..21500 (kept: x 11200..21500), y -11900..-10300, same as the
original. What it builds: the same asphalt carriageway, kerbs, sidewalks, edge strips
and lane markings, minus the keep-out overlap at the west end.

Run in the live editor (PC session only):
    py "Scripts/fix_kp_cl_bay_drive.py"
Log: fix_kp_cl_bay_drive.txt next to this script (becomes cl_bay_drive.txt when Bridget
moves this file over cl_bay_drive.py on merge).
"""
import math
import os
import sys
import traceback

import unreal

try:
    _HERE = os.path.abspath(__file__)
except NameError:      # editor console exec without __file__: Scripts/ sits in the project dir
    _HERE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "fix_kp_cl_bay_drive.py")
HERE = os.path.dirname(_HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402  (job 345: skip every spot inside the River Walk keep-out)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl231x_"
FOLDER = "City/Cleanup/Bayfront"
CUBE = "/Engine/BasicShapes/Cube"
LOG_PATH = os.path.splitext(_HERE)[0] + ".txt"

# ---- where (CLEANUP_NOTES.md heading: x 7800..21500, y about -11000; the road strip itself is
#      tower_city_bay's road_bay_drive, y -11900..-10300) and the bridge exclusion at its west end
HEADING_X0, HEADING_X1 = 7800.0, 21500.0
ROAD_Y0, ROAD_Y1 = -11900.0, -10300.0
CENTRE_Y = (ROAD_Y0 + ROAD_Y1) / 2.0                 # -11100
BRIDGE_X1 = 10900.0                                  # rw_banks ROAD_X east end (ramp foot, surface -3798.0)
BUILD_X0, BUILD_X1 = BRIDGE_X1, HEADING_X1
SEG = 1000.0                                         # 10 m segments, checked and built one at a time

# ---- heights (cm): city_grid's street levels on the bay ground planes (top -3799.3)
ASPH_TOP = -3798.0                                   # asphalt top (old road plane was -3798.6)
SLAB_BOT = -3810.0                                   # every solid runs down past the ground planes
SW_TOP = ASPH_TOP + 15.0                             # kerb and sidewalk top: 15 cm reveal
PAINT_BOT, PAINT_TOP = ASPH_TOP - 0.2, ASPH_TOP + 0.5
GROUND_LO, GROUND_HI, GROUND_SPREAD = -3806.0, -3792.0, 3.0   # accepted flat bay ground

# ---- cross-section (rw_banks road_bridge): edge strip, sidewalk, kerb, carriageway, kerb, sidewalk, edge
EDGE_W, SW_W, KB_W = 20.0, 155.0, 20.0
CARR_Y0 = ROAD_Y0 + EDGE_W + SW_W + KB_W             # -11705
CARR_Y1 = ROAD_Y1 - EDGE_W - SW_W - KB_W             # -10495
# (key, y0, y1, top, material key)
STRIPS = (
    ("edge_s", ROAD_Y0, ROAD_Y0 + EDGE_W, ASPH_TOP, "edge"),
    ("walk_s", ROAD_Y0 + EDGE_W, ROAD_Y0 + EDGE_W + SW_W, SW_TOP, "pave"),
    ("kerb_s", ROAD_Y0 + EDGE_W + SW_W, CARR_Y0, SW_TOP, "granite"),
    ("kerb_n", CARR_Y1, CARR_Y1 + KB_W, SW_TOP, "granite"),
    ("walk_n", CARR_Y1 + KB_W, CARR_Y1 + KB_W + SW_W, SW_TOP, "pave"),
    ("edge_n", ROAD_Y1 - EDGE_W, ROAD_Y1, ASPH_TOP, "edge"),
)
# lane markings (rw_banks road_bridge positions, relative to the centre line)
YELLOW_OFF = 10.0                                    # double yellow strips centred +-10 from centre
EDGE_LINE_OFF = 580.0                                # solid white lines, 25 inside the carriageway edges
DASH_OFF = 307.5                                     # dashed lines at the carriageway quarter points
PAINT_W = 10.0
DASH_ORIGIN, DASH_LEN, DASH_PITCH = 6250.0, 300.0, 900.0   # the bridge's dash phase (ROAD_X0 6100 + 150)

CAR_PREFIXES = ("carx_", "bay_cars_", "traf_")        # vehicles standing on the road this job re-lays

L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing (city_grid.py's pattern)
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    try:      # flag ISM use on the base material, or Map Check warns it is missing
        for _m in comp.get_materials():
            if _m is not None:
                unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                      unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"note: material usage flag not set for {label} ({e})")
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Cube instances queued by part key (one material and shadow flag per key); flush() spawns one actor each."""

    def __init__(self):
        self.q = {}

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        if abs(x1 - x0) < 0.05 or abs(y1 - y0) < 0.05 or abs(z1 - z0) < 0.05:
            return
        self.q.setdefault(key, (CUBE, mat, [], shadow))[2].append(
            xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 0.0,
                  abs(x1 - x0) / 100.0, abs(y1 - y0) / 100.0, abs(z1 - z0) / 100.0))
        bump("box_" + key)

    def flush(self):
        n = 0
        for key, (_sm, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, _sm, mat, ts, shadow)
            n += len(ts)
            log(f"instanced {key}: {len(ts)} pieces")
        self.q = {}
        return n


# ------------------------------------------------------------------ assets (all on main already)
def load_materials():
    missing = []

    def need(path):
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        return a

    mats = {k: need(p) for k, p in (
        ("asph", "/Game/City/Grid/MI_Grid_Asphalt_Junction"),
        ("granite", "/Game/City/Grid/MI_Grid_Granite"),
        ("pave", "/Game/City/Grid/MI_Grid_Pavers"),
        ("edge", "/Game/Bay/MI_Bay_ConcreteWhite"),
        ("paint_w", "/Game/City/Grid/MI_Grid_PaintWhite"),
        ("paint_y", "/Game/City/Grid/MI_Grid_PaintYellow"),
    )}
    if missing:
        raise RuntimeError("missing materials (run city_grid.py / tower_city_bay.py first): " + ", ".join(missing))
    return mats


# ------------------------------------------------------------------ clearance gates
def gate(clear, box, ignore_cars=False, ignore_veg=False):
    """(blockers, ignored) label lists for a box, from this run's Clearance scan.

    Protected areas (Ryan's tower/plaza) always block. Car boxes are ignored only where the caller
    says so (slabs laid under the cars standing on this road) and vegetation boxes only where the
    caller says so (crown/frond bounding boxes overhanging these ground-level slabs from the verges);
    both are reported in `ignored` so the caller logs them. Our own boxes never block. margin is 0:
    every piece here butts its neighbours edge to edge by design."""
    x0, x1, y0, y1, z0, z1 = box
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
    if why is not None and why.startswith("protected"):
        return [why], []
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    blockers, ignored = [], []
    for i in clear._hits(q, 0.0):       # noqa: SLF001  (same shared module; blocked_by reports only the first hit)
        b, who = clear.boxes[i]
        if b is None:
            continue
        who_s = str(who)
        if who_s.startswith(P):
            continue
        if ignore_cars and who_s.startswith(CAR_PREFIXES):
            ignored.append(who_s)
        elif ignore_veg and clear._is_veg(i):   # noqa: SLF001  city_clear's own vegetation classification
            ignored.append(who_s)
        else:
            blockers.append(who_s)
    return sorted(set(blockers)), sorted(set(ignored))


def segment_ground(clear, x0, x1):
    """Traced ground along a segment: (zs, None) when it is the flat bay ground, else (None, why)."""
    mid = (x0 + x1) / 2.0
    pts = [(x0 + 150.0, ROAD_Y0 + 150.0), (x0 + 150.0, ROAD_Y1 - 150.0),
           (mid, ROAD_Y0 + 150.0), (mid, ROAD_Y1 - 150.0),
           (x1 - 150.0, ROAD_Y0 + 150.0), (x1 - 150.0, ROAD_Y1 - 150.0)]
    zs = []
    for x, y in pts:
        z = clear.ground(x, y)
        if z is None:
            return None, f"no ground at ({x:.0f}, {y:.0f})"
        zs.append(z)
    bad = [round(z, 1) for z in zs if z < GROUND_LO or z > GROUND_HI]
    if bad:
        return None, f"ground {bad} is not the flat bay ground in {GROUND_LO:.0f}..{GROUND_HI:.0f} (water, a roof or dug ground)"
    if max(zs) - min(zs) > GROUND_SPREAD:
        return None, f"ground uneven along the segment ({min(zs):.1f}..{max(zs):.1f})"
    return zs, None


def seg_in_keepout(x0, x1):
    """True when any probe across the segment footprint is inside the River Walk keep-out.

    Job 345: no Bay Drive piece where rw_banks' road bridge lands (or anywhere else in
    RWK.rw_keepout). Probes sit on the verges and the centre line so a keep-out region
    clipping any part of the cross-section is caught."""
    mid = (x0 + x1) / 2.0
    for sx in (x0 + 50.0, mid, x1 - 50.0):
        if sx < x0 or sx > x1:
            continue
        for sy in (ROAD_Y0 + 150.0, CENTRE_Y, ROAD_Y1 - 150.0):
            if RWK.rw_keepout(sx, sy):
                return True
    return False


def dash_runs(x0, x1):
    """The part of each global 300/900 dash (bridge phase) falling inside [x0, x1]."""
    k = int(math.floor((x0 - DASH_ORIGIN) / DASH_PITCH))
    runs = []
    while True:
        d0 = DASH_ORIGIN + k * DASH_PITCH
        if d0 >= x1:
            break
        lo, hi = max(d0, x0), min(d0 + DASH_LEN, x1)
        if hi - lo >= 5.0:
            runs.append((lo, hi))
        k += 1
    return runs


# ------------------------------------------------------------------ run
def run():
    # materials first: a missing one aborts with nothing touched (checklist item 8)
    mats = load_materials()

    # idempotent cleanup: only our own prefix, ever
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"destroyed {len(mine)} old {P}* actors (only my own)")

    log(f"west x {HEADING_X0:.0f}..{BRIDGE_X1:.0f} left untouched: rw_banks road bridge footprint "
        f"(ROAD_X 6100..10900, inlet span x 7500..9100); building x {BUILD_X0:.0f}..{BUILD_X1:.0f} "
        f"flush from its east ramp foot")
    log("River Walk keep-out (job 345): any segment part inside RWK.rw_keepout is trimmed "
        "off (west end) or skipped whole; skips and trims are counted below")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    built_segs, skipped_segs = [], []

    x = BUILD_X0
    while x < BUILD_X1:
        x0, x1 = x, min(x + SEG, BUILD_X1)
        x = x1
        tag = f"x {x0:.0f}..{x1:.0f}"

        # River Walk keep-out gate (job 345): trim a keep-out prefix off the segment
        # (the road-bridge box reaches 3 m past the old 10900 start); skip the segment
        # whole if anything else inside its kept range is in the keep-out.
        sx0 = x0
        while sx0 < x1 and RWK.rw_keepout(sx0 + 1.0, CENTRE_Y):
            sx0 += 50.0
        if sx0 >= x1:
            skipped_segs.append((tag, "inside the River Walk keep-out (road bridge box)"))
            log(f"skip segment {tag}: inside the River Walk keep-out")
            bump("keepout_skipped")
            continue
        stag = tag
        if sx0 > x0:
            stag = f"x {sx0:.0f}..{x1:.0f}"
            log(f"segment {tag}: trimmed to {stag} (west part inside the River Walk keep-out)")
            bump("keepout_trimmed")
        if seg_in_keepout(sx0, x1):
            skipped_segs.append((stag, "kept range reaches into the River Walk keep-out"))
            log(f"skip segment {stag}: kept range reaches into the River Walk keep-out")
            bump("keepout_skipped")
            continue

        _zs, why_ground = segment_ground(clear, sx0, x1)
        if why_ground is not None:
            skipped_segs.append((stag, why_ground))
            log(f"skip segment {stag}: {why_ground}")
            continue

        # vegetation is ignored here too: palm/tree crown bounding boxes overhang the carriageway
        # edge from the verges (shore palms at y -10400, fronds reaching ~3 m) while their trunks
        # stand outside it, and the slab is at ground level; every ignored label is logged below
        blockers, ignored_carr = gate(clear, (sx0, x1, CARR_Y0, CARR_Y1, SLAB_BOT, ASPH_TOP),
                                       ignore_cars=True, ignore_veg=True)
        if blockers:
            skipped_segs.append((stag, "carriageway blocked by " + ", ".join(blockers)))
            log(f"skip segment {stag}: carriageway blocked by {', '.join(blockers)}")
            continue

        pieces = []
        B.box("asph", sx0, x1, CARR_Y0, CARR_Y1, SLAB_BOT, ASPH_TOP, mats["asph"])
        pieces.append("asphalt")
        for key, y0, y1, top, mat_key in STRIPS:
            blockers, ignored = gate(clear, (sx0, x1, y0, y1, SLAB_BOT, top),
                                      ignore_cars=True, ignore_veg=True)
            if blockers:
                log(f"segment {stag}: skip {key} (blocked by {', '.join(blockers)})")
                bump("strip_skipped")
                continue
            for who in ignored:
                log(f"segment {stag}: {key} laid under/over {who} on the strip")
                bump("under_" + ("car" if who.startswith(CAR_PREFIXES) else "vegetation"))
            B.box(key, sx0, x1, y0, y1, SLAB_BOT, top, mats[mat_key])
            pieces.append(key)

        # lane markings on the new asphalt (double yellow, edge lines, dashed lane lines)
        for off in (-YELLOW_OFF, YELLOW_OFF):
            cy = CENTRE_Y + off
            B.box("paint_yellow", sx0, x1, cy - PAINT_W / 2.0, cy + PAINT_W / 2.0,
                  PAINT_BOT, PAINT_TOP, mats["paint_y"], shadow=False)
        for off in (-EDGE_LINE_OFF, EDGE_LINE_OFF):
            cy = CENTRE_Y + off
            B.box("paint_white_edge", sx0, x1, cy - PAINT_W / 2.0, cy + PAINT_W / 2.0,
                  PAINT_BOT, PAINT_TOP, mats["paint_w"], shadow=False)
        for d0, d1 in dash_runs(sx0, x1):
            for off in (-DASH_OFF, DASH_OFF):
                cy = CENTRE_Y + off
                B.box("paint_white_dash", d0, d1, cy - PAINT_W / 2.0, cy + PAINT_W / 2.0,
                      PAINT_BOT, PAINT_TOP, mats["paint_w"], shadow=False)

        if ignored_carr:
            log(f"segment {stag}: asphalt laid under/over {', '.join(ignored_carr)} on the road strip")
            bump("under_carriageway", len(ignored_carr))
        # no claim() here: the tallest of these slabs is a 27 cm surface (city_clear SURFACE_H is
        # 40 cm, so claim() would drop the box), our own prefix is excluded from the scan, and
        # segments butt edge to edge at margin 0, so a later segment can never be blocked by -- or
        # overlap -- this one
        built_segs.append(stag)
        bump("segments_built")
        log(f"built segment {stag}: {', '.join(pieces)} + markings")

    n_inst = B.flush()
    log(f"segments built {len(built_segs)} of {len(built_segs) + len(skipped_segs)} "
        f"({BUILD_X0:.0f}..{BUILD_X1:.0f} at y {ROAD_Y0:.0f}..{ROAD_Y1:.0f}); "
        f"{n_inst} instances in {sum(1 for k in counts if k.startswith('box_'))} instanced actors")
    for stag, why in skipped_segs:
        log(f"  skipped {stag}: {why}")
    log(f"keep-out: {counts.get('keepout_trimmed', 0)} segment(s) trimmed, "
        f"{counts.get('keepout_skipped', 0)} segment(s) skipped whole")
    log(f"counts: {counts}")
    if not built_segs:
        log("WARNING: no segment built (see skips above) -- Bay Drive is unchanged")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
