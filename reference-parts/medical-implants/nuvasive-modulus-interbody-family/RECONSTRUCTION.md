# NuVasive Modulus ALIF, 28 x 34 mm, about 8 mm mean height, 10 deg (AM Ti-6Al-4V ELI): reconstruction

Anterior lumbar interbody spacer placed through the abdomen to hold disc height and graft until the vertebrae fuse.

Catalog row `nuvasive-modulus-interbody-family` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; solid and porous structures built together), material Ti-6Al-4V ELI. **Fidelity C**: only a GUDID description gives 8 x 34 x 28 mm and 10 deg (AP and lateral order uncertain); the shape and the porous regions are typical for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nuvasive-modulus-interbody-family.step`, `nuvasive-modulus-interbody-family.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Modulus XLIF Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172123.pdf) (US FDA, 2017-10-11) | US-gov public record | powder bed fusion, Ti-6Al-4V ELI |
| S2 | [Modulus TLIF Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172341.pdf) (US FDA, 2017-10-26) | US-gov public record | 510(k) summary |
| S3 | [Modulus ALIF System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210271.pdf) (US FDA, 2021-03-01) | US-gov public record | ALIF 510(k) summary |
| S4 | [GUDID device descriptions, Modulus (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Modulus%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID description: 8 mm, 34 x 28 mm, 10 deg |
| S5 | [openFDA 510(k) database record for K172123 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K172123%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline, lordotic wedge sized so the mean height is the stated 8 mm, central cavity, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 34 mm | S4 GUDID (stated; AP/lateral order uncertain) | +-6 |
| `W` | 28 mm | S4 GUDID (stated) | +-6 |
| `H` | 10.4 mm | est.: the stated 8 mm taken as the mean height (anterior 10.4 mm at 10 deg over 28 mm) | +-2 |
| `lordosis` | 10 deg | S4 GUDID (stated) | exact |
| `win_l` | 22 mm | est.: large central vertical cavity | +-4 |
| `win_w` | 14 mm | est. | +-3 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 28 x 34 mm and 10 deg (S4); 8 mm (S4, which dimension it is is uncertain)

## Still guessed

- which of 8 mm is anterior or mean
- AP vs lateral order
- cavity
- porous layers
- **Plausible, not from evidence:** D-shaped outline
- **Plausible, not from evidence:** central cavity
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous surfaces drawn solid; pore size and porosity are not published

## Model and FT-1

- Bounding box 34.0 × 28.0 × 10.2 mm, volume 3.3 cm³ (14.7 g in Ti-6Al-4V ELI by handbook density; 8.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.07 (up axis z, height 10.24 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.934 (up axis z, height 10.24 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.543 (up axis z, height 10.24 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K172123 (2017-10); K172341 (2017-10); K210271 (2021-03)
