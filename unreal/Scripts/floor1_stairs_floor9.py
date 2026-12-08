"""Floor 1 down stairs to floor 9 (stairs option A; Ryan: "Cut the hole", then "lower the ground" / "Use the plugin").

Run inside the editor with WurkitOffice open (the Landscape Patch plugin must be on in the .uproject):
    py "Scripts/floor1_stairs_floor9.py"
SLAB_FBX can point at the FBX from blender/bridget/floor1_slab_build.py; without it the slab mesh already imported is used.
Safe to run again: it clears every stairs_down_* / stairs_f9_* actor (and the old stairs_b1_* ones) first and re-sets everything else in place.

What it does, in Unreal cm (layout x 1.35..3.3, y -14.75..-10.6 is Unreal x -1475..-1060, y 135..330):
1. Ground: a LandscapeCircleHeightPatch (actor stairs_ground_patch, on the landscape's "Patches" edit layer) flattens the
   landscape to about -1700 under the stairwell. The landscape there sat at 0, level with the floor, and would have shown
   through the opening. Outside the building (x < -1500) the plaza stays at 0; the slope between x -1500 and -1465 is
   hidden inside the shaft's west wall.
2. floor_1 (a contract actor) keeps its label, tag and bounds but gets SM_floor_1_slab: the same slab with an opening at
   x -1475..-1170, y 142..322. The stairs and room_kitchen floor plates are trimmed off the opening.
3. The up flights (solid blocks from floor1_stairs.py) become 5 cm treads with risers and a 15 cm landing, so there is
   headroom under them.
4. Two down flights sit under the up flights, mirrored: 8 x 20 cm risers to a mid landing at -160, 8 more to the lower
   landing at -320 (3.35 m clear under every up tread). The stair divider carries on down; walls, floor and ceiling close
   the shaft; the lower landing ends at a steel door marked 9 in the east wall, like the rooftop door at the top.
Saves only the actors it touched, the patch and the landscape.
"""
import os

import unreal

FOLDER = "Floor1/Stairs"
P = "stairs_down_"
B = "stairs_f9_"
OLD_B = "stairs_b1_"   # the door was B1 until Ryan: "It would be for 9 though. Not the basement."
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
WALL, FLOOR, FRAME = "/Game/Materials/M_Wall_Paint", "/Game/Materials/M_Floor_Stone", "/Game/Materials/M_Frame"
STEEL = "/Game/Materials/Kitchen/M_Kitchen_Stainless"
SIGNS = "/Game/Signs"
SLAB = "/Game/FurnitureHQ/bsl_architecture/SM_floor_1_slab"

HX0, HX1, HY0, HY1 = -1475.0, -1170.0, 142.0, 322.0     # the opening in floor_1
L1 = (142.5, 230.0)        # lane 1: up flight 1 (rises to -x), down flight 2 under it
L2 = (235.0, 322.5)        # lane 2: up flight 2 (rises to +x), down flight 1 under it
RUN, RISE, TREAD = 26.0, 20.0, 5.0
LOW = -320.0               # floor 9 landing
SY0, SY1 = 127.5, 337.5    # shaft walls' outer faces (as the floor-1 stairwell walls)
EX0, EX1 = -1075.0, -1060.0   # east wall, door wall
DOOR_Y0, DOOR_Y1, DOOR_H = 187.0, 277.0, 210.0

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()      # packages of actors cleared on a re-run, so their deletion is saved too


def actors():
    return {a.get_actor_label(): a for a in ea.get_all_level_actors()}


def set_box(a, x0, x1, y0, y1, z0, z1):
    """Place an engine-cube actor (100 cm, pivot at the centre) to fill the box."""
    a.modify()     # Python transform edits don't mark the actor's package dirty on their own
    a.set_actor_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), False, False)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    touched.append(a)


