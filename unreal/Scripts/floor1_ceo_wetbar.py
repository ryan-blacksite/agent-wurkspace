"""Floor 10 (level Floor1): a TV over the CEO fireplace and a dressed-up wet bar (2026-12-09).

Ryan: "Did I tell you to add a TV above my fireplace? If not, can you? Might as well get some entertainment in
there. And spice up my wetbar! Something like this... ish" (with a reference photo: walnut chevron-inlay wall,
floating lit shelves with bottles and glassware, brass-and-glass tube lights, a black marble waterfall island with an
inlaid walnut front, an undermount sink with a tall chrome faucet, and tan leather bar stools with brass trim).

Meshes from blender/bridget/ceo_wetbar_build.py, all in /Game/FurnitureHQ/kt_furn_ceo:
- ceod_tv: a 65-inch TV centred over the fireplace on the walnut panel (face x 648), 1.50-2.33 m, clear of the fire
  recess below and the fascia above. Off: a dark glossy screen.
- The bar fills the wall shared with Taylor's office (x 1276..1482, face y 800), with nothing else moved:
  - ceod_bar_wall: the walnut chevron-inlay panel, floor to ceiling.
  - ceod_bar_shelves: three floating walnut shelves with LED strips, each with a soft rect light underneath.
  - ceod_wetbar: the back counter becomes the new one (marble top, undermount sink, tall faucet), same spot.
  - ceod_bar_island: the waterfall island, 1.0 m in front of the counter, stool side facing the room.
  - ceod_bar_stool_0..2 at the island, facing the bar.
  - ceod_bar_pendant_0..2 over the island, each with a small warm point light. The tray ceiling is 3.40 m over
    most of the island and 3.20 m at the east end, so each pendant takes the drop that hangs it to 2.45 m.
  - The bottles and glasses that stood on the old counter go onto the shelves and counter, with more from the
    same set to fill the shelves.
- art_office_ryan_0_canvas_field hung on this wall, where the shelves go now, so it comes off.
Set CEO_WETBAR_FBX to ceo_wetbar_build's output folder, then:  py "Scripts/floor1_ceo_wetbar.py"
Saves only the actors it touches, the new meshes and the two new materials. Safe to run again.
"""
import os

import unreal

