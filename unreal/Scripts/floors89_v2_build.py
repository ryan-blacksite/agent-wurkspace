"""Floors 8 and 9, v2: rebuilt from Ryan's v2 reference pictures (blacksite-comms references/floor8-9/v2/).

Four areas, one picture each:
- floor 9 outer wall: rounded glass offices on oak floors off a grey carpet corridor (floor9-wall-offices).
- floor 9 open area by the atrium: oak slat ceiling with light lines, desk pods with planter boxes, a lounge on a
  jute rug and a coffee bar with paper globes in the cafe shell (floor9-open-seating).
- floor 8 under it: a run of arched glass rooms, polished concrete, an olive sofa on a round rug, concrete
  planters and columns, a moss wall with paper globes at the far end (floor8-offices).
- floor 8 lift lobby: a moss wall in a white panel with the Wurkit logo, a half-round counter, a tree bench and
  paper globes from an oak beam grid (floor8-elevator-entry).

Furniture, plants and surfaces are free Fab / Megascans models. The architecture pieces (pods, arches, moss wall,
counters, ceilings, planters, lanterns) come from blender/bridget/f89v2_arch_build.py via floors89_v2_import.py.
The atrium stairs, bleachers, base and rails are left alone. Re-running removes and rebuilds everything this
script owns (labels f8v_ / f9v_), and clears the rejected second pass (f8x_ / f9x_) and the old f9b office boxes.
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

V2 = "/Game/Floors89/V2"
MS = "/Game/Fab/Megascans/Surfaces"
PL = "/Game/Fab/Megascans/Plants"
Z9, C9 = -380.0, -35.0          # floor 9 floor / ceiling
Z8, C8 = -760.0, -416.0         # floor 8 floor / ceiling underside
EV9, EV8 = 7.0, 7.7             # fixed exposure per floor (EV100)

MESH = {
    "pod": f"{V2}/SM_F89V2_f9_pod",
    "arch": f"{V2}/SM_F89V2_f8_arch_bay",
    "moss_wall": f"{V2}/SM_F89V2_f8_moss_wall",
    "recp": f"{V2}/SM_F89V2_f8_recp_counter",
    "tree_bench": f"{V2}/SM_F89V2_f8_tree_bench",
    "slats": f"{V2}/SM_F89V2_ceil_slats",
    "slat_led": f"{V2}/SM_F89V2_ceil_slat_led",
    "beams": f"{V2}/SM_F89V2_ceil_beams_lobby",
    "planter_wood": f"{V2}/SM_F89V2_planter_wood",
    "planter_conc": f"{V2}/SM_F89V2_planter_conc",
    "planter_sq": f"{V2}/SM_F89V2_planter_conc_sq",
    "column": f"{V2}/SM_F89V2_column_conc",
    "coffee": f"{V2}/SM_F89V2_coffee_counter",
    "rug": f"{V2}/SM_F89V2_rug_round",
    "globe": f"{V2}/SM_F89V2_globe_pendant",
    "ring": f"{V2}/SM_F89V2_ring_light",
    "stool_hg": f"{V2}/SM_F89V2_stool_hourglass",
    "stool_drum": f"{V2}/SM_F89V2_stool_drum",
    "desk": "/Game/Fab/Megascans/3D/Urban_Office_Equipment_Desk_Wood_Large_01_yfclfi0/Medium/SM_yfclfi0_tier_2/StaticMeshes/SM_yfclfi0_tier_2",
    "task_chair": "/Game/Fab/Orthopedic_chair/Chair",
    "monitors": "/Game/Fab/Basic_PC_Monitors/basic_pc_monitors/StaticMeshes/basic_pc_monitors",
    "sofa": "/Game/Fab/Contemporary_Modular_Curved_Sofa/Modern_Sofa/StaticMeshes/Modern_Sofa",
    "pouf": "/Game/Fab/Archviz_Ottoman_Stool/ottoman_stool/StaticMeshes/ottoman_stool",
    "bar_stool": "/Game/Fab/Archviz_Wood_Bar_Stool/wood_bar_stool/StaticMeshes/wood_bar_stool",
    "round_table": "/Game/Fab/Circular_Coffee_Table/circular_coffee_table/StaticMeshes/circular_coffee_table",
    "lounge_chair": "/Game/Fab/Modern_Swivel_Lounge_Chair_and_Side_Table/fbx_armchair",
    "wood_chair": "/Game/Nimikko_Furniture_Chairs_01/Meshes/SM_Chair_Wood_05",
    "table": "/Game/RestaurantScene/Meshes/SM_Table",
    "shelves": "/Game/RestaurantScene/Meshes/SM_WallShelves",
    "mug": "/Game/RestaurantScene/Meshes/SM_CoffeMug",
    "frond_pot": "/Game/RestaurantScene/Meshes/SM_PlantPot",
    "tree": "/Game/Fab/Potted_Tree/PottedTree",
    "succulent": "/Game/Fab/Potted_Cactus_and_Succulent/cactus_group-2k/StaticMeshes/cactus_group-2k",
    "plane": "/Engine/BasicShapes/Plane",
    "cube": "/Engine/BasicShapes/Cube",
}
POTHOS = [f"{PL}/Money_Plant_uchmfdyia/Medium/uchmfdyia_tier_2/StaticMeshes/SM_uchmfdyia_Var{v}" for v in "ABCDEF"]
FERN = [f"{PL}/Boston_Fern_rhDrC/Medium/rhDrC_tier_2/StaticMeshes/SM_rhDrC_Var{v}" for v in "ABC"]
XANADU = [f"{PL}/Xanadu_siroZ/Medium/siroZ_tier_2/StaticMeshes/SM_siroZ_Var{v}" for v in "ABCDEFG"]

SURF = {
    "oak_floor": f"{MS}/Strip_Bond_Oak_Parquet_tiimfapv/Medium/tiimfapv_tier_2/Materials/MI_tiimfapv",
    "conc_floor": f"{MS}/Concrete_Floor_ucenbgdg/Medium/ucenbgdg_tier_2/Materials/MI_ucenbgdg",
    "carpet": f"{MS}/Plush_Carpet_umonbbqdy/Medium/umonbbqdy_tier_2/Materials/MI_umonbbqdy",
    "fabric": f"{MS}/Furniture_Fabric_sjfvbjpc/Medium/sjfvbjpc_tier_2/Materials/MI_sjfvbjpc",
    "moss": f"{MS}/Forest_Moss_tjjoabyr/Medium/tjjoabyr_tier_2/Materials/MI_tjjoabyr",
    "panel": f"{V2}/M_F89V2_PanelWhite",
    "logo": "/Game/Branding/M_Logo_Wurkit",
}

_cache = {}


def load(path):
    if path not in _cache:
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"f89v2: missing asset {path}")
        _cache[path] = a
    return _cache[path]


# ------------------------------------------------------------------ materials
def tinted(name, parent, tint, tiling=None):
    """A Megascans MI child with a base colour tint (M_MS_Srf exposes BaseColorTint and Tiling)."""
    path = f"{V2}/{name}"
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else \
        tools.create_asset(name, V2, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, load(parent))
    MEL.set_material_instance_vector_parameter_value(mi, "BaseColorTint", unreal.LinearColor(*tint, 1.0))
    if tiling:
        MEL.set_material_instance_scalar_parameter_value(mi, "Tiling", tiling)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi


def make_materials():
    m = {k: load(f"{V2}/M_F89V2_{n}") for k, n in (("beige", "FabricBeige"), ("olive", "FabricOlive"),
                                                   ("grey", "FabricGrey"), ("carpet", "CarpetGrey"),
                                                   ("conc_floor", "ConcFloor"), ("moss", "Moss"))}
    for k in ("oak_floor", "panel", "logo"):
        m[k] = load(SURF[k])
    return m


def nanite_on(path):
    sm = load(path)
    ns = sm.get_editor_property("nanite_settings")
    if not ns.enabled:
        ns.enabled = True
        sm.set_editor_property("nanite_settings", ns)
        unreal.EditorAssetLibrary.save_loaded_asset(sm)


# ------------------------------------------------------------------ placing
def _spawn(label, mesh_path, folder, rot, scale, mats):
    a = eas.spawn_actor_from_object(load(mesh_path), unreal.Vector(0, 0, 0))
    a.set_actor_rotation(rot, False)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    comp = a.static_mesh_component
    for key, mat in (mats or {}).items():
        if isinstance(key, int):
            comp.set_material(key, mat)
        else:
            comp.set_material_by_name(key, mat)
    return a


def stand(label, mesh, x, y, z, folder, yaw=0.0, s=1.0, rot=None, mats=None):
    """Stand a mesh with its bounds centred on (x, y) and its lowest point on z."""
    scale = s if isinstance(s, tuple) else (s, s, s)
    a = _spawn(label, MESH.get(mesh, mesh), folder, rot or unreal.Rotator(roll=0, pitch=0, yaw=yaw), scale, mats)
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(x - o.x, y - o.y, z - (o.z - e.z)), False, False)
    return a


def hang(label, mesh, x, y, top, folder, yaw=0.0, s=1.0, mats=None):
    """Hang a mesh with its bounds centred on (x, y) and its highest point on top."""
    scale = s if isinstance(s, tuple) else (s, s, s)
    a = _spawn(label, MESH.get(mesh, mesh), folder, unreal.Rotator(roll=0, pitch=0, yaw=yaw), scale, mats)
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(x - o.x, y - o.y, top - (o.z + e.z)), False, False)
    return a


def at(label, mesh, x, y, z, folder, yaw=0.0, s=1.0, mats=None):
    """Place a mesh by its own pivot (the Blender pieces are modelled with meaningful origins)."""
    scale = s if isinstance(s, tuple) else (s, s, s)
    a = _spawn(label, MESH.get(mesh, mesh), folder, unreal.Rotator(roll=0, pitch=0, yaw=yaw), scale, mats)
    a.set_actor_location(unreal.Vector(x, y, z), False, False)
    return a


def slab(label, x0, x1, y0, y1, z, mat, folder):
    """A floor skin: the engine plane is 100 x 100 cm, facing up."""
    a = _spawn(label, MESH["plane"], folder, unreal.Rotator(), ((x1 - x0) / 100, (y1 - y0) / 100, 1.0), {0: mat})
    a.set_actor_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, z), False, False)
    return a


def block(label, x0, x1, y0, y1, z0, z1, mat, folder):
    a = _spawn(label, MESH["cube"], folder, unreal.Rotator(),
               ((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100), {0: mat})
    a.set_actor_location(unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), False, False)
    return a


def light(label, kind, x, y, z, folder, lumens, kelvin=2900, radius=600, w=0, h=0, shadows=True):
    cls = unreal.RectLight if kind == "rect" else unreal.PointLight
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z))
    if kind == "rect":
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-90, yaw=0), False)
    c = a.light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    c.set_editor_property("intensity", lumens)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", kelvin)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("cast_shadows", shadows)
    if kind == "rect":
        c.set_editor_property("source_width", w)
        c.set_editor_property("source_height", h)
        c.set_editor_property("barn_door_angle", 70.0)
    else:
        c.set_editor_property("source_radius", 18.0)
        c.set_editor_property("soft_source_radius", 18.0)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def globe(label, x, y, ceiling, folder, lift=0.0, lumens=450.0, shadows=False, s=1.0):
    """Paper globe with a warm point light at the lantern's centre. lift hides part of the cord in the ceiling."""
    a = at(label, "globe", x, y, ceiling + lift, folder, s=s)
    o, e = a.get_actor_bounds(False)
    light(label + "_lamp", "point", x, y, o.z - e.z + 30.0, folder, lumens, kelvin=2700, radius=700, shadows=shadows)
    return a