def box(label, x0, x1, y0, y1, z0, z1, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(0, 0, 0))
    set_box(a, x0, x1, y0, y1, z0, z1)
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def disc(label, x0, x1, y, z, r, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector((x0 + x1) / 2, y, z), unreal.Rotator(0.0, 90.0, 0.0))
    a.set_actor_scale3d(unreal.Vector(2 * r / 100, 2 * r / 100, (x1 - x0) / 100))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def light(label, x, y, z, cd=6.0, radius=450.0):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    lamp.set_actor_label(label)
    lamp.set_folder_path(FOLDER)
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(255, 236, 214, 255))
    touched.append(lamp)


# ------------------------------------------------------------------ 1. ground
def ground():
    land = next(a for a in ea.get_all_level_actors() if isinstance(a, unreal.Landscape))
    patch = actors().get("stairs_ground_patch")
    if patch is None:
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        patch = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(-1200, 250, -1600))
        patch.set_actor_label("stairs_ground_patch")
        patch.set_folder_path(FOLDER)
        root = sds.k2_gather_subobject_data_for_instance(patch)[0]
        sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.LandscapeCircleHeightPatch,
                                                           blueprint_context=None))
    comp = patch.get_component_by_class(unreal.LandscapeCircleHeightPatch)
    patch.set_actor_location(unreal.Vector(-1200, 250, -1600), False, False)
    comp.set_editor_property("radius", 255.0)
    comp.set_editor_property("falloff", 40.0)
    comp.set_editor_property("exclusive_radius", True)
    if comp.get_landscape() != land:
        comp.set_landscape(land)       # the plugin adds a "Patches" edit layer the first time
    touched.append(patch)
    L.append(f"ground patch on layer {comp.get_editor_property('detail_panel_layer_name')}")


# ------------------------------------------------------------------ 2. slab and plates
def slab_mesh():
    fbx = os.environ.get("SLAB_FBX")
    if fbx:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path, t.destination_name = fbx, os.path.dirname(SLAB), os.path.basename(SLAB)
        t.automated, t.replace_existing, t.save = True, True, False
        o = unreal.FbxImportUI()
        o.import_materials = o.import_textures = False
        o.static_mesh_import_data.combine_meshes = True
        o.static_mesh_import_data.auto_generate_collision = False
        t.options = o
        tools.import_asset_tasks([t])
    m = unreal.load_asset(SLAB)
    if m is None:
        raise RuntimeError("SM_floor_1_slab is missing: run with SLAB_FBX set")
    # an opening needs per-poly collision; the default convex hull would fill it in
    bs = m.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    m.set_material(0, unreal.load_asset(FLOOR))
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def slab_and_plates():
    by = actors()
    f = by["floor_1"]
    o, e = f.get_actor_bounds(False)
    if abs(o.x - e.x + 1530) > 1 or abs(o.x + e.x - 1530) > 1 or abs(o.y - e.y + 1380) > 1 or abs(o.y + e.y - 1380) > 1:
        raise RuntimeError(f"floor_1 is not where expected: {o} +- {e}")
    f.modify()
    f.static_mesh_component.set_static_mesh(slab_mesh())
    f.set_actor_location(unreal.Vector(0, 0, -17.5), False, False)
    f.set_actor_scale3d(unreal.Vector(1, 1, 1))
    f.static_mesh_component.set_material(0, unreal.load_asset(FLOOR))
    touched.append(f)
    set_box(by["stairs"], HX1, -1060, 135, 330, 0, 2)          # stairs room plate: only the entry in front of the flights
    set_box(by["room_kitchen"], -1475, -1060, 330, 790, 0, 2)  # it overlapped the stairs room; the kitchen starts at the partition
    L.append("floor_1 slab with opening, plates trimmed")


