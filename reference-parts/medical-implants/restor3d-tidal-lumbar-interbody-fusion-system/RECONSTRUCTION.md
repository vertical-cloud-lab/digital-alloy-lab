# restor3d TiDAL lumbar ALIF cage, medium footprint 28 x 35 mm, 12 mm, 12 deg (AM Ti-6Al-4V, GUDID 1113-M1212): reconstruction

Placed through the abdomen into the front of a lumbar disc space (anterior lumbar interbody fusion), it restores disc height and lordosis and holds bone graft while the vertebrae fuse, usually with supplemental fixation.

Catalog row `restor3d-tidal-lumbar-interbody-fusion-system` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1, S2: additive, ASTM F2924 material; laser or electron beam not named), material Ti-6Al-4V. **Fidelity B**: footprint, height and lordosis are one listed implant's stated size (GUDID 1113-M1212, S3); which way round the footprint is and where the height is measured are inferred, and the outline, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-tidal-lumbar-interbody-fusion-system.step`, `restor3d-tidal-lumbar-interbody-fusion-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [restor3d TiDAL Lumbar Interbody Fusion Device 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220523.pdf) (US FDA, 2022-06-17) | US-gov public record | lumbar interbody cage L2-S1, Ti-6Al-4V per ASTM F2924, additive; large central windows, endplate lattices and teeth (text only) |
| S2 | [restor3d TiDAL Lumbar Interbody Fusion System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K234087.pdf) (US FDA, 2024-01-22) | US-gov public record | the system's footprints by approach (PLIF, ALIF, TLIF, OLIF, LLIF), no sizes; endplate surface lattices and teeth |
| S3 | [GUDID record 1113-M1212: Lumbar ALIF Implant, Medium Footprint, 28x35, 12 mm Height, 12° (restor3d Lumbar Implant, sterile; K220523)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221113-M1212%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 28 x 35 mm footprint, 12 mm height and 12 deg lordosis of the modeled size; the series' other records (26x32 and 30x38 footprints, 10-16 mm, 12-18 deg) for the height convention |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline (medlib.interbody_cage) cut by a lordotic wedge from 9.0 mm at the back to 15.0 mm at the front, two graft windows, transverse teeth and an anterior inserter hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | S3 GUDID 1113-M1212 (stated footprint 28x35; 35 taken as the medial-lateral width, est.: the larger number, as ALIF cages are wider than deep) | exact |
| `W` | 28 mm | S3 GUDID 1113-M1212 (stated footprint 28x35; 28 taken as the anterior-posterior depth) | exact |
| `H` | 12 mm | S3 GUDID 1113-M1212 (stated: 12 mm Height); taken as the height at mid-depth, est.: as an anterior height, the series' 10 mm, 15 deg size would be 2.5 mm tall at the back; as a posterior height, this size would be 18 mm at the front | exact |
| `lordosis` | 12 deg | S3 GUDID 1113-M1212 (stated: 12 deg) | exact |
| `window_l` | 9.5 mm | est.: two large central graft windows (S1) side by side, each 9.5 mm across | +-2 |
| `window_w` | 13 mm | est.: window depth, leaving about 7.5 mm front and back walls | +-2 |
| `window_x` | 5.75 mm | est.: window centers either side of a 2 mm central strut | +-1 |
| `window_r` | 2.5 mm | est.: window corner radius | +-1 |
| `tooth_pitch` | 1.6 mm | est.: transverse endplate teeth (S1, S2 mention teeth) | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `inserter_d` | 5 mm | est.: threaded inserter hole in the anterior face | +-1 |
| `inserter_depth` | 7 mm | est.: blind hole in the 7.5 mm anterior wall, stopping short of the windows | +-2 |

## What the evidence pins down

- 28 x 35 mm footprint, 12 mm height, 12 deg (S3, GUDID 1113-M1212)
- large central windows, endplate lattices and teeth (S1, S2)
- Ti-6Al-4V per ASTM F2924, additive (S1, S2)

## Still guessed

- 12 mm as the mid-depth height
- which footprint number is the depth
- outline shape
- window layout
- teeth
- endplate lattice (cell, pore size, depth)
- inserter interface
- **Plausible, not from evidence:** D-shaped ALIF outline
- **Plausible, not from evidence:** two graft windows
- **Plausible, not from evidence:** transverse teeth
- **Plausible, not from evidence:** anterior inserter hole
- **Plausible, not from evidence:** endplate lattices drawn solid

## Model and FT-1

- Bounding box 35.0 × 28.0 × 15.0 mm, volume 6.1 cm³ (27.0 g in Ti-6Al-4V by handbook density; 16.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.919x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.735 (up axis z, height 14.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.919 (up axis z, height 14.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.536 (up axis y, height 28.0 mm)
- Fine features: none flagged
- Full-size section that fits: A full-size slice of the lower 10.8 mm (posterior wall, windows and teeth) fits T3.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.91x, on D40 (39.8 mm, 15 mm tall). Lying flat it is taller at the front than T3's 11 mm build height and wider across than D40 takes inside its margin. A full-size slice of the lower part (posterior wall, windows and teeth) fits T3.

## Regulatory route

- Regulator: FDA 510(k) K220523 (2022-06), K234087 (2024-01)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 35 x 28 x 10.9 | T3 | the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls |
