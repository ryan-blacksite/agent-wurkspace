"""bay_lamps_detail: real street lamps for the bay city (Bridget runs this in the editor).

SWARM.md section 6, the whole request, word for word:
"Street lamps are a cylinder and a box: `bay_street_lamp_poles` and `bay_street_lamp_heads`
(65 each). Removes: those two actors, after reading their transforms (pole base and head
direction). Build: a modern street light at each: tapered dark grey pole on a small base
plate, a slim curved or angled arm, a flat LED head with a softly glowing underside
(emissive, no light actors), height as before (about 8 m). Instanced: one actor per part."

What it builds and where: at every old lamp spot, one modern street light (base plate,
two-piece tapered pole, cap, collar, angled arm, flat head housing, emissive lens) in
folder Bay/LampsDetail, one instanced actor per part (lampx_ prefix). The two old actors
are destroyed after their instance transforms are read. Safe to re-run: destroys every
lampx_* actor first, then rebuilds (on a re-run the old actors are already gone, so the
spots are read back from the lampx_base / lampx_housing instances instead).

Run in the live editor (no save step here: Bridget saves):
    py "Scripts/bay_lamps_detail.py"
"""
import math
import os
import traceback

import unreal

P = "lampx_"
FOLDER = "Bay/LampsDetail"
REMOVES = ("bay_street_lamp_poles", "bay_street_lamp_heads")
G = -3800.0            # plaza / street level (pole bases sit here, as the old poles did)
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
POLE_MAT = "/Game/Bay/M_Bay_LampPole"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ copied style: tower_city_bay.py Batch
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one part (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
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
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                         abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))

    def flush(self):
        n = 0
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat_list, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ materials
def materials():
    pole = unreal.load_asset(POLE_MAT)
    if pole is None:
        raise RuntimeError(f"missing reused pole material {POLE_MAT}")
    name, folder = "M_LampX_Lens", "/Game/Bay/LampsDetail"
    lens = unreal.load_asset(f"{folder}/{name}") or tools.create_asset(
        name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(lens)
    c = mel.create_material_expression(lens, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.95, 0.90, 0.80, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(lens, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", 0.4)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    e = mel.create_material_expression(lens, unreal.MaterialExpressionConstant3Vector, -400, 300)
    e.set_editor_property("constant", unreal.LinearColor(1.20, 1.02, 0.72, 1.0))
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(lens)
    return pole, lens


# ------------------------------------------------------------------ reading the old lamps
def ism_of(actor):
    try:
        c = actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
        if c is not None:
            return c
    except Exception:  # noqa: BLE001
        pass
    for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        return c
    return None


def read_instances(label):
    """Instance transforms of one old actor, or None when the actor is gone. Each entry is
    (x, y, z, yaw, sx, sy, sz): translation, yaw and scale of the instance."""
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            comp = ism_of(a)
            if comp is None:
                raise RuntimeError(f"{label} has no InstancedStaticMeshComponent")
            out = []
            for i in range(comp.get_instance_count()):
                t = comp.get_instance_transform(i, True)
                out.append((t.translation.x, t.translation.y, t.translation.z,
                            t.rotation.rotator().yaw, t.scale3d.x, t.scale3d.y, t.scale3d.z))
            return out
    return None


def spots_from_removes(poles, heads):
    """Pole base + pole top (from the cylinder instance) and head centre + yaw (from the box)."""
    n = min(len(poles), len(heads))
    if len(poles) != len(heads):
        L.append(f"pole/head count mismatch: {len(poles)} poles, {len(heads)} heads; pairing first {n}")
    spots = []
    for i in range(n):
        bx, by, cz, _, _, _, ssz = poles[i]
        hx, hy, _, yaw, _, _, _ = heads[i]
        spots.append((bx, by, cz + ssz * 50.0, hx, hy, yaw))
    return spots


def spots_from_lampx():
    """Re-run fallback: the removes are already gone, so read the spots back from the
    lampx_base plates (pole base) and lampx_housing heads (head centre, yaw, top)."""
    plates = read_instances(P + "base")
    housings = read_instances(P + "housing")
    if not plates or not housings:
        return None
    n = min(len(plates), len(housings))
    spots = []
    for i in range(n):
        bx, by = plates[i][0], plates[i][1]
        hx, hy, hz, yaw = housings[i][0], housings[i][1], housings[i][2], housings[i][3]
        spots.append((bx, by, hz - 13.0, hx, hy, yaw))
    return spots


# ------------------------------------------------------------------ building the new lamps
def build_lamp(bt, bx, by, top, hx, hy, yaw, pole, lens):
    h = top - G
    mid = G + h * 0.55
    bt.box("base", bx - 45, bx + 45, by - 45, by + 45, G - 2, G + 14, pole)
    bt.cyl("pole_low", bx, by, G - 2, mid, 15, pole)
    bt.cyl("pole_up", bx, by, mid - 30, top + 25, 10, pole)
    bt.cyl("cap", bx, by, top + 25.5, top + 31.5, 11, pole)
    bt.cyl("collar", bx, by, top - 80, top - 60, 12, pole)
    jx, jy, jz = bx, by, top - 70.0          # arm root, inside the collar
    mx, my, mz = hx, hy, top + 8.0           # arm tip, inside the head housing
    dx, dy, dz = mx - jx, my - jy, mz - jz
    d = math.hypot(dx, dy)
    ln = math.hypot(d, dz)
    ayaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else yaw
    pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 0.0
    bt.add("arm", CUBE, [pole], xform((jx + mx) / 2, (jy + my) / 2, (jz + mz) / 2,
                                      ayaw, ln / 100, 0.10, 0.12, pitch=pitch))
    bt.add("housing", CUBE, [pole], xform(hx, hy, top + 13.0, yaw, 1.50, 0.46, 0.14))
    bt.add("lens", CUBE, [lens], xform(hx, hy, top + 3.5, yaw, 1.28, 0.34, 0.03), False)


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    mine = [a for label, a in acts.items() if label.startswith(P)]

    poles = read_instances(REMOVES[0])
    heads = read_instances(REMOVES[1])
    if poles is not None and heads is not None:
        if not poles or not heads:
            raise RuntimeError(f"{REMOVES} have no instances left to read")
        spots = spots_from_removes(poles, heads)
        src = "removes"
    else:
        spots = spots_from_lampx() if mine else None
        if not spots:
            missing = [r for r in REMOVES if acts.get(r) is None]
            raise RuntimeError(f"missing removes {missing} and no {P}* actors to re-read; "
                               "first run needs bay_street_lamp_poles/heads")
        src = "lampx (re-run)"
    L.append(f"read {len(spots)} lamp spots from {src}")

    for a in mine:
        eas.destroy_actor(a)
    L.append(f"destroyed {len(mine)} {P}* actors")
    for r in REMOVES:
        a = acts.get(r)
        if a is not None:
            eas.destroy_actor(a)
            L.append(f"removed {r}")
        else:
            L.append(f"{r} already gone")

    pole, lens = materials()
    bt = Batch()
    for bx, by, top, hx, hy, yaw in spots:
        build_lamp(bt, bx, by, top, hx, hy, yaw, pole, lens)
    k, n = bt.flush()
    L.append(f"made {k} actors, {n} instances for {len(spots)} lamps")


try:
    run()
except Exception:  # noqa: BLE001
    L.append("FAILED: " + traceback.format_exc()[-2000:])
unreal.log("MCPBAYLAMPS " + " | ".join(L))
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
