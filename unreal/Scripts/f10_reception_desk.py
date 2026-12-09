"""Three-quarter-circle reception booth on floor 10 (job f10_reception_desk).

Ryan: "Can we remove the current receptionist desk and replace it with a 3 quarter circle desk/booth with the chair in the middle. And have it placed in the middle of where the two walkways come together. Then remove the FLY logo and the black wall/partition it is on. This will leave that little area a waiting area."

What it builds (level Floor1, floor top z 3, units are cm, z is up), centred on (-892, -437)
where the front hall (x -1060..-725, along y) meets the main walk from +x (y -685..-190):
- A 270-degree booth, opening facing west (-x, toward the waiting-area room), outer radius 105.
  Every ring layer is ONE smooth static mesh (GeometryScript: a 270-degree annulus-sector outline,
  129 points per arc, extruded and saved under /Game/Reception/), not straight segments:
    SM_Recp_Plinth  dark recessed kick plinth, 8 cm high, set back 5 cm from the front face
    SM_Recp_Front   warm wood body / front panel, floor+8 up to the underside of the top
    SM_Recp_Top     light quartz counter top, 4 cm slab, top 110 cm above the floor,
                    3.5 cm overhang on the outer edge, the inner edge and both ends
    SM_Recp_Work    lower work surface inside the booth, top 75 cm above the floor
    SM_Recp_LED     thin warm emissive strip under the outer top lip (no light actor)
- The task-chair mesh (read from furn_263, or from recp_chair on a re-run) at the centre facing
  east; the monitor mesh (from furn_264 / recp_monitor) on the east stretch of the work surface,
  screen toward the chair, pushed out only as far as its bounds stay clear of the counter top;
  a small dark keyboard box between them.
- Removes: furn_262_counter, furn_263_kt.furn.chair.task, furn_264_kt.furn.monitor.office,
  brand_FLY_0_panel, brand_FLY_0_logo, fly_lobby_spot.
Labels start with recp_, folder Floor1/Reception. Materials are /Game/Reception/M_Recp_*.
Safe to re-run: destroys every recp_* actor first, overwrites the SM_Recp_* / M_Recp_* assets.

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

CX, CY = -892.0, -437.0     # booth centre, middle of where the walkways meet
FZ = 3.0                    # hall floor top
ARC0, SWEEP = 225.0, 270.0  # arc runs 225 -> 495 (= 135); the 90-degree gap faces west
NARC = 128                  # steps per arc (129 points, 2.1 degrees each)

R_OUT = 105.0               # outer edge of the counter top
OVERHANG = 3.5              # top past the body, outside, inside and at both ends
R_BODY_OUT = R_OUT - OVERHANG   # 101.5 wood front face
R_BODY_IN = 76.0                # inside face of the body
R_TOP_IN = R_BODY_IN - OVERHANG  # 72.5
R_WORK_IN = 38.0            # inner edge of the lower work surface (chair sits inside this)
PLINTH_H = 8.0
TOP_Z = FZ + 110.0          # counter top surface
TOP_T = 4.0                 # quartz slab thickness
WORK_Z = FZ + 75.0          # work surface top
WORK_T = 4.0

REMOVES = ("furn_262_counter", "furn_263_kt.furn.chair.task", "furn_264_kt.furn.monitor.office",
           "brand_FLY_0_panel", "brand_FLY_0_logo", "fly_lobby_spot")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
GSP = unreal.GeometryScript_Primitives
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


def sector(r0, r1, ext_cm=0.0):
    """Outline of the 270-degree annulus sector r0..r1 around (0, 0): outer arc, then inner arc reversed.

    ext_cm lengthens (+) or shortens (-) both ends, measured along the mid radius."""
    ext = math.degrees(ext_cm / ((r0 + r1) / 2.0))
    a0, a1 = ARC0 - ext, ARC0 + SWEEP + ext
    angs = [math.radians(a0 + (a1 - a0) * i / NARC) for i in range(NARC + 1)]
    return ([(r1 * math.cos(t), r1 * math.sin(t)) for t in angs]
            + [(r0 * math.cos(t), r0 * math.sin(t)) for t in reversed(angs)])


def orientation(dm):
    """+1 / -1 from the signed volume (the area is always positive, so any negative value is the volume)."""
    res = unreal.GeometryScript_MeshQueries.get_mesh_volume_area(dm)
    vals = [float(v) for v in (res if isinstance(res, (tuple, list)) else (res,))]
    return -1 if min(vals) < 0 else 1


def extrude(pts, height):
    dm = unreal.DynamicMesh()
    GSP.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(),
                                      [unreal.Vector2D(x, y) for x, y in pts], height, 0, True)
    return dm


_ref = [None]


def facing_out(dm):
    """True when dm is wound the same way as an engine box (faces outward); None when it can't be checked."""
    try:
        if _ref[0] is None:
            box = unreal.DynamicMesh()
            GSP.append_box(box, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform())
            _ref[0] = orientation(box)
        return orientation(dm) == _ref[0]
    except Exception as e:  # noqa: BLE001
        L.append(f"winding not checked ({e})")
        return None


