# STEP divertor-cassette section demonstrator, deposited in grade 91 steel (Eurofer97 surrogate): reconstruction

Structural, shielding body of a divertor cassette that holds the plasma-facing targets.

Catalog row `step-divertor-cassette-section-am-demonstrator` in [`../catalog.md`](../catalog.md). Process DED (est.), material P91. **Fidelity C**: the 1.1 m x 0.762 m footprint is dimensioned and the chamber layout drawn in S1 fig. 8; height, walls and holes are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `step-divertor-cassette-section-am-demonstrator.step` and `step-divertor-cassette-section-am-demonstrator.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [STEP exhaust system: architecture and technology development overview (IAEA FEC 2025)](https://conferences.iaea.org/event/392/contributions/35630/) (UKAEA, 2025) | copyrighted, cited only | sec. 3.3 and fig. 8: modified cassette section 1.1 m x 0.762 m; grade 91 deposition, PWHT, NDT, PAUT |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A base plate with an outer wall and two rib directions forming the three-by-two chambers drawn in S1 fig. 8, with round flow holes through the walls. The footprint is as dimensioned; the rest is estimated.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 1100 mm | S1 fig. 8: 1.1 m | +-0 |
| `wid` | 762 mm | S1 fig. 8: 0.762 m | +-0 |
| `height` | 180 mm | est.: from the proportions of the CAD and the photo | +-60 |
| `base_t` | 30 mm | est.: base plate | +-15 |
| `wall_t` | 25 mm | est.: deposited walls | +-10 |
| `n_x` | 3 count | S1 fig. 8: three chambers along the length | +-0 |
| `n_y` | 2 count | S1 fig. 8: two chambers across | +-0 |
| `hole_d` | 70 mm | est.: flow holes through the walls (S1 fig. 8 shows rows of round holes) | +-25 |

## What the evidence pins down

- modified cassette section 1.1 m x 0.762 m, three by two chambers (S1 fig. 8)
- grade 91 deposition, PWHT, dimensional check, NDT, metallography, mechanical tests and PAUT (S1)

## Still guessed

- the height and every thickness
- the hole pattern
- the deposition process
- **Plausible, not from evidence:** 180 mm height
- **Plausible, not from evidence:** 25 mm walls on a 30 mm base
- **Plausible, not from evidence:** 70 mm flow holes

## Model and FT-1

- Bounding box 1100.0 × 762.0 × 180.0 mm, volume 47056.3 cm³ (365157.0 g in P91 by handbook density; 125640.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0611x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0611 (up axis z, height 180.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0268 (up axis z, height 180.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0187 (up axis y, height 762.0 mm)
- Fine features: none flagged
- Full-size section that fits: none (deposition-scale part)

## Printing it on FT-1

A 1.1 m deposited part: FT-1 has no use for it beyond a 0.04x model. Its value here is the material route (RAFM-class steel by deposition), not the geometry.