FBX = os.environ.get("CEO_WETBAR_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
MATS = "/Game/Materials/CEO"
FOLDER = "Floor1/Rooms/CEO"
TV = (648.2, 805.0, 150.0, -90.0)          # back on the panel face, front to +x
BAR_X, WALL_Y = 1379.0, 800.0              # bar centre line; the wall's face (clad at y 798..800)
ISLAND_Y = 996.0                           # counter front y ~858, 1.0 m aisle, island 0.75 m deep
STOOLS = ((1319.0, 1060.0), (1379.0, 1060.0), (1439.0, 1060.0))
PENDANT_X = (1319.0, 1379.0, 1439.0)
PENDANT_BOTTOM = 245.0
SHELF_TOPS = (135.0, 175.0, 215.0)
SHELF_ITEM_Y = 815.0
COUNTER_TOP = 92.0
ART = "art_office_ryan_0_canvas_field"
# where the bar things go: label -> (mesh, x, y, z); labels of the old counter items keep their names
ITEMS = {
    "ceod_bar_tray_0": ("tray", 1310, 830, COUNTER_TOP),
    "ceod_bar_decanter_1": ("decanter", 1298, 826, COUNTER_TOP + 3),
    "ceod_bar_glass_rocks_6": ("glass_rocks", 1318, 836, COUNTER_TOP + 3),
    "ceod_bar_glass_rocks_7": ("glass_rocks", 1328, 825, COUNTER_TOP + 3),
    "ceod_bar_ice_bucket_4": ("ice_bucket", 1362, 830, COUNTER_TOP),
    "ceod_bar_bottle_champagne_5": ("bottle_champagne", 1362, 830, COUNTER_TOP + 3),
    "ceod_bar_bottle_gin_3": ("bottle_gin", 1305, SHELF_ITEM_Y, SHELF_TOPS[0]),
    "ceod_bar_bottle_wine_2": ("bottle_wine", 1324, SHELF_ITEM_Y, SHELF_TOPS[0]),
    "ceod_bar_glass_wine_8": ("glass_wine", 1302, SHELF_ITEM_Y, SHELF_TOPS[2]),
    "ceod_bar_glass_wine_9": ("glass_wine", 1317, SHELF_ITEM_Y, SHELF_TOPS[2]),
}
EXTRA = [  # mesh, x, shelf index
    ("decanter", 1346, 0), ("bottle_gin", 1370, 0), ("bottle_wine", 1390, 0), ("bottle_champagne", 1412, 0),
    ("bottle_wine", 1433, 0), ("bottle_gin", 1453, 0),
    ("bottle_wine", 1303, 1), ("bottle_gin", 1323, 1), ("decanter", 1346, 1), ("bottle_champagne", 1372, 1),
    ("decanter", 1398, 1), ("bottle_wine", 1420, 1), ("bottle_gin", 1442, 1),
    ("glass_wine", 1332, 2), ("glass_wine", 1347, 2), ("glass_rocks", 1405, 2), ("glass_rocks", 1419, 2),
    ("glass_rocks", 1433, 2), ("glass_rocks", 1447, 2),
]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = {}
gone_pkgs = []
saved_assets = []


def keep(a):
    touched[a.get_package().get_name()] = a


def flat(name, rgb, rough, metal=0.0):
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for v, prop, y in ((rough, MP.MP_ROUGHNESS, 150), (metal, MP.MP_METALLIC, 250)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", v)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    saved_assets.append(m.get_path_name())
    return m


def import_mesh(name, slots):
    path = f"{DEST}/kt_furn_ceo_{name}"
    if FBX:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(FBX, f"{name}.fbx")
        t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_{name}"
        t.automated, t.replace_existing, t.save = True, True, True
        ui = unreal.FbxImportUI()
        ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
        ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        ui.static_mesh_import_data.combine_meshes = True
        ui.static_mesh_import_data.auto_generate_collision = True
        ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        t.options = ui
        tools.import_asset_tasks([t])
    mesh = unreal.load_asset(path)
    if mesh is None:
        raise RuntimeError(f"ceo wetbar: {path} missing; set CEO_WETBAR_FBX")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        hit = [m for k, m in slots.items() if slot.startswith(k)]
        if not hit:
            raise RuntimeError(f"ceo wetbar: {name} slot {slot} unmapped")
        mesh.set_material(i, hit[0])
    unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)
    saved_assets.append(mesh.get_path_name())
    return mesh


def place(acts, label, obj, x, y, z, yaw=0.0):
    """Reuse the labelled actor (setting its mesh) or spawn it; obj is a mesh or an actor class."""
    got = acts.get(label, [])
    if len(got) > 1:
        raise RuntimeError(f"ceo wetbar: {len(got)} actors labelled {label}")
    rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
    if got:
        a = got[0]
        a.modify()
        a.set_actor_location_and_rotation(unreal.Vector(x, y, z), rot, False, False)
        if isinstance(obj, unreal.StaticMesh):
            a.static_mesh_component.set_static_mesh(obj)
    elif isinstance(obj, unreal.StaticMesh):
        a = ea.spawn_actor_from_object(obj, unreal.Vector(x, y, z), rot)
    else:
        a = ea.spawn_actor_from_class(obj, unreal.Vector(x, y, z), rot)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    keep(a)
    return a


def light(acts, label, cls, x, y, z, cd, radius, rgb, pitch=0.0, yaw=0.0, rect=None):
    a = place(acts, label, cls, x, y, z)
    if pitch or yaw:
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False)
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_intensity(cd)
    c.set_attenuation_radius(radius)
    c.set_light_color(unreal.LinearColor(*[v / 255.0 for v in rgb], 1.0))
    if rect:
        c.set_editor_property("source_width", rect[0])
        c.set_editor_property("source_height", rect[1])
        c.set_editor_property("barn_door_angle", 30.0)
        c.set_editor_property("barn_door_length", 10.0)
    else:
        c.set_editor_property("source_radius", 3.0)
    return a


def ceiling_z(x, y, ignore):
    """Ceiling height over (x, y), looking past the pendants a previous run hung there."""
    w = unreal.EditorLevelLibrary.get_editor_world()
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 200), unreal.Vector(x, y, 400),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                 unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        raise RuntimeError(f"ceo wetbar: no ceiling over ({x}, {y})")
    return hit.to_tuple()[4].z


def run():
    ld = unreal.load_asset
    mats = {"walnut": ld(f"{MATS}/M_CEO_Walnut"), "black": ld("/Game/Materials/Eli/M_Eli_MatteBlack"),
            "marble": ld(f"{MATS}/M_CEO_MarbleBlack"), "led": ld(f"{MATS}/M_CEO_LED"), "chrome": ld(f"{MATS}/M_CEO_Chrome"),
            "gold": ld(f"{MATS}/M_CEO_Gold"), "glass": ld("/Game/Materials/M_Glass"), "sink": ld(f"{MATS}/M_CEO_BlackQuartz"),
            "screen": ld(f"{MATS}/M_Break_Screen")}
    if any(v is None for v in mats.values()):
        raise RuntimeError(f"ceo wetbar: material missing {[k for k, v in mats.items() if v is None]}")
    mats["inlay"] = flat("M_CEO_Inlay", (0.21, 0.14, 0.075), 0.4)          # maple line, a step lighter than the walnut
    mats["cognac"] = flat("M_CEO_Cognac", (0.17, 0.065, 0.024), 0.5)        # tan / cognac leather
    mesh = {n: import_mesh(n, mats) for n in ("tv", "bar_wall", "bar_shelves", "bar_back", "bar_island", "bar_stool",
                                                "bar_pendant", "bar_pendant_s")}
    L.append("meshes ok")

    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)

    place(acts, "ceod_tv", mesh["tv"], TV[0], TV[1], TV[2], TV[3])
    place(acts, "ceod_bar_wall", mesh["bar_wall"], BAR_X, WALL_Y, 0.0)
    place(acts, "ceod_bar_shelves", mesh["bar_shelves"], BAR_X, WALL_Y + 2.0, 0.0)
    if not acts.get("ceod_wetbar"):
        raise RuntimeError("ceo wetbar: ceod_wetbar not found")
    place(acts, "ceod_wetbar", mesh["bar_back"], BAR_X, WALL_Y + 2.0, 0.0)
    place(acts, "ceod_bar_island", mesh["bar_island"], BAR_X, ISLAND_Y, 0.0)
    for i, (x, y) in enumerate(STOOLS):
        place(acts, f"ceod_bar_stool_{i}", mesh["bar_stool"], x, y, 0.0, 180.0)
    drops = []
    hung = [a for k, v in acts.items() if k.startswith("ceod_bar_pendant") for a in v]
    for i, x in enumerate(PENDANT_X):
        cz = ceiling_z(x, ISLAND_Y, hung)
        m = mesh["bar_pendant"] if cz > 330 else mesh["bar_pendant_s"]
        drop = 95.0 if cz > 330 else 75.0
        place(acts, f"ceod_bar_pendant_{i}", m, x, ISLAND_Y, cz)
        light(acts, f"ceod_bar_pendant_light_{i}", unreal.PointLight, x, ISLAND_Y, cz - drop + 18.0, 4.0, 380.0,
              (255, 178, 110))
        drops.append(f"{x:.0f}:{cz:.0f}-{drop:.0f}")
    for i, z in enumerate(SHELF_TOPS):
        light(acts, f"ceod_bar_shelf_light_{i}", unreal.RectLight, BAR_X, WALL_Y + 2.0 + 20.0, z - 5.0, 3.5, 120.0,
              (255, 184, 120), pitch=-90.0, yaw=90.0, rect=(160.0, 4.0))   # yaw 90: the strip runs along the shelf
    L.append("pendants " + " ".join(drops))

    # bottles and glasses: the old counter's onto the new counter and shelves, more from the same set on the shelves
    for label, (mname, x, y, z) in ITEMS.items():
        got = acts.get(label, [])
        if len(got) != 1:
            raise RuntimeError(f"ceo wetbar: expected one {label}, found {len(got)}")
        place(acts, label, ld(f"{DEST}/kt_furn_ceo_{mname}"), float(x), float(y), float(z))
    for k, (mname, x, s) in enumerate(EXTRA):
        place(acts, f"ceod_bar_shelf_item_{k}", ld(f"{DEST}/kt_furn_ceo_{mname}"), float(x), SHELF_ITEM_Y, SHELF_TOPS[s])

    # the canvas on this wall comes off: the shelves hang where it was
    for a in acts.get(ART, []):
        gone_pkgs.append(a.get_package())
        ea.destroy_actor(a)
        L.append(f"removed {ART}")

    pkgs = [a.get_package() for a in touched.values()] + gone_pkgs
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    L.append(f"saved {len(pkgs)} actor packages ok={ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOWETBAR " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_wetbar.txt", "w").write(
    " | ".join(L) + "\n" + "\n".join(saved_assets) + "\n" + "\n".join(sorted(touched)) + "\nDONE\n")