# ------------------------------------------------------------------ shared groups
def slat_ceiling(prefix, xs, ys, ceiling, folder, led_rows, yaw=0.0):
    """Oak slat modules (4.0 x 1.2 m, slats along x; yaw 90 turns them along y) on a grid, a light line on every
    led_rows-th module row (rows run across the slats: j for yaw 0, i for yaw 90)."""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            at(f"{prefix}_slat_{i}_{j}", "slats", x, y, ceiling, folder, yaw=yaw)
            row = i if yaw else j
            if row % led_rows == 1:
                at(f"{prefix}_led_{i}_{j}", "slat_led", x, y, ceiling - 0.5, folder, yaw=yaw)
                lt = light(f"{prefix}_led_{i}_{j}_light", "rect", x, y, ceiling - 11.0, folder, 420.0,
                           kelvin=3000, radius=900, w=380.0, h=4.0, shadows=False)
                if yaw:
                    lt.set_actor_rotation(unreal.Rotator(roll=0, pitch=-90, yaw=yaw), False)


def desk_pod(prefix, cx, cy, floor, folder, m, yaw=0.0, plants=True):
    """Four oak desks in two facing pairs either side of a planter spine with trailing pothos.
    The spine runs along local x; yaw turns the pod (90 = spine along world y)."""
    import math
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def w(u, v):
        return cx + u * c - v * sn, cy + u * sn + v * c

    for k, pu in enumerate((-70.0, 70.0)):
        px, py = w(pu, 0.0)
        stand(f"{prefix}_planter{k}", "planter_wood", px, py, floor, folder, yaw=yaw, s=(1.0, 1.0, 1.4))
        if plants:
            top = floor + 75.0 * 1.4 - 6.0
            for n, du in enumerate((-45.0, 0.0, 45.0)):
                qx, qy = w(pu + du, 8.0 if n % 2 else -8.0)
                stand(f"{prefix}_pothos{k}{n}", POTHOS[(k * 3 + n) % 6], qx, qy, top, folder,
                      yaw=60.0 * n + 90 * k, s=1.8)
            qx, qy = w(pu + 22.0, 0.0)
            stand(f"{prefix}_fern{k}", FERN[k % 3], qx, qy, top, folder, yaw=40.0 * k, s=1.1)
    for side, sv in ((0, -1.0), (1, 1.0)):
        for k, du in enumerate((-61.0, 61.0)):
            face = yaw + (0.0 if side == 0 else 180.0)
            x, y = w(du, sv * 50.5)
            stand(f"{prefix}_desk{side}{k}", "desk", x, y, floor, folder, yaw=face)
            x, y = w(du, sv * 33.0)
            stand(f"{prefix}_mon{side}{k}", "monitors", x, y, floor + 74.0, folder, yaw=face, s=0.42)
            x, y = w(du + 6.0 * sv, sv * 128.0)
            stand(f"{prefix}_chair{side}{k}", "task_chair", x, y, floor, folder,
                  yaw=face + 180.0 + 8.0 * (k - 0.5), s=0.34)


# ------------------------------------------------------------------ clean up
def clear():
    gone = 0
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if l.startswith(("f8x_", "f9x_", "f8v_", "f9v_", "stg_", "f9b_office", "f9b_light_office")):
            eas.destroy_actor(a)
            gone += 1
    unreal.log(f"f89v2: cleared {gone} actors")


# ------------------------------------------------------------------ floor 9
def floor9_offices(m):
    f = "Floor9/V2/Offices"
    # corridor carpet in front of the offices, oak inside them
    slab("f9v_corridor_carpet", -700.0, 1494.0, -905.0, -690.0, Z9 + 0.6, m["carpet"], f)
    for k, cx in enumerate((187.0, 552.0, 917.0, 1282.0)):
        p = f"f9v_office{k}"
        at(p + "_pod", "pod", cx, -1330.0, Z9, f)
        slab(p + "_floor", cx - 155.0, cx + 155.0, -1326.0, -935.0, Z9 + 0.8, m["oak_floor"], f)
        # plaster back wall inside the pod, as in the picture (hides the outer window)
        block(p + "_backwall", cx - 150.0, cx + 150.0, -1330.0, -1322.0, Z9, C9, m["panel"], f)
        hang(p + "_ring", "ring", cx, -1110.0, C9, f, s=(1.0, 1.0, 1.6))
        light(p + "_ring_light", "point", cx, -1110.0, C9 - 135.0, f, 650.0, kelvin=3000, radius=480)
        stand(p + "_lounge", "lounge_chair", cx + 70.0, -1230.0, Z9, f, yaw=200.0 + 20 * k, s=0.85)
        stand(p + "_stool_a", "stool_drum", cx - 40.0, -1060.0, Z9, f, mats={0: m["panel"]})
        stand(p + "_stool_b", "stool_drum", cx + 35.0, -1005.0, Z9, f, mats={0: m["panel"]})
        stand(p + "_side_table", "round_table", cx - 10.0, -1110.0, Z9, f,
              rot=unreal.Rotator(roll=90, pitch=0, yaw=0), s=0.36)
        stand(p + "_chair", "wood_chair", cx - 110.0, -1180.0, Z9, f, yaw=60.0)
        stand(p + "_plant", FERN[k % 3], cx - 120.0, -1290.0, Z9, f, s=1.3)


