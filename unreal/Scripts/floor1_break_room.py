"""Floor 1: open up the break room (2026-12-08). Ryan: take out the wall between the lounge and the kitchen (the white
wall with the bookshelf and art, plus the glass partition), put a TV on a wall, add a second kitchen nook table, and a
white couch facing the TV with two matching white chairs. Modern minimalist, no browns.

- Out (parked, hidden, folder Floor1/Parked, so they can come back): the white wall between lounge and kitchen
  (wall_solid_20) with its bookshelf and both prints, the glass partition closing the kitchen off from the hall
  (wall_glass_17), and the print on the lounge's east wall where the TV goes.
- Out (deleted): the old lounge sofa, its cushions, the two guest chairs, the side table and its plant and prop.
- Kitchen nook: the table and its four chairs move a little north, and a matching second set goes beside them. No walnut
  (Ryan: whites, greys, blacks, glass and metal): white table tops on chrome bases, matte-black chair frames with grey
  upholstered seats. Material overrides on these actors only; Katrina's kitchen assets are untouched.
- Lounge: a wall-mounted TV on the solid east wall over a floating white media console; the CEO-office sofa shape
  in white boucle facing it, two white lounge chairs either side, a chrome-and-glass coffee table, the rug centred.

Reuses the helpers in floor1_ceo_office.py (run that first).   py "Scripts/floor1_break_room.py"   Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import os

import unreal

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
_ceo = os.path.join(_here, "floor1_ceo_office.py")
_src = open(_ceo, encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("def run():")], _ceo, "exec"))     # helpers only

FOLDER = "Floor1/Rooms/Break"
P = "brk_"
L = []
TX = -1240.0                       # nook tables' x
TY = (520.0, 740.0)                # nook tables' y (the first one was at 614)
CHAIRS = ((63.0, 0.0, 89.0), (-62.0, 0.0, -90.0), (0.0, 63.0, 180.0), (0.0, -62.0, 0.0))   # dx, dy, yaw per chair
WALL_X = -732.0                    # the lounge's east wall face (wall_solid_11)
TV_Y, TV_Z = 1060.0, 150.0
LIGHT_SHIFT = 25.0                 # Dec 9 height change (tower_levels.py): lights at 240+ moved up this much


def park(a):
    a.modify()     # Python transform edits don't mark the actor's package dirty on their own
    p = a.get_actor_location()
    if p.z > -500:
        a.set_actor_location(unreal.Vector(p.x, p.y, p.z - 1000.0), False, False)
    a.set_actor_hidden_in_game(True)
    a.set_is_temporarily_hidden_in_editor(True)
    a.set_folder_path("Floor1/Parked")


def recolor(a, by_name):
    """Override an actor's materials by the name of the material each slot has now, e.g. {"M_Kitchen_Walnut": white}."""
    a.modify()
    c = a.static_mesh_component
    for i, m in enumerate(c.get_materials()):
        base = c.static_mesh.get_material(i)
        for key in {m.get_name() if m else "", base.get_name() if base else ""}:
            if key in by_name:
                c.set_material(i, by_name[key])
                break


def skin(a, pick):
    """Set an actor's materials per slot name: pick(slot_name) -> material or None to keep."""
    c = a.static_mesh_component
    mesh = c.static_mesh
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        mt = pick(str(sm.get_editor_property("material_slot_name")).lower())
        if mt:
            c.set_material(i, mt)


