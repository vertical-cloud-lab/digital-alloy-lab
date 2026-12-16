# Dose chamber on FT-1: where it fits, how deep, and the layer time (issue 422)

Written by `layout_time.py`. Lengths in mm along the stroke (x) unless stated.

## Longest chamber each stage allows

Stroke = cord end (1.5 mm into the overflow slot) to 1.5 mm behind the chamber's back lip; land 4.0 mm between the plate and the front lip; the cord re-clamped on the carriage as needed.

| Bed | Stage | Travel | Longest chamber |
|---|---|---:|---:|
| t3 | X-LSM150B (FT-1) | 152.4 | 31.4 |
| t3 | X-LSM200B (option) | 203.2 | 82.2 |
| d40 | X-LSM150B (FT-1) | 152.4 | 103.4 |
| d40 | X-LSM100B (FT-1V) | 101.6 | 52.6 |
| d40 | X-LSM200B (option) | 203.2 | 154.2 |

## Chamber depth and dose for each build

Depth = the build's dose volume over the chamber's area, plus 5 mm for the first fill's levelling. Solid ratio = what a dose supplies over what a steady-state layer takes (parts at full density, loose powder at 0.5). Chamber packing: loose 0.52, tapped 0.56 (Kraner 2020's apparent and tapped densities).

