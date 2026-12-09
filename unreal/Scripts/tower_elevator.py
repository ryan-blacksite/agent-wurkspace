"""Tower step 3: a rideable elevator with a glass back (Ryan, Dec 8, asked "Want me to have it made rideable?": "Yes. And
make the back wall glass to see out as you go up!!!").

Run after tower_build.py (and again whenever tower_build.py has been re-run: it remakes the landing doors this points at):
    py "Scripts/tower_elevator.py"
Safe to run again. What it does:
1. floor_1 (contract actor: label, tag, place and bounds kept) gets SM_floor_1_slab rebuilt with a second hole, over the
   elevator shaft (blender/bridget/floor1_slab_build.py), so the car can come up from below. Set SLAB_FBX to reimport.
2. elevator (contract actor, the same) gets SM_elevator_front: the same wall with an opening behind the landing doors
   (blender/bridget/elevator_front_build.py). Set FRONT_FBX to reimport. The tower copies on floors 1-9 are remade from
   it here, so every landing opens; their copied contract tags are cleared (only the main floor's is the elevator).
3. The shaft's back, on the glass line, becomes glass on every floor: the main floor's solid wall_solid_ext_w and the
   tower's painted tower_f*_shaft_back go; lift_f*_glass panes with a sill and head like the curtain wall take their place.
4. The landing door frames (solid panels behind the doors) become a head and two jambs on every floor; the doors on
   floors 10, 9 and 1 (the lit buttons) become movable, and the planter by the main-floor doors moves clear of the left
   leaf's travel.
5. lift_car, a BP_TowerElevator, is placed at the origin with the landing doors and floor heights filled in.

BP_TowerElevator (/Game/Tower) is a car with a stone floor, white sides, a glass back with a chrome rail, a lit ceiling
and the button panel inside. Its graph is Scripts/tower_elevator_graph.dsl (written with
the editor's Blueprint graph tool). In Play: walk up to the doors on floor 10, 9 or 1 and the car comes and opens; step
in and press 1 (lobby), 9 or 0 (floor 10). The doors close, the car rides the shaft and the doors open at the floor.
The rider is carried with the car (the project has no walking character yet, so Play uses the default flying pawn).
"""
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

T = "lift_"
FOLDER = "Tower/Lift"
BP_PATH = "/Game/Tower/BP_TowerElevator"
SLAB = "/Game/FurnitureHQ/bsl_architecture/SM_floor_1_slab"
FRONT = "/Game/FurnitureHQ/bsl_architecture/SM_elevator_front"
CUBE, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Plane"
STONE, CORE = "/Game/Materials/M_Floor_Stone", "/Game/Materials/M_Core_Stone"
CHROME, WHITE = "/Game/Materials/CEO/M_CEO_Chrome", "/Game/Materials/CEO/M_Break_White"
STEEL, GLASS = "/Game/Materials/M_Steel", "/Game/Materials/M_Glass_Exterior"
GLOW, PANEL = "/Game/Materials/Tower/M_Tower_Downlight", "/Game/Signs/M_Elevator_Panel"

STOREY = TL.STOREY
SX0, SX1, SY0, SY1 = -1060.0, -725.0, -1344.0, -1147.0       # shaft
# floor, car floor height (floor 1's lobby is 8 mm proud); heights from tower_levels.py (380 cm storeys since Dec 9)
LANDINGS = [(10, 0.0), (9, TL.zf(9)), (1, TL.zf(1) + 0.8)]
CONTRACT_TAGS = {"elevator", "stairs", "floor_1"}

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()


def actors():
    return {a.get_actor_label(): a for a in ea.get_all_level_actors()}


def tag(a, label, folder=FOLDER):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder=FOLDER):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def drop(a):
    removed.add(a.get_outermost().get_name())
    ea.destroy_actor(a)


