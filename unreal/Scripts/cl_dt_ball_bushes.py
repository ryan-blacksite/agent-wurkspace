"""Job 217 `cl_dt_ball_bushes`: Downtown -- replace smooth ball bushes and pill-shaped hedges.

Ryan (CLEANUP_NOTES.md, Dec 13), word for word:
- Where: planters on avenue x -19330..-16330 near y -22000, the roof edge of C-S2,
  and the Paseo median (x -4430..-4230). Shots 14_dt_avenueA_north.jpg,
  15_dt_colD_south_border.jpg, 17_paseo_street.jpg.
- What's wrong: "The bushes are smooth green balls and pills in one flat colour.
  They look like toys."
- Done looks like: "The planting has leaves and uneven shapes, and no smooth
  one-colour ball is left."

What it builds: leafy overplanting shells round the smooth shrubs the earlier jobs
left in those three spots (city_grid's Paseo-median `gridx_shrub` balls, the
forecourt-bed shrubs on avenue A, the roof-edge shrubs on C-S2). Every smooth
core gets a crown of crossed leaf-card clusters in two shrub greens with a few
pale flowering accents, sized to the core and pushed out past its surface so the
silhouette turns uneven and no smooth ball shows from the street or the air.
On the median the touching shells join into one continuous leafy hedge row.

Additions only (City build-out rules + SAFETY): this script destroys only its
own `cl217x_` actors at the start, never deletes, moves, hides or re-materials
anyone else's actors, and never edits another script. The smooth cores stay in
the level (a worker may not remove them); they are dressed, not removed, so
every clearance check below runs with vegetation set aside and this script
never calls claim()/commit() (those would clear the very shrubs being dressed).

Where (world cm, z up; street about -3783, Paseo median centre x -4330):
- median: |x + 4330| <= 40, y -37500..25500 (the Paseo carriageway run).
- avenue: x -19330..-16330, y -23000..-21000 (avenue A by B-S2, near y -22000).
- roof: the whole C-S2 block (city_plan.block("C-S2")), any height.

Run in the live editor (PC session only, after Bridget's batch):
    py "Scripts/cl_dt_ball_bushes.py"
Log: cl_dt_ball_bushes.txt next to this script.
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
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

P = "cl217x_"
FOLDER = "City/Cleanup/Planting"
LIFE = "/Game/City/StreetLife"
SEED = 21713

MED_X = (CP.PASEO_MEDIAN[0] + CP.PASEO_MEDIAN[1]) / 2.0   # -4330, median centre
MED_HALF = 40.0                                            # median soil is +-75; cores sit near the centre
MED_Y0, MED_Y1 = CP.PASEO_ROAD[2], CP.PASEO_ROAD[3]
AVE_X0, AVE_X1 = -19330.0, -16330.0                        # avenue A (city_plan.AVENUES[0])
AVE_Y0, AVE_Y1 = -23000.0, -21000.0                        # near y -22000, by B-S2's east beds

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def reuse(path, what):
    """An asset already on main, or None when it is missing (logged). No fallbacks:
    leaf cards only read right with their authored materials."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        a = unreal.load_asset(path)
        if a is not None:
            return a
    log("  missing: %s (%s)" % (path, what))
    return None


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh with one material."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)            # first, so a later failure still leaves a cl217x_ actor to clean up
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    try:  # flag ISM use on the base material, or Map Check warns it is missing
        mel.set_base_material_usage(mat.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues leaf-cluster instances by (mesh, material); each queue becomes one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        if mesh is None or mat is None:
            return
        e = self.q.setdefault(key, (mesh, mat, []))
        if e[0] is not mesh or e[1] is not mat:
            raise RuntimeError("part %s mixes meshes or materials" % key)
        e[2].append(t)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts = self.q[key]
            ism_actor(key, mesh, mat, ts, shadow=True)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return n, k


def shrub_instances(bounds):
    """Every smooth-shrub instance standing in the three areas: (x, y, z, rx, ry, yaw, rz, where, label).

    Only sphere/cube-mesh pieces whose actor label says shrub, bush, topiary,
    hedge or pill: the smooth balls and pills. Leaf-card crowns, planter walls
    and soil fail the mesh test (their meshes are cards, lathes and boxes under
    other labels). rx/ry/rz are the piece's half extents in cm, read from the
    instance scale (engine sphere r 50 and engine cube 100 across are centred).
    bounds is the C-S2 block rectangle from city_plan.
    """
    bx0, bx1, by0, by1 = bounds
    words = ("shrub", "bush", "topiary", "hedge", "pill")
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        low = label.lower()
        if not any(w in low for w in words):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            if not isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            try:
                vis = c.is_visible()
            except Exception:  # noqa: BLE001
                vis = True
            if not vis:
                continue
            sm = c.static_mesh
            mn = sm.get_name() if sm is not None else ""
            if "Sphere" not in mn and "Cube" not in mn:
                continue
            half = 50.0
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                    x, y, z = t.translation.x, t.translation.y, t.translation.z
                    yaw = t.rotation.rotator().yaw
                    sx, sy, sz = t.scale3d.x, t.scale3d.y, t.scale3d.z
                except Exception:  # noqa: BLE001
                    continue
                if sx <= 0 or sy <= 0 or sz <= 0:
                    continue
                rx, ry, rz = sx * half, sy * half, sz * half
                if not (30.0 <= rx <= 135.0 and 30.0 <= ry <= 135.0):
                    continue
                if not (12.0 <= rz <= 130.0):
                    continue
                if rz / max(rx, ry) > 1.05:      # not a ball or squat pill (a columnar piece): leave it
                    continue
                if abs(x - MED_X) <= MED_HALF and MED_Y0 <= y <= MED_Y1:
                    where = "median"
                elif AVE_X0 <= x <= AVE_X1 and AVE_Y0 <= y <= AVE_Y1:
                    where = "avenue"
                elif bx0 <= x <= bx1 and by0 <= y <= by1:
                    where = "roof"
                else:
                    continue
                out.append((x, y, z, rx, ry, yaw, rz, where, label))
    out.sort(key=lambda s: (s[7], s[0], s[1]))
    return out


def dress(B, clear, M, mesh_a, mesh_b, idx, s):
    """A leafy shell round one smooth core so no flat ball or pill shows.

    Leaf-card puffs are spread evenly over the core's surface (a jittered
    Fibonacci sphere, buried points skipped), straddling the smooth skin so
    only leaves show from outside; two uneven top accents break the silhouette
    and one or two pale clumps flower among the greens. Two greens alternate
    for uneven tone; every puff gets its own yaw and a small pitch/roll so no
    two cards line up. Each puff's own small box is checked (vegetation aside:
    the dressed core never blocks); a puff that would hit something solid (a
    lamp pole, a planter wall, a sign) is skipped, never forced in.
    """
    x, y, z, rx, ry, yaw, rz, where, _label = s
    rng = random.Random(SEED + idx)
    r_avg = (rx + ry) / 2.0
    sc = max(0.55, min(0.95, r_avg / 70.0))
    placed = skipped = 0

    def put(mx, my, mz, mat, mesh, smul=1.0):
        """One puff at (mx, my, mz), or a counted skip when something solid is there."""
        nonlocal placed, skipped
        tag = "A" if mesh is mesh_a else "B"
        h = 52.0 * sc * smul
        why = clear.blocked_by(mx - h, mx + h, my - h, my + h, mz - 0.9 * h, mz + 0.9 * h,
                               margin=0.0, veg_ok=True)
        if why is not None:
            skipped += 1
            return
        B.add("leaf_%s%s" % (mat, tag), mesh, M[mat],
              xform(mx, my, mz, rng.uniform(0.0, 360.0), rng.uniform(-14.0, 14.0), rng.uniform(-14.0, 14.0),
                    sc * smul, sc * smul, sc * smul * rng.uniform(0.78, 0.9)))
        placed += 1

    golden = math.pi * (3.0 - math.sqrt(5.0))
    n = 22 if r_avg < 70.0 else 30
    for i in range(n):                                   # even skin of puffs over the core
        t = (i + 0.5) / n
        phi = math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * t)))
        th = golden * i + rng.uniform(-0.2, 0.2)
        dx, dy, dz = math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)
        if dz < -0.25:                                   # buried in the soil or planter: invisible, skip
            continue
        jr = rng.uniform(1.0, 1.12)
        mx, my = to_world(x, y, yaw, dx * rx * jr, dy * ry * jr)
        mz = z + dz * rz * jr
        mat = "c" if (i % 3 == 2 and M["c"] is not None) else "a"
        put(mx, my, mz, mat, mesh_b if i % 2 else mesh_a)
    for k in range(2):                                   # uneven top accents breaking the silhouette
        mx = x + rng.uniform(-0.3, 0.3) * rx
        my = y + rng.uniform(-0.3, 0.3) * ry
        mz = z + rz * rng.uniform(0.95, 1.15)
        mat = "c" if (k == 1 and M["c"] is not None) else "a"
        put(mx, my, mz, mat, mesh_a if k % 2 else mesh_b, 1.1)
    if M["bloom"] is not None and (where != "median" or int(round((x + y) / 135.0)) % 3 == 0):
        for _k in range(2 if where != "median" else 1):   # pale flowering accents tucked in
            a = rng.uniform(0.0, 2.0 * math.pi)
            mx, my = to_world(x, y, yaw, rx * 0.72 * math.cos(a), ry * 0.72 * math.sin(a))
            mz = z + rz * rng.uniform(0.35, 0.75)
            h = 52.0 * sc * 0.55
            why = clear.blocked_by(mx - h, mx + h, my - h, my + h, mz - 0.9 * h, mz + 0.9 * h,
                                   margin=0.0, veg_ok=True)
            if why is not None:
                skipped += 1
                continue
            B.add("leaf_bloom", mesh_b, M["bloom"],
                  xform(mx, my, mz, rng.uniform(0.0, 360.0), rng.uniform(-14.0, 14.0), rng.uniform(-14.0, 14.0),
                        sc * 0.55, sc * 0.55, sc * 0.45))
            placed += 1
    return placed, skipped


