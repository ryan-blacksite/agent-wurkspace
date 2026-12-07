# blender/katrina/hq/

The photoreal pass over Katrina's 47 pieces.

- `hq_pieces.py`: hand-built desk, task chair, sofa, shelf and floor lamp, plus the shared materials (wood grain, leather, brushed metal, linen, marble) and the studio stage.
- `hq_all.py`: the other 42, built from `piece_specs.py` with real materials and hand rebuilds of the guest chair, monitor, desk lamp and rug. `python hq_all.py OUTDIR 800 96 ../ [piece ...]`

- `export_glb.py`: rebuilds each piece, bakes its procedural materials into textures (base colour, roughness, metallic, normal, glow) and writes one GLB per piece to `../assets_hq/`. `python export_glb.py ../assets_hq ../ [piece ...]`

Renders use Cycles with denoising and AgX. `.blend` files are not committed while Git LFS is unreachable from the cloud.
