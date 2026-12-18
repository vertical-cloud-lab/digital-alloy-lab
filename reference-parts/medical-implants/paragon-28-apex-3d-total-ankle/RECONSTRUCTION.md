# Paragon 28 APEX 3D total ankle, ARC tibial tray size 3 (porous Ti, tray with two vertical pegs): reconstruction

The tibial half of a cemented total ankle, seated on the cut distal tibia with the polyethylene bearing and talar component below.

Catalog row `paragon-28-apex-3d-total-ankle` in [`../catalog.md`](../catalog.md). Process 3D printing (powder bed fusion assumed; not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions (GUDID lists sizes by number only); the tray is a typical total-ankle tibial component size; the two-peg layout is stated (S5) but the peg sizes are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `paragon-28-apex-3d-total-ankle.step`, `paragon-28-apex-3d-total-ankle.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K192994](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K192994.pdf) (FDA, 2020-07-10) | US-gov public record | 510(k) device description (cemented fixed-bearing total ankle) |
| S2 | [Paragon 28 announces FDA clearance of APEX 3D Total Ankle](https://prnewswire.com/news-releases/paragon-28-inc-is-pleased-to-announce-that-the-us-food-and-drug-administration-has-cleared-the-apex-3d-total-ankle-replacement-system-301093511.html) (Paragon 28 via PR Newswire, 2020-07-14) | copyrighted, cited only | porous structure characterization |
| S3 | [510(k) summary K250641](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250641.pdf) (FDA, 2025-03) | US-gov public record | company release |
| S4 | [GUDID record P10-100-BL3S-S: Tibia, Arc, Left, Size 3, Standard, 3DP (APEX 3D Total Ankle Replacement System, K192994)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22P10-100-BL3S-S%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the tibia is the 3D-printed component (3DP); modeled size 3, standard length, ARC tibia |
| S5 | [APEX 3D Total Ankle Replacement System, system overview (P10-STM-0001 Rev A)](https://paragon28.com/app/uploads/2021/08/DIGITAL-P10-STM-0001-Rev-A_APEX_TAR_SystemOverview.pdf) (Paragon 28, 2021) | copyrighted, cited only | ARC tibial tray with two non-coated vertical pegs positioned slightly posterior to the mid-line |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-trapezoid plate extruded to the tray thickness, with two chamfered vertical pegs on the bone side (up), set slightly behind the anterior-posterior mid-line.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 38 mm | est.: anterior width of a mid-size total ankle tibial tray (typically 30-45 mm) | +-6 |
| `ML_post` | 31 mm | est.: posterior width (the tray is a rounded trapezoid, wider in front) | +-5 |
| `AP` | 33 mm | est.: anterior-posterior depth of the tray | +-5 |
| `t` | 4 mm | est.: tray thickness | +-1 |
| `corner_r` | 5 mm | est.: corner radius | +-2 |
| `n_pegs` | 2 count | S5 (stated): two vertical pegs | exact |
| `peg_d` | 5 mm | est.: peg diameter | +-1.5 |
| `peg_len` | 8 mm | est.: peg length above the tray | +-2 |
| `peg_x` | 8 mm | est.: pegs either side of the medial-lateral center | +-3 |
| `peg_y` | 3 mm | est.: how far behind the anterior-posterior mid-line the pegs sit (S5: slightly posterior) | +-2 |

## What the evidence pins down

- cemented fixed-bearing total ankle with 3D-printed porous implants (S1-S3)
- the tibia is the 3D-printed component, sizes 1-6 (S4)
- two non-coated vertical pegs slightly posterior to the mid-line (S5)

## Still guessed

- every dimension (tray size, thickness, peg size and position), and the material grade where marked est.
- **Plausible, not from evidence:** rounded-trapezoid tray
- **Plausible, not from evidence:** peg diameter, length and exact positions
- **Plausible, not from evidence:** material (est.)
- **Plausible, not from evidence:** flat bone side (the ARC tibia's low arc is not modeled)
- **Plausible, not from evidence:** porous structure drawn solid

## Model and FT-1

- Bounding box 36.9 × 33.0 × 12.0 mm, volume 4.8 cm³ (21.1 g in Ti-6Al-4V by handbook density; 12.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.917x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.818 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.475 (up axis z, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: The tray with its pegs cut to 11 mm, printed flat with the pegs up.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.91x, on T3 (112 x 51 mm, 11 mm tall). For a full-size piece, print `print/tray-and-pegs-11mm.stl` (the tray with its pegs cut to 11 mm), flat on its underside with the pegs up.

## Regulatory route

- Regulator: FDA 510(k) K192994 (2020-07)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-pegs-11mm.stl` ([preview](print/tray-and-pegs-11mm.png)) | 36.9 x 33 x 10.8 | T3 | the tibial tray with the roots of its pegs at full size |
