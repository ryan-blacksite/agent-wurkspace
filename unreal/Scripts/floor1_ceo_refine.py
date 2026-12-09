"""Floor 10 (level Floor1): refinement pass on the CEO office TV, wet bar and marble floor (2026-12-09).

Ryan: "go through it and refine it", after the TV, wet bar and grey marble floor were merged (#107, #108).
What the pass found in the room, and where each fix lives:
- Bar bottles read as bright green and orange plastic under the shelf lights. Their glass and whisky colours are now
  dark bottle-green and deep amber (here, and the same values in floor1_ceo_decor.py).
- The chevron inlay lines glowed near-white. Now a maple line a step lighter than the walnut (floor1_ceo_wetbar.py).
- The shelf strip lights were turned across the shelf, so each made one hot spot on the wall. Now they run along
  the shelf, a little dimmer (floor1_ceo_wetbar.py).
- The floor still read taupe and its veins closed into loops. Cooler stone, longer veins, softer gloss
  (floor1_ceo_floor.py).
- The TV needed nothing.
Run, in this order:  py "Scripts/floor1_ceo_refine.py"  then floor1_ceo_wetbar.py (no CEO_WETBAR_FBX needed) and
floor1_ceo_floor.py. This script saves only the two bottle materials. Safe to run again.
"""
import unreal

MATS = "/Game/Materials/CEO"
BOTTLES = {"M_CEO_GreenGlass": ((0.0025, 0.009, 0.005), 0.08),     # dark bottle-green glass
           "M_CEO_Whisky": ((0.06, 0.018, 0.003), 0.08)}           # deep amber
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
L = []


def run():
    for name, (rgb, rough) in BOTTLES.items():
        m = unreal.load_asset(f"{MATS}/{name}")
        if m is None:
            raise RuntimeError(f"ceo refine: {name} missing")
        mel.delete_all_material_expressions(m)
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
        c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
        mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
        for v, prop, y in ((rough, MP.MP_ROUGHNESS, 150), (0.0, MP.MP_METALLIC, 250)):
            k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
            k.set_editor_property("r", v)
            mel.connect_material_property(k, "", prop)
        mel.recompile_material(m)
        ok = unreal.EditorAssetLibrary.save_loaded_asset(m, False)
        L.append(f"{name} saved ok={ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOREFINE " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_refine.txt", "w").write(" | ".join(L) + "\nDONE\n")