def exposure(label, z0, z1, ev):
    """A fixed exposure for one floor, so the night windows don't swing the auto exposure."""
    a = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0.0, 0.0, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(3000.0 / 200.0, 2700.0 / 200.0, (z1 - z0) / 200.0))
    a.set_editor_property("unbound", False)
    a.set_editor_property("priority", 5.0)
    s = a.settings
    s.override_auto_exposure_min_brightness = True
    s.override_auto_exposure_max_brightness = True
    s.auto_exposure_min_brightness = ev
    s.auto_exposure_max_brightness = ev
    s.override_auto_exposure_bias = True
    s.auto_exposure_bias = 0.0
    s.override_motion_blur_amount = True
    s.motion_blur_amount = 0.0
    a.settings = s
    a.set_actor_label(label)
    a.set_folder_path("Floors89/V2/Exposure")
    return a


def floor9_open(m):
    f = "Floor9/V2/Open"
    # concrete skin, kept off the atrium opening (x 100..1459, y 149..1309)
    slab("f9v_floor_conc", -718.0, 1494.0, -690.0, 147.0, Z9 + 0.4, m["conc_floor"], f)
    slab("f9v_floor_conc_w", -760.0, 98.0, 147.0, 1344.0, Z9 + 0.4, m["conc_floor"], f)
    # slats run along y, toward the viewer from the office corridor, as in the picture
    slat_ceiling("f9v_ceil", [-570.0 + 120.0 * i for i in range(15)], [-600.0, -200.0],
                 -108.0, f + "/Ceiling", 3, yaw=90.0)
    # desks stay back on the -x side; the band in front of the atrium opening (y 149) is the overlook lounge
    desk_pod("f9v_podA", -250.0, -470.0, Z9, f + "/Desks", m, yaw=90.0)
    desk_pod("f9v_podB", -250.0, -80.0, Z9, f + "/Desks", m, yaw=90.0)
    # overlook lounges (Ryan, Dec 12): couches and tables along the opening, facing it, looking down onto floor 8.
    # At yaw 0 the sofa model's seat faces +y, toward the opening (checked in a capture).
    lf = f + "/Lounge"
    for g, cx in enumerate((420.0, 1040.0)):
        p = f"f9v_look{g}"
        at(p + "_rug", "rug", cx, -120.0, Z9 + 0.5, lf)
        stand(p + "_sofa", "sofa", cx, -250.0, Z9 + 1.0, lf, yaw=0.0, s=0.30,
              mats={0: m["beige"], 1: m["beige"]})
        stand(p + "_table", "round_table", cx, -90.0, Z9 + 1.0, lf,
              rot=unreal.Rotator(roll=90, pitch=0, yaw=0), s=0.6)
        stand(p + "_table_plant", "succulent", cx, -90.0, Z9 + 1.0 + 0.6 * 40.0, lf, s=1.0)
        stand(p + "_pouf_a", "pouf", cx - 150.0, -40.0, Z9 + 1.0, lf, s=1.25, mats={0: m["grey"]})
        stand(p + "_pouf_b", "pouf", cx + 150.0, -40.0, Z9 + 1.0, lf, s=1.25, mats={0: m["grey"]})
        stand(p + "_chair", "lounge_chair", cx + (190.0 if g else -190.0), -170.0, Z9 + 1.0, lf,
              yaw=(150.0 if g else 30.0), s=0.9)
    # big leafy plants
    pf = f + "/Plants"
    for k, (x, y, mesh, s) in enumerate([(-640.0, -560.0, "frond_pot", 1.1), (-640.0, 60.0, "tree", 0.34),
                                         (60.0, 80.0, "frond_pot", 1.0), (1350.0, -640.0, "tree", 0.32),
                                         (140.0, 120.0, "frond_pot", 1.0), (-700.0, 330.0, "tree", 0.36),
                                         (560.0, 90.0, "frond_pot", 0.9), (-560.0, -300.0, "frond_pot", 1.2)]):
        stand(f"f9v_plant{k}", mesh, x, y, Z9, pf, yaw=47.0 * k, s=s)
    for k, (x, y) in enumerate([(-640.0, -360.0), (-640.0, -160.0)]):
        stand(f"f9v_planter_sq{k}", "planter_sq", x, y, Z9, pf)
        stand(f"f9v_planter_sq{k}_plant", XANADU[k + 2], x, y, Z9 + 50.0, pf, yaw=70.0 * k, s=1.3)
    # coffee bar in the cafe shell, facing the floor
    cf = f + "/CoffeeBar"
    stand("f9v_coffee_counter", "coffee", -960.0, 836.0, Z9, cf, yaw=90.0)
    stand("f9v_coffee_shelves", "shelves", -1455.0, 836.0, Z9 + 120.0, cf, yaw=90.0)
    for k, y in enumerate((706.0, 836.0, 966.0)):
        stand(f"f9v_bar_stool{k}", "bar_stool", -870.0, y, Z9, cf)
        globe(f"f9v_cafe_globe{k}", -960.0, y, C9, cf, lift=40.0 + 20.0 * (k % 2))
        stand(f"f9v_mug{k}", "mug", -950.0, y + 40.0, Z9 + 105.0, cf)
    light("f9v_cafe_fill", "rect", -1100.0, 836.0, C9 - 2.0, cf, 600.0, kelvin=3000, radius=800, w=300.0, h=600.0)


