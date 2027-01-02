# Nvision SnapHammer hammertoe implant, 3.5 x 15 mm cannulated (AM titanium): reconstruction

Fuses the proximal interphalangeal joint of a lesser toe after hammertoe correction: the threaded half is screwed into the proximal phalanx on the snap-off post, the post is snapped off, and the middle phalanx is pressed onto the bladed half, which holds the two bones together while they fuse.

Catalog row `nvision-biomedical-snaphammer-hammertoe-correction-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; laser or electron beam not named), material titanium (Ti-6Al-4V ELI per the ASTM F3001 testing in S1). **Fidelity B**: the diameter and length are S1's stated sizes (3.5 mm, the 15 mm end of the 12-15 mm range); the thread, fins, barbs and cannula are estimated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nvision-biomedical-snaphammer-hammertoe-correction-system.step`, `nvision-biomedical-snaphammer-hammertoe-correction-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SnapHammer Hammertoe Correction System 510(k) summary (K231453)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K231453.pdf) (US FDA, 2024-02-16) | US-gov public record | AM titanium implant threaded in on a snap-off post; 3.0 and 3.5 mm diameters, 12-15 mm long; cannulated versions |
| S2 | [SnapHammer Hammertoe Correction System 510(k) summary (K250613)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250613.pdf) (US FDA, 2025-04-02) | US-gov public record | the same implants (steam sterilization added) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A sawtooth profile revolved for the threaded half and collar; a barbed fin outline extruded and crossed with a copy turned 90 degrees, on a thin core, for the distal half; cannula cut (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 3.5 mm | S1 (stated): the larger of the two diameters, 3.0 and 3.5 mm | exact |
| `L` | 15 mm | S1 (stated): the longest of the 12-15 mm lengths | exact |
| `thread_len` | 7 mm | est.: threaded half for the proximal phalanx | +-2 |
| `pitch` | 0.9 mm | est.: thread pitch (ring teeth stand in for the helix) | +-0.3 |
| `thread_depth` | 0.4 mm | est. | +-0.15 |
| `collar_len` | 1 mm | est.: collar at the fusion site | +-0.5 |
| `fin_t` | 0.9 mm | est.: thickness of each of the four fins on the distal half | +-0.3 |
| `barb_pitch` | 1.5 mm | est.: barb spacing on the fins | +-0.5 |
| `barb_h` | 0.35 mm | est.: barb height | +-0.15 |
| `cannula_d` | 1.3 mm | est.: cannula for a K-wire of about 1.1 mm | +-0.2 |

## What the evidence pins down

- 3.5 mm diameter, 15 mm long (S1)
- AM titanium, threaded in on a snap-off post, cannulated versions (S1)

## Still guessed

- thread form and pitch
- distal fixation features (fins, barbs)
- whether a size is cannulated
- the snap-off post (not modeled)
- **Plausible, not from evidence:** threaded proximal half with ring teeth
- **Plausible, not from evidence:** four barbed fins on the distal half
- **Plausible, not from evidence:** 1 mm collar
- **Plausible, not from evidence:** 1.3 mm cannula

## Model and FT-1

- Bounding box 3.5 × 3.5 × 15.0 mm, volume 0.1 cm³ (None g in titanium (Ti-6Al-4V ELI per the ASTM F3001 testing in S1) by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.14 (up axis x, height 3.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.38 (up axis x, height 3.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.38 (up axis x, height 3.5 mm)
- Fine features: none flagged
- Full-size section that fits: The whole implant, lying on its side.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole implant lying on its side, several at once; the thread teeth and barbs are near the smallest feature FT-1 can resolve, so check them under a loupe.

## Regulatory route

- Regulator: FDA 510(k) K231453 (2024-02); K250613 (2025-04)
