# Powder for a build on FT-1's Ø40 bed (issue 492)

Made by [`powder_budget.py`](../powder_budget.py). Tags: *source* (a file or datasheet), *model* (arithmetic on those, or the DEM), *estimate* (this script's own choice).

## The answer

- **MK-08's walls run up to 60 mm** above the powder plane (were 35); the arm, its bracket, the motor and the slit don't move. Filled to 5 mm under the rim it holds **59 g**, and a 15 mm first-coupon build (500 layers) runs on one fill: 50 g dosed plus the ~3 g that stays in the V. One fill lasts 561 strokes (527 when a new lot's calibration comes out of the same fill). Model.
- As drawn (35 mm) it filled to 31 g and lasted 275 strokes: not a 15 mm build, nor a 10 mm one. Model.
- **The overflow lasts a 15 mm build without a stop:** 18 g (12.8 cm³) of its 25 g (72 %), at the bed's 0.5 packing. Empty the cup before each build: a new lot's calibration leaves 3.4 g in it. If the bed packed as loosely as 0.30 the build would send 25 g and fill it at layer 499 of 500. Model.
- **Powder per build: 50 g dosed** for 15 mm, 33 g for 10 mm: 2 layers' worth a stroke, the dose ftctl calibrates each lot to (`commission.dose_calibration`). The 45 g figure was `fast_track.py`'s 1.8× dose factor, which no control code uses. Of the 50 g, the coupons keep 14 g as metal, the bed keeps 18 g loose and the overflow takes 18 g. Model.
- The taller hopper's modes and the CAD checks: [`hopper_modes.md`](hopper_modes.md), [`hopper_rim_checks.md`](hopper_rim_checks.md).

## Inputs

| Input | Value | Tag | From |
|---|---|---|---|
| One 30 µm layer on the Ø39.8 plate at 0.5 packing | 0.0500 g | model | `commission.layer_mass_g` |
| Dose a stroke: 2 layers' worth | 0.100 g | source | `commission.dose_calibration` (target_layers) |
| The DEM's base lot at the 0.11 s pulse | 0.101 g (2.03 layers' worth; 0.0035 g of it during the stroke) | model | issue 413's run, `powder_slit_dem.dose_budget` |
| The first build's parts | 350 mm² of 1244 mm² (28 %) | source | `out/scan_program.json` (A, B, C 10 × 10; d, e 5 × 5) |
| Apparent / tapped density | 1.40 / 1.50 g/cm³ | source | Kraner et al. 2020, powder-deposit.md §2 |
| MK-08 sheet | 0.79 mm 304 | source | `fab/parts.py` SHEET_T |
| Freeboard in the hopper | 5 mm | estimate | open hopper, 1,000 mm/s², 13-29 g at the slit |
| Heel left in the V | everything under the bend line (z 6) | estimate | the lips are 24° off horizontal, flatter than the lot's ~42° heap |
| Overflow kept clear under the powder plane | 5 mm | estimate | |

## What the bed keeps and what goes to the overflow

Over loose powder a layer keeps 0.0500 g; over the parts, which melt to full density, it keeps twice that per mm². With 28 % of the plate melted a layer keeps **0.0641 g** (model; 0.0605-0.0677 g at 0.45-0.55 packing), and a 0.100 g dose sends **0.0359 g** a stroke to the overflow, not the 0.050 g that counting a bare layer gives.

## The hopper (MK-08) by rim height

| Rim above the powder plane (mm) | Outside envelope (cm³) | Inside to the brim (cm³ / g) | Filled to 5 mm under the rim (cm³ / g) | Heel (g) | Usable (g) | 0.100 g strokes |
|---|---|---|---|---|---|---|
| 35 | 29.3 | 25.9 / 36.3 | 21.8 / 30.6 | 3.1 | 27.5 | 275 |
| 50 | 43.1 | 38.2 / 53.5 | 34.1 / 47.8 | 3.1 | 44.7 | 447 |
| 55 | 47.7 | 42.3 / 59.2 | 38.2 / 53.5 | 3.1 | 50.4 | 504 |
| 60 | 52.3 | 46.4 / 65.0 | 42.3 / 59.2 | 3.1 | 56.1 | 561 |
| 65 | 56.9 | 50.5 / 70.7 | 46.4 / 65.0 | 3.1 | 61.9 | 618 |

All model, at 1.40 g/cm³ (tapped, 1.50 g/cm³: × 1.07). The 35 mm row is MK-08 as drawn until issue 492: its "~30 cm³" is the outside envelope.

## The overflow

| Part | Volume (cm³) | Tag |
|---|---|---|
| Slot through the well block, 7 × 44 × 40 mm | 12.3 | model (CAD) |
| Cup MK-16 under it, 7 × 47 × 21.7 mm inside | 7.1 | model (CAD) |
| Both, less the top 5 mm of the slot | 17.9 (25.1 g) | model |

## The overflow against the bed's packing

The 15 mm first-coupon build at the 0.100 g dose. 0.5 is the basis of `commission.layer_mass_g` and the configurations table (the lot's apparent density, 1.40 g/cm³, is 0.52 of solid). PR 474's DEM lays a single first layer at 0.15-0.21 (feed-piston/README.md §3.3); the bed packs closer as layers pile up, but no multilayer run has said how close (its 20-layer ORC job isn't started).

| Bed packing | A layer keeps (g) | To the overflow (g / cm³) | Overflow used | With a calibration's powder left in the cup | Fills at layer |
|---|---|---|---|---|---|
| 0.30 | 0.0497 | 25.2 / 18.0 | 100 % | 114 % | 499 |
| 0.40 | 0.0569 | 21.6 / 15.4 | 86 % | 100 % | - |
| 0.45 | 0.0605 | 19.8 / 14.1 | 79 % | 92 % | - |
| 0.50 | 0.0641 | 18.0 / 12.8 | 72 % | 85 % | - |
| 0.55 | 0.0677 | 16.2 / 11.6 | 64 % | 78 % | - |

All model, the packing an estimate.

## A new lot's calibration

`dose_calibration` (6 pulses × 3) takes about 1.4 g and `dose_spread_test` (20 cycles) about 2.0 g: **3.4 g** in 38 strokes (model: issue 388's parked doses by pulse, the base lot). It all lands in the overflow cup, which is weighed and emptied before the build.

## Builds

The 35 mm hopper fills to 30.6 g and the 60 mm one to 59.2 g (5 mm under the rim); the overflow takes 25.1 g.

| Hopper rim (mm) | Build | Layers | Dosed (g) | Stays in the bed (g) | To the overflow (g / cm³) | Overflow used | Fill needed, with the heel (g) | One fill lasts (layers) | One fill? |
|---|---|---|---|---|---|---|---|---|---|
| 35 | first coupons, 5 mm | 167 | 16.7 | 10.7 | 6.0 / 4.3 | 24 % | 19.8 | 275 | yes |
| 35 | first coupons, 5 mm, new lot (calibrated on this fill) | 167 | 16.7 | 10.7 | 6.0 / 4.3 | 24 % | 23.2 | 241 | yes |
| 35 | first coupons, 10 mm | 333 | 33.3 | 21.3 | 12.0 / 8.5 | 48 % | 36.4 | 275 | no |
| 35 | first coupons, 10 mm, new lot (calibrated on this fill) | 333 | 33.3 | 21.3 | 12.0 / 8.5 | 48 % | 39.8 | 241 | no |
| 35 | first coupons, 15 mm | 500 | 50.0 | 32.0 | 18.0 / 12.8 | 72 % | 53.1 | 275 | no |
| 35 | first coupons, 15 mm, new lot (calibrated on this fill) | 500 | 50.0 | 32.0 | 18.0 / 12.8 | 72 % | 56.5 | 241 | no |
| 35 | 15 mm, the dose 10 % high | 500 | 55.0 | 32.0 | 23.0 / 16.4 | 92 % | 58.1 | 250 | no |
| 35 | 15 mm, no parts (a bare plate) | 500 | 50.0 | 25.0 | 25.0 / 17.9 | 100 % | 53.1 | 275 | no |
| 35 | 15 mm, no parts, the dose 10 % high | 500 | 55.0 | 25.0 | 30.0 / 21.4 | 120 % | 58.1 | 250 | no |
| 60 | first coupons, 5 mm | 167 | 16.7 | 10.7 | 6.0 / 4.3 | 24 % | 19.8 | 561 | yes |
| 60 | first coupons, 5 mm, new lot (calibrated on this fill) | 167 | 16.7 | 10.7 | 6.0 / 4.3 | 24 % | 23.2 | 527 | yes |
| 60 | first coupons, 10 mm | 333 | 33.3 | 21.3 | 12.0 / 8.5 | 48 % | 36.4 | 561 | yes |
| 60 | first coupons, 10 mm, new lot (calibrated on this fill) | 333 | 33.3 | 21.3 | 12.0 / 8.5 | 48 % | 39.8 | 527 | yes |
| 60 | first coupons, 15 mm | 500 | 50.0 | 32.0 | 18.0 / 12.8 | 72 % | 53.1 | 561 | yes |
| 60 | first coupons, 15 mm, new lot (calibrated on this fill) | 500 | 50.0 | 32.0 | 18.0 / 12.8 | 72 % | 56.5 | 527 | yes |
| 60 | 15 mm, the dose 10 % high | 500 | 55.0 | 32.0 | 23.0 / 16.4 | 92 % | 58.1 | 510 | yes |
| 60 | 15 mm, no parts (a bare plate) | 500 | 50.0 | 25.0 | 25.0 / 17.9 | 100 % | 53.1 | 561 | yes |
| 60 | 15 mm, no parts, the dose 10 % high | 500 | 55.0 | 25.0 | 30.0 / 21.4 | 120 % | 58.1 | 510 | yes |

## Chapter 7's numbers, checked

| Chapter 7 | This model | Why they differ |
|---|---|---|
| Hopper ~30 cm³, ~42 g | 25.9 cm³ inside to the brim (36.3 g); 27.5 g usable | 30 cm³ is the outside envelope (29.3 cm³); the walls, a fill short of the brim and the heel in the V take the rest |
| The build needs 45-50 g | 50.0 g dosed in 500 strokes | 45 g is `fast_track.py`'s 1.8× sizing; the control doses 2.0× |
| ~25 g of excess, ~18 cm³ | 18.0 g, 12.8 cm³ | the parts melt to full density and keep 28 % of the plate at twice a bare layer's powder |
| a 12 cm³ overflow slot | 19.5 cm³ (slot 12.3 + cup 7.1) | the cup MK-16 under the slot holds powder too |