def run():
    B = Batch()
    try:
        bounds = CP.block("C-S2")
    except Exception as ex:  # noqa: BLE001
        log("ERROR: city_plan has no C-S2 block (%s); nothing built" % ex)
        return
    M = {"a": reuse(LIFE + "/MI_Lifex_Leaf_shrub_a", "mid-green shrub leaves"),
         "c": reuse(LIFE + "/MI_Lifex_Leaf_shrub_c", "deep-green shrub leaves"),
         "bloom": reuse(LIFE + "/MI_Lifex_Leaf_bloomw", "pale flowering accents")}
    mesh_a = reuse(LIFE + "/SM_Lifex_LeafA", "leaf-card ball mesh A")
    mesh_b = reuse(LIFE + "/SM_Lifex_LeafB", "leaf-card ball mesh B")
    if M["a"] is None or mesh_a is None or mesh_b is None:
        log("ERROR: the StreetLife leaf kit is missing; nothing built")
        return
    if M["c"] is None:
        log("note: single green only (shrub_c missing)")
    # Only now touch the level: everything above can fail without losing a previous run.
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("cleared %d %s actors" % (len(gone), P))
    # Vegetation is set aside for the checks (the dressed core never blocks its
    # own shell). Nothing is ever removed: this script never calls claim() or
    # commit(), it only ever asks blocked_by() with veg_ok=True.
    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)

    shrubs = shrub_instances(bounds)
    log("found %d smooth shrubs to dress" % len(shrubs))
    by_where = {}
    for s in shrubs:
        by_where[s[7]] = by_where.get(s[7], 0) + 1
    for w in sorted(by_where):
        log("  %s: %d" % (w, by_where[w]))
    if not shrubs:
        log("WARNING: no smooth shrubs found in any of the three areas; nothing built")
        return

    total_p = total_s = 0
    for idx, s in enumerate(shrubs):
        p, q = dress(B, clear, M, mesh_a, mesh_b, idx, s)
        total_p += p
        total_s += q
    n, k = B.flush()
    log("dressed %d shrubs with %d leaf clusters in %d actors (%d placed by dress, %d skipped: solid in the way)"
        % (len(shrubs), n, k, total_p, total_s))
    log("done: median + avenue + C-S2 roof read leafy; smooth cores remain under the shells for the source jobs")


try:
    run()
except Exception:
    log("ERROR: unhandled exception")
    log(traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
