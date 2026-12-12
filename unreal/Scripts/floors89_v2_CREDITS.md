# Floors 8/9 v2: asset sources

Everything placed by `floors89_v2_build.py` comes from free Fab listings, Megascans, or our own Blender kit
(`blender/bridget/f89v2_arch_build.py`). Nothing paid.

## Needs attribution (CC-BY on Fab)

- Circular Coffee Table: TheeMAarts (`/Game/Fab/Circular_Coffee_Table`)
- Modern Swivel Lounge Chair and Side Table: Wondie Alexio (`/Game/Fab/Modern_Swivel_Lounge_Chair_and_Side_Table`)
- Potted Tree (`/Game/Fab/Potted_Tree`), Fab listing edf89bfc-6af9-4fc5-8882-eef6c03636a6: check the author's name on the listing before release

## Other free Fab packs in use (check each listing's licence before release)

Orthopedic_chair, Basic_PC_Monitors, Archviz_Ottoman_Stool, Archviz_Wood_Bar_Stool, Contemporary_Modular_Curved_Sofa,
Potted_Cactus_and_Succulent, Nimikko_Furniture_Chairs_01, RestaurantScene (tables and materials).

## Megascans (free with Fab, Unreal use)

Desk yfclfi0; plants: Boston Fern rhDrC, Money Plant uchmfdyia, Xanadu siroZ; surfaces: oak parquet tiimfapv,
terrazzo sbok3hp0, plush carpet umonbbqdy, plaster pjBoU0, furniture fabric sjfvbjpc, moss tjjoabyr, jute xjviejd,
concrete slab segnfcga, concrete floor ucenbgdg, clean wood planks te4ldacl, granite thflcb3v.

## Rebuilding

The FBX kit pieces aren't kept in git. Regenerate them with Blender 5.3:
`blender --background --factory-startup --python blender/bridget/f89v2_arch_build.py -- <outdir>`, then run
`floors89_v2_materials.py`, `floors89_v2_import.py` (env `F89V2_FBX=<outdir>`) and `floors89_v2_build.py` in the editor.
