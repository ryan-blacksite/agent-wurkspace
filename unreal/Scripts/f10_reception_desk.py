"""Three-quarter-circle reception booth on floor 10 (job f10_reception_desk).

Ryan: "Can we remove the current receptionist desk and replace it with a 3 quarter circle desk/booth with the chair in the middle. And have it placed in the middle of where the two walkways come together. Then remove the FLY logo and the black wall/partition it is on. This will leave that little area a waiting area."

What it builds (level Floor1, floor top z 3, units are cm, z is up), centred on (-892, -437)
where the front hall (x -1060..-725, along y) meets the main walk from +x (y -685..-190):
- A 270-degree booth ring, opening facing west (-x, toward the waiting-area room), outer
  radius 105, counter 30 deep, built from 72 short straight closed-joint segments.
- Counter top at z 108 (105 above the floor), light grey; white solid-surface outside face;
  matte-black plinth recessed 4 cm at the floor; slim dark trim line at the top edge;
  emissive LED strip under the top lip on the inside (a thin emissive strip, no light actor).
- A lower 75 cm ledge ring inside the booth for the receptionist side.
- The task-chair mesh read from furn_263 before it is destroyed, placed at the centre
  facing east; its monitor mesh (read from furn_264) on the east stretch of ledge plus a
  small dark keyboard box.
- Removes: furn_262_counter, furn_263_kt.furn.chair.task, furn_264_kt.furn.monitor.office,
  brand_FLY_0_panel, brand_FLY_0_logo, fly_lobby_spot.
Labels start with recp_, folder Floor1/Reception. New materials go in /Game/Reception/
(the trim reuses /Game/Materials/M_Frame when it exists).
Safe to re-run: destroys every recp_* actor first, then rebuilds.

Run in the live editor (Bridget runs it; this script never saves):
    py "Scripts/f10_reception_desk.py"
"""

import math
import os

import unreal

P = "recp_"
FOLDER = "Floor1/Reception"
MATS = "/Game/Reception"
CUBE = "/Engine/BasicShapes/Cube"
TRIM_REUSE = "/Game/Materials/M_Frame"

CX, CY = -892.0, -437.0     # booth centre, middle of where the walkways meet
FZ = 3.0                    # hall floor top
R_OUT, R_IN = 105.0, 75.0   # outer radius, counter inner radius (30 cm deep)
NSEG = 72                   # 24 per quarter over the 270-degree arc (smoother curve, still segmented)
ARC0, SWEEP = 225.0, 270.0  # arc runs 225 -> 495 (= 135); the 90-degree gap faces west
TOP_Z = 108.0               # counter top (105 above the floor)
LEDGE_Z = 78.0              # lower ledge top (75 above the floor)

REMOVES = ("furn_262_counter", "furn_263_kt.furn.chair.task", "furn_264_kt.furn.monitor.office",
           "brand_FLY_0_panel", "brand_FLY_0_logo", "fly_lobby_spot")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []


