# Prop test brief (same for every run)

You are building ONE 3D prop for a photoreal Unreal Engine city/office (a modern glass HQ tower downtown). This is a
tool test: the same prop is being built by another agent with a different tool, and the results are compared for
looks, token use and time. Work alone, do your best work, and keep it honest.

## The look (owner's rules)
- Modern, high-end, minimalist. Colours: whites, light and mid greys, glass, brushed/satin metal, dark greys and blacks.
- NO browns or wood tones at all.
- Real-looking, like something you could buy or see on a real street: real proportions, bevelled/rounded edges where a
  real object has them, no toy or cartoon look, no flat-faceted round parts (use enough segments).
- No real brand names or logos.

## Output rules
- Metres, real-world scale. Origin on the ground (or the desk surface) at the centre of the footprint. Front faces -Y.
- One .glb at OUT/<prop>.glb (glTF 2.0, materials as glTF PBR: base colour, metallic, roughness, emissive where lit).
  Separate parts with their own materials are fine and expected.
- One preview PNG at OUT/<prop>.png.
- Your build script/source at OUT/ (so the build can be re-run).
- OUT/notes.md: 3-6 lines: what you built, dimensions, materials, anything the tool could not do.
- Timing: as your FIRST action run `date -u +%s > OUT/t_start` and as your LAST action `date -u +%s > OUT/t_end`.

## Limits
- Time box about 40 minutes of work. Stop when it looks real or when more effort stops helping.
- Do not install anything, do not use the network, do not use git, do not touch any other folder than OUT.
- Do not look at the other route's folder.
- You cannot message anyone. Your final message is a short report: done or not, files, and what limited quality.

## The props (you build only the one named in your task)
- park_bench: a modern public park/plaza bench, about 1.8 m long, seat 0.45 m high, with a back. Dark charcoal powder-
  coated steel or cast-aluminium frame (two or three legs/supports), slats or a seat surface in light grey (aluminium,
  composite or concrete look). Rounded slat edges, realistic fixing details.
- street_lamp: a modern city street light about 8 m tall: small base plate with a bolt cover/collar, tapered dark grey
  pole, cap, slim angled or curved arm, flat slim LED head with a glowing (emissive) underside lens. No light actors.
- desk_sign: an executive desk nameplate sitting on a desk, about 25 cm wide: satin black or dark grey base, a frosted
  glass or white acrylic plate (or brushed metal plate), with the raised or engraved lettering "BLACKSITE LABS" in a clean
  sans-serif. Real 3D lettering, not a texture.