def run():
    ld = unreal.load_asset
    boucle = velvet("M_Break_Boucle", (0.74, 0.73, 0.71), (0.95, 0.94, 0.92))
    pillow = velvet("M_Break_PillowGrey", (0.30, 0.30, 0.31), (0.6, 0.6, 0.62))
    white = flat("M_Break_White", (0.80, 0.80, 0.78), 0.35)
    screen = flat("M_Break_Screen", (0.006, 0.007, 0.009), 0.06)
    black = ld("/Game/Materials/Eli/M_Eli_MatteBlack")

    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)
    for k in [k for k in acts if k.startswith(P)]:
        for a in acts[k]:
            ea.destroy_actor(a)

    parked = 0
    for k in ["wall_solid_20", "furn_289_kt.furn.shelf.builtin", "art_room_kitchen_0_line_arcs",
              "art_room_lounge_1_line_arcs", "art_room_lounge_0_photo_ridges"] + \
             [k for k in acts if k.startswith("wall_glass_17_")]:
        for a in acts.get(k, []):
            park(a)
            parked += 1
    removed = 0
    for k in ["furn_281_kt.furn.sofa.lounge", "furn_282_kt.furn.table.side", "furn_283_kt.decor.plant.small",
              "prop_30_table", "furn_284_kt.furn.chair.guest", "furn_285_kt.furn.chair.guest"] + \
             [k for k in acts if k.startswith("cushion_02_")]:
        for a in acts.get(k, []):
            ea.destroy_actor(a)
            removed += 1
    L.append(f"parked {parked}, removed {removed}")

    # ---- kitchen nook: two matching tables
    table = acts.get("kitchen_table", [None])[0]
    chairs = [acts.get(f"kitchen_chair_{i}", [None])[0] for i in range(4)]
    if table is None or None in chairs:
        raise RuntimeError("break room: kitchen table or chairs not found")
    z_t, z_c = table.get_actor_location().z, chairs[0].get_actor_location().z
    for a in [table] + chairs:
        a.modify()
    table.set_actor_location(unreal.Vector(TX, TY[0], z_t), False, False)
    for c, (dx, dy, yaw) in zip(chairs, CHAIRS):
        c.set_actor_location(unreal.Vector(TX + dx, TY[0] + dy, z_c), False, False)
        c.set_actor_rotation(unreal.Rotator(0.0, 0.0, yaw), False)
    for a in acts.get("furn_278_kt.decor.plant.small", []):
        a.modify()
        p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(TX + 1.0, TY[0] + 1.0, p.z), False, False)
    t2 = place(table.static_mesh_component.static_mesh, P + "table2", TX, TY[1], z_t, 0.0, 1.0, FOLDER)
    for i, (dx, dy, yaw) in enumerate(CHAIRS):
        place(chairs[0].static_mesh_component.static_mesh, f"{P}table2_chair{i}", TX + dx, TY[1] + dy, z_c, yaw, 1.0, FOLDER)
    chrome = ld("/Game/Materials/CEO/M_CEO_Chrome")
    nook = [table, t2] + chairs + [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(f"{P}table2_chair")]
    for a in nook:
        is_table = a in (table, t2)
        recolor(a, {"M_Kitchen_Walnut": white if is_table else black, "M_Frame": chrome, "M_Kitchen_Leather": pillow})
    L.append(f"nook recoloured: {len(nook)} pieces")
    plant = ld("/Game/FurnitureHQ/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small")
    if plant:
        put(place(plant, P + "table2_plant", 0, 0, 0, 0.0, 1.0, FOLDER), TX, TY[1], t2.get_actor_bounds(False)[0].z +
            t2.get_actor_bounds(False)[1].z)

    # ---- TV wall
    cube(P + "tv_frame", WALL_X - 5.0, WALL_X - 1.0, TV_Y - 86.0, TV_Y + 86.0, TV_Z - 50.0, TV_Z + 50.0, black)
    cube(P + "tv_screen", WALL_X - 5.4, WALL_X - 4.9, TV_Y - 84.0, TV_Y + 84.0, TV_Z - 47.0, TV_Z + 48.0, screen)
    cube(P + "console", WALL_X - 40.0, WALL_X, TV_Y - 110.0, TV_Y + 110.0, 26.0, 58.0, white)
    cube(P + "console_shadow", WALL_X - 38.0, WALL_X, TV_Y - 108.0, TV_Y + 108.0, 24.0, 26.0, black)
    cube(P + "soundbar", WALL_X - 14.0, WALL_X - 5.0, TV_Y - 45.0, TV_Y + 45.0, 85.0, 92.0, black)
    for k in [k for k in ea.get_all_level_actors() if k.get_actor_label().startswith(P)]:
        k.set_folder_path(FOLDER)

    # ---- the white couch facing the TV, two white chairs, coffee table, rug
    sofa = place(ld(f"{DEST}/kt_furn_ceo_sofa"), P + "sofa", -1140.0, TV_Y, 0.0, -90.0, 1.0, FOLDER)
    skin(sofa, lambda s: pillow if "pillow" in s else (boucle if "velvet" in s else None))
    arm = ld("/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge")
    for i, (y, yaw) in enumerate(((870.0, ARM_YAW + 35.0), (1250.0, ARM_YAW - 35.0))):
        a = place(arm, f"{P}chair{i}", -1000.0, y, 0.0, yaw, 1.0, FOLDER)
        skin(a, lambda s: boucle)
        ground(a, 0.0)
    place(ld(f"{DEST}/kt_furn_ceo_coffee_table"), P + "coffee_table", -985.0, TV_Y, 0.0, 90.0, 1.0, FOLDER)
    place(ld(f"{DEST}/kt_furn_ceo_vase_black"), P + "table_vase", -985.0, TV_Y - 30.0, 41.3, 0.0, 0.7, FOLDER)
    for a in acts.get("furn_280_kt.furn.rug.office", []):
        a.modify()
        p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(-1010.0, TV_Y, p.z), False, False)
    light(unreal.SpotLight, P + "spot_lounge", -1000.0, TV_Y, 300.0 + LIGHT_SHIFT, (-1000.0, TV_Y, 0.0), 8.0, 50.0)
    light(unreal.SpotLight, P + "spot_nook", TX, 630.0, 300.0 + LIGHT_SHIFT, (TX, 630.0, 0.0), 8.0, 50.0)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


ARM_YAW = -90.0     # kt meshes face +Y at yaw 0, so -90 turns the lounge chairs to face +X (east, the TV)

try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPBRK " + " | ".join(L))
