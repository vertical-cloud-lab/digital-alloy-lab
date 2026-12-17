# Stryker Infinity total ankle with Adaptis, tibial tray (porous Ti, tray with two bars): reconstruction

The tibial half of a total ankle: the porous tray sits against the cut tibia for ingrowth, and the bearing and talar dome sit below it.

Catalog row `stryker-infinity-total-ankle-adaptis` in [`../catalog.md`](../catalog.md). Process 3D printing (powder bed fusion assumed; not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the tray is a typical total-ankle tibial component size and the fixation features are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-infinity-total-ankle-adaptis.step`, `stryker-infinity-total-ankle-adaptis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [INFINITY Total Ankle System (Stryker)](https://www.stryker.com/us/en/foot-and-ankle/products/infinity.html) (Stryker, 2025) | copyrighted, cited only | company page: Adaptis porous metal, 3D printed monoblock tibial tray and talar dome options |
| S2 | [openFDA INFINITY Total Ankle 510(k) records](https://api.fda.gov/device/510k.json?search=device_name:%22infinity%22+AND+device_name:%22ankle%22) (FDA, 2013-2020) | US-gov public record | supporting source |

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
| `bar_w` | 3.5 mm | est.: fixation bar width | +-1 |
| `bar_h` | 7 mm | est.: fixation bar height above the tray | +-2 |
| `bar_x` | 8 mm | est.: bar offset from the midline | +-3 |

## What the evidence pins down

- a 3D-printed single monoblock porous-metal tibial tray (S1)

## Still guessed

- every dimension (tray size, thickness, stem or peg size and position), and the material grade where marked est.
- **Plausible, not from evidence:** rounded-trapezoid tray
- **Plausible, not from evidence:** two fixation bars on the bone side
- **Plausible, not from evidence:** material grade (est.)
- **Plausible, not from evidence:** porous scaffold drawn solid

## Model and FT-1

- Bounding box 36.9 × 33.0 × 11.0 mm, volume 5.6 cm³ (24.6 g in Ti-6Al-4V by handbook density; 14.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 10.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.818 (up axis z, height 10.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.475 (up axis z, height 10.99 mm)
- Fine features: none flagged
- Full-size section that fits: The tray plate with 5 mm of the stem or pegs, printed flat.

## Printing it on FT-1

Fits FT-1 at full size lying flat (underside down, bars up, 11 mm tall).

## Regulatory route

- Regulator: FDA 510(k) (Adaptis K-number not identified)
