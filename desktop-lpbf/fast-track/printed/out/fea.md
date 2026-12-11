# FEA for the printing study: tables

From `fea.json`, written 2026-12-11 03:21 UTC by [`../fea_printed.py`](../fea_printed.py) (CalculiX 2.21, C3D10). Inputs are in [`ccx/`](ccx/). Material values and their sources: [`../materials.py`](../materials.py). What the numbers mean for each part: [`../README.md`](../README.md).

## Scattered 1070 nm light on the T3 recoater arm and bracket (parked beside the bed)

Steady state, box air 39 °C, h 10 W/m²K, ε 0.9, foot held at 37 °C. Lambertian sources over the three blanks, time-averaged at the duty shown; plus a 600 W/m² multi-bounce floor. No shadowing: an upper bound.

| Material | α (1070 nm) | A (bed) | duty | reflected (W) | flux mean (W/m²) | flux max (W/m²) | arm mean (°C) | arm max (°C) | bracket mean (°C) | bracket max (°C) | HDT 0.45 MPa (°C) | Tg (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | 0.15 | 0.3 | 0.83 | 280 | 985 | 4,176 | 45.2 | 46.7 | 39.7 | 43.0 | - | - |
| 6061-T6 | 0.15 | 0.6 | 0.61 | 160 | 572 | 1,917 | 43.9 | 45.4 | 39.1 | 41.9 | - | - |
| PA6-CF (FDM) | 0.90 | 0.3 | 0.83 | 280 | 985 | 4,176 | 100.0 | 135.7 | 75.8 | 122.4 | 186 | 68 |
| PA6-CF (FDM) | 0.90 | 0.6 | 0.61 | 160 | 572 | 1,917 | 76.5 | 91.3 | 61.1 | 84.3 | 186 | 68 |
| PPA-CF (FDM) | 0.90 | 0.3 | 0.83 | 280 | 985 | 4,176 | 99.6 | 133.2 | 75.6 | 121.0 | 227 | 85 |
| PPA-CF (FDM) | 0.90 | 0.6 | 0.61 | 160 | 572 | 1,917 | 76.3 | 90.2 | 61.0 | 83.7 | 227 | 85 |
| PPS-CF (FDM) | 0.90 | 0.3 | 0.83 | 280 | 985 | 4,176 | 99.6 | 133.2 | 75.6 | 121.0 | 264 | 100 |
| PPS-CF (FDM) | 0.90 | 0.6 | 0.61 | 160 | 572 | 1,917 | 76.3 | 90.2 | 61.0 | 83.7 | 264 | 100 |
| PC (FDM) | 0.25 | 0.3 | 0.83 | 280 | 985 | 4,176 | 62.7 | 73.6 | 49.7 | 65.1 | 112 | 145 |
| PC (FDM) | 0.25 | 0.6 | 0.61 | 160 | 572 | 1,917 | 55.1 | 68.9 | 45.1 | 52.6 | 112 | 145 |
| ULTEM 9085 (FDM) | 0.40 | 0.3 | 0.83 | 280 | 985 | 4,176 | 72.1 | 91.4 | 56.4 | 81.3 | 178 | 177 |
| ULTEM 9085 (FDM) | 0.40 | 0.6 | 0.61 | 160 | 572 | 1,917 | 60.1 | 70.3 | 49.1 | 61.1 | 178 | 177 |
| PA12 (MJF) | 0.90 | 0.3 | 0.83 | 280 | 985 | 4,176 | 100.4 | 138.5 | 76.0 | 123.9 | 175 | 55 |
| PA12 (MJF) | 0.90 | 0.6 | 0.61 | 160 | 572 | 1,917 | 76.6 | 92.6 | 61.3 | 85.1 | 175 | 55 |
| Rigid 10K (SLA) | 0.30 | 0.3 | 0.83 | 280 | 985 | 4,176 | 65.9 | 76.4 | 51.7 | 68.7 | 218 | - |
| Rigid 10K (SLA) | 0.30 | 0.6 | 0.61 | 160 | 572 | 1,917 | 57.2 | 69.0 | 46.3 | 54.6 | 218 | - |

## Recoater: T3 hopper arm (MK-28d) + carriage bracket (MK-28e)

Foot fixed on the X-LSM150B carriage; the hopper a stiff block carrying 0.132 kg empty + 0.190 kg of powder. Printed grades orthotropic (arm built flat, bracket on its side), modulus at the arm's mean temperature from the scatter case (40 °C at least). Blade numbers are the mean over the blade's nodes. Creep: the static sag x (1/creep factor - 1) (estimate; see materials.py). The last column is the blade's vertical give for 1 N of drag, as a ratio to 6061.

| Material | T (°C) | E in plane at T (MPa) | sag, full hopper (µm) | rise as the powder runs out (µm) | creep in 10 h (µm) | drag: x (µm/N) | drag: z (µm/N) | lift: z (µm/N) | f1 (Hz) | f2 (Hz) | drag z vs 6061 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | 45.2 | 68,249 | -32.4 | 18.8 | 0.0 | 15.0 | -1.51 | 10.2 | 78 | 96 | 1x |
| PA6-CF (FDM) | 100.0 | 1,949 | -1,207.5 | 708.2 | -650.2 | 748.4 | -65.22 | 384.6 | 13 | 13 | 43x |
| PPA-CF (FDM) | 99.6 | 5,357 | -460.3 | 269.7 | -153.4 | 324.6 | -26.94 | 146.8 | 19 | 21 | 18x |
| PPS-CF (FDM) | 99.6 | 4,991 | -498.5 | 292.1 | -124.6 | 359.5 | -29.58 | 159.1 | 18 | 20 | 20x |
| PC (FDM) | 62.7 | 1,995 | -1,131.3 | 663.2 | -199.6 | 615.7 | -56.94 | 359.5 | 13 | 14 | 38x |
| ULTEM 9085 (FDM) | 72.1 | 2,411 | -905.9 | 530.9 | -100.7 | 430.2 | -42.04 | 287.2 | 15 | 18 | 28x |
| PA12 (MJF) | 100.4 | 653 | -3,306.8 | 1,940.5 | -2,204.5 | 1,589.4 | -156.67 | 1,050.2 | 8 | 9 | 104x |
| Rigid 10K (SLA) | 65.9 | 8,205 | -266.8 | 156.0 | -89.0 | 119.5 | -11.76 | 84.3 | 27 | 34 | 8x |

## T3 slot nozzle body (MK-27a) on its 2 mm PEEK base plate, bounding case

Block top 197 °C through a 2,000 W/m²K contact; argon inside at 25 → 36 °C with h 40 W/m²K; outer faces h 10 W/m²K to 39 °C; the exit face radiates to 200 °C over its whole view, the rest to 39 °C (ε 0.9); scattered light as the scatter case (duty 0.83). Upper bound on the exit face.

| Material | A (bed) | h argon side (W/m²K) | α | body mean (°C) | body max (°C) | lowest 2 mm, mean (°C) | exit face max (°C) | HDT 0.45 MPa (°C) | Tg (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | 0.3 | 40 | 0.15 | 81.6 | 83.1 | 81.9 | 83.1 | - | - |
| 6061-T6 | 0.6 | 40 | 0.15 | 80.5 | 82.1 | 80.9 | 82.1 | - | - |
| AlSi10Mg (DMLS, stress relieved) | 0.3 | 40 | 0.30 | 85.1 | 86.9 | 85.5 | 86.9 | - | - |
| AlSi10Mg (DMLS, stress relieved) | 0.6 | 40 | 0.30 | 82.9 | 84.8 | 83.3 | 84.8 | - | - |
| ULTEM 1010 (FDM) | 0.3 | 40 | 0.40 | 74.1 | 164.7 | 103.4 | 164.7 | 217 | 209 |
| ULTEM 1010 (FDM) | 0.6 | 40 | 0.40 | 71.2 | 160.6 | 103.1 | 160.6 | 217 | 209 |
| PEKK (FDM, Antero 800NA) | 0.3 | 40 | 0.40 | 75.7 | 159.2 | 104.1 | 159.2 | 158 | 156 |
| PEKK (FDM, Antero 800NA) | 0.6 | 40 | 0.40 | 72.7 | 157.0 | 103.7 | 157.0 | 158 | 156 |
| PPS-CF (FDM) | 0.3 | 40 | 0.90 | 88.7 | 222.1 | 107.1 | 222.1 | 264 | 100 |
| PPS-CF (FDM) | 0.6 | 40 | 0.90 | 82.6 | 165.3 | 106.0 | 165.3 | 264 | 100 |
| Rigid 10K (SLA) | 0.3 | 40 | 0.30 | 75.2 | 152.1 | 103.9 | 152.1 | 218 | - |
| Rigid 10K (SLA) | 0.6 | 40 | 0.30 | 72.9 | 150.4 | 103.5 | 150.4 | 218 | - |

## T3 slot nozzle body, near the thermal FE's conditions

As above, but h 120 W/m²K on the argon side (86 L/min through 30 Ø1.5 holes: Re ~3,000, Nu ~15) and the exit face's sink weighted by view factor (127 °C). The 'no laser' rows set it against thermal_t3.md's 46 °C for the 6061 body as drawn (argon on).

| Material | A (bed) | h argon side (W/m²K) | α | body mean (°C) | body max (°C) | lowest 2 mm, mean (°C) | exit face max (°C) | HDT 0.45 MPa (°C) | Tg (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | no laser | 40 | 0.15 | 75.8 | 77.4 | 76.2 | 77.3 | - | - |
| 6061-T6 | no laser | 120 | 0.15 | 50.3 | 52.4 | 50.7 | 52.2 | - | - |
| 6061-T6 | 0.3 | 120 | 0.15 | 52.1 | 54.1 | 52.5 | 54.0 | - | - |
| AlSi10Mg (DMLS, stress relieved) | 0.3 | 120 | 0.30 | 53.9 | 56.2 | 54.4 | 56.2 | - | - |
| ULTEM 1010 (FDM) | 0.3 | 120 | 0.40 | 53.0 | 146.9 | 73.8 | 143.7 | 217 | 209 |
| PEKK (FDM, Antero 800NA) | 0.3 | 120 | 0.40 | 53.4 | 141.2 | 74.1 | 139.2 | 158 | 156 |
| PPS-CF (FDM) | 0.3 | 120 | 0.90 | 61.0 | 186.7 | 75.3 | 186.7 | 264 | 100 |
| Rigid 10K (SLA) | 0.3 | 120 | 0.30 | 52.3 | 133.1 | 73.9 | 131.3 | 218 | - |

## Piston stage: bracket plate (MK-15a) + riser (MK-15b)

Plate held on 12 mm discs round its four M6 (bonded, no bolt preload modeled), 10 N down on the riser's top, room temperature. Both pieces in the material shown.

| Material | riser top, 10 N (µm) | stiffness (N/µm) | softer than 6061 |
|---|---:|---:|---:|
| 6061-T6 | -0.815 | 12.3 | 1.0x |
| PPA-CF (FDM) | -6.137 | 1.6 | 7.5x |
| PA6-CF (FDM) | -15.532 | 0.6 | 19.1x |
| PC (FDM) | -28.658 | 0.3 | 35.2x |
| PA12 (MJF) | -32.953 | 0.3 | 40.4x |
