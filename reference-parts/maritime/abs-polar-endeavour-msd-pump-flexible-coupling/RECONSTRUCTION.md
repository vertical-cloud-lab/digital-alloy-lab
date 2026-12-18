# Printed jaw hub of the flexible coupling for the MSD effluent pump of the tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS): reconstruction

One of the two metal hubs of the jaw coupling between the motor and the effluent pump of the tanker's marine sanitation device; the elastomer-type spider between the hubs takes misalignment and shock (S1).

Catalog row `abs-polar-endeavour-msd-pump-flexible-coupling` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; 3D Metalforge runs LPBF and DED), bore and keyway machined, material 17-4PH. **Fidelity D**: S3's photo fixes the hub's form and proportions (three sector jaws, keyed bore, set-screw hole), but nothing in it has a known size; the 64 mm hub is the size of a common jaw coupling for a small pump.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `abs-polar-endeavour-msd-pump-flexible-coupling.step` and `abs-polar-endeavour-msd-pump-flexible-coupling.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker](https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker) (ABS (American Bureau of Shipping), 2021-11-24) | copyrighted, cited only | flexible coupling for the MSD pump: metal coupling sleeves with a non-metallic spider; six months in service, crew inspection, remote ABS survey |
| S2 | [3D printed marine parts validated after successful tests on board Endeavour oil tanker](https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/) (3D Printing Industry, 2021-11-28) | copyrighted, cited only | 3D Metalforge and Sembcorp Marine; validated in good working condition |
| S3 | [3D Printed Parts Installed on Oil Tanker](https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345) (MarineLink, 2021-02-16) | copyrighted, cited only | ABS image, panel 'Full Flexible Coupling for Marine Sanitation Devices (MSDs) Effluent Pump': a black six-leg spider and the metal hub with three jaws, keyed bore and a set-screw hole (all proportions here) |
| S4 | [Polar Tankers trials 3D-printed pump parts on tanker](https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker) (The Maritime Executive, 2021-02-16) | copyrighted, cited only | 'a full flexible coupling for an effluent pump'; the shop's print materials: stainless steel, maraging steel, bronze, Inconel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a cylindrical hub with three sector jaws (each 50 deg, from 0.55 of the radius to the rim) on one face, then a bore, a keyway and a radial set-screw hole through the keyway. Proportions are from S3's photo of the hub: diameter about 330 px, bore about 120 px (0.36), hub body about 0.45 and jaws about 0.28 of the diameter. The photo has no known size, so the hub is drawn at 64 mm, the size of a common jaw coupling for a pump of a few kilowatts. The second hub (the same part, turned 60 deg) and the spider are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `OD` | 64 mm | est.: about the size of a commercial jaw coupling for a few-kW pump motor; nothing in S3's photo has a known size | +-30 % |
| `bore` | 24 mm | S3 photo: bore about 0.36 of the hub diameter (120 px against 330 px) | +-15 % |
| `L_hub` | 30 mm | S3 photo: hub body about 0.45 of its diameter long below the jaws | +-20 % |
| `jaw_h` | 18 mm | S3 photo: jaws stand about 0.28 hub diameters | +-20 % |
| `jaw_ang` | 50 deg | S3 photo: three sector jaws, each a little under a sixth of the circle (room for the mating hub's jaws and six spider legs) | +-8 |
| `jaw_ri` | 18 mm | S3 photo: jaws start about 0.55 of the radius out, past a ring around the bore | +-3 mm |
| `key_w` | 8 mm | standard: DIN 6885 key for a 24 mm shaft (8 x 7, hub groove 3.3 mm) | +-1 mm |
| `key_t` | 3.3 mm | standard: DIN 6885 hub groove depth | +-0.5 mm |
| `set_d` | 5 mm | S3 photo: radial set-screw hole through the keyway; drawn as an M6 tap drill | +-1 mm |

## What the evidence pins down

- a jaw-type flexible coupling: metal hubs with three sector jaws, keyed bores and set screws, and a six-leg non-metallic spider (S1, S3 photo)
- ABS approval after six months in service on Polar Endeavour, 2021 (S1)

## Still guessed

- absolute size, bore and jaw dimensions
- alloy and process
- whether both hubs were printed
- **Plausible, not from evidence:** 17-4PH as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)
- **Plausible, not from evidence:** hub diameter 64 mm (scales every length)
- **Plausible, not from evidence:** DIN 6885 keyway for a 24 mm shaft, M6 set screw

## Model and FT-1

- Bounding box 64.0 × 64.0 × 48.0 mm, volume 97.8 cm³ (762.8 g in 17-4PH by handbook density; 261.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.312x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.229 (up axis z, height 48.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.312 (up axis z, height 48.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.312 (up axis z, height 48.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the jaws (64 mm across) fits T3; the whole hub at 0.3x fits D40

## Printing it on FT-1

The hub is 64 mm across and 48 mm tall, too tall for FT-1 at full size. A full-size 11 mm slice through the jaws fits T3 and tests the jaw roots; printing the whole hub at about 0.3x on D40 shows the jaw and keyway form.

## Notes

S3's photo shows the spider printed too, in a black polymer; the row's metal-part count is not stated (S1).