def split_normals(dm):
    """Smooth along the curve, hard at the edges. Returns True when the mesh carries its own normals."""
    lib = getattr(unreal, "GeometryScript_Normals", None)
    if lib is None or not hasattr(lib, "compute_split_normals"):
        return False
    try:
        so = unreal.GeometryScriptSplitNormalsOptions()
        so.set_editor_property("split_by_opening_angle", True)
        so.set_editor_property("opening_angle_deg", 30.0)
        so.set_editor_property("split_by_face_group", False)
        lib.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())
        return True
    except Exception as e:  # noqa: BLE001
        L.append(f"compute_split_normals failed, asset build recomputes normals ({e})")
        return False


def setp(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception:  # noqa: BLE001
        pass


def save_mesh(dm, name, own_normals):
    """Write dm to /Game/Reception/<name>: overwrite in place when it exists, else create. Never saves."""
    path = f"{MATS}/{name}"
    eal = unreal.EditorAssetLibrary
    if eal.does_asset_exist(path):
        sm = unreal.load_asset(path)
        try:
            co = unreal.GeometryScriptCopyMeshToAssetOptions()
            setp(co, "enable_recompute_normals", not own_normals)
            setp(co, "enable_recompute_tangents", True)
            setp(co, "replace_materials", False)
            setp(co, "emit_transaction", False)
            res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
                dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
            if isinstance(sm, unreal.StaticMesh) and "SUCCESS" in str(res).upper():
                return sm, "overwritten"
            L.append(f"{name}: overwrite gave {res}, deleting and making it again")
        except Exception as e:  # noqa: BLE001
            L.append(f"{name}: overwrite failed ({e}), deleting and making it again")
        sm = None
        if not eal.delete_asset(path):
            raise RuntimeError(f"f10_reception_desk: could not replace existing asset {path}")
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    setp(opts, "enable_collision", True)
    setp(opts, "collision_mode", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    setp(opts, "enable_recompute_normals", not own_normals)
    setp(opts, "enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(sm, unreal.StaticMesh):
        raise RuntimeError(f"f10_reception_desk: mesh {path} not made: {res}")
    return sm, "created"


def ring(label, name, mat, r0, r1, z0, z1, ext_cm=0.0):
    """One smooth ring layer: one static mesh asset, one actor at the booth centre."""
    pts = sector(r0, r1, ext_cm)
    dm = extrude(pts, z1 - z0)
    ok = facing_out(dm)
    if ok is False:             # wound the wrong way round: the faces would point inward
        dm = extrude(pts[::-1], z1 - z0)
        ok = facing_out(dm)
    own = split_normals(dm)
    sm, how = save_mesh(dm, name, own)
    a = eas.spawn_actor_from_object(sm, unreal.Vector(CX, CY, z0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    a.static_mesh_component.set_material(0, mat)
    touched.append(a)
    L.append(f"{P + label}: {name} {how}, {len(pts)} outline points, r {r0}..{r1}, z {z0}..{z1}, "
             f"normals {'split 30deg' if own else 'recomputed by the asset build'}, faces out: {ok}")
    return a


def bounds(a):
    origin, extent = a.get_actor_bounds(False)[:2]
    return origin, extent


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

    # ---- materials: plain constant colour / roughness / metallic, rebuilt on every run
    stone = flat("M_Recp_Stone", (0.86, 0.85, 0.82), 0.22)            # light quartz top
    wood = flat("M_Recp_Wood", (0.33, 0.19, 0.10), 0.5)               # warm walnut front
    plinth_m = flat("M_Recp_Plinth", (0.015, 0.015, 0.016), 0.6)      # dark recessed kick
    work_m = flat("M_Recp_Work", (0.78, 0.77, 0.74), 0.4)             # matte light work surface
    led_m = flat("M_Recp_LED", (1.0, 0.72, 0.42), 0.5, emissive=3.0)  # warm strip, low glow
    dark = flat("M_Recp_Dark", (0.02, 0.02, 0.02), 0.5)               # keyboard
    cube = unreal.load_asset(CUBE)

    # ---- ring layers, one smooth mesh each. Pieces that touch are pushed 0.5 cm into each other and
    # stop at different end angles, so no two faces share a plane.
    top_under = TOP_Z - TOP_T
    ring("plinth", "SM_Recp_Plinth", plinth_m, R_BODY_IN + 2.0, R_BODY_OUT - 5.0,
         FZ, FZ + PLINTH_H + 0.5, ext_cm=-4.0)
    ring("front", "SM_Recp_Front", wood, R_BODY_IN, R_BODY_OUT, FZ + PLINTH_H, top_under + 0.5)
    ring("top", "SM_Recp_Top", stone, R_TOP_IN, R_OUT, top_under, TOP_Z, ext_cm=OVERHANG)
    ring("work", "SM_Recp_Work", work_m, R_WORK_IN, R_BODY_IN + 0.5, WORK_Z - WORK_T, WORK_Z, ext_cm=-1.5)
    ring("led", "SM_Recp_LED", led_m, R_BODY_OUT - 0.5, R_BODY_OUT + 1.5,
         top_under - 1.2, top_under + 0.3, ext_cm=-1.0)

    # ---- chair at the centre facing east (+x, toward the main walk)
    chair = eas.spawn_actor_from_object(chair_mesh, unreal.Vector(CX, CY, FZ),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    chair.set_actor_label(P + "chair")
    chair.set_folder_path(FOLDER)
    touched.append(chair)
    ground(chair, FZ)
    try:
        o, e = bounds(chair)
        reach = max(abs(o.x - CX) + e.x, abs(o.y - CY) + e.y)
        L.append(f"{P}chair at ({CX}, {CY}) facing +x; reaches {reach:.1f} from the centre, top z {o.z + e.z:.1f} "
                 f"(work surface starts at r {R_WORK_IN}, underside z {WORK_Z - WORK_T})"
                 + ("" if reach <= R_WORK_IN - 1.0 or o.z + e.z <= WORK_Z - WORK_T
                    else " -- CHECK: chair box overlaps the work surface ring in plan"))
    except Exception:  # noqa: BLE001
        L.append(f"{P}chair at ({CX}, {CY}) facing +x (bounds unreadable)")

    # ---- monitor on the east stretch of the work surface, screen toward the chair (yaw 0, as fixed in
    # round 1). It is taller than the counter, so keep its whole box inside the top's inner edge.
    r_lim = R_TOP_IN - 1.0
    if mon_mesh is not None:
        mon = eas.spawn_actor_from_object(mon_mesh, unreal.Vector(CX + 56.0, CY, WORK_Z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        mon.set_actor_label(P + "monitor")
        mon.set_folder_path(FOLDER)
        touched.append(mon)
        try:
            o, e = bounds(mon)
            off = (math.sqrt(r_lim ** 2 - e.y ** 2) - e.x) if e.y < r_lim else 56.0
            loc = mon.get_actor_location()
            mon.set_actor_location(unreal.Vector(loc.x + (CX + off - o.x), loc.y + (CY - o.y), loc.z), False, False)
            L.append(f"{P}monitor box centre {off:.1f} east of the booth centre (half size {e.x:.1f} x {e.y:.1f} x "
                     f"{e.z:.1f}), far corners at r {math.hypot(off + e.x, e.y):.1f} (limit {r_lim}), "
                     f"front edge at r {off - e.x:.1f}"
                     + ("" if off - e.x >= R_WORK_IN else " -- CHECK: front hangs past the work surface edge"))
        except Exception:  # noqa: BLE001
            L.append(f"{P}monitor left at spawn point, bounds unreadable")
        ground(mon, WORK_Z)
    else:
        scr = eas.spawn_actor_from_object(cube, unreal.Vector(CX + 62.0, CY, WORK_Z + 20.0),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        scr.set_actor_scale3d(unreal.Vector(0.03, 0.55, 0.34))
        scr.static_mesh_component.set_material(0, dark)
        scr.set_actor_label(P + "monitor")
        scr.set_folder_path(FOLDER)
        touched.append(scr)
        L.append(f"{P}monitor: plain box (no monitor mesh)")

    # ---- keyboard in front of the monitor: 12 deep, 40 wide, long side across the chair
    kx = R_WORK_IN + 1.5 + 6.0
    kb = eas.spawn_actor_from_object(cube, unreal.Vector(CX + kx, CY, WORK_Z + 1.0),
                                     unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    kb.set_actor_scale3d(unreal.Vector(0.12, 0.40, 0.02))
    kb.static_mesh_component.set_material(0, dark)
    kb.set_actor_label(P + "keyboard")
    kb.set_folder_path(FOLDER)
    touched.append(kb)
    L.append(f"{P}keyboard at r {kx - 6.0}..{kx + 6.0} on the work surface")
    L.append(f"made {len(touched)} {P}* actors")

try:
    run()
except Exception:
    import traceback
    L.append("ERROR: " + traceback.format_exc())

with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
    f.write("\n".join(L) + "\n")
unreal.log("f10_reception_desk: " + " | ".join(L))