# ------------------------------------------------------------------ floor 8
def floor8_rooms(m):
    f = "Floor8/V2/Rooms"
    slab("f8v_floor_conc", -718.0, 1494.0, -880.0, 1344.0, Z8 + 0.4, m["conc_floor"], "Floor8/V2/Floor")
    slab("f8v_rooms_floor", -606.0, 1494.0, -1344.0, -900.0, Z8 + 0.4, m["oak_floor"], f)
    for k in range(7):
        at(f"f8v_arch{k}", "arch", -456.0 + 300.0 * k, -880.0, Z8, f)
    # room partitions, every two bays
    for k, x in enumerate((-606.0, -6.0, 594.0, 1194.0)):
        block(f"f8v_partition{k}", x - 7.5, x + 7.5, -1344.0, -900.0, Z8, C8, m["panel"], f)
    for k, (x0, x1) in enumerate(((-606.0, -6.0), (-6.0, 594.0), (594.0, 1194.0), (1194.0, 1494.0))):
        cx = (x0 + x1) / 2
        two = (x1 - x0) > 400
        stand(f"f8v_room{k}_table", "table", cx, -1130.0, Z8, f, yaw=0.0 if two else 90.0)
        for n, (dx, dy, yaw) in enumerate(((-55, -75, 0), (55, -75, 0), (-55, 75, 180), (55, 75, 180))):
            stand(f"f8v_room{k}_chair{n}", "wood_chair", cx + dx, -1130.0 + dy, Z8, f, yaw=yaw)
        globe(f"f8v_room{k}_globe", cx, -1130.0, C8, f, lift=60.0, lumens=600.0)
        stand(f"f8v_room{k}_plant", "succulent", cx + 20.0, -1135.0, Z8 + 75.0, f)
        stand(f"f8v_room{k}_tree", "frond_pot", x1 - 60.0, -1290.0, Z8, f, s=0.7, yaw=30.0 * k)


