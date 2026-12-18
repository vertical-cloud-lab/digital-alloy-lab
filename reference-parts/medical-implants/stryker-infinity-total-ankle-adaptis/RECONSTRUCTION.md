# Stryker INFINITY total ankle with ADAPTIS, tibial tray size 3 (porous Ti, tray with three pegs): reconstruction

The tibial half of a total ankle: the porous tray sits against the cut tibia for ingrowth, held by its three pegs, and the bearing and talar dome sit below it.

Catalog row `stryker-infinity-total-ankle-adaptis` in [`../catalog.md`](../catalog.md). Process 3D printing (powder bed fusion assumed; not named), material Ti-6Al-4V. **Fidelity D**: the sources give no tray dimensions (GUDID, S4, lists sizes 1-5 by number only); the tray is a typical total-ankle tibial component size; the three-peg layout is stated (S3) but the peg sizes are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-infinity-total-ankle-adaptis.step`, `stryker-infinity-total-ankle-adaptis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [INFINITY Total Ankle System (Stryker)](https://www.stryker.com/us/en/foot-and-ankle/products/infinity.html) (Stryker, 2025) | copyrighted, cited only | company page: ADAPTIS porous metal, 3D printed monoblock tibial tray and talar dome options |
| S2 | [openFDA INFINITY Total Ankle 510(k) records](https://api.fda.gov/device/510k.json?search=device_name:%22infinity%22+AND+device_name:%22ankle%22) (FDA, 2013-2020) | US-gov public record | supporting source |
| S3 | [INFINITY with ADAPTIS Technology Total Ankle System, operative technique (p. 31, Tibial Peg Broaching)](https://www.stryker.com/content/dam/stryker/foot-and-ankle/products/infin/resources/Infinity-with-Adaptis-Technology-Operative-Technique.pdf) (Stryker, 2023) | copyrighted, cited only | fixation: three tibial pegs, one posterior and two anterior (posterior and anterior peg broaches; 'ensuring all three pegs') |
| S4 | [GUDID record 33680003: INFINITY ADAPTIS Tibial Tray, Size: 3 (510(k) K181557)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2233680003%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | modeled size 3; trays come in sizes 1-5 (long options for 3-5) with no millimeters; clearance K181557 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-trapezoid plate extruded to the tray thickness, with one posterior and two anterior chamfered cylindrical pegs on the bone side (up).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 38 mm | est.: anterior width of a mid-size total ankle tibial tray (typically 30-45 mm) | +-6 |
| `ML_post` | 31 mm | est.: posterior width (the tray is a rounded trapezoid, wider in front) | +-5 |
| `AP` | 33 mm | est.: anterior-posterior depth of the tray | +-5 |
| `t` | 4 mm | est.: tray thickness | +-1 |
| `corner_r` | 5 mm | est.: corner radius | +-2 |
| `n_pegs` | 3 count | S3 (stated): one posterior and two anterior tibial pegs | exact |
| `peg_d` | 5 mm | est.: peg diameter (not stated in S3) | +-1.5 |
| `peg_len` | 6.5 mm | est.: peg length above the tray | +-2 |
| `peg_ant_x` | 9 mm | est.: anterior pegs either side of the midline | +-3 |
| `peg_ant_y` | 8 mm | est.: anterior pegs set back from the anterior edge | +-3 |
| `peg_post_y` | 7 mm | est.: posterior peg on the midline, set in from the posterior edge | +-3 |

## What the evidence pins down

- a 3D-printed single monoblock porous-metal tibial tray (S1)
- three tibial pegs: one posterior on the midline and two anterior (S3)
- tibial trays in sizes 1-5, long options for 3-5, cleared under K181557 (S4)

## Still guessed

- every dimension (tray size, thickness, peg size and position), and the material grade where marked est.
- **Plausible, not from evidence:** rounded-trapezoid tray
- **Plausible, not from evidence:** peg diameter, length and exact positions
- **Plausible, not from evidence:** material grade (est.)
- **Plausible, not from evidence:** porous scaffold drawn solid

## Model and FT-1

- Bounding box 36.9 × 33.0 × 10.5 mm, volume 4.8 cm³ (21.4 g in Ti-6Al-4V by handbook density; 12.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.05 (up axis z, height 10.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.818 (up axis z, height 10.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.475 (up axis z, height 10.5 mm)
- Fine features: none flagged
- Full-size section that fits: The whole tray, lying flat with the pegs up.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay the tray flat, underside down, with the pegs up.

## Regulatory route

- Regulator: FDA 510(k) (Adaptis K-number not identified)
