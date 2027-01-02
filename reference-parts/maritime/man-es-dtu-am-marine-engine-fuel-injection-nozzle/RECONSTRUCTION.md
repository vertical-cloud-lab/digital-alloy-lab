# Printed fuel injection nozzle for a large marine engine (DTU with MAN Energy Solutions): reconstruction

Atomizes fuel into the combustion chamber of a large marine engine: the nozzle at the end of the fuel valve injects the fuel that mixes with the air in the cylinder (S1).

Catalog row `man-es-dtu-am-marine-engine-fuel-injection-nozzle` in [`../catalog.md`](../catalog.md). Process Binder jetting or LPBF (not stated which made the tested nozzle), material Mar-M-247. **Fidelity D**: the sources describe the nozzle in words only: no photo with a scale, drawing or dimension is published, so it is drawn at a typical size for a large engine's fuel valve nozzle.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `man-es-dtu-am-marine-engine-fuel-injection-nozzle.step` and `man-es-dtu-am-marine-engine-fuel-injection-nozzle.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cargo ships can be more sustainable with 3D printed parts (DTU press release)](https://ioplus.nl/archive/en/selected/cargo-ships-can-be-more-sustainable-with-3d-printed-parts/) (DTU, reprinted by Innovation Origins / ioplus.nl, 2022-01-12) | copyrighted, cited only | text only: the printed nozzle's role, its more curved geometry, LPBF and binder jetting compared, tests at DTU and on MAN's full-scale test engine at Research Centre Copenhagen |
| S2 | [Can Additive Manufacturing Help Cargo Ships Become More Eco-Friendly?](https://www.3dnatives.com/en/additive-manufacturing-cargo-ships-more-eco-friendly-190120214/) (3Dnatives, 2022-01-19) | copyrighted, cited only | text only: the same project, binder jetting judged best for the nozzle's flow features and high-temperature alloys |
| S3 | [Additive Manufacturing for Fuel Injectors: Design, Processes and Materials (T. Dahmen, DTU PhD thesis)](https://doi.org/10.13140/rg.2.2.21672.85762) (DTU, 2021) | not read (DTU's repository page is behind a bot check) | the thesis behind the project; its record lists LPBF and binder jetting for large marine engine fuel injectors |
| S4 | [Densification, microstructure, and mechanical properties of heat-treated MAR-M247 fabricated by Binder Jetting](https://doi.org/10.1016/j.addma.2021.101912) (Additive Manufacturing (Elsevier), 2021) | copyrighted, cited only (DOI only) | the same author's binder jetting study of a high-temperature nickel superalloy; it does not say the tested nozzle was made of it |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A seating collar, a 22 mm body and a hemispherical tip with a 5 mm bore ending in a sac. Five 0.9 mm spray holes leave the sac along the axis and bend out to the tip surface, each a circular arc swept with the hole's circle; this curved path stands for the 'slightly more curved geometry' of the printed design (S1). Every dimension is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_d` | 22 mm | est.: nozzle body of a large engine's fuel valve; no dimension is published (S1, S2) | +-40 % |
| `body_l` | 45 mm | est.: nozzle body length below the collar | +-40 % |
| `collar_d` | 30 mm | est.: seating collar diameter | +-40 % |
| `collar_h` | 6 mm | est.: seating collar height | +-40 % |
| `bore_d` | 5 mm | est.: central fuel bore | +-40 % |
| `n_holes` | 5 count | est.: spray holes, spread over one side of the tip | +-2 |
| `hole_d` | 0.9 mm | est.: spray hole diameter | +-40 % |
| `sector` | 80 deg | est.: azimuthal spread of the spray holes | +-40 deg |
| `exit_angle` | 60 deg | est.: angle of the hole exits from the nozzle axis | +-20 deg |

## What the evidence pins down

- a printed fuel injection nozzle with a more curved internal geometry, developed by DTU with MAN Energy Solutions and tested in DTU's laboratory and then on MAN's full-scale test engine at Research Centre Copenhagen (S1)
- LPBF and binder jetting were compared, and binder jetting was judged best for the flow features and high-temperature alloys (S1, S2)

## Still guessed

- every dimension
- the number and layout of the spray holes
- the alloy and the process of the tested nozzle
- which engine and which fuel valve it fits
- **Plausible, not from evidence:** a collar, a cylindrical body and a hemispherical tip with a central bore and sac
- **Plausible, not from evidence:** five curved spray holes on one side
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** Mar-M-247 as the alloy (S2: 'special high-temperature materials'; S4 is the same author's binder jetting study of it)

## Model and FT-1

- Bounding box 30.0 × 30.0 × 62.0 mm, volume 23.0 cm³ (196.7 g in Mar-M-247 by handbook density; 61.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis x, height 29.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis x, height 29.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.317 (up axis y, height 30.0 mm)
- Fine features: smallest channel/hole 0.45 mm at 0.5 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the tip (22 mm across, the top 14 mm) prints full size on the D40 plate: five curved 0.9 mm channels

## Printing it on FT-1

Print the tip full size on D40 (22 mm across, 14.5 mm tall): it tests whether FT-1 can keep curved 0.9 mm channels open and clean them of powder, the feature that made this part a candidate for printing.

## Notes

A 2022 press release; the long-run engine test it announced has not been reported, nor any installation in a ship's engine.
