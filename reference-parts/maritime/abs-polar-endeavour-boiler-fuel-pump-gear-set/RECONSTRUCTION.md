# Printed gear set (drive and idler gear-shafts) for the boiler fuel supply pump of the tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS): reconstruction

The meshing gear pair of the boiler fuel oil supply pump on a Suezmax tanker; one of the three spares printed for ABS's shipboard trial (S1).

Catalog row `abs-polar-endeavour-boiler-fuel-pump-gear-set` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; 3D Metalforge runs LPBF and DED), machined, material 17-4PH. **Fidelity D**: S3's photo fixes the layout and proportions (two 12-tooth spur gear-shafts, face width, shafts, stubs), but no dimension is published and nothing in the photo has a known size; the 60 mm gear is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `abs-polar-endeavour-boiler-fuel-pump-gear-set.step` and `abs-polar-endeavour-boiler-fuel-pump-gear-set.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker](https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker) (ABS (American Bureau of Shipping), 2021-11-24) | copyrighted, cited only | the gear set and gear shaft for the boiler fuel supply pump; six months in service, crew inspection, remote ABS survey |
| S2 | [3D printed marine parts validated after successful tests on board Endeavour oil tanker](https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/) (3D Printing Industry, 2021-11-28) | copyrighted, cited only | 3D Metalforge and Sembcorp Marine; validated in good working condition |
| S3 | [3D Printed Parts Installed on Oil Tanker](https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345) (MarineLink, 2021-02-16) | copyrighted, cited only | ABS image of the four printed parts; panel 'Gear Set with Shaft for Centrifugal Pump': two spur gear-shafts, one with a short shaft and one with a long shaft (all proportions here) |
| S4 | [Polar Tankers trials 3D-printed pump parts on tanker](https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker) (The Maritime Executive, 2021-02-16) | copyrighted, cited only | same ABS image (gear set and ejector nozzle); the shop's print materials: stainless steel, maraging steel, bronze, Inconel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Each gear is an involute spur-gear outline (12 teeth, module 4, 20 deg pressure angle, +0.5 profile shift) extruded over the face width, with integral shafts. The two gear-shafts are placed at the working center distance for the shifted pair (51.4 mm) and turned half a tooth so they mesh, as two solids. Proportions are from S3's photo of the parts: on the short gear-shaft the tip diameter is about 115 px, the face width about 105 px, the shaft about 45 px and the length about 242 px; the long gear-shaft, about 1.22x nearer the camera, is about 560 px long with a shoulder about one tip diameter beyond the gear. The photo has no known size, so the 60 mm tip diameter is a typical boiler fuel pump gear.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `da` | 60 mm | est.: tip diameter of a boiler fuel-oil gear pump's gears (a few m3/h); nothing in S3's photo has a known size | +-30 % |
| `z` | 12 teeth | S3 photo: about seven tooth ridges across the visible half of each gear | +-2 |
| `m` | 4 mm | est.: module that gives the 60 mm tip with 12 teeth and +0.5 profile shift (long-addendum pump gear) | +-1 mm |
| `x` | 0.5  | est.: profile shift, usual for low-tooth-count pump gears | +-0.2 |
| `b` | 55 mm | S3 photo: face width about 0.91 of the tip diameter (105 px against 115 px) | +-15 % |
| `ds` | 24 mm | S3 photo: shaft about 0.39 of the tip diameter (45 px against 115 px) | +-15 % |
| `L_idler` | 126 mm | S3 photo: short gear-shaft about 2.1 tip diameters long (242 px), stubs about 67-70 px each | +-15 % |
| `L_drive` | 240 mm | S3 photo: long gear-shaft about 4.0 tip diameters long (560 px at 1.22x nearer the camera) | +-15 % |
| `stub` | 35 mm | S3 photo: shaft stubs beside the gears about 0.6 tip diameters | +-8 mm |
| `d_end` | 22 mm | S3 photo: a shoulder on the long shaft about one tip diameter from the gear; est. 2 mm smaller beyond it | +-2 mm |
| `key_w` | 8 mm | standard: DIN 6885 key for a 22 mm shaft (8 x 7, shaft groove 4 mm) | +-1 mm |

## What the evidence pins down

- an external gear pump's pair: a drive gear on a long shaft and an idler gear on a short shaft, about 12 teeth each, face width about 0.9 of the tip diameter (S3 photo)
- ABS approval after six months in service on Polar Endeavour, 2021 (S1)

## Still guessed

- absolute size, module and tooth form
- shaft ends, keyway and shoulder details
- alloy and process
- **Plausible, not from evidence:** 17-4PH as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)
- **Plausible, not from evidence:** tip diameter 60 mm (scales every length)
- **Plausible, not from evidence:** module 4 with +0.5 profile shift, 20 deg involute teeth
- **Plausible, not from evidence:** keyway on the drive end

## Model and FT-1

- Bounding box 240.0 × 60.0 × 110.4 mm, volume 331.0 cm³ (2581.9 g in 17-4PH by handbook density; 883.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.183x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis y, height 59.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.142 (up axis y, height 59.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0863 (up axis z, height 110.41 mm)
- Fine features: smallest wall 0.202 mm at 0.183 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across one gear (60 mm tip circle, teeth and shaft) fits the T3 plate; the whole gear set at 0.2x fits T3

## Printing it on FT-1

The pair is about 240 mm long, so FT-1 prints it whole only at about 0.2x. A full-size 11 mm slice across one gear fits T3 and tests involute teeth with a 1 mm tip land in the chosen steel.

## Notes

The catalog has a separate row for the gear shaft (`abs-polar-endeavour-boiler-fuel-pump-gear-shaft`): it is the long drive gear-shaft of this pair, built alone with the same dimensions. Some sources call the pump centrifugal (S3, S4); the photo shows gear-pump gears.