def floor8_open(m):
    f = "Floor8/V2/Open"
    slat_ceiling("f8v_ceil", [-400.0, 0.0, 400.0, 800.0, 1200.0], [-800.0 + 120.0 * j for j in range(8)],
                 C8, f + "/Ceiling", 2)
    for k, x in enumerate((0.0, 600.0, 1200.0)):
        stand(f"f8v_column{k}", "column", x, -40.0, Z8, f, s=(1.0, 1.0, (C8 - Z8) / 349.0))
    lf = f + "/Lounge"
    at("f8v_rug", "rug", 250.0, -480.0, Z8 + 0.5, lf)
    stand("f8v_sofa", "sofa", 250.0, -410.0, Z8 + 1.0, lf, yaw=180.0, s=0.30, mats={0: m["olive"], 1: m["olive"]})
    for k, (x, y, yaw) in enumerate([(-120.0, -560.0, 90.0), (620.0, -300.0, 0.0), (520.0, -620.0, 90.0)]):
        stand(f"f8v_planter{k}", "planter_conc", x, y, Z8, lf, yaw=yaw)
        for n in range(4):
            off = -72.0 + 48.0 * n
            px, py = (x, y + off) if yaw == 90.0 else (x + off, y)
            stand(f"f8v_planter{k}_plant{n}", XANADU[(k * 4 + n) % 7] if n % 2 == 0 else FERN[(k + n) % 3], px, py,
                  Z8 + 48.0, lf, yaw=55.0 * n + 20 * k, s=1.3 if n % 2 == 0 else 1.5)
    stand("f8v_tree", "tree", 880.0, -140.0, Z8, lf, s=0.32)
    # far wall: moss with a cluster of paper globes in front
    mf = f + "/MossWall"
    block("f8v_far_moss", 1480.0, 1492.0, -620.0, -80.0, Z8 + 20.0, Z8 + 320.0, m["moss"], mf)
    block("f8v_far_moss_frame", 1486.0, 1494.0, -640.0, -60.0, Z8, Z8 + 340.0, m["panel"], mf)
    for k, (dx, y, lift) in enumerate([(-80, -420, 30), (-120, -330, 90), (-60, -280, 0), (-140, -220, 60),
                                       (-100, -480, 110), (-50, -360, 140), (-150, -400, 10)]):
        globe(f"f8v_far_globe{k}", 1420.0 + dx, y, C8, mf, lift=float(lift), lumens=350.0)
    # desks on the atrium side, coffee counter at the back
    desk_pod("f8v_podA", 220.0, 330.0, Z8, f + "/Desks", m)
    desk_pod("f8v_podB", 1120.0, 330.0, Z8, f + "/Desks", m)
    stand("f8v_coffee_counter", "coffee", 1180.0, 860.0, Z8, f + "/Coffee", yaw=180.0)
    stand("f8v_coffee_shelves", "shelves", 1180.0, 1330.0, Z8 + 120.0, f + "/Coffee")


