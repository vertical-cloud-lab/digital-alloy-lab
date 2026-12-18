# FloSpine Ti-Largo cervical cage, 11 x 14 mm, 5 mm, 7 deg (printed Ti-6Al-4V ELI, ASTM F3001): reconstruction

Placed from the front of the neck into a cervical disc space (ACDF) to restore disc height and hold bone graft until the vertebrae fuse.

Catalog row `flospine-ti-largo-cervical-interbody` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001), material Ti-6Al-4V ELI (grade 23, ASTM F3001). **Fidelity B**: footprint, thickness and lordosis are stated (S1, S2); the keystone outline, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `flospine-ti-largo-cervical-interbody.step`, `flospine-ti-largo-cervical-interbody.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ti-Largo Cervical Interbody System 510(k) summary (K223231)](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223231.pdf) (US FDA, 2023-02-24) | US-gov public record | ASTM F3001 additive manufacturing; footprint, thickness and lordosis ranges |
| S2 | [FDA GUDID device records, brand Ti-Largo (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Ti-Largo%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 11 x 14 x 5 mm, 7 deg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.cage_from_dims`, cervical kind: a rounded rectangle cut by the lordosis wedge, with a graft window, teeth and an inserter hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 14 mm | S2 GUDID (stated: 14 mm, taken as the width) | exact |
| `W` | 11 mm | S2 GUDID (stated: 11 mm, taken as the depth) | exact |
| `H` | 5 mm | S2 GUDID (stated thickness, taken as the tallest height) | exact |
| `lordosis` | 7 deg | S1 and S2 (stated) | exact |
| `tooth_pitch` | 1.2 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.4 mm | est. | +-0.2 |

## What the evidence pins down

- 11 x 14 mm footprint, 5 mm thick, 7 deg (S2)
- ADM grade 23 titanium per ASTM F3001 (S1)

## Still guessed

- keystone taper
- window pattern
- tooth form
- **Plausible, not from evidence:** rounded-rectangle stand-in for the keystone outline
- **Plausible, not from evidence:** central lumen
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the smaller graft windows and the 3D surface texture are not modeled

## Model and FT-1

- Bounding box 14.0 × 11.0 × 5.0 mm, volume 0.5 cm³ (None g in Ti-6Al-4V ELI (grade 23, ASTM F3001) by handbook density; 1.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.2 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.23 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.36 (up axis y, height 11.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Lay it on an endplate; the teeth and the central lumen are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K223231 (2023-02)
