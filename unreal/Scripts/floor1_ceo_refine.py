"""Floor 10 (level Floor1): refinement passes on the CEO office TV, wet bar and marble (2026-12-09).

Ryan: "go through it and refine it", after the TV, wet bar and grey marble floor were merged (#107, #108).
Pass 1 (#109): darker bottle colours (here), a quieter chevron inlay and shelf strip lights turned along the shelf
(floor1_ceo_wetbar.py), and the floor's veins breaking at the tile joints (floor1_ceo_floor.py).

Pass 2, Ryan: "fix the same marble wiring mistake on the desk wall, hearth and bar tops, give the bottles real bottle
shapes, and move the coat stand off the end of the bar."
- Marble: the shared noise helper in floor1_ceo_office.py asked for a pin named "Position"; the pin is "World
  Position", so nothing was connected and the veins never got their diagonal shear or their meander. The helper is
  fixed there, and this script rebuilds M_CEO_MarbleBlack (desk wall slab, bar tops, island, balcony table) and
  M_CEO_MarbleGrey (hearth) with the same colours and vein settings as before.
- Bottles: new meshes from blender/bridget/ceo_bottles_build.py replace the wine, champagne and gin bottles and the
  decanter in place, so every bottle already on the bar picks them up. Two new materials: M_CEO_GinGlass (emerald
  glass), M_CEO_Crystal (clear cut glass that shows its edges) and M_CEO_Capsule (burgundy foil; M_CEO_RedWine
  read as hot pink under the shelf lights).
- Coat stand (ceod_hall_tree): from the diagonal wall beside the bar counter to the short wall on the right as you
  walk in, facing the room.
Set CEO_BOTTLES_FBX to ceo_bottles_build's output folder to bring in the meshes (leave it unset to skip that step),
then:  py "Scripts/floor1_ceo_refine.py"
Saves only the materials and meshes it builds and the coat stand actor. Safe to run again.
"""
import os

import unreal

_here = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
_src = open(os.path.join(_here, "floor1_ceo_office.py"), encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("def walnut_dark():")], "floor1_ceo_office.py", "exec"))   # material helpers, marble()

BOTTLES_FBX = os.environ.get("CEO_BOTTLES_FBX", "")
HALL_TREE = ("ceod_hall_tree", 1022.5, 524.0, 90.0)     # centre of its footprint; yaw 90 faces it west, into the room
saved = []


def crystal():
    """Clear cut glass: almost see-through face on, more solid toward its edges, so the shape reads on a shelf."""
    m = material("M_CEO_Crystal")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
    mel.connect_material_property(vec(m, (0.60, 0.66, 0.66), -400, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.04, -400, 150), "", MP.MP_ROUGHNESS)
    fr = node(m, unreal.MaterialExpressionFresnel, -700, 300, exponent=2.5, base_reflect_fraction=0.0)
    mel.connect_material_property(lerp(m, const(m, 0.04, -700, 420), const(m, 0.60, -700, 500), fr, -400, 350), "",
                                  MP.MP_OPACITY)
    return finish(m)


def import_mesh(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(BOTTLES_FBX, f"{name}.fbx")
    if not os.path.isfile(t.filename):
        raise RuntimeError(f"ceo refine: {t.filename} missing")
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
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_{name}")
    if mesh is None:
        raise RuntimeError(f"ceo refine: {name}.fbx did not import")
    got = []
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        hit = [m for k, m in slots.items() if slot.startswith(k)]
        if not hit:
            raise RuntimeError(f"ceo refine: {name} slot {slot} unmapped")
        mesh.set_material(i, hit[0])
        got.append(slot)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)
    saved.append(mesh.get_path_name())
    return got


def run():
    # 1. the office marbles, same settings as floor1_ceo_office.py, now with the shear and meander connected
    for m in (marble("M_CEO_MarbleBlack", (0.010, 0.010, 0.011), (0.03, 0.028, 0.026),
                     [(0.005, 30.0, 4.0, 1.1, (0.62, 0.43, 0.17), 0.85),          # broad gold veins
                      (0.014, 60.0, 3.0, 0.6, (0.55, 0.40, 0.18), 0.7),           # finer gold
                      (0.03, 70.0, 3.0, 0.5, (0.30, 0.29, 0.27), 0.0)], 0.07),    # faint grey hairlines
              marble("M_CEO_MarbleGrey", (0.42, 0.41, 0.40), (0.58, 0.57, 0.56),
                     [(0.003, 10.0, 2.0, 0.35, (0.30, 0.295, 0.29), 0.0),         # soft grey drifts
                      (0.004, 70.0, 4.0, 0.45, (0.26, 0.255, 0.25), 0.0),         # sparse thin grey veins
                      (0.02, 110.0, 3.0, 0.25, (0.34, 0.335, 0.33), 0.0)], 0.06)):  # faint hairlines
        saved.append(m.get_path_name())
    L.append("marbles ok")

    # 2. bottle materials and meshes
    ld = unreal.load_asset
    mats = {"glass_green": flat("M_CEO_GreenGlass", (0.0025, 0.009, 0.005), 0.08),     # dark bottle-green glass
            "glass_gin": flat("M_CEO_GinGlass", (0.006, 0.034, 0.019), 0.08),          # emerald gin glass
            "liq_amber": flat("M_CEO_Whisky", (0.06, 0.018, 0.003), 0.08),             # deep amber
            "crystal": crystal(), "liq_red": flat("M_CEO_Capsule", (0.045, 0.004, 0.008), 0.3),   # burgundy capsule foil
            "gold": ld(f"{MATS}/M_CEO_Gold"),
            "label": ld(f"{MATS}/M_CEO_Label"), "steel": ld("/Game/Materials/Kitchen/M_Kitchen_Stainless")}
    if any(v is None for v in mats.values()):
        raise RuntimeError(f"ceo refine: material missing {[k for k, v in mats.items() if v is None]}")
    saved.extend(mats[k].get_path_name() for k in ("glass_green", "glass_gin", "liq_amber", "crystal", "liq_red"))
    if BOTTLES_FBX:
        for name in ("bottle_wine", "bottle_champagne", "bottle_gin", "decanter"):
            L.append(f"{name}: {','.join(import_mesh(name, mats))}")
    else:
        L.append("meshes skipped (CEO_BOTTLES_FBX not set)")

    # 3. the coat stand
    label, x, y, yaw = HALL_TREE
    got = [a for a in ea.get_all_level_actors() if a.get_actor_label() == label]
    if len(got) != 1:
        raise RuntimeError(f"ceo refine: expected one {label}, found {len(got)}")
    a = got[0]
    a.modify()
    a.set_actor_location_and_rotation(unreal.Vector(x, y, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False, False)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
    L.append(f"{label} -> ({x}, {y}) yaw {yaw}, saved ok={ok} ({a.get_package().get_name()})")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOREFINE " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_refine.txt", "w").write(" | ".join(L) + "\n" + "\n".join(saved) + "\nDONE\n")
