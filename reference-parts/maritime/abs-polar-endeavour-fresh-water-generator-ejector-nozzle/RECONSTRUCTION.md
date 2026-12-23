# Printed nozzle for the combined brine/air ejector of the fresh water generator, tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS): reconstruction

Motive-water nozzle of the combined brine/air ejector of the tanker's fresh water generator: the jet it forms pulls the vacuum in the evaporator and draws off the brine (S1).

Catalog row `abs-polar-endeavour-fresh-water-generator-ejector-nozzle` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; 3D Metalforge runs LPBF and DED), machined (thread, hex, bore), material 316L. **Fidelity D**: S3's photo fixes the outside form and proportions (spigot, chamfered hex, collar, male thread), but nothing in it has a known size; the thread is taken as G 1-1/2 and the converging bore is plausible, not seen.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `abs-polar-endeavour-fresh-water-generator-ejector-nozzle.step` and `abs-polar-endeavour-fresh-water-generator-ejector-nozzle.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker](https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker) (ABS (American Bureau of Shipping), 2021-11-24) | copyrighted, cited only | ejector nozzle for the fresh water generator: raises fluid velocity to pull vacuum and remove brine; six months in service, crew inspection, remote ABS survey |
| S2 | [3D printed marine parts validated after successful tests on board Endeavour oil tanker](https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/) (3D Printing Industry, 2021-11-28) | copyrighted, cited only | 'combined brine/air injector nozzle'; validated in good working condition |
| S3 | [3D Printed Parts Installed on Oil Tanker](https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345) (MarineLink, 2021-02-16) | copyrighted, cited only | ABS image, panel 'Nozzle for Combined Brine/Air Ejector': the machined nozzle from above (all outside proportions here) |
| S4 | [Polar Tankers trials 3D-printed pump parts on tanker](https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker) (The Maritime Executive, 2021-02-16) | copyrighted, cited only | same ABS image; the shop's print materials: stainless steel, maraging steel, bronze, Inconel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A revolved and extruded stack: male thread (plain cylinder at the major diameter), a round collar, a hex prism whose top corners are chamfered by intersecting it with a revolved cone, and a slightly tapered spigot with a thin lip; the bore is a revolved cut from the 35 mm inlet down to a 20 mm throat at the threaded end. Outside proportions are from S3's photo (thread about 235 px, collar 280 px, hex 265 px across corners, spigot 205 px, inlet bore 170 px; heights corrected for a view about 20 deg above horizontal). The photo has no known size, so the thread is taken as G 1-1/2 (47.8 mm).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thread_od` | 47.8 mm | est.: male thread taken as G 1-1/2 (BSP); in S3's photo it is about 235 px across | +-25 % |
| `thread_len` | 14 mm | S3 photo: visible thread about 55 px tall (view about 20 deg above the horizontal) | +-4 mm |
| `collar_d` | 57 mm | S3 photo: round collar under the hex about 280 px, 1.19 thread diameters | +-15 % |
| `collar_t` | 7 mm | S3 photo: collar about 35 px tall | +-2 mm |
| `hex_af` | 47 mm | S3 photo: hex about 265 px across corners (54 mm), so about 47 mm across flats | +-15 % |
| `hex_h` | 19 mm | S3 photo: hex about 90 px tall | +-4 mm |
| `spigot_od` | 42 mm | S3 photo: upper spigot about 205 px across, tapering slightly to the lip | +-15 % |
| `spigot_h` | 20 mm | S3 photo: spigot about 90 px tall | +-5 mm |
| `bore` | 35 mm | S3 photo: inlet bore about 170 px across, a thin lip | +-15 % |
| `throat` | 20 mm | est.: motive-water jet of a fresh water generator's brine/air ejector (about 30 m3/h at about 25 m/s) | +-6 mm |
| `throat_len` | 8 mm | est.: short parallel throat at the outlet face | +-4 mm |

## What the evidence pins down

- a turned nozzle with a thin-lipped inlet spigot, a hex with chamfered corners, a round collar and a male thread (S3 photo)
- the motive-water nozzle of a fresh water generator's combined brine/air ejector; ABS approval after six months in service (S1)

## Still guessed

- absolute size and thread
- the internal converging profile and throat
- alloy and process
- **Plausible, not from evidence:** 316L as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)
- **Plausible, not from evidence:** G 1-1/2 thread (scales every length); thread drawn as a plain cylinder
- **Plausible, not from evidence:** converging bore to a 20 mm throat at the threaded end (the photo shows only the inlet bore)

## Model and FT-1

- Bounding box 57.0 × 57.0 × 60.0 mm, volume 59.4 cm³ (472.4 g in 316L by handbook density; 158.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.263x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.193 (up axis x, height 56.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.263 (up axis x, height 56.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.263 (up axis x, height 56.99 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice across the hex and bore fits T3 (57 mm collar); the whole nozzle at about 0.25x fits D40

## Printing it on FT-1

At about 57 mm across and 60 mm tall it does not fit FT-1 whole at full size. A full-size 11 mm slice across the hex and converging bore fits T3 and shows the bore's finish, which sets the ejector's efficiency; the whole nozzle at about 0.25x fits D40.
