# Downloaded asset packs (kept out of git)

These folders hold free downloads from Fab (Megascans and other free listings). They aren't committed (see
`.gitignore`), so they don't count against the free 1 GiB Git LFS limit. Each machine that runs Unreal installs them
itself. Nothing on this list was paid for.

## How to install them on a new machine

1. Sign in to Fab in the Unreal Editor (Window > Fab), or on fab.com with the same Epic account.
2. Add each listing below and choose **Add to Project**. For Megascans, choose the **Medium** quality tier, which
   puts the files where our scripts expect them.
3. Open the level and check the Message Log for missing assets.

The Fab name below is the pack's folder name with underscores as spaces. That's how Fab names its download
folder; search Fab for it. For Megascans the code in brackets is the Megascans asset ID, which also works as a
search term.

## The packs

"Used by" lists the scripts in `unreal/Scripts` that place the pack's assets. The level also holds many placed
actors that reference these packs; open the level without the packs and those show as missing.

| Fab name | Kind | Folder | Used by |
| --- | --- | --- | --- |
| Archviz Ottoman Stool | Fab pack | `unreal/Content/Fab/Archviz_Ottoman_Stool/` | `floors89_v2_build` |
| Archviz Wood Bar Stool | Fab pack | `unreal/Content/Fab/Archviz_Wood_Bar_Stool/` | `floors89_v2_build` |
| Basic PC Monitors | Fab pack | `unreal/Content/Fab/Basic_PC_Monitors/` | `floors89_v2_build` |
| CEILING SPOTLIGHTS | Fab pack | `unreal/Content/Fab/CEILING_SPOTLIGHTS/` | nothing yet (unused download) |
| Circular Coffee Table | Fab pack | `unreal/Content/Fab/Circular_Coffee_Table/` | `floors89_v2_build` |
| Contemporary Modular Curved Sofa | Fab pack | `unreal/Content/Fab/Contemporary_Modular_Curved_Sofa/` | `floors89_v2_build` |
| MaterialFunctions | Fab shared library files | `unreal/Content/Fab/MaterialFunctions/` | `floors89_v2_build` |
| MaterialParameterCollection | Fab shared library files | `unreal/Content/Fab/MaterialParameterCollection/` | `floors89_v2_build` |
| Materials | Fab shared library files | `unreal/Content/Fab/Materials/` | nearly every script that places a Megascans or Fab asset (67 scripts, from `floor1_*` and `tower_*` to `city_*` and `floors89_v2_*`) |
| Modern Swivel Lounge Chair and Side Table | Fab pack | `unreal/Content/Fab/Modern_Swivel_Lounge_Chair_and_Side_Table/` | `floors89_v2_build` |
| Modern Wooden Lounge Chair | Fab pack | `unreal/Content/Fab/Modern_Wooden_Lounge_Chair/` | nothing yet (unused download) |
| Monstera Deliciosa Potted Mid-Century plant | Fab pack | `unreal/Content/Fab/Monstera_Deliciosa_Potted_Mid-Century_plant/` | nothing yet (unused download) |
| Office Desk and Chair Set | Fab pack | `unreal/Content/Fab/Office_Desk_and_Chair_Set/` | nothing yet (unused download) |
| Orthopedic chair | Fab pack | `unreal/Content/Fab/Orthopedic_chair/` | `floors89_v2_build` |
| Potted Cactus and Succulent | Fab pack | `unreal/Content/Fab/Potted_Cactus_and_Succulent/` | `floors89_v2_build` |
| Potted Tree | Fab pack | `unreal/Content/Fab/Potted_Tree/` | `floors89_v2_build` |
| Textures | Fab shared library files | `unreal/Content/Fab/Textures/` | nearly every script that places a Megascans or Fab asset (10 scripts, from `floor1_*` and `tower_*` to `city_*` and `floors89_v2_*`) |
| Blue Book (vecsfd2qx) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Blue_Book_vecsfd2qx/` | `floor1_books`, `floor1_ceo_final`, `interact_tags` |
| Ceramic Bowl (tmrlegrhw) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Ceramic_Bowl_tmrlegrhw/` | `floor1_modern`, `floor1_props`, `interact_tags` |
| Ceramic Flower Pot (uirgdihiw) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Ceramic_Flower_Pot_uirgdihiw/` | `floor1_modern`, `floor1_props`, `interact_tags` |
| Green Book (vdkvbb2) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Green_Book_vdkvbb2/` | `floor1_books`, `interact_tags` |
| Red Book (vebrbcmqx) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Red_Book_vebrbcmqx/` | `floor1_books`, `interact_tags` |
| Urban Office Equipment Desk Wood Large 01 (yfclfi0) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/Urban_Office_Equipment_Desk_Wood_Large_01_yfclfi0/` | `floors89_v2_build` |
| White Book (vf0pbfyoa) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/White_Book_vf0pbfyoa/` | `floor1_books`, `floor1_ceo_final`, `interact_tags` |
| White and Blue Book (vdkvbea) | Megascans 3d | `unreal/Content/Fab/Megascans/3D/White_and_Blue_Book_vdkvbea/` | `floor1_books`, `interact_tags` |
| Global foliage actor (comes with Megascans plants) | Megascans plants | `unreal/Content/Fab/Megascans/Plants/BP_GlobalFoliageActor.uasset` | created by the Megascans plant import |
| Boston Fern (rhDrC) | Megascans plants | `unreal/Content/Fab/Megascans/Plants/Boston_Fern_rhDrC/` | `floors89_v2_build` |
| Money Plant (uchmfdyia) | Megascans plants | `unreal/Content/Fab/Megascans/Plants/Money_Plant_uchmfdyia/` | `floors89_v2_build` |
| Xanadu (siroZ) | Megascans plants | `unreal/Content/Fab/Megascans/Plants/Xanadu_siroZ/` | `floors89_v2_build` |
| Black Galaxy Granite (thflcb3v) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Black_Galaxy_Granite_thflcb3v/` | `floors89_v2_import`, `floors89_v2_build` |
| Brushed Aluminum (sdixdedc) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Brushed_Aluminum_sdixdedc/` | `floor1_megascans` |
| Clean Wood Planks (te4ldacl) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Clean_Wood_Planks_te4ldacl/` | `floors89_v2_import`, `floors89_v2_build` |
| Concrete Floor (ucenbgdg) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Concrete_Floor_ucenbgdg/` | `floors89_v2_build`, `floors89_v2_materials` |
| Concrete Slab (segnfcga) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Concrete_Slab_segnfcga/` | `floors89_v2_import`, `floors89_v2_build` |
| Concrete Tiles (tellaaxo) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Concrete_Tiles_tellaaxo/` | `floor1_megascans` |
| Fabric Generic Jute Plain Weave (xjviejd) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Fabric_Generic_Jute_Plain_Weave_xjviejd/` | `floors89_v2_import`, `floors89_v2_build` |
| Forest Moss (tjjoabyr) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Forest_Moss_tjjoabyr/` | `floors89_v2_build`, `floors89_v2_import`, `floors89_v2_materials` |
| Furniture Fabric (sjfvbjpc) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Furniture_Fabric_sjfvbjpc/` | `floors89_v2_build`, `floors89_v2_import`, `floors89_v2_materials` |
| Grass Cut (pjxmz0) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Grass_Cut_pjxmz0/` | `floor1_megascans` |
| Painted Plaster (pjBoU0) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Painted_Plaster_pjBoU0/` | `floor1_ceo_decor`, `floor1_ceo_fire`, `floor1_megascans`, `floors89_v2_materials`, `floors89_v2_build` |
| Plush Carpet (umonbbqdy) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Plush_Carpet_umonbbqdy/` | `floors89_v2_build`, `floors89_v2_materials` |
| Polished Terrazzo (sbok3hp0) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Polished_Terrazzo_sbok3hp0/` | `floor1_megascans`, `floors89_v2_materials`, `floors89_v2_build` |
| Strip Bond Oak Parquet (tiimfapv) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Strip_Bond_Oak_Parquet_tiimfapv/` | `floors89_v2_build` |
| Wooden Floor (wdipfjw) | Megascans surfaces | `unreal/Content/Fab/Megascans/Surfaces/Wooden_Floor_wdipfjw/` | `floor1_ceo_walls`, `floor1_kitchen` |
| RestaurantScene | Fab pack | `unreal/Content/RestaurantScene/` | `floors89_v2_build` |
| Nimikko Furniture Chairs 01 | Fab pack | `unreal/Content/Nimikko_Furniture_Chairs_01/` | `floors89_v2_build` |
| Megaplant Library | Fab pack | `unreal/Content/Megaplant_Library/` | nothing yet (unused download) |
| FreePBRLampsPack | Fab pack | `unreal/Content/FreePBRLampsPack/` | nothing yet (unused download) |
| cafe table and stool | Fab pack | `unreal/Content/cafe_table_and_stool/` | nothing yet (unused download) |
| (RestaurantScene's demo sequences) | Fab pack extra | `unreal/Content/Cinematics/` | nothing (came with RestaurantScene) |

## Rule

A new download goes in its own folder under `unreal/Content/Fab/` (Fab does this by default) and gets a row here.
If Fab puts a pack at the top of `unreal/Content/`, add its folder to `.gitignore` too.
