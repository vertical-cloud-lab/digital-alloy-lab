# CoreLink M3 Stand-Alone anterior lumbar cage, 27 x 35 mm, 11 mm, 8 deg (Ti-6Al-4V, ASTM F3001): reconstruction

Placed from the front of the abdomen into a lumbar disc space (anterior lumbar interbody fusion) and held by three bone screws and a lock, to restore disc height and lordosis and hold bone graft while the vertebrae fuse.

Catalog row `corelink-m3-stand-alone-anterior-lumbar-cage` in [`../catalog.md`](../catalog.md). Process additive manufacturing (method not stated), material Ti-6Al-4V (ASTM F3001). **Fidelity B**: lordosis, footprint and height are stated in the GUDID record (S2), taken to be this system; windows, teeth and screw holes are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `corelink-m3-stand-alone-anterior-lumbar-cage.step`, `corelink-m3-stand-alone-anterior-lumbar-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CoreLink M3 Stand-Alone Anterior Lumbar System 510(k) summary (K180814)](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180814.pdf) (US FDA, 2018-08-10) | US-gov public record | printed Ti-6Al-4V (ASTM F3001); cage, lock and three screws |
| S2 | [FDA GUDID device record 3AS2735-0811, Foundation 3D ALIF Stand-Alone Cage, 8 deg, 27 x 35 x 11 mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%223AS2735-0811%22) (US FDA / NLM, 2024-08-15) | US-gov public record | 8 deg, 27 x 35 mm footprint, 11 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`medlib.cage_from_dims`, alif kind: a D-shaped outline cut by the lordosis wedge, with a graft window, endplate teeth and three screw holes through the anterior face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | S2 GUDID (stated 27 x 35 mm footprint; 35 mm taken as the side-to-side width) | exact |
| `W` | 27 mm | S2 GUDID (stated; 27 mm taken as the front-to-back depth) | exact |
| `H` | 11 mm | S2 GUDID (stated height; taken as the tallest, anterior height) | exact |
| `lordosis` | 8 deg | S2 GUDID (stated) | exact |
| `screws` | 3 count | S1 (stated: three bone screws) | exact |
| `screw_d` | 5.5 mm | est.: screw hole for a lumbar stand-alone bone screw | +-1.0 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.5 mm | est. | +-0.2 |

## What the evidence pins down

- 27 x 35 mm footprint, 11 mm tall, 8 deg (S2)
- three bone screws (S1)
- Ti-6Al-4V to ASTM F3001 (S1)

## Still guessed

- window sizes and positions
- tooth form
- screw hole size, angle and positions
- lock seat
- which components are printed (the summary allows wrought or printed)
- **Plausible, not from evidence:** D-shaped ALIF outline
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** three screw holes through the anterior face, alternating down and up
- **Plausible, not from evidence:** the locking plate and screws are not modeled

## Model and FT-1

- Bounding box 35.0 × 27.0 × 11.0 mm, volume 4.7 cm³ (None g in Ti-6Al-4V (ASTM F3001) by handbook density; 12.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 11.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.934 (up axis z, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.556 (up axis y, height 27.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it on an endplate; the teeth, the graft window and the three screw holes are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K180814 (2018-08)
