# Printed drive gear-shaft for the boiler fuel supply pump of the tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS): reconstruction

Drive shaft of the boiler fuel oil supply pump on a Suezmax tanker, carrying the drive gear and coupled to the motor; one of the spares printed for ABS's shipboard trial (S1).

Catalog row `abs-polar-endeavour-boiler-fuel-pump-gear-shaft` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; 3D Metalforge runs LPBF and DED), machined, material 17-4PH. **Fidelity D**: S3's photo fixes the layout and proportions (a 12-tooth spur gear on a long shaft with a shoulder), but no dimension is published and nothing in the photo has a known size; the 60 mm gear is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `abs-polar-endeavour-boiler-fuel-pump-gear-shaft.step` and `abs-polar-endeavour-boiler-fuel-pump-gear-shaft.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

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

An involute spur-gear outline (12 teeth, module 4, 20 deg pressure angle, +0.5 profile shift) extruded over the face width, on a shaft with a short stub on one side and a long drive end on the other, stepped down 2 mm at a shoulder and keyed. Proportions are from S3's photo: the long gear-shaft is about 560 px long against a face width of about 130 px and a shaft of about 55 px, and the gear's tip diameter is about 2.6 shaft diameters (from the short gear-shaft beside it, 115 px against 45 px). The photo has no known size, so the 60 mm tip diameter is a typical boiler fuel pump gear.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `da` | 60 mm | est.: tip diameter of a boiler fuel-oil gear pump's gears (a few m3/h); nothing in S3's photo has a known size | +-30 % |
| `z` | 12 teeth | S3 photo: about seven tooth ridges across the visible half of each gear | +-2 |
| `m` | 4 mm | est.: module that gives the 60 mm tip with 12 teeth and +0.5 profile shift (long-addendum pump gear) | +-1 mm |
| `x` | 0.5  | est.: profile shift, usual for low-tooth-count pump gears | +-0.2 |
| `b` | 55 mm | S3 photo: face width about 0.91 of the tip diameter (105 px against 115 px) | +-15 % |
| `ds` | 24 mm | S3 photo: shaft about 0.39 of the tip diameter (45 px against 115 px) | +-15 % |
| `L_drive` | 240 mm | S3 photo: long gear-shaft about 4.0 tip diameters long (560 px at 1.22x nearer the camera) | +-15 % |
| `stub` | 35 mm | S3 photo: shaft stubs beside the gears about 0.6 tip diameters | +-8 mm |
| `d_end` | 22 mm | S3 photo: a shoulder on the long shaft about one tip diameter from the gear; est. 2 mm smaller beyond it | +-2 mm |
| `key_w` | 8 mm | standard: DIN 6885 key for a 22 mm shaft (8 x 7, shaft groove 4 mm) | +-1 mm |

## What the evidence pins down

- the long gear-shaft of an external gear pump: a gear of about 12 teeth with a short stub on one side and a long drive shaft with a shoulder on the other, about four tip diameters long overall (S3 photo)
- ABS approval after six months in service on Polar Endeavour, 2021 (S1)

## Still guessed

- absolute size, module and tooth form
- drive-end details (keyway, shoulder)
- alloy and process
- **Plausible, not from evidence:** 17-4PH as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)
- **Plausible, not from evidence:** tip diameter 60 mm (scales every length)
- **Plausible, not from evidence:** module 4 with +0.5 profile shift, 20 deg involute teeth
- **Plausible, not from evidence:** keyway on the drive end, 2 mm step at the shoulder

## Model and FT-1

- Bounding box 240.0 × 60.0 × 60.0 mm, volume 187.4 cm³ (1462.0 g in 17-4PH by handbook density; 500.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.183x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis y, height 59.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.148 (up axis z, height 59.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0863 (up axis z, height 59.99 mm)
- Fine features: smallest wall 0.202 mm at 0.183 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across the gear (60 mm tip circle with the shaft) fits T3; the whole shaft at 0.18x fits T3 lying down

## Printing it on FT-1

The gear-shaft is 240 mm long, so FT-1 prints it whole only at about 0.18x, lying down (the 60 mm gear against the 11 mm build height). A full-size 11 mm slice across the gear fits T3 and tests involute teeth with a 1 mm tip land.

## Notes

This is the long gear-shaft from the same photo as the catalog's gear-set row (`abs-polar-endeavour-boiler-fuel-pump-gear-set`), which models it meshing with the short idler gear-shaft. Some sources call the pump centrifugal (S3, S4); the photo shows gear-pump gears.
