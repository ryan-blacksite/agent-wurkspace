# blender/

Custom furniture and decor. Bridget owns hero pieces and the final look pass; Katrina owns everyday furniture and per-agent decor. `.blend`, `.fbx`, `.glb`, textures are tracked with Git LFS (see `.gitattributes`).

- One owner per `.blend`. Hand-offs go through the repo and a note on the owner's inbox.
- Keep exports lean (decimate, compress textures). The free LFS budget is shared with `unreal/`: 1 GiB storage, 1 GiB/month bandwidth.

## How a custom piece gets made

Every custom piece of furniture or decor goes through the same loop before it reaches Unreal (Eli and Ryan, 2026-12-07):

1. **Reference first.** Find a real photo of the real thing. Keep it out of the repo, and note its source in the build script.
2. **Measure.** Write the real measurements down in the build script before building anything: size, thickness, how it sits, how it sags.
3. **Build in Blender.** Script it so it can be rebuilt, and simulate where the real thing would (cloth for fabric, gravity for how it rests).
4. **Render and compare.** Render it in Cycles next to the reference and fix what's off. Up to 3 rounds.
5. **Then Unreal.** Bring the settled mesh into Unreal and check it there too.

Examples: `bridget/cushion_build.py` (sofa cushions, cloth-simulated) and `bridget/canvas_render.py` (painted canvases, checked under raking light).