def floor8_lobby(m):
    f = "Floor8/V2/Lobby"
    slab("f8v_lobby_floor", -1494.0, -718.0, -1113.0, 58.0, Z8 + 0.5, m["oak_floor"], f)
    at("f8v_lobby_beams", "beams", -1048.0, -547.0, C8, f)
    at("f8v_moss_wall", "moss_wall", -895.0, -250.0, Z8, f)
    # Wurkit logo on the moss, above the counter. The plane faces up; yaw 180 + roll 90 turns it to face -y,
    # toward the lift (same turn as the existing brand_Wurkit_1_logo sign).
    logo = _spawn("f8v_logo", MESH["plane"], f, unreal.Rotator(roll=90, pitch=0, yaw=180), (1.6, 0.98, 1.0),
                  {0: m["logo"]})
    logo.set_actor_location(unreal.Vector(-895.0, -257.0, Z8 + 185.0), False, False)
    at("f8v_recp_counter", "recp", -895.0, -140.0, Z8, f)
    stand("f8v_recp_side", "coffee", -660.0, -760.0, Z8, f, yaw=-90.0)
    for k, (x, y) in enumerate([(-1060.0, -470.0), (-760.0, -500.0), (-1180.0, -560.0)]):
        stand(f"f8v_stool{k}", "stool_hg", x, y, Z8, f)
    at("f8v_tree_bench", "tree_bench", -1260.0, -760.0, Z8, f)
    stand("f8v_bench_tree", "tree", -1260.0, -760.0, Z8 + 15.0, f, s=0.36)
    for k in range(5):
        import math
        a = math.radians(72.0 * k + 20.0)
        stand(f"f8v_bench_fern{k}", FERN[k % 3], -1260.0 + 55.0 * math.cos(a), -760.0 + 55.0 * math.sin(a),
              Z8 + 34.0, f, yaw=60.0 * k)
    # globes between the beams
    gx = [-1048.0 - 420.0 + 120.0 * i + 60.0 for i in (1, 3, 5)]
    gy = [-547.0 - 540.0 + 120.0 * j + 60.0 for j in (1, 3, 5, 7)]
    n = 0
    for i, x in enumerate(gx):
        for j, y in enumerate(gy):
            # smaller globes hung high, bottoms about 2.3-2.6 m up, as in the picture
            globe(f"f8v_lobby_globe{n}", x, y, C8 - 30.0, f, lift=70.0 + float((i * 37 + j * 53) % 40),
                  lumens=380.0, s=0.7)
            n += 1
    light("f8v_lobby_wash", "rect", -895.0, -420.0, C8 - 32.0, f, 700.0, kelvin=3000, radius=900, w=500.0, h=200.0)


def main():
    clear()
    nanite_on(MESH["lounge_chair"])
    m = make_materials()
    floor9_offices(m)
    floor9_open(m)
    floor8_rooms(m)
    floor8_open(m)
    floor8_lobby(m)
    exposure("f9v_post", Z9, C9, EV9)
    exposure("f8v_post", Z8, C8, EV8)
    unreal.log("f89v2: build done")


main()