| Bed | Chamber (x by y) | Build | DF | Fill | Step a layer (mm) | Depth (mm) | Powder (g) | g a layer, dosed / needed | Solid ratio | DF for ratio 1 |
|---|---|---|---:|---|---:|---:|---:|---|---:|---:|
| t3 | 30 x 52 | three tensile bars (11 mm, 366 layers) | 1.5 | loose | 0.164 | 65 | 131 | 0.357 / 0.392 | 0.91 | 1.65 |
| t3 | 30 x 52 | three tensile bars (11 mm, 366 layers) | 2 | loose | 0.219 | 85 | 174 | 0.476 / 0.392 | 1.21 | 1.65 |
| t3 | 30 x 52 | three tensile bars (11 mm, 366 layers) | 2 | tapped | 0.219 | 85 | 188 | 0.512 / 0.392 | 1.31 | 1.53 |
| t3 | 30 x 52 | three tensile bars (11 mm, 366 layers) | 2.5 | loose | 0.274 | 105 | 218 | 0.595 / 0.392 | 1.52 | 1.65 |
| t3 | 50 x 52 | three tensile bars (11 mm, 366 layers) | 1.5 | loose | 0.099 | 41 | 131 | 0.357 / 0.392 | 0.91 | 1.65 |
| t3 | 50 x 52 | three tensile bars (11 mm, 366 layers) | 2 | loose | 0.131 | 53 | 174 | 0.476 / 0.392 | 1.21 | 1.65 |
| t3 | 50 x 52 | three tensile bars (11 mm, 366 layers) | 2 | tapped | 0.131 | 53 | 188 | 0.512 / 0.392 | 1.31 | 1.53 |
| t3 | 50 x 52 | three tensile bars (11 mm, 366 layers) | 2.5 | loose | 0.164 | 65 | 218 | 0.595 / 0.392 | 1.52 | 1.65 |
| t3 | 80 x 52 | three tensile bars (11 mm, 366 layers) | 1.5 | loose | 0.062 | 28 | 131 | 0.357 / 0.392 | 0.91 | 1.65 |
| t3 | 80 x 52 | three tensile bars (11 mm, 366 layers) | 2 | loose | 0.082 | 35 | 174 | 0.476 / 0.392 | 1.21 | 1.65 |
| t3 | 80 x 52 | three tensile bars (11 mm, 366 layers) | 2 | tapped | 0.082 | 35 | 188 | 0.512 / 0.392 | 1.31 | 1.53 |
| t3 | 80 x 52 | three tensile bars (11 mm, 366 layers) | 2.5 | loose | 0.103 | 43 | 218 | 0.595 / 0.392 | 1.52 | 1.65 |
| d40 | 30 x 42 | first coupons (10 mm, 333 layers) | 1.5 | loose | 0.044 | 20 | 26 | 0.078 / 0.063 | 1.24 | 1.21 |
| d40 | 30 x 42 | first coupons (10 mm, 333 layers) | 2 | loose | 0.059 | 25 | 35 | 0.104 / 0.063 | 1.65 | 1.21 |
| d40 | 30 x 42 | first coupons (10 mm, 333 layers) | 2 | tapped | 0.059 | 25 | 37 | 0.112 / 0.063 | 1.78 | 1.13 |
| d40 | 30 x 42 | first coupons (10 mm, 333 layers) | 2.5 | loose | 0.074 | 30 | 43 | 0.130 / 0.063 | 2.06 | 1.21 |
| d40 | 30 x 42 | a 15 mm build (500 layers, the bed piston's limit) | 1.5 | loose | 0.044 | 27 | 39 | 0.078 / 0.062 | 1.26 | 1.19 |
| d40 | 30 x 42 | a 15 mm build (500 layers, the bed piston's limit) | 2 | loose | 0.059 | 35 | 52 | 0.104 / 0.062 | 1.68 | 1.19 |
| d40 | 30 x 42 | a 15 mm build (500 layers, the bed piston's limit) | 2 | tapped | 0.059 | 35 | 56 | 0.112 / 0.062 | 1.80 | 1.11 |
| d40 | 30 x 42 | a 15 mm build (500 layers, the bed piston's limit) | 2.5 | loose | 0.074 | 42 | 65 | 0.130 / 0.062 | 2.09 | 1.19 |

## Recoat a layer (s): today's hopper against the dose chamber

| Bed | Chamber (mm) | Stroke today / piston (mm) | Return | Plate step | Dose: hopper / piston step | Spread | Host | Recoat today | Recoat piston |
|---|---:|---|---:|---:|---|---:|---:|---:|---:|
| t3 | 30 | 140.5 / 151.0 | 1.45 / 1.56 | 0.12 | 0.05 / 0.17 | 3.55 / 3.81 | 0.50 | **5.68** | **6.04** |
| t3 | 50 | 140.5 / 171.0 | 1.45 / 1.75 | 0.12 | 0.05 / 0.15 | 3.55 / 4.32 | 0.50 | **5.68** | **6.71** |
| d40 | 30 | 66.6 / 79.0 | 0.74 / 0.86 | 0.12 | 0.35 / 0.13 | 1.70 / 2.02 | 0.50 | **3.42** | **3.51** |

The plate step and the piston's step run together after the return (two axes; the piston may rise only once the cord is back behind the chamber), as ftctl steps the plate today and as mujoco/sequence.py plays it; each includes the 0.10 s settle.

## Per build (h), PR 425's scan list, 300 W laser's set and heat limits

| Build | Alloy | Plate heat | A | Layer today / piston (s) | Build today / piston (h) | Piston minus today (min) |
|---|---|---|---:|---|---|---:|
| t3 | AlSi10Mg | block at set point | 0.30 | 54.9 / 54.9 | 5.58 / 5.58 | +0.0 |
| t3 | AlSi10Mg | block at set point | 0.45 | 82.3 / 82.3 | 8.37 / 8.37 | +0.0 |
| t3 | AlSi10Mg | block at set point | 0.60 | 109.8 / 109.8 | 11.16 / 11.16 | +0.0 |
| t3 | AlSi10Mg | block 20 K low | 0.30 | 39.6 / 40.0 | 4.03 / 4.06 | +2.2 |
| t3 | AlSi10Mg | block 20 K low | 0.45 | 45.9 / 45.9 | 4.66 / 4.66 | +0.0 |
| t3 | AlSi10Mg | block 20 K low | 0.60 | 61.1 / 61.1 | 6.22 / 6.22 | +0.0 |
| t3 | AlSi10Mg | block unheated | 0.30 | 39.6 / 40.0 | 4.03 / 4.06 | +2.2 |
| t3 | AlSi10Mg | block unheated | 0.45 | 39.6 / 40.0 | 4.03 / 4.06 | +2.2 |
| t3 | AlSi10Mg | block unheated | 0.60 | 41.1 / 41.1 | 4.18 / 4.18 | +0.0 |
| t3 | 316L | block at set point | 0.30 | 87.4 / 87.4 | 8.89 / 8.89 | +0.0 |
| t3 | 316L | block at set point | 0.45 | 131.1 / 131.1 | 13.33 / 13.33 | +0.0 |
| t3 | 316L | block at set point | 0.60 | 174.8 / 174.8 | 17.77 / 17.77 | +0.0 |
| t3 | 316L | block 20 K low | 0.30 | 52.9 / 53.2 | 5.38 / 5.41 | +2.2 |
| t3 | 316L | block 20 K low | 0.45 | 73.0 / 73.0 | 7.42 / 7.42 | +0.0 |
| t3 | 316L | block 20 K low | 0.60 | 97.4 / 97.4 | 9.90 / 9.90 | +0.0 |
| t3 | 316L | block unheated | 0.30 | 52.9 / 53.2 | 5.38 / 5.41 | +2.2 |
| t3 | 316L | block unheated | 0.45 | 52.9 / 53.2 | 5.38 / 5.41 | +2.2 |
| t3 | 316L | block unheated | 0.60 | 65.4 / 65.4 | 6.65 / 6.65 | +0.0 |
| d40 | AlSi10Mg | block at set point | 0.30 | 15.4 / 15.4 | 1.43 / 1.43 | +0.0 |
| d40 | AlSi10Mg | block at set point | 0.45 | 23.2 / 23.2 | 2.14 / 2.14 | +0.0 |
| d40 | AlSi10Mg | block at set point | 0.60 | 30.9 / 30.9 | 2.86 / 2.86 | +0.0 |
| d40 | AlSi10Mg | block 20 K low | 0.30 | 8.4 / 8.4 | 0.78 / 0.78 | +0.0 |
| d40 | AlSi10Mg | block 20 K low | 0.45 | 12.6 / 12.6 | 1.17 / 1.17 | +0.0 |
| d40 | AlSi10Mg | block 20 K low | 0.60 | 16.8 / 16.8 | 1.56 / 1.56 | +0.0 |
| d40 | AlSi10Mg | block unheated | 0.30 | 6.8 / 6.9 | 0.63 / 0.64 | +0.5 |
| d40 | AlSi10Mg | block unheated | 0.45 | 8.1 / 8.1 | 0.75 / 0.75 | +0.0 |
| d40 | AlSi10Mg | block unheated | 0.60 | 10.8 / 10.8 | 1.00 / 1.00 | +0.0 |
| d40 | 316L | block at set point | 0.30 | 24.6 / 24.6 | 2.27 / 2.27 | +0.0 |
| d40 | 316L | block at set point | 0.45 | 36.9 / 36.9 | 3.41 / 3.41 | +0.0 |
| d40 | 316L | block at set point | 0.60 | 49.2 / 49.2 | 4.55 / 4.55 | +0.0 |
| d40 | 316L | block 20 K low | 0.30 | 13.4 / 13.4 | 1.24 / 1.24 | +0.0 |
| d40 | 316L | block 20 K low | 0.45 | 20.1 / 20.1 | 1.86 / 1.86 | +0.0 |
| d40 | 316L | block 20 K low | 0.60 | 26.8 / 26.8 | 2.48 / 2.48 | +0.0 |
| d40 | 316L | block unheated | 0.30 | 8.6 / 8.6 | 0.79 / 0.79 | +0.0 |
| d40 | 316L | block unheated | 0.45 | 12.9 / 12.9 | 1.19 / 1.19 | +0.0 |
| d40 | 316L | block unheated | 0.60 | 17.2 / 17.2 | 1.59 / 1.59 | +0.0 |
