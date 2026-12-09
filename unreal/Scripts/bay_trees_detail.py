"""bay_trees_detail: real street trees.

Ryan (SWARM.md job 5): "Street trees are spheres on sticks: `bay_trees_trunks` (102 trunks),
`bay_trees_crowns_leaf` (55 crowns), `bay_trees_crowns_leaf2` (103 crowns). Palms (`bay_trees_palms`,
`bay_shore_palms`) stay." / "Removes: those three actors, after reading their instance transforms
(trunk base, height, crown size)." / "Build: at each trunk, a tree that reads as real from the office:
a tapering trunk with a few branches, and a crown made of several overlapping, slightly irregular clumps
(not one ball), two or three greens, a round tree grate at the base. Vary size and turn with
`random.Random(12)`. Instanced: one actor per part."

What it builds and where: at every old trunk spot (bayfront lawn, promenades, city streets, ground
z -3800) a detailed street tree in folder Bay/TreesDetail: a two-segment tapering trunk, 3-4 tilted
branches, a crown of 6 overlapping irregular clumps in two greens, and a round metal tree grate at
the base. One instanced actor per part (`treex_` prefix). Palms are untouched.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/bay_trees_detail.py"
Safe to re-run: it destroys every treex_* actor first, then rebuilds.
"""
import json
import math
import os
import random
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "treex_"
FOLDER = "Bay/TreesDetail"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
REMOVES = ("bay_trees_trunks", "bay_trees_crowns_leaf", "bay_trees_crowns_leaf2")

