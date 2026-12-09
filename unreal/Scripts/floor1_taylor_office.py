"""Floor 1: Taylor's office / CEO waiting room (2026-12-08), after office-reference/concept3.png
(ryan-blacksite/blacksite-comms). Same materials and furniture family as Ryan's office next door.

- West wall (x 1057, y -23..545): one built-in from blender/bridget/taylor_office_build.py. Dark slats with warm LED
  lines, a lit walnut display niche over closed walnut cabinets, a walnut fascia. Taylor's books and decor go on the
  niche shelves. Her side of the CEO door wall keeps its slats, door and "CEO office" plate.
- Taylor's desk in the north part, facing the CEO door: walnut executive desk, leather chair, two guest chairs.
- Waiting lounge as in concept3: charcoal velvet sofa against the slats facing the view, chrome-and-glass coffee
  table, a black marble plinth with a vase and orb by the glass.
- Polished grey marble floor; tray ceiling with soffit, glossy black recess with linear lights, LED cove, downlights.
- Out: the old desk set, sofa, side tables, rug, lamps, bin, cushions and bookshelf. The line-arcs print that hung
  on the west wall is parked (hidden, folder Floor1/Parked).

Reuses the helpers in floor1_ceo_office.py (run that first; it makes the shared M_CEO_* materials).
Set TAYLOR_OFFICE_FBX to taylor_office_build's output folder, then:  py "Scripts/floor1_taylor_office.py"
Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import os

import unreal

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
_ceo = os.path.join(_here, "floor1_ceo_office.py")
_src = open(_ceo, encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("def run():")], _ceo, "exec"))     # helpers only

FBX = os.environ.get("TAYLOR_OFFICE_FBX", "")
FOLDER = "Floor1/Rooms/Taylor"
P = "tayo_"
WX, YS = 1057.0, 545.0          # west wall face, the built-in's south end
NICHE_Y = (YS - 445.0 + 3.0, YS - 245.0 - 3.0)
DESK = (1260.0, 110.0)
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, ceiling at 345, walls run up into the roof slab to 380
RAISE = 60.0                    # pieces reaching the old ceiling keep their bottom and grow this much
CEIL_SHIFT = 25.0               # pieces hung at the ceiling (bottom at 280+) moved up this much
LIGHT_SHIFT = 25.0              # lights at 240+ moved up this much
TAYLOR_H = 318.0                # taylor_wall's height as built (taylor_office_build.py LH); stretched by RAISE
L = []


def tplace(mesh, label, x, y, z, yaw=0.0, scale=1.0):
    return place(mesh, label, x, y, z, yaw, scale, FOLDER)


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("taylor office: set TAYLOR_OFFICE_FBX to the folder with taylor_office_build's .fbx files")
    ld = unreal.load_asset
    need = ("M_CEO_Walnut", "M_CEO_LED", "M_CEO_MarbleBlack", "M_CEO_MarbleGrey", "M_CEO_Felt", "M_CEO_Soffit",
            "M_CEO_Recess", "M_CEO_Downlight")
    m = {k: ld(f"{MATS}/{k}") for k in need}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"taylor office: missing {missing}; run floor1_ceo_office.py first")
    black = ld("/Game/Materials/Eli/M_Eli_MatteBlack")
    slots = {"walnut": m["M_CEO_Walnut"], "black": black, "led": m["M_CEO_LED"], "slat": m["M_CEO_Felt"],
             "soffit": m["M_CEO_Soffit"], "recess": m["M_CEO_Recess"], "downlight": m["M_CEO_Downlight"]}
    mesh = {n: import_mesh(n, slots) for n in ("taylor_wall", "taylor_ceiling", "taylor_downlights")}
    ceo = {n: ld(f"{DEST}/kt_furn_ceo_{n}") for n in ("desk", "exec_chair", "guest_chair", "sofa", "coffee_table",
                                                      "dome_lamp", "armillary", "vase_bronze", "vase_black", "orb",
                                                      "pen_stand", "laptop", "dish")}
    if any(v is None for v in ceo.values()):
        raise RuntimeError("taylor office: CEO furniture meshes missing; run floor1_ceo_office.py first")

    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)
    for k in [k for k in acts if k.startswith(P)]:
        for a in acts[k]:
            ea.destroy_actor(a)

    # ---- clear out
    gone = ["furn_205_kt.furn.shelf.builtin", "furn_209_kt.furn.desk.standard", "furn_210_kt.furn.chair.task",
            "furn_211_kt.furn.monitor.office", "furn_212_kt.furn.lamp.desk", "furn_215_kt.furn.rug.office",
            "furn_216_kt.furn.lamp.floor", "furn_217_kt.furn.bin.waste", "furn_218_kt.furn.table.side",
            "furn_300_kt.furn.sofa.lounge", "furn_301_kt.furn.table.side", "prop_26_table"]
    gone += [k for k in acts if k.startswith("cushion_taylor_")]
    removed = 0
    for k in gone:
        for a in acts.get(k, []):
            ea.destroy_actor(a)
            removed += 1
    for a in acts.get("art_office_taylor_0_line_arcs", []):
        p = a.get_actor_location()
        if p.z > -500:
            a.set_actor_location(unreal.Vector(p.x, p.y, p.z - 1000.0), False, False)
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
        a.set_folder_path("Floor1/Parked")
    L.append(f"removed {removed}")

    # ---- the slats already on her side of the CEO door wall and the south wall go dark like concept3 (their oak
    # battens take the felt finish; set on these actors only, the shared material is untouched)
    oak = ld(f"{MATS}/M_CEO_Oak")
    dark = 0
    for k in [k for k in acts if k.startswith("ceo_slats_")]:
        for a in acts[k]:
            c = a.static_mesh_component
            for j in range(c.get_num_materials()):
                if c.get_material(j) == oak:
                    c.set_material(j, m["M_CEO_Felt"])
                    dark += 1
    L.append(f"oak slats darkened {dark}")

    # ---- built-in, floor, ceiling
    a = tplace(mesh["taylor_wall"], P + "wall", WX, YS, 0.0, -90.0)
    a.set_actor_scale3d(unreal.Vector(1.0, 1.0, (TAYLOR_H + RAISE) / TAYLOR_H))   # bottom at 0 stays put
    for a in acts.get("office_taylor", []):
        a.static_mesh_component.set_material(0, m["M_CEO_MarbleGrey"])
    tplace(mesh["taylor_ceiling"], P + "ceiling", 0.0, 0.0, CEIL_SHIFT)      # modelled at 295..315 (3.2 m storeys)
    tplace(mesh["taylor_downlights"], P + "downlights", 0.0, 0.0, CEIL_SHIFT)

    # ---- Taylor's desk, facing the CEO door; offsets are the CEO desk's turned a quarter
    dx, dy = DESK
    tplace(ceo["desk"], P + "desk", dx, dy, 0.0, 0.0)
    tplace(ceo["exec_chair"], P + "chair", dx, dy - 88.0, 0.0, 0.0)
    for i, x in enumerate((dx - 55.0, dx + 55.0)):
        tplace(ceo["guest_chair"], f"{P}guest_{i}", x, dy + 140.0, 0.0, 180.0 + (8.0 if i == 0 else -8.0))
    top = 76.6
    tplace(ceo["dome_lamp"], P + "lamp", dx + 82.0, dy - 12.0, 76.0)
    tplace(ceo["pen_stand"], P + "pens", dx, dy - 22.0, top, 0.0)
    tplace(ceo["laptop"], P + "laptop", dx - 24.0, dy - 20.0, top, -10.0)
    tplace(ceo["dish"], P + "dish", dx + 52.0, dy + 10.0, 76.0)
    for a in acts.get("prop_12_desk", []):
        a.modify()
        put(a, dx - 80.0, dy - 5.0, top)

    # ---- waiting lounge (concept3): sofa against the slats looking at the view, coffee table, plinth by the glass
    tplace(ceo["sofa"], P + "sofa", WX + 52.0, 420.0, 0.0, -90.0)
    tplace(ceo["coffee_table"], P + "coffee_table", 1235.0, 420.0, 0.0, 90.0)
    tplace(ceo["vase_black"], P + "table_vase", 1235.0, 398.0, 41.3, 0.0, 0.7)
    tplace(ceo["armillary"], P + "table_sphere", 1237.0, 448.0, 41.3, 30.0)
    cube(P + "plinth", 1418.0, 1462.0, 398.0, 442.0, 0.0, 55.0, m["M_CEO_MarbleBlack"]).set_folder_path(FOLDER)
    tplace(ceo["vase_bronze"], P + "plinth_vase", 1433.0, 412.0, 55.0, 0.0, 1.2)
    tplace(ceo["orb"], P + "plinth_orb", 1450.0, 430.0, 55.0)

    # ---- niche: Taylor's books and decor (shelf tops 80 / 125 / 170 / 215 cm)
    BAYS["tn"] = (NICHE_Y, (80.0, 125.0, 170.0, 215.0))
    globals()["SHELF_X"] = WX + 22.0
    for i, (lvl, k, s, frac) in enumerate(((0, "vase_bronze", 1.4, 0.22), (0, "armillary", 1.2, 0.75),
                                           (1, "orb", 1.0, 0.82), (2, "vase_black", 0.9, 0.2), (2, "dish", 1.6, 0.7),
                                           (3, "vase_bronze", 0.9, 0.5), (3, "vase_black", 0.6, 0.85))):
        on_shelf(tplace(ceo[k], f"{P}shelf_{k}_{i}", 0, 0, 0, 0.0, s), "tn", lvl, frac)
    books = sorted([a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("book_12_")],
                   key=lambda b: b.get_name())
    half = len(books) // 2
    nb = books_row(books[:half], "tn", 1, True) + books_row(books[half:], "tn", 2, False)
    L.append(f"books moved {nb}")

    # ---- light
    # lights moved up LIGHT_SHIFT on Dec 9 without turning, so the angled spots' aim points move up with them
    for i, y in enumerate((60.0, 200.0, 340.0, 480.0)):            # slat and niche washers from the west downlights
        cd, ang, tz = (16.0, 30.0, 140.0) if y == 200.0 else (8.0, 36.0, 150.0)
        light(unreal.SpotLight, f"{P}spot_wall{i}", 1104.0, y, 293.0 + LIGHT_SHIFT, (WX + 5.0, y, tz + LIGHT_SHIFT), cd, ang)
    light(unreal.SpotLight, P + "spot_desk", dx, dy, 312.0 + LIGHT_SHIFT, (dx, dy, 0.0), 9.0, 40.0)
    light(unreal.SpotLight, P + "spot_lounge", 1180.0, 420.0, 312.0 + LIGHT_SHIFT, (1180.0, 420.0, 0.0), 8.0, 45.0)
    light(unreal.SpotLight, P + "spot_plinth", 1452.0, 400.0, 293.0 + LIGHT_SHIFT, (1440.0, 420.0, 55.0 + LIGHT_SHIFT), 7.0,
          25.0)
    for i, (x, y, wdt, along_x) in enumerate(((1165.0, 295.0, 450.0, False), (1286.0, 52.0, 250.0, True),
                                             (1407.0, 378.0, 600.0, False), (1363.0, 705.0, 100.0, True))):
        r = rect_up(f"{P}cove{i}", x, y, 300.0 + LIGHT_SHIFT, wdt, 10.0)
        if along_x:
            r.set_actor_rotation(unreal.Rotator(0.0, 90.0, 90.0), False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPTAYO " + " | ".join(L))
