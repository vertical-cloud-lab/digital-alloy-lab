# NuVasive Modulus ALIF, 34 x 28 mm, 8 mm posterior height, 10 deg (AM Ti-6Al-4V ELI, GUDID 1921022P2): reconstruction

Anterior lumbar interbody spacer placed through the abdomen to hold disc height and graft until the vertebrae fuse.

Catalog row `nuvasive-modulus-interbody-family` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; solid and porous structures built together), material Ti-6Al-4V ELI. **Fidelity B**: width, depth, height and lordosis are one listed implant's stated size (GUDID 1921022P2, S6); which end the 8 mm height is measured at is inferred (posterior), and the shape and porous regions are typical for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nuvasive-modulus-interbody-family.step`, `nuvasive-modulus-interbody-family.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Modulus XLIF Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172123.pdf) (US FDA, 2017-10-11) | US-gov public record | powder bed fusion, Ti-6Al-4V ELI |
| S2 | [Modulus TLIF Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172341.pdf) (US FDA, 2017-10-26) | US-gov public record | 510(k) summary |
| S3 | [Modulus ALIF System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210271.pdf) (US FDA, 2021-03-01) | US-gov public record | ALIF 510(k) summary |
| S4 | [GUDID device descriptions, Modulus (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Modulus%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID brand search: the number order (height x width x length) and the 6 mm, 30 deg size |
| S5 | [openFDA 510(k) database record for K172123 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K172123%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S6 | [GUDID record 1921022P2: Modulus ALIF, 8x34x28mm 10° (sterile; K193593)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221921022P2%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width 34 mm, depth 28 mm, height 8 mm and 10 deg lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline cut by a lordotic wedge from the stated 8 mm at the back to 12.9 mm at the front, central cavity, teeth and inserter hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 34 mm | S6 GUDID 1921022P2 (stated: 34, the medial-lateral width; Modulus strings read height x width x length, as the TLIF-A strings in S4 step 7-14 mm, then 9/11/14 mm, then 30/34/40 mm) | exact |
| `W` | 28 mm | S6 GUDID 1921022P2 (stated: 28, the anterior-posterior depth) | exact |
| `H` | 8 mm | S6 GUDID 1921022P2 (stated: 8 mm); taken as the posterior height, est.: S4 lists 6 mm at 30 deg over the same 28 mm depth (1921037P2), impossible as an anterior or mean height | exact |
| `lordosis` | 10 deg | S6 GUDID 1921022P2 (stated: 10 deg) | exact |
| `win_l` | 22 mm | est.: large central vertical cavity | +-4 |
| `win_w` | 14 mm | est. | +-3 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `inserter_d` | 5 mm | est.: threaded inserter hole in the anterior face | +-1 |
| `inserter_depth` | 5 mm | est.: blind hole in the 5.5 mm anterior wall, stopping short of the cavity | +-1.5 |

## What the evidence pins down

- 34 x 28 mm footprint, 8 mm height and 10 deg (S6, GUDID 1921022P2)
- number order height x width x length (S4 strings)

## Still guessed

- 8 mm as the posterior height (inferred from the 6 mm, 30 deg size)
- outline shape
- cavity
- teeth
- porous layers
- **Plausible, not from evidence:** D-shaped outline
- **Plausible, not from evidence:** central cavity
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous surfaces drawn solid; pore size and porosity are not published

## Model and FT-1

- Bounding box 34.0 × 28.0 × 12.9 mm, volume 4.4 cm³ (19.6 g in Ti-6Al-4V ELI by handbook density; 11.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.934x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.85 (up axis z, height 12.94 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.934 (up axis z, height 12.94 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.543 (up axis z, height 12.94 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.374 mm at 0.934 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: A full-size slice of the lower 10.8 mm (posterior wall, cavity and teeth) fits T3.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.93x, on D40 (39.8 mm, 15 mm tall). Lying flat it is taller at the front than T3's 11 mm build height, and its footprint is wider across than D40 takes. A full-size slice of the lower part (posterior wall, cavity and teeth) fits T3.

## Regulatory route

- Regulator: FDA 510(k) K172123 (2017-10); K172341 (2017-10); K210271 (2021-03)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 34 x 28 x 10.9 | T3 | the lower 10.9 mm of the part at full size, cut flat: its lower endplate teeth, graft window and walls |