L = []
touched = []


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, folder, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    touched.append(a)
    return a


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""
    def __init__(self, folder, prefix):
        self.folder, self.prefix, self.q = folder, prefix, {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, [mat], xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def seg(self, key, x0, y0, z0, x1, y1, z1, r, mat):
        """A cylinder strut between two points (for tilted branches)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, CYL, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2,
                                        yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def flush(self):
        n = 0
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(f"{self.prefix}_{key}", self.folder, sm, mat_list, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def ism_of(actor):
    for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        return c
    return None


def read_instances(actor):
    """[(x, y, z, sx, sy, sz)] world-space instance transforms of an ISM actor."""
    comp = ism_of(actor)
    if comp is None:
        raise RuntimeError("actor %s has no InstancedStaticMeshComponent" % actor.get_actor_label())
    out = []
    for i in range(comp.get_instance_count()):
        t = comp.get_instance_transform(i, True)
        out.append((t.translation.x, t.translation.y, t.translation.z,
                    t.scale3d.x, t.scale3d.y, t.scale3d.z))
    return out


def build_tree(bt, x, y, g, h, r0, rng, mats, idx):
    s = max(0.5, min(1.6, h / 320.0)) * rng.uniform(0.92, 1.08)
    yaw0 = rng.uniform(0.0, 360.0)
    # tapering trunk: two stacked segments, joints overlapped so they stay closed
    zmid = g + 0.55 * h
    bt.cyl("trunk_lower", x, y, g - 10.0, zmid, 17.0 * s, mats["trunk"])
    bt.cyl("trunk_upper", x, y, zmid - 8.0, g + h, 11.0 * s, mats["trunk"])
    # a few branches reaching up and out into the crown
    nb = 3 + (idx % 2)
    for j in range(nb):
        aj = math.radians(yaw0 + j * (360.0 / nb) + rng.uniform(-12.0, 12.0))
        c, sn = math.cos(aj), math.sin(aj)
        z0 = g + h * (0.60 + 0.09 * j)
        d = r0 * rng.uniform(0.45, 0.60)
        bt.seg("branch", x + c * 4.0, y + sn * 4.0, z0,
               x + c * d, y + sn * d, z0 + h * 0.30, 5.5 * s, mats["trunk"])
    # crown: several overlapping, slightly irregular clumps, not one ball
    zc = g + h + r0 * 0.35
    for j in range(6):
        aj = math.radians(yaw0 * 0.7 + j * 137.5 + rng.uniform(-10.0, 10.0))
        rr = r0 * rng.uniform(0.40, 0.58)
        off = r0 * 0.45 * rng.uniform(0.4, 1.0)
        cx, cy = x + math.cos(aj) * off, y + math.sin(aj) * off
        cz = zc + ((j % 3) - 1) * r0 * 0.28 + rng.uniform(-8.0, 8.0)
        mat = mats["leaf"] if j % 2 == 0 else mats["leaf2"]
        bt.ell("crown_leaf" if j % 2 == 0 else "crown_leaf2", cx, cy, cz,
               rr * rng.uniform(0.85, 1.15), rr * rng.uniform(0.85, 1.15),
               rr * 0.85 * rng.uniform(0.85, 1.15), mat, rng.uniform(0.0, 90.0))
    # round tree grate at the base, proud of the ground so nothing flickers
    bt.cyl("grate", x, y, g, g + 7.0, 95.0 * s, mats["grate"])


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    own = sorted(lab for lab in acts if lab.startswith(P))
    for lab in own:
        eas.destroy_actor(acts[lab])
    L.append("destroyed %d own: %s" % (len(own), ",".join(own)))

    # read the old trees' transforms; first run saves them, re-runs load them
    src = os.path.splitext(__file__)[0] + "_source.json"
    trunks, crowns = [], []
    pending = []
    for lab in REMOVES:
        a = acts.get(lab)
        if a is None:
            L.append("%s already gone (re-run)" % lab)
            continue
        insts = read_instances(a)
        L.append("%s: %d instances" % (lab, len(insts)))
        if lab == "bay_trees_trunks":
            for (x, y, z, sx, _sy, sz) in insts:
                h = sz * 100.0
                trunks.append((x, y, z - h / 2.0, h, sx * 50.0))
        else:
            for (x, y, z, sx, _sy, _sz) in insts:
                crowns.append((x, y, z, sx * 50.0))
        pending.append(a)
    if trunks:
        with open(src, "w", encoding="utf-8") as _f:
            json.dump({"trunks": trunks, "crowns": crowns}, _f)
        L.append("saved source %s" % src)
        for a in pending:
            lab = a.get_actor_label()
            eas.destroy_actor(a)
            L.append("destroyed %s" % lab)
    else:
        if os.path.exists(src):
            with open(src, encoding="utf-8") as _f:
                data = json.load(_f)
            trunks = [tuple(t) for t in data.get("trunks", [])]
            crowns = [tuple(c) for c in data.get("crowns", [])]
            L.append("loaded source %s: %d trunks %d crowns" % (src, len(trunks), len(crowns)))
        for a in pending:
            lab = a.get_actor_label()
            eas.destroy_actor(a)
            L.append("destroyed %s" % lab)
        if not trunks:
            raise RuntimeError("no trunk transforms found and source file missing: %s" % src)
    L.append("palms untouched")

    mats = {
        "trunk": unreal.load_asset("/Game/Bay/M_Bay_Trunk"),
        "leaf": unreal.load_asset("/Game/Bay/M_Bay_Leaf"),
        "leaf2": unreal.load_asset("/Game/Bay/M_Bay_Leaf2"),
        "grate": unreal.load_asset("/Game/Bay/M_Bay_LampPole"),
    }
    missing = sorted(k for k, m in mats.items() if m is None)
    if missing:
        raise RuntimeError("missing materials: %s" % ",".join(missing))

    rng = random.Random(12)
    bt = Batch(FOLDER, P.rstrip("_"))
    trunks.sort(key=lambda t: (t[0], t[1]))
    for idx, (x, y, g, h, _r) in enumerate(trunks):
        best = min(crowns, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2) if crowns else None
        r0 = best[3] if best is not None else max(120.0, min(320.0, h * 0.65))
        build_tree(bt, x, y, g, h, r0, rng, mats, idx)
    ka, ni = bt.flush()
    L.append("rebuilt %d trees: %d instances in %d actors (%s)" %
             (len(trunks), ni, ka, ",".join(sorted(a.get_actor_label() for a in touched))))
    L.append("made %d actors" % len(touched))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s %s" % (e, traceback.format_exc()[-1200:]))
unreal.log("MCPBAYTREES " + " | ".join(L))
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