def flat(name, rgb, rough, metal=0.0, emissive=0.0):
    """A plain material in /Game/Reception, rebuilt on every run."""
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(
        name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for v, prop, y in ((rough, MP.MP_ROUGHNESS, 150), (metal, MP.MP_METALLIC, 250)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", v)
        mel.connect_material_property(k, "", prop)
    if emissive:
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 400)
        k.set_editor_property("r", emissive)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 350)
        mel.connect_material_expressions(c, "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms):
    """One actor carrying every instance of one booth part."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def ring_instances(r0, r1, z0, z1, overlap=1.06):
    """Closed-joint straight segments around the 270-degree arc; returns instance transforms."""
    rm = (r0 + r1) / 2.0
    half = math.radians(SWEEP / NSEG) / 2.0
    seg = 2.0 * rm * math.tan(half) * overlap
    out = []
    for k in range(NSEG):
        ang = math.radians(ARC0 + SWEEP * (k + 0.5) / NSEG)
        x, y = CX + rm * math.cos(ang), CY + rm * math.sin(ang)
        yaw = math.degrees(ang) + 90.0
        out.append(xform(x, y, (z0 + z1) / 2.0, yaw, seg / 100.0, (r1 - r0) / 100.0, (z1 - z0) / 100.0))
    return out


def ground(a, bottom_z):
    """Drop an actor so its bounds bottom sits at bottom_z (mesh origins vary)."""
    try:
        origin, extent = a.get_actor_bounds(False)[:2]
        loc = a.get_actor_location()
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (bottom_z - (origin.z - extent.z))),
                             False, False)
    except Exception:  # noqa: BLE001
        L.append(f"{a.get_actor_label()}: could not ground, left at spawn height")


def mesh_of(actor):
    comp = None
    try:
        comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    except Exception:  # noqa: BLE001
        comp = None
    if comp is None:
        comp = getattr(actor, "static_mesh_component", None)
    if comp is None:
        return None
    try:
        return comp.get_static_mesh()
    except Exception:  # noqa: BLE001
        pass
    return getattr(comp, "static_mesh", None)


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    rerun = any(k.startswith(P) for k in acts)
    L.append(f"first run: {not rerun}")

    # ---- read the chair / monitor meshes before anything is destroyed
    chair_src = acts.get("furn_263_kt.furn.chair.task") or acts.get(P + "chair")
    mon_src = acts.get("furn_264_kt.furn.monitor.office") or acts.get(P + "monitor")
    chair_mesh = mesh_of(chair_src) if chair_src is not None else None
    mon_mesh = mesh_of(mon_src) if mon_src is not None else None
    if chair_mesh is None:
        raise RuntimeError("f10_reception_desk: chair mesh unreadable "
                           f"(from {'recp_chair' if rerun else 'furn_263_kt.furn.chair.task'})")
    L.append(f"chair mesh: {chair_mesh.get_path_name()}; monitor mesh: "
             f"{mon_mesh.get_path_name() if mon_mesh is not None else 'MISSING, boxes used'}")

    # ---- removes: missing on the first run is an error, on a re-run they are already gone
    missing = [m for m in REMOVES if m not in acts]
    if missing and not rerun:
        raise RuntimeError(f"f10_reception_desk: expected actors missing: {sorted(missing)}")
    if missing:
        L.append(f"already gone: {sorted(missing)}")

    # ---- clear our own pieces, then the removes
    n_old = 0
    for label, a in list(acts.items()):
        if label.startswith(P):
            eas.destroy_actor(a)
            n_old += 1
    L.append(f"cleared {n_old} {P}* actors")
    n_rm = 0
    for m in REMOVES:
        if m in acts:
            try:
                eas.destroy_actor(acts[m])
                n_rm += 1
            except Exception:  # noqa: BLE001
                L.append(f"could not destroy {m}")
    L.append(f"removed {n_rm} old actors ({', '.join(m for m in REMOVES if m not in missing)})")

    # ---- materials: reuse the dark frame metal for the trim when it exists
    white = flat("M_Reception_White", (0.82, 0.82, 0.80), 0.4)
    top_m = flat("M_Reception_Top", (0.55, 0.55, 0.53), 0.3)
    black = flat("M_Reception_Black", (0.02, 0.02, 0.02), 0.8)
    led = flat("M_Reception_LED", (1.0, 0.93, 0.80), 0.5, emissive=2.5)
    trim = unreal.load_asset(TRIM_REUSE) or flat("M_Reception_Trim", (0.10, 0.10, 0.11), 0.35, metal=0.9)
    L.append(f"trim: {'reused ' + TRIM_REUSE if unreal.load_asset(TRIM_REUSE) else 'new M_Reception_Trim'}")
    cube = unreal.load_asset(CUBE)

    # ---- booth ring parts: (label, r0, r1, z0, z1, material)
    parts = [("plinth", R_IN, R_OUT - 4.0, FZ, FZ + 8.5, black),
             ("carcass", R_IN, R_OUT, FZ + 8.0, 99.0, white),
             ("trim", R_IN - 1.0, R_OUT + 1.0, 99.0, 101.0, trim),
             ("top", R_IN - 2.0, R_OUT + 2.0, 103.0, TOP_Z, top_m),
             ("led", R_IN - 2.0, R_IN + 0.5, 100.5, 102.5, led),
             ("ledge", 45.0, 70.0, FZ + 8.0, 75.0, white),
             ("ledge_top", 43.0, 72.0, 74.5, LEDGE_Z, top_m)]
    for label, r0, r1, z0, z1, mat in parts:
        inst = ring_instances(r0, r1, z0, z1)
        if label != "led":
            for end in (ARC0, ARC0 + SWEEP):  # finished end caps where the ring stops
                e = math.radians(end)
                rm = (r0 + r1) / 2.0
                inst.append(xform(CX + rm * math.cos(e), CY + rm * math.sin(e), (z0 + z1) / 2.0,
                                  math.degrees(e), (r1 - r0) / 100.0, 8.0 / 100.0, (z1 - z0) / 100.0))
        ism_actor(label, cube, mat, inst)
        L.append(f"{P + label}: {len(inst)} instances")

    # ---- chair at the centre facing east (+x, toward the main walk), monitor + keyboard on the ledge
    chair = eas.spawn_actor_from_object(chair_mesh, unreal.Vector(CX, CY, FZ),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    chair.set_actor_label(P + "chair")
    chair.set_folder_path(FOLDER)
    touched.append(chair)
    ground(chair, FZ)
    L.append(f"{P}chair at ({CX}, {CY}) facing +x")

    mx, my = CX + 60.0, CY
    if mon_mesh is not None:
        # r1 shot showed the screen facing +x (visitors); face -x (chair at centre)
        mon = eas.spawn_actor_from_object(mon_mesh, unreal.Vector(mx, my, LEDGE_Z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        mon.set_actor_label(P + "monitor")
        mon.set_folder_path(FOLDER)
        touched.append(mon)
        ground(mon, LEDGE_Z)
    else:
        scr = eas.spawn_actor_from_object(cube, unreal.Vector(mx, my, LEDGE_Z + 20.0),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
        scr.set_actor_scale3d(unreal.Vector(0.5, 0.55, 0.34))
        scr.static_mesh_component.set_material(0, black)
        scr.set_actor_label(P + "monitor")
        scr.set_folder_path(FOLDER)
        touched.append(scr)
    kb = eas.spawn_actor_from_object(cube, unreal.Vector(CX + 44.0, CY, LEDGE_Z + 1.0),
                                     unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    kb.set_actor_scale3d(unreal.Vector(0.45, 0.15, 0.02))
    kb.static_mesh_component.set_material(0, black)
    kb.set_actor_label(P + "keyboard")
    kb.set_folder_path(FOLDER)
    touched.append(kb)
    L.append(f"{P}monitor at ({mx}, {my}) facing -x; {P}keyboard at ({CX + 44.0}, {CY})")


try:
    run()
except Exception:
    import traceback
    L.append("ERROR: " + traceback.format_exc())

with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
    f.write("\n".join(L) + "\n")
unreal.log("f10_reception_desk: " + " | ".join(L))
