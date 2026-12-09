# Tensile specimens on the candidate plates

Written by `analysis/tensile/plates.py` (issue #338).

Blanks carry 1 mm of stock a side (1.5 mm on the flat bar's width), 2 mm on each end, and a 3 mm base for the cut off the plate; they sit 3 mm in from the plate's edge and 2 mm apart, inside the scan's reach, and on FT-1 15 mm or more from the lens axis. Powder: {G_PER_CM3_BED:.2f} g dosed per cm³ of bed (AlSi10Mg, 50 % packing, 1.8 dose factor). Time: 1.1 m/s and 182 µm hatch on the full machine, 1.25 m/s and 100 µm on FT-1 (no heat dwell counted), 30 µm layers, 8 s recoat a layer.

## Specimens and blanks

| Specimen | Net L × grip × T (mm) | Blank (mm) | Flat: footprint, height | On edge | Upright: footprint, height |
|---|---|---|---|---|---|
| E8 sub-size flat, T 6 | 100 × 10 × 6.0 | 104 × 13 × 8 | 104 × 13, 11 | 104 × 8, 16 | 13 × 8, 107 |
| E8 sub-size flat, T 3 | 100 × 10 × 3.0 | 104 × 13 × 5 | 104 × 13, 8 | 104 × 5, 16 | 13 × 5, 107 |
| E8M round, D 6 (G 30) | 72 × 10 × Ø | 76 × 12 × 12 | 76 × 12, 15 | 76 × 12, 15 | 12 × 12, 79 |
| E8M round, D 4 (G 20) | 54 × 8 × Ø | 58 × 10 × 10 | 58 × 10, 13 | 58 × 10, 13 | 10 × 10, 61 |
| E8M round, D 2.5 (G 12.5) | 40 × 6 × Ø | 44 × 8 × 8 | 44 × 8, 11 | 44 × 8, 11 | 8 × 8, 47 |

## What fits

| Plate | Area (cm²) | Stroke (mm) | Flat sub-size bars | powder, time | Upright sub-size bars | powder, time | Ø6 rounds flat / upright | Ø4 rounds flat / upright |
|---|---|---|---|---|---|---|---|---|
| Full: L75 today | 45 | 40 | 0 | – | 6 (needs 107 mm of stroke) | 1165 g, 11.2 h | 0 / 4 | 0 / 6 |
| Full A: Ø120 round module | 112 | 40 | 3 | 298 g, 2.9 h | 42 (needs 107 mm of stroke) | 2899 g, 29.7 h | 6 / 30 | 8 / 42 |
| Full B: 112 x 34 rectangular module | 38 | 40 | 2 | 101 g, 2.2 h | 21 (needs 107 mm of stroke) | 983 g, 18.9 h | 2 / 14 | 2 / 18 |
| Full C: L75, 110 mm stroke | 45 | 110 | 0 | – | 6 | 1165 g, 11.2 h | 0 / 4 | 0 / 6 |
| FT-1: Ø40 today | 13 | 15 | 0 | – | 4 (needs 107 mm of stroke) | 324 g, 11.4 h | 0 / 2 | 0 / 4 |
| FT-1 A: Ø125 round plate | 123 | 15 | 2 | 326 g, 3.0 h | 40 (needs 107 mm of stroke) | 3167 g, 41.1 h | 4 / 32 | 6 / 40 |
| FT-1 B: 112 x 34 rectangular plate | 38 | 15 | 2 | 101 g, 3.0 h | 21 (needs 107 mm of stroke) | 983 g, 25.4 h | 2 / 14 | 2 / 18 |
| FT-1 C: Ø40, 110 mm stroke | 13 | 110 | 0 | – | 4 | 324 g, 11.4 h | 0 / 2 | 0 / 4 |
