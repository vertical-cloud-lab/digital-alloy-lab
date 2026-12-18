# Choice Spine HARRIER-SA titanium lumbar spacer, 28 x 36 x 13 mm, 10 deg (Ti-6Al-4V ELI, ASTM F3001; plate and screws not modeled): reconstruction

Placed from the front of the abdomen into a lumbar disc space (anterior lumbar interbody fusion) and held by four bone screws under a cover plate, to restore disc height and lordosis and hold bone graft while the vertebrae fuse.

Catalog row `choicespine-harrier-sa-lumbar-interbody` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001; method not stated), material Ti-6Al-4V ELI (ASTM F3001 Class C). **Fidelity B**: depth, width, height and lordosis are stated in the GUDID record (S2); window, teeth and screw holes are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `choicespine-harrier-sa-lumbar-interbody.step`, `choicespine-harrier-sa-lumbar-interbody.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Choice Spine HARRIER-SA Lumbar Interbody System 510(k) summary (K180519)](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180519.pdf) (US FDA, 2018-04-09) | US-gov public record | titanium spacer to ASTM F3001; four bone screws |
| S2 | [FDA GUDID device record S-YT10-28361013, HARRIER-SA,ST,SPACER,Ti,28X36X13,10DEG (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22S-YT10-28361013%22) (US FDA / NLM, 2018-08-20) | US-gov public record | 28 mm deep, 36 mm wide, 13 mm tall, 10 deg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.cage_from_dims`, alif kind: a D-shaped outline cut by the lordosis wedge, with a graft window, endplate teeth and four screw holes through the anterior face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 36 mm | S2 GUDID (stated width) | exact |
| `W` | 28 mm | S2 GUDID (stated depth) | exact |
| `H` | 13 mm | S2 GUDID (stated height; taken as the tallest, anterior height) | exact |
| `lordosis` | 10 deg | S2 GUDID (stated) | exact |
| `screws` | 4 count | S1 (stated: four bone screws) | exact |
| `screw_d` | 5.5 mm | est.: screw hole for a lumbar stand-alone bone screw | +-1.0 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.5 mm | est. | +-0.2 |

## What the evidence pins down

- 28 mm deep, 36 mm wide, 13 mm tall, 10 deg (S2)
- four bone screws (S1)
- titanium spacer to ASTM F3001 (S1)

## Still guessed

- outline
- window size and position
- tooth form
- screw hole size, angle and positions
- cover plate seat
- **Plausible, not from evidence:** D-shaped ALIF outline
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** four screw holes through the anterior face, alternating down and up
- **Plausible, not from evidence:** the anterior cover plate and the screws are not modeled

## Model and FT-1

- Bounding box 36.0 × 28.0 × 13.0 mm, volume 5.7 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001 Class C) by handbook density; 15.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.905x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.846 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.905 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.536 (up axis y, height 28.0 mm)
- Fine features: none flagged
- Full-size section that fits: the lower 10.9 mm of the spacer over its whole 36 x 28 mm footprint fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.90x, on D40 (39.8 mm, 15 mm tall). Print the full-size lower 10.9 mm slab in `print/` on T3: the whole 36 x 28 mm footprint, the graft window, one toothed endplate and the lower screw holes.

## Regulatory route

- Regulator: FDA 510(k) K180519 (2018-05)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 36 x 28 x 10.8 | T3 | the lower 10.9 mm of the titanium spacer over its whole 36 x 28 mm footprint: the graft window, one toothed endplate and the lower screw holes |
