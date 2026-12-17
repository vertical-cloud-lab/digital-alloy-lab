# Paragon 28 APEX 3D total ankle, tibial tray (porous Ti, tray with four pegs): reconstruction

The tibial half of a cemented total ankle, seated on the cut distal tibia with the polyethylene bearing and talar component below.

Catalog row `paragon-28-apex-3d-total-ankle` in [`../catalog.md`](../catalog.md). Process 3D printing (powder bed fusion assumed; not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `paragon-28-apex-3d-total-ankle.step`, `paragon-28-apex-3d-total-ankle.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K192994](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K192994.pdf) (FDA, 2020-07-10) | US-gov public record | 510(k) device description (cemented fixed-bearing total ankle) |
| S2 | [Paragon 28 announces FDA clearance of APEX 3D Total Ankle](https://prnewswire.com/news-releases/paragon-28-inc-is-pleased-to-announce-that-the-us-food-and-drug-administration-has-cleared-the-apex-3d-total-ankle-replacement-system-301093511.html) (Paragon 28 via PR Newswire, 2020-07-14) | copyrighted, cited only | porous structure characterization |
| S3 | [510(k) summary K250641](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250641.pdf) (FDA, 2025-03) | US-gov public record | company release |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-trapezoid plate extruded to the tray thickness with the fixation features added on the bone side (up).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 38 mm | est.: tibial component width of a mid-size total ankle (typically 30-45 mm) | +-6 |
| `AP_back` | 28 mm | est.: posterior edge length | +-5 |
| `AP` | 33 mm | est.: anterior-posterior depth of the tray | +-5 |
| `ML_post` | 31 mm | est.: posterior width (the tray is a rounded trapezoid, wider in front) | +-5 |
| `t` | 4 mm | est.: tray thickness | +-1 |
| `corner_r` | 5 mm | est.: corner radius | +-2 |
| `peg_d` | 4 mm | est.: peg diameter | +-1 |
| `peg_len` | 9 mm | est.: peg length | +-3 |

## What the evidence pins down

- cemented fixed-bearing total ankle with 3D-printed porous implants (S1-S3)

## Still guessed

- every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est.
- **Plausible, not from evidence:** rounded-trapezoid tray
- **Plausible, not from evidence:** four pegs on the bone side
- **Plausible, not from evidence:** which component is printed (tibial tray assumed)
- **Plausible, not from evidence:** material (est.)

## Model and FT-1

- Bounding box 36.9 × 33.0 × 13.0 mm, volume 4.8 cm³ (21.2 g in Ti-6Al-4V by handbook density; 12.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.847x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.847 (up axis z, height 12.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.818 (up axis z, height 12.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.475 (up axis z, height 12.99 mm)
- Fine features: none flagged
- Full-size section that fits: The tray plate with 5 mm of the stem or pegs, printed flat.

## Printing it on FT-1

About 38 x 33 mm in plan and under 40 mm tall with the stem: lay the tray flat (underside down) to fit FT-1's 11 mm build with pegs or bars up, or cut the stem to the top 7 mm.

## Regulatory route

- Regulator: FDA 510(k) K192994 (2020-07)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-pegs-11mm.stl` ([preview](print/tray-and-pegs-11mm.png)) | 36.9 x 33 x 10.8 | T3 | the tibial tray with the roots of its pegs at full size |
