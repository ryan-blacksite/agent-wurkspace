# blender/katrina/assets_hq/

The photoreal furniture and decor as GLBs, one per piece, for Unreal. 48 pieces: Katrina's 47 plus the lounge sofa.

Made by `../hq/export_glb.py` from the same builders that render the photoreal previews. The procedural Cycles
materials are baked into textures inside each GLB (base colour, roughness, metallic, normal, and glow for lamps
and screens), 1024 px for pieces over 0.8 m and 512 px for the rest.

Same convention as `../assets/`: metres, Z-up, origin on the floor at the piece centre, front facing -Y. So
`unreal/Scripts/dress_offices.py` places them exactly where Katrina's first pass went. `sheet.jpg` shows every GLB
re-imported into Blender and rendered.

Rebuild: `python export_glb.py ../assets_hq ../` from `blender/katrina/hq/` with Blender's Python (bpy).