# ------------------------------------------------------------------ 1-2. meshes with openings
def mesh(path, env):
    fbx = os.environ.get(env)
    if fbx:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path, t.destination_name = fbx, os.path.dirname(path), os.path.basename(path)
        t.automated, t.replace_existing, t.save = True, True, False
        o = unreal.FbxImportUI()
        o.import_materials = o.import_textures = False
        o.static_mesh_import_data.combine_meshes = True
        o.static_mesh_import_data.auto_generate_collision = False
        t.options = o
        tools.import_asset_tasks([t])
    m = unreal.load_asset(path)
    if m is None:
        raise RuntimeError(f"{path} is missing: run with {env} set")
    # an opening needs per-poly collision; the default convex hull would fill it in
    m.get_editor_property("body_setup").set_editor_property("collision_trace_flag",
                                                            unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    return m


def check_bounds(a, x0, x1, y0, y1, z0, z1):
    o, e = a.get_actor_bounds(False)
    got = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
    if any(abs(g - w) > 1.0 for g, w in zip(got, (x0, x1, y0, y1, z0, z1))):
        raise RuntimeError(f"{a.get_actor_label()} bounds changed: {got}")


def meshes(by):
    slab = mesh(SLAB, "SLAB_FBX")
    slab.set_material(0, unreal.load_asset(STONE))
    unreal.EditorAssetLibrary.save_loaded_asset(slab, False)
    f = by["floor_1"]
    f.modify()
    f.static_mesh_component.set_static_mesh(slab)
    check_bounds(f, -1530, 1530, -1380, 1380, -35, 0)
    touched.append(f)

    front = mesh(FRONT, "FRONT_FBX")
    front.set_material(0, unreal.load_asset(CORE))
    unreal.EditorAssetLibrary.save_loaded_asset(front, False)
    e = by["elevator"]
    e.modify()
    e.static_mesh_component.set_static_mesh(front)
    e.set_actor_location(unreal.Vector(-892.5, -1135.0, 160.0), False, False)
    e.set_actor_scale3d(unreal.Vector(1, 1, 1))
    e.static_mesh_component.set_material(0, unreal.load_asset(CORE))
    check_bounds(e, SX0, SX1, -1147.5, -1122.5, 0, 320)
    touched.append(e)
    n = 0
    for lab, a in by.items():   # the tower's copies of the front wall, floors 1-9
        if lab.startswith("tower_f") and lab.endswith("_elevator"):
            a.modify()
            a.static_mesh_component.set_static_mesh(front)
            a.set_actor_scale3d(unreal.Vector(1, 1, 1))
            touched.append(a)
            n += 1
    # copies made by duplicate_actor carried the main floor's contract tags; the app must find only the main floor's
    cleared = 0
    for lab, a in by.items():
        if lab.startswith("tower_") and any(str(t) in CONTRACT_TAGS for t in a.tags):
            a.modify()
            a.tags = [t for t in a.tags if str(t) not in CONTRACT_TAGS]
            touched.append(a)
            cleared += 1
    L.append(f"floor_1 slab with shaft hole; elevator front with doorway (+{n} tower copies); contract tags cleared on {cleared} copies")


# ------------------------------------------------------------------ 3. glass on the shaft's back
def shaft_glass(by):
    src = {k: by.get(f"wall_window_3_{k}") for k in ("pane", "sill", "head", "end1")}
    if None in src.values():
        raise RuntimeError("wall_window_3 pieces missing (the curtain wall the shaft glass copies)")
    mats = {k: a.static_mesh_component.get_material(0) for k, a in src.items()}
    for lab in [l for l in by if l.startswith(T + "f")] + \
               [l for l in by if l.startswith("tower_f") and l.endswith("_shaft_back")] + \
               (["wall_solid_ext_w"] if "wall_solid_ext_w" in by else []):
        drop(by[lab])
    for n in range(1, 11):
        z, f = TL.zf(n), f"{FOLDER}/F{n}"
        h = TL.LOBBY if n == 1 else STOREY          # the lobby's glass runs both its storeys
        box(f"{T}f{n}_glass_sill", SX0, SX1, -1342.0, -1332.0, z, z + 10, mats["sill"], f)
        box(f"{T}f{n}_glass_pane", SX0, SX1, -1339.0, -1336.0, z + 10, z + h - 10, mats["pane"], f)
        box(f"{T}f{n}_glass_head", SX0, SX1, -1342.0, -1332.0, z + h - 10, z + h, mats["head"], f)
    L.append("shaft back glazed on floors 1-10")


def frames(by):
    """The landing door frame was a solid panel behind the doors (it read as a frame only while they were shut). On
    every floor it becomes the head of a real frame, with a jamb either side of the doorway."""
    for n in range(1, 11):
        z, f = TL.zf(n), f"{FOLDER}/F{n}"
        a = by.get("elevator_door_frame" if n == 10 else f"tower_f{n}_elevator_door_frame")
        if a is None:
            raise RuntimeError(f"floor {n} elevator door frame missing: run tower_build.py first")
        mat = a.static_mesh_component.get_material(0)
        a.modify()
        a.set_actor_location(unreal.Vector(-892.5, -1120.0, z + 244.0), False, False)
        a.set_actor_scale3d(unreal.Vector(1.65, 0.06, 0.12))
        touched.append(a)
        box(f"{T}f{n}_jamb_w", -975.0, -965.0, -1123.0, -1117.0, z, z + 238.0, mat, f)
        box(f"{T}f{n}_jamb_e", -820.0, -810.0, -1123.0, -1117.0, z, z + 238.0, mat, f)
    L.append("door frames opened up on floors 1-10")


# ------------------------------------------------------------------ 4. doors free to slide
def doors(by):
    out = {}
    for floor, _ in LANDINGS:
        p = "" if floor == 10 else f"tower_f{floor}_"
        pair = []
        for leaf in ("a", "b"):
            a = by.get(f"{p}elevator_door_{leaf}")
            if a is None:
                raise RuntimeError(f"{p}elevator_door_{leaf} missing: run tower_build.py first")
            a.modify()
            a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            touched.append(a)
            pair.append(a)
        out[floor] = pair
    p = by.get("furn_295_kt.furn.planter.floor")   # stood where the left door leaf slides open
    if p:
        p.modify()
        p.set_actor_location(unreal.Vector(-1006.0, -1068.0, 0.0), False, False)
        touched.append(p)
    return out


# ------------------------------------------------------------------ 5. the car
def blueprint():
    bp = unreal.load_asset(BP_PATH)
    if bp:
        return bp
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", unreal.Actor)
    bp = tools.create_asset(os.path.basename(BP_PATH), os.path.dirname(BP_PATH), unreal.Blueprint, fac)
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    # the first handle is the actor itself; the root is its scene component (DefaultSceneRoot)
    root = next(h for h in sub.k2_gather_subobject_data_for_blueprint(bp)
                if isinstance(lib.get_object(lib.get_data(h)), unreal.SceneComponent))

    def add(parent, cls, name):
        h, fail = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{name}: {fail}")
        sub.rename_subobject(h, unreal.Text(name))
        return h, lib.get_object(lib.get_data(h))

    def part(parent, name, x0, x1, y0, y1, z0, z1, mat, collide=True):
        h, c = add(parent, unreal.StaticMeshComponent, name)
        c.set_editor_property("static_mesh", unreal.load_asset(CUBE))
        c.set_editor_property("relative_location", unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        c.set_editor_property("relative_scale3d", unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
        c.set_editor_property("override_materials", [unreal.load_asset(mat)])
        c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        if not collide:
            c.set_collision_profile_name("NoCollision")
        return c

    lib.get_object(lib.get_data(root)).set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    car, cc = add(root, unreal.SceneComponent, "Car")
    cc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    # car box x -1052..-733, y -1328..-1150 (shaft x -1060..-725, y -1344..-1147); floor top at the car's z
    part(car, "CarFloor", -1052, -733, -1328, -1150, -12, 0, STONE)
    part(car, "WallW", -1052, -1046, -1328, -1156, 0, 252, WHITE)
    part(car, "WallE", -739, -733, -1328, -1156, 0, 252, WHITE)
    part(car, "BackGlass", -1046, -739, -1328, -1325, 0, 252, GLASS)
    part(car, "BackRail", -1040, -745, -1323, -1319, 92, 96, CHROME)
    part(car, "BackKick", -1046, -739, -1325, -1323, 0, 12, CHROME)
    part(car, "FrontW", -1052, -965, -1156, -1150, 0, 252, STEEL)
    part(car, "FrontE", -820, -733, -1156, -1150, 0, 252, STEEL)
    part(car, "FrontHead", -965, -820, -1156, -1150, 238, 252, STEEL)
    part(car, "Ceiling", -1052, -733, -1328, -1150, 252, 258, WHITE)
    part(car, "CeilingGlow", -980, -805, -1300, -1180, 250.5, 252, GLOW, collide=False)
    h, pnl = add(car, unreal.StaticMeshComponent, "Panel")
    pnl.set_editor_property("static_mesh", unreal.load_asset(PLANE))
    pnl.set_editor_property("relative_location", unreal.Vector(-776.0, -1156.3, 128.0))
    pnl.set_editor_property("relative_rotation", unreal.MathLibrary.make_rot_from_zx(unreal.Vector(0, -1, 0), unreal.Vector(-1, 0, 0)))
    pnl.set_editor_property("relative_scale3d", unreal.Vector(0.18, 0.405, 1.0))
    pnl.set_editor_property("override_materials", [unreal.load_asset(PANEL)])
    pnl.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    pnl.set_collision_profile_name("NoCollision")
    h, lamp = add(car, unreal.PointLightComponent, "CarLight")
    lamp.set_editor_property("relative_location", unreal.Vector(-892.5, -1240.0, 225.0))
    lamp.set_editor_property("intensity", 40.0)
    lamp.set_editor_property("attenuation_radius", 450.0)
    lamp.set_editor_property("light_color", unreal.Color(r=255, g=244, b=230, a=255))
    lamp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
    L.append("BP_TowerElevator created")
    return bp


def place(bp, pairs):
    by = actors()
    for lab in [l for l in by if l == f"{T}car"]:
        drop(by[lab])
    car = ea.spawn_actor_from_object(bp, unreal.Vector(0, 0, 0))
    tag(car, f"{T}car")
    try:
        car.set_editor_property("DoorsA", [pairs[f][0] for f, _ in LANDINGS])
        car.set_editor_property("DoorsB", [pairs[f][1] for f, _ in LANDINGS])
        car.set_editor_property("LandingZ", [z for _, z in LANDINGS])
    except Exception as e:   # noqa: BLE001
        L.append(f"car placed, but its graph variables are not there yet ({e}); write tower_elevator_graph.dsl first")
        return
    L.append("lift_car placed with doors and landings")


def save():
    pkgs, seen = [], set()
    for a in touched:
        try:
            p = a.get_outermost()
        except Exception:   # noqa: BLE001 - destroyed since
            continue
        if p.get_name() not in seen:
            seen.add(p.get_name())
            pkgs.append(p)
    skipped = []
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        if n in removed or n == "/Game/Maps/Floor1" or "/__ExternalObjects__/Maps/Floor1/" in n:
            pkgs.append(p)
        else:
            skipped.append(n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}" + (f" | NOT saved (not ours): {len(skipped)}" if skipped else ""))


def run():
    by = actors()
    meshes(by)
    shaft_glass(by)
    frames(actors())
    pairs = doors(actors())
    bp = blueprint()
    place(bp, pairs)
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-800:]}")
unreal.log("MCPLIFT " + " | ".join(L))
