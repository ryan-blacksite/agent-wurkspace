# Sculta trial: three props, Sculta vs Blender (Dec 11, 2026)

Ryan asked for a test of Sculta (open-source headless 3D modeler in Rust, github.com/wrong-nebula/sculta) on Fable 5.2.
Bridget ran it in the cloud. Nothing here is placed in the Unreal level.

## How the test was run
- Same written brief for every run (`tools/BRIEF.md`): park bench, 8 m street lamp, desk nameplate; whites, greys,
  glass, metal, dark greys and blacks, no browns, real-looking, glTF PBR materials, metres, origin on the ground, front -Y.
- Six Fable 5.2 agents, one per prop per tool, working alone. The Sculta agents used only Sculta (CLI, built from source);
  the Blender agents used headless Blender 5.3.1 (the `bpy` Python module).
- Every .glb was then rendered in the same Blender studio light (`tools/judge_render.py`) so the looks compare fairly.
  Side by sides are in `compare/`. Each agent's own preview is next to its .glb.

## Results
| Prop | Sculta tokens | Sculta time | Blender tokens | Blender time | Triangles (S / B) |
|---|---:|---:|---:|---:|---:|
| Park bench | 169,432 | 1 m 30 s | 167,774 | 3 m 56 s | 9.3k / 29.7k |
| Street lamp | 175,647 | 1 m 21 s | 166,444 | 2 m 42 s | 8.0k / 13.4k |
| Desk sign | 193,140 | 3 m 16 s | 158,623 | 1 m 37 s | 5.2k / 16.4k |
| **Total** | **538,219** | **6 m 7 s** | **492,841** | **8 m 15 s** | |

Tokens and time are each agent's whole run (reading, writing, tool runs), as reported by the agent harness.
One run per prop, so treat the numbers as rough.

## Looks (same light, see compare/)
- **Bench:** a match. Both read as real aluminium-slat plaza benches. Sculta's has the charcoal frame the brief asked for;
  Blender's frame came out mid grey and has a third leg.
- **Street lamp:** a match. Near-identical tapered pole, curved arm and flat LED head with a glowing lens.
- **Desk sign:** Blender wins on the lettering. Sculta has no real fonts (its built-in text is a 5x7 pixel font), so the
  agent hand-built each letter from shapes; it reads well but the S and spacing are not a real typeface. Blender used a
  real font (Inter, open-source, from this machine's system fonts). Sculta's plate is frosted glass; Blender's is opaque.
- **Against existing Blender props:** there is no Blender-made bench or street lamp in this repo (the city's benches and
  lamps were built inside Unreal scripts), so the same-brief Blender builds above are the comparison. Next to Katrina's
  photoreal floor lamp (blender/katrina/assets_hq), both routes have the same clean modelling but no image textures
  (her marble base has one); neither trial route made textures.

## What Sculta does well and badly
- Good: tool runs take milliseconds (Blender scripts took 15 to 20 s with a preview render), meshes are much lighter,
  and every part passes a strict watertight check.
- Bad: no real fonts, no UVs or textures (flat PBR values only), and its own preview renderer is too crude to judge
  looks (agents and I needed Blender to see the real result). Agents must learn its language each run, which ate the
  token savings Sculta claims.

## Verdict
Worth using for hard-surface street and office props (benches, lamps, bollards, planters, railings, bins): same look,
lighter meshes, a bit faster. Keep Blender for anything with lettering, textures or organic shapes, and for the look
check. It will not save tokens as is; a short house cheat sheet for the Sculta language would likely cut the learning
overhead (a guess, not measured).

## Files
- `sculta/<prop>/`: .glb, build script (.sculta), agent preview, notes.
- `blender/<prop>/`: .glb, build script (_build.py), agent preview, notes.
- `compare/`: same-light side by sides, plus a close-up of the lamp heads.
- `tools/`: the brief and the same-light render script.
