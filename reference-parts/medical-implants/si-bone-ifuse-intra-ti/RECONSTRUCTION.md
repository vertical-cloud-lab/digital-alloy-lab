# SI-BONE iFuse INTRA Ti intra-articular implant, typical size (AM Ti-6Al-4V ELI, K253488): reconstruction

Placed inside the sacroiliac joint space (between the sacrum and ilium) rather than across it, it holds the joint and lets bone grow through it to fuse it.

Catalog row `si-bone-ifuse-intra-ti` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named in S1), material Ti-6Al-4V ELI. **Fidelity D**: no dimension is published; only the class (a porous intra-articular block) is known

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `si-bone-ifuse-intra-ti.step`, `si-bone-ifuse-intra-ti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iFuse INTRA Ti Implant System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253488.pdf) (US FDA, 2026-02-11) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K253488 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K253488%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record 6030K: iFuse INTRA Ti Implant](https://api.fda.gov/device/udi.json?search=brand_name:%22iFuse%20INTRA%20Ti%20Implant%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | confirms one sterile implant record; it states no size, so no dimension is taken from it |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded to a constant height; a window and teeth are cut.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 25 mm | est.: the SI joint's articular part is a few tens of mm long; none stated (S1) | +-8 |
| `W` | 12 mm | est. | +-4 |
| `H` | 8 mm | est.: the joint space is narrow, so the implant is thin | +-3 |
| `window_l` | 12 mm | est.: graft window | +-4 |
| `window_w` | 5 mm | est. | +-2 |
| `tooth_pitch` | 1.5 mm | est. | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- Ti-6Al-4V ELI, additively manufactured, intra-articular placement (S1)
- a single implant catalog entry, 6030K, with no stated size (S3)

## Still guessed

- all dimensions
- shape
- pore structure
- **Plausible, not from evidence:** bullet-shaped block
- **Plausible, not from evidence:** one graft window
- **Plausible, not from evidence:** surface teeth
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 25.0 × 12.0 × 8.0 mm, volume 1.6 cm³ (7.0 g in Ti-6Al-4V ELI by handbook density; 4.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.34 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.792 (up axis y, height 12.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole implant lying flat; every dimension is a guess.

## Regulatory route

- Regulator: FDA 510(k) K253488 (2026-02)