# ------------------------------------------------------------------ 3. up flights as treads
def up_flights(floor):
    by = actors()
    for k in range(1, 17):
        top = RISE * k
        if k <= 8:                                   # lane 1, from x -1170 towards -x
            x1 = -1170 - RUN * (k - 1)
            lane, fx = L1, (x1 - 2, x1)              # riser on the +x (entry) edge
        else:                                        # lane 2, from the landing towards +x
            x1 = -1352 + RUN * (k - 9)
            lane, fx = L2, (x1 - RUN, x1 - RUN + 2)  # riser on the -x edge
        set_box(by[f"stairs_step_{k}"], x1 - RUN, x1, lane[0], lane[1], top - TREAD, top)
        r = by.get(f"stairs_riser_{k}") or box(f"stairs_riser_{k}", 0, 1, 0, 1, 0, 1, floor)
        set_box(r, fx[0], fx[1], lane[0], lane[1], top - RISE, top - TREAD)
    set_box(by["stairs_landing"], -1475, -1378, L1[0], L2[1], 160 - 15, 160)
    L.append("up flights rebuilt as treads and risers")


# ------------------------------------------------------------------ 4. down flights, shaft, door
def flat(name, rgb, rough, metal=0.0):
    path = f"{SIGNS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, SIGNS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for prop, v, y in ((MP.MP_ROUGHNESS, rough, 150), (MP.MP_METALLIC, metal, 250)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", v)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def sign_material():
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", "floor9.png")
    t.destination_path, t.destination_name = SIGNS, "T_Sign_F9"
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{SIGNS}/T_Sign_F9")
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    path = f"{SIGNS}/M_Sign_F9"
    m = unreal.load_asset(path) or tools.create_asset("M_Sign_F9", SIGNS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 250)
    k.set_editor_property("r", 0.06)
    e = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 250)
    mel.connect_material_expressions(s, "RGB", e, "A")
    mel.connect_material_expressions(k, "", e, "B")
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 450)
    r.set_editor_property("r", 0.45)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def down_flights(floor, wall, frame):
    # down flight 1 in lane 2, under up flight 2: from the opening's edge at x -1170 towards -x
    for k in range(1, 9):
        x1 = -1170 - RUN * (k - 1)
        top = -RISE * k
        box(f"{P}step_{k}", x1 - RUN, x1, L2[0], L2[1], top - TREAD, top, floor)
        if k < 8:   # riser down to the next tread, on this tread's -x edge
            box(f"{P}riser_{k}", x1 - RUN, x1 - RUN + 2, L2[0], L2[1], top - RISE, top - TREAD, floor)
    box(f"{P}landing", -1475, -1378, L1[0], L2[1], -160 - 15, -160, floor)
    # down flight 2 in lane 1, under up flight 1: from the mid landing towards +x
    box(f"{P}riser_9", -1380, -1378, L1[0], L1[1], -160 - RISE - TREAD, -160, floor)
    for j in range(1, 8):
        x0 = -1378 + RUN * (j - 1)
        top = -160 - RISE * j
        box(f"{P}step_{8 + j}", x0, x0 + RUN, L1[0], L1[1], top - TREAD, top, floor)
        box(f"{P}riser_{9 + j}", x0 + RUN - 2, x0 + RUN, L1[0], L1[1], top - RISE, top - TREAD, floor)
    # the stair divider carries on down
    box(f"{P}rail", -1378, -1170, 231.9, 233.1, LOW, 0, frame)

    # shaft: floor, walls, a ceiling under the slab over the lower landing
    box(f"{P}floor", -1500, EX1, SY0, SY1, LOW - 20, LOW, floor)
    box(f"{P}wall_s", -1500, EX1, SY0, L1[0], LOW - 20, -35, wall)
    box(f"{P}wall_n", -1500, EX1, L2[1], SY1, LOW - 20, -35, wall)
    box(f"{P}wall_w", -1500, -1475, L1[0], L2[1], -175, -35, wall)
    box(f"{P}wall_w_low", -1500, -1465, L1[0], L2[1], LOW - 120, -175, wall)   # hides the ground's slope; under the mid landing
    box(f"{P}ceiling", HX1, EX0, L1[0], L2[1], -37, -35, wall)


def floor9_door(wall, frame, steel):
    door_mat = flat("M_Door_Steel", (0.16, 0.17, 0.18), 0.5, metal=0.3)
    sign = sign_material()
    Z0 = LOW
    box(f"{B}wall_e_0", EX0, EX1, L1[0], DOOR_Y0, Z0, -35, wall)
    box(f"{B}wall_e_1", EX0, EX1, DOOR_Y1, L2[1], Z0, -35, wall)
    box(f"{B}wall_e_head", EX0, EX1, DOOR_Y0, DOOR_Y1, Z0 + DOOR_H, -35, wall)
    box(f"{B}frame_s", EX0 - 2, EX0, DOOR_Y0 - 5, DOOR_Y0, Z0, Z0 + DOOR_H + 5, frame)
    box(f"{B}frame_n", EX0 - 2, EX0, DOOR_Y1, DOOR_Y1 + 5, Z0, Z0 + DOOR_H + 5, frame)
    box(f"{B}frame_head", EX0 - 2, EX0, DOOR_Y0, DOOR_Y1, Z0 + DOOR_H, Z0 + DOOR_H + 5, frame)
    LX = -1071.0
    box(f"{B}door", LX, LX + 5, DOOR_Y0 + 0.5, DOOR_Y1 - 0.5, Z0 + 0.5, Z0 + DOOR_H - 0.5, door_mat)
    hy = DOOR_Y1 - 12
    disc(f"{B}rose", LX - 1.5, LX, hy, Z0 + 105, 3.5, steel)
    box(f"{B}lever", LX - 6, LX - 1.5, hy - 14, hy + 1, Z0 + 104, Z0 + 106, steel)
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), unreal.Vector(LX - 0.3, (DOOR_Y0 + DOOR_Y1) / 2 - 8, Z0 + 152),
                                   unreal.MathLibrary.make_rot_from_zx(unreal.Vector(-1, 0, 0), unreal.Vector(0, 1, 0)))
    a.set_actor_scale3d(unreal.Vector(0.5, 0.35, 1.0))
    a.static_mesh_component.set_material(0, sign)
    a.set_actor_label(f"{B}sign")
    a.set_folder_path(FOLDER)
    touched.append(a)


def save():
    keep = set(a.get_outermost().get_name() for a in touched) | removed
    pkgs, skipped, seen = [], [], set()
    for a in touched:                      # always save what we changed, dirty flag or not
        if a.get_outermost().get_name() not in seen:
            seen.add(a.get_outermost().get_name())
            pkgs.append(a.get_outermost())
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        obj = next((a for a in ea.get_all_level_actors() if a.get_outermost().get_name() == n), None)
        landish = obj is not None and isinstance(obj, (unreal.Landscape, unreal.LandscapeStreamingProxy))
        if n in keep or landish or n == "/Game/Maps/Floor1":
            pkgs.append(p)
        else:
            skipped.append(obj.get_actor_label() if obj else n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)} packages: {ok}" + (f" | NOT saved (not ours): {skipped}" if skipped else ""))


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith((P, B, OLD_B))]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    floor, wall, frame, steel = (unreal.load_asset(p) for p in (FLOOR, WALL, FRAME, STEEL))
    ground()
    slab_and_plates()
    up_flights(floor)
    down_flights(floor, wall, frame)
    floor9_door(wall, frame, steel)
    light(f"{P}light_mid", -1425, 232.5, 110, cd=12.0)
    light(f"{P}light_run", -1270, 186.0, -110, cd=8.0)
    light(f"{P}light_low", -1120, 232.5, -70, cd=12.0)
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    L.append(f"FAILED: {e}")
    raise
finally:
    unreal.log("MCPLOWER " + " | ".join(L))
