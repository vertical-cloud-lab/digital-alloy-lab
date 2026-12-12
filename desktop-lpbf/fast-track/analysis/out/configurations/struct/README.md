# Structure: gantry and head mount, by configuration (CalculiX 2.21)

Part of the configuration comparison of PR 294 (2026-12-11). Scripts: [`struct_cfg.py`](../../../configurations/struct_cfg.py) runs the cases, [`struct_report.py`](../../../configurations/struct_report.py) writes this folder and `plots/struct-*.png`, and [`columns_struct.py`](../../../configurations/columns_struct.py) picks the columns of `configurations.csv`.

## What it shows

- **Machined against flat-stacked head mount:** on the frame as drawn with bolted joints, the first natural frequency is 48.7 Hz with the machined mount and 48.6 Hz with the flat-stacked one (-0.1 Hz); on the frame with two more diagonals and stiff feet, 62.0 Hz machined and 61.9 Hz flat. The flat redesign costs no stiffness that matters.
- **PR 364's gusset fix** (two gussets cut back to clear the input stack) changes the first natural frequency by +0.11 Hz on the machined mount and +0.16 Hz on the flat one against three full triangular gussets: it costs nothing measurable. With no gussets at all the machined mount gives 48.9 Hz, so for the first mode the gussets add mass, not stiffness (stresses in the mount were not checked here).
- **Bolted joints decide whether the frame passes the 60 Hz floor:** on the frame as drawn the first natural frequency runs from 43.7 Hz (soft joints) through 48.7 Hz (middle) to 64.5 Hz (rigid joints). With bolted joints it stays under 60 Hz. Two more diagonals with stiff brace ends and thick foot plates give 62.0 Hz, over the floor. These match the repo's earlier results (struct-joints.json, before PR 364) within 0.40 Hz.
- **Gravity:** the lens drops 10.5 µm and the spot at the bed moves 9.1 µm sideways (frame as drawn, bolted, machined). Both are fixed offsets that focusing and the scan calibration remove.
- **Spot shift per laser:** each newton of pull on the fiber moves the spot 0.71 µm in the worst direction. With the pulls assumed per head-load class, light 1.4 µm (2 N), medium 3.6 µm (5 N), heavy 7.1 µm (10 N). The added collimator mass lowers the first natural frequency to 47.5 Hz (light, 0.64 kg), 46.9 Hz (medium, 1 kg), 45.2 Hz (heavy, 2 kg) on the frame as drawn and 60.6 Hz, 59.9 Hz, 57.9 Hz with two more diagonals and stiff feet (only the light class stays over 60 Hz).
- **All of the head's parts:** the numbers above carry the scan head and lens (7.14 kg), as the repo's earlier FEA did. With everything MK-09 really carries (10.37 kg, from cad/vendor/laser-optics/FIDELITY.md, section 'What the head plate carries': hurrySCAN 5.8 kg, LINOS lens 1.34 kg, the head's input stack 1.82 kg, the collimator in MK-22b 0.64 kg, the lens collar and its switch 0.53 kg, the MON4 photodiode branch 0.24 kg; center of gravity 55.9 mm toward the plate, 5.2 mm forward, 8.0 mm lower) the first natural frequency drops to 43.1 Hz on the frame as drawn and 55.4 Hz with two more diagonals and stiff feet, so neither reaches the 60 Hz minimum with the full head. With stiffer joints and the full head: g4b, every joint at the stiff end (10 kN m/rad, 50 kN/mm), feet fixed: 59.96 Hz; g4b, brace ends stiffened, feet fixed: 61.49 Hz; g4b, rigid joints: 74.71 Hz; g3, stiff-end joints: 48.48 Hz; g3, rigid joints: 57.66 Hz. So with the full head, the only bolted frame here over 60 Hz is g4b with its brace ends stiffened to 100 kN m/rad and its feet held as if fixed to a rigid bench (61.5 Hz); on thick foot plates it is 55.4 Hz, and with every joint at the single-bracket stiff end it sits at the line.
- **Which lasers' loads matter:** the heavy class (L1p1, L1p8, L1p7, L1p2, L1p3, L1p4, L1p5, L1p6, L1v8, L1v9: a QBH collimator and armored cable) gives the largest shift and the lowest frequency; the light class (L1, L1b, L1d, L1j, L1v1, L1v2, L1v3: an affixed collimator) the smallest. The fiber must be held off the head (a riser or strain relief on the frame), since its pull, not gravity, moves the spot during a build.
- **Slot-and-nut joints of the flat mount:** on a like-for-like model (the same split mesh, only the slot springs changed from rigid to loose, 1 kN m/rad and 10 kN/mm), they cost 0.003 Hz and 0.08 µm of lens drop (0.003 Hz and 0.06 µm with two more diagonals). They are not in the load path that sets the first mode.

## Tables (written by `struct_report.py` from the finished cases)

### Modes 1 / 2 / 3 and the head under gravity, 12 mm mesh

| Configuration | Frame and joints | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm | Spot shift per N of fiber pull: along / across, µm/N |
|---|---|---|---:|---:|---:|---|
| `FT-1-machined` | g3, bolted (middle), feet fixed | 48.7 / 69.0 / 128.7 | 10.5 | 24 | 9.1 | 0.440 / 0.712 |
| `FT-1-machined` | g4b, bolted, stiff brace ends, thick foot plates | 62.0 / 70.7 / 130.5 | 7.8 | 18 | 5.0 | 0.285 / 0.401 |
| `FT-1-machined-fullgussets` | g3, bolted (middle), feet fixed | 48.6 / 68.8 / 128.7 | 10.6 | 24 | 9.2 | 0.440 / 0.712 |
| `FT-1-machined-fullgussets` | g4b, bolted, stiff brace ends, thick foot plates | 61.9 / 70.5 / 130.4 | 7.9 | 18 | 5.0 | 0.285 / 0.401 |
| `FT-1-flat` | g3, bolted (middle), feet fixed | 48.6 / 69.3 / 129.1 | 10.5 | 24 | 9.9 | 0.445 / 0.707 |
| `FT-1-flat` | g4b, bolted, stiff brace ends, thick foot plates | 61.9 / 71.0 / 130.8 | 7.8 | 18 | 4.8 | 0.288 / 0.394 |
| `FT-1-flat-fullgussets` | g3, bolted (middle), feet fixed | 48.5 / 69.0 / 129.0 | 10.6 | 25 | 10.1 | 0.445 / 0.707 |
| `FT-1-flat-fullgussets` | g4b, bolted, stiff brace ends, thick foot plates | 61.7 / 70.7 / 130.7 | 7.9 | 18 | 4.9 | 0.288 / 0.394 |

### g3 as drawn (`FT-1-machined`): the joint-stiffness range, 12 mm mesh

| Joints | Modes 1 / 2 / 3, Hz |
|---|---|
| rigid springs (the joint model's stiff end), feet fixed | 64.5 / 105.0 / 174.8 |
| single brackets, stiff end (10 kN m/rad, 50 kN/mm), feet fixed | 54.7 / 79.4 / 146.9 |
| single brackets, middle (3 kN m/rad, 20 kN/mm), feet fixed | 48.7 / 69.0 / 128.7 |
| single brackets, soft end (1 kN m/rad, 10 kN/mm), feet fixed | 43.7 / 60.7 / 112.2 |
| middle, feet on thick plates (100 kN m/rad, 100 kN/mm) | 41.5 / 63.5 / 114.3 |
| middle, feet on bolted plates (30 kN m/rad, 50 kN/mm) | 34.7 / 58.5 / 102.2 |
| g4b: middle, brace ends stiffened (100 kN m/rad, 100 kN/mm), feet fixed | 70.5 / 77.6 / 147.4 |
| g4b: middle, brace ends stiffened, feet on thick plates | 62.0 / 70.7 / 130.5 |
| g4b: middle, brace ends stiffened, feet on bolted plates | 55.0 / 65.1 / 117.6 |

### Added mass at the collimator (mode 1, Hz) and the spot shift from its weight (µm)

| Frame and joints | Payload | +0 kg | +0.5 kg | +1 kg | +2 kg |
|---|---|---:|---:|---:|---:|
| g3 bolted | 7.14 kg (the FEA's head and lens) | 48.74 Hz (0.00 µm) | 47.81 Hz (2.16 µm) | 46.89 Hz (4.32 µm) | 45.19 Hz (8.64 µm) |
| g3 bolted | 10.37 kg (vendor-true, FIDELITY.md) | 43.12 Hz (11.89 µm) | 42.42 Hz (14.05 µm) | 41.75 Hz (16.21 µm) | 40.49 Hz (20.53 µm) |
| g4b bolted thick plates | 7.14 kg (the FEA's head and lens) | 62.01 Hz (0.00 µm) | 60.94 Hz (1.40 µm) | 59.90 Hz (2.79 µm) | 57.92 Hz (5.59 µm) |
| g4b bolted thick plates | 10.37 kg (vendor-true, FIDELITY.md) | 55.43 Hz (7.54 µm) | 54.58 Hz (8.93 µm) | 53.73 Hz (10.33 µm) | 52.09 Hz (13.12 µm) |

### Fiber pull at the collimator boot's end: spot shift, µm

| Frame and joints | Direction | 5 N | 10 N | 20 N |
|---|---|---:|---:|---:|
| g3 bolted | along beam axis | 2.20 | 4.40 | 8.81 |
| g3 bolted | across x | 3.56 | 7.12 | 14.24 |
| g3 bolted | across y | 2.40 | 4.81 | 9.61 |
| g4b bolted thick plates | along beam axis | 1.43 | 2.85 | 5.70 |
| g4b bolted thick plates | across x | 1.85 | 3.69 | 7.38 |
| g4b bolted thick plates | across y | 2.01 | 4.01 | 8.03 |

### T-nut-slot joints inside the flat mount (split model)

| Model | Per T-nut-slot joint | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm |
|---|---|---|---:|---:|---:|
| g3 bolted (middle), flat MK-09 split | rigid | 49.6 / 71.2 / 130.6 | 9.4 | 20 | 7.9 |
| g3 bolted (middle), flat MK-09 split | 100 kN m/rad, 100 kN/mm | 49.6 / 71.2 / 130.6 | 9.4 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 10 kN m/rad, 50 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 3 kN m/rad, 20 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 1 kN m/rad, 10 kN/mm | 49.6 / 71.2 / 130.6 | 9.5 | 20 | 8.0 |
| g3 bolted (middle), flat MK-09 split | 1 N m/rad, 10 N/mm (a probe, 1,000 times softer) | 49.5 / 53.1 / 71.0 | 9.5 | 20 | 8.0 |
| g4b bolted, thick plates, flat MK-09 split | rigid | 62.9 / 73.1 / 133.1 | 7.0 | 15 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 10 kN m/rad, 50 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 3 kN m/rad, 20 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |
| g4b bolted, thick plates, flat MK-09 split | 1 kN m/rad, 10 kN/mm | 62.9 / 73.1 / 133.1 | 7.0 | 16 | 4.7 |

### Mesh convergence

| Case | Element size, mm | Nodes | Modes 1 / 2 / 3, Hz | Lens sag, µm | Spot shift under gravity, µm | ccx time modal / static, s |
|---|---:|---:|---|---:|---:|---|
| g3 as drawn, bolted joints (middle) | 16 | 69759 | 48.63 / 68.86 / 128.10 | 10.67 | 9.39 | 16 / 75 |
| g3 as drawn, bolted joints (middle) | 12 | 97742 | 48.74 / 69.01 / 128.69 | 10.53 | 9.06 | 39 / 128 |
| g3 as drawn, bolted joints (middle) | 9 | 162269 | 49.68 / 69.66 / 128.93 | 10.18 | 9.77 | 64 / 193 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 16 | 69759 | 48.63 / 68.86 / 128.10 | 10.67 | 9.39 | 16 / 75 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 12 | 97742 | 48.74 / 69.01 / 128.69 | 10.53 | 9.06 | 39 / 128 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 9 | 162269 | 48.74 / 69.23 / 128.43 | 10.55 | 9.31 | 98 / 289 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | 7 | 264007 | 48.56 / 69.01 / 128.02 | 10.58 | 9.37 | 153 / 454 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | 16 | 68684 | 48.53 / 69.17 / 128.80 | 10.57 | 10.27 | 25 / 81 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | 12 | 96715 | 48.65 / 69.30 / 129.12 | 10.46 | 9.87 | 40 / 125 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | 9 | 159524 | 48.64 / 69.38 / 128.91 | 10.50 | 9.93 | 71 / 235 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | 16 | 83022 | 62.31 / 70.41 / 130.29 | 7.86 | 5.05 | 30 / 99 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | 12 | 111097 | 62.01 / 70.69 / 130.49 | 7.82 | 4.97 | 82 / 235 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | 9 | 179504 | 61.87 / 70.70 / 129.60 | 7.86 | 4.87 | 83 / 266 |
| g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | 16 | 69759 | 42.95 / 58.91 / 115.17 | 15.27 | 21.40 | 25 / n/a |
| g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | 12 | 97834 | 43.12 / 59.10 / 116.32 | 15.04 | 20.74 | 31 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | 16 | 83022 | 55.61 / 60.85 / 121.53 | 11.11 | 10.90 | 29 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | 12 | 111097 | 55.43 / 61.07 / 121.79 | 11.03 | 10.64 | 46 / n/a |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | 16 | 69966 | 48.49 / 68.62 / 127.96 | 10.75 | 9.58 | 25 / 81 |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | 12 | 98137 | 48.63 / 68.80 / 128.65 | 10.58 | 9.23 | 40 / 126 |
| g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | 16 | 83022 | 61.43 / 67.86 / 134.13 | n/a | n/a | 30 / n/a |
| g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | 12 | 111097 | 61.49 / 67.75 / 134.65 | n/a | n/a | 59 / n/a |
| g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | 9 | 179504 | 61.47 / 67.89 / 134.24 | n/a | n/a | 84 / n/a |
| g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out | 16 | 83022 | 59.85 / 68.11 / 134.92 | n/a | n/a | 36 / n/a |
| g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out | 12 | 111097 | 59.96 / 68.41 / 135.82 | n/a | n/a | 48 / n/a |
| g3 as drawn, soft joints, touches under 10 nodes left out | 16 | 69759 | 43.61 / 60.71 / 111.71 | 15.44 | 11.86 | 27 / 88 |
| g3 as drawn, soft joints, touches under 10 nodes left out | 12 | 97834 | 43.67 / 60.74 / 112.20 | 15.23 | 11.44 | 50 / 160 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | 16 | 69759 | 54.52 / 78.97 / 145.94 | 7.53 | 7.43 | 26 / 82 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | 12 | 97834 | 54.74 / 79.41 / 146.89 | 7.40 | 7.19 | 44 / 182 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | 16 | 69759 | 64.28 / 102.94 / 173.17 | 4.57 | 5.27 | 25 / 81 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | 12 | 97834 | 64.53 / 105.01 / 174.75 | 4.47 | 5.18 | 39 / 163 |
| g3 bolted (middle), collimator 0.5 kg added, touches under 10 nodes left out | 16 | 69759 | 47.66 / 66.94 / 125.56 | n/a | n/a | 26 / n/a |
| g3 bolted (middle), collimator 0.5 kg added, touches under 10 nodes left out | 12 | 97834 | 47.81 / 67.12 / 126.25 | n/a | n/a | 32 / n/a |
| g3 bolted (middle), collimator 1 kg added, touches under 10 nodes left out | 16 | 69759 | 46.74 / 65.14 / 123.34 | n/a | n/a | 26 / n/a |
| g3 bolted (middle), collimator 1 kg added, touches under 10 nodes left out | 12 | 97834 | 46.89 / 65.33 / 124.05 | n/a | n/a | 28 / n/a |
| g3 bolted (middle), collimator 2 kg added, touches under 10 nodes left out | 16 | 69759 | 45.02 / 61.88 / 119.15 | n/a | n/a | 26 / n/a |
| g3 bolted (middle), collimator 2 kg added, touches under 10 nodes left out | 12 | 97834 | 45.19 / 62.08 / 120.02 | n/a | n/a | 29 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 0.5 kg added, touches under 10 nodes left out | 16 | 83022 | 61.22 / 68.51 / 128.27 | n/a | n/a | 32 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 0.5 kg added, touches under 10 nodes left out | 12 | 111097 | 60.94 / 68.79 / 128.45 | n/a | n/a | 56 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 1 kg added, touches under 10 nodes left out | 16 | 83022 | 60.17 / 66.73 / 126.49 | n/a | n/a | 31 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 1 kg added, touches under 10 nodes left out | 12 | 111097 | 59.90 / 67.01 / 126.66 | n/a | n/a | 49 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 2 kg added, touches under 10 nodes left out | 16 | 83022 | 58.13 / 63.53 / 123.45 | n/a | n/a | 31 / n/a |
| g4b bolted (stiff brace ends, thick foot plates), collimator 2 kg added, touches under 10 nodes left out | 12 | 111097 | 57.92 / 63.77 / 123.62 | n/a | n/a | 47 / n/a |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | 16 | 68827 | 49.54 / 71.09 / 130.29 | 9.51 | 8.30 | 26 / 86 |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | 12 | 95854 | 49.65 / 71.17 / 130.60 | 9.39 | 7.89 | 36 / 120 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | 16 | 68827 | 49.54 / 71.07 / 130.27 | 9.59 | 8.44 | 26 / 96 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | 12 | 95854 | 49.64 / 71.16 / 130.57 | 9.48 | 8.04 | 30 / 92 |

| Case | Metric | From, mm | To, mm | Change, % |
|---|---|---:|---:|---:|
| g3 as drawn, bolted joints (middle) | f1_Hz | 16 | 12 | +0.24 |
| g3 as drawn, bolted joints (middle) | lens_sag_um | 16 | 12 | -1.32 |
| g3 as drawn, bolted joints (middle) | spot_gravity_um | 16 | 12 | -3.54 |
| g3 as drawn, bolted joints (middle) | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.24 |
| g3 as drawn, bolted joints (middle) | f1_Hz | 12 | 9 | +1.92 |
| g3 as drawn, bolted joints (middle) | lens_sag_um | 12 | 9 | -3.29 |
| g3 as drawn, bolted joints (middle) | spot_gravity_um | 12 | 9 | +7.82 |
| g3 as drawn, bolted joints (middle) | spot_shift_per_N_fiber_um_N | 12 | 9 | -6.25 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.24 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.32 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.54 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.24 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 12 | 9 | -0.01 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 12 | 9 | +0.22 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 12 | 9 | +2.71 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 12 | 9 | -1.31 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 9 | 7 | -0.38 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 9 | 7 | +0.26 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 9 | 7 | +0.71 |
| g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 9 | 7 | +0.91 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.23 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.08 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.97 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.27 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | f1_Hz | 12 | 9 | -0.02 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | lens_sag_um | 12 | 9 | +0.40 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | spot_gravity_um | 12 | 9 | +0.68 |
| flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 12 | 9 | -0.96 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | f1_Hz | 16 | 12 | -0.48 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | lens_sag_um | 16 | 12 | -0.52 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -1.67 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -1.96 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | f1_Hz | 12 | 9 | -0.23 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | lens_sag_um | 12 | 9 | +0.46 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | spot_gravity_um | 12 | 9 | -2.08 |
| g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 12 | 9 | -0.49 |
| g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.38 |
| g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.53 |
| g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.05 |
| g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | f1_Hz | 16 | 12 | -0.31 |
| g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | lens_sag_um | 16 | 12 | -0.73 |
| g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -2.40 |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.28 |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.58 |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.65 |
| g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.25 |
| g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.10 |
| g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | f1_Hz | 12 | 9 | -0.04 |
| g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.18 |
| g3 as drawn, soft joints, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.14 |
| g3 as drawn, soft joints, touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.36 |
| g3 as drawn, soft joints, touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.60 |
| g3 as drawn, soft joints, touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | +0.02 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.39 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | lens_sag_um | 16 | 12 | -1.72 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -3.16 |
| g3 as drawn, stiff-end joints, touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.48 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.40 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | lens_sag_um | 16 | 12 | -2.29 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | spot_gravity_um | 16 | 12 | -1.74 |
| g3 as drawn, rigid joints, touches under 10 nodes left out | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.63 |
| g3 bolted (middle), collimator 0.5 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.30 |
| g3 bolted (middle), collimator 1 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.32 |
| g3 bolted (middle), collimator 2 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | +0.36 |
| g4b bolted (stiff brace ends, thick foot plates), collimator 0.5 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | -0.46 |
| g4b bolted (stiff brace ends, thick foot plates), collimator 1 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | -0.44 |
| g4b bolted (stiff brace ends, thick foot plates), collimator 2 kg added, touches under 10 nodes left out | f1_Hz | 16 | 12 | -0.37 |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | f1_Hz | 16 | 12 | +0.21 |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | lens_sag_um | 16 | 12 | -1.21 |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | spot_gravity_um | 16 | 12 | -4.96 |
| g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.19 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | f1_Hz | 16 | 12 | +0.21 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | lens_sag_um | 16 | 12 | -1.15 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | spot_gravity_um | 16 | 12 | -4.78 |
| g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | spot_shift_per_N_fiber_um_N | 16 | 12 | -0.22 |

### The model before PR 364: the repo's numbers and this wrapper's re-run (12 mm mesh)

| Metric | Hz | Status |
|---|---:|---|
| gantry_f1_bonded | 61.91 | from repo |
| gantry_f1 | 48.76 | from repo |
| gantry_f1_g4b | 61.61 | from repo |

Written 2026-12-11 22:32 UTC; 82 cases; model commit bd13fb26.


## How the numbers are made

- **Model:** `cad/ft_model.py` of the working tree (commit bd13fb26), state FT-1, gantry `four_post_braced_front_g3` (g3), with PR 364's gusset fix on MK-09 as drawn (the two gussets over the input stack are trapezoids that stop above it). The wrapper reuses `analysis/fea/ft_joints.py` and `ft_struct.py` unchanged: every frame member, the brace pivots and the two halves of the head mount are meshed on their own with gmsh (10-node tetrahedra, C3D10, largest element h, smallest 1.5 mm), and each bolted joint is a rigid patch on each side joined by three translational and three rotational springs. The "bonded" cases fuse every member into one mesh.
- **Braces:** since #350 the model draws the side diagonals and back knee braces cut square between 80/20 14014 pivots, 40 to 60 mm short of the posts. `fix_braces` runs each such brace on along its center line into the member (54 to 68 mm), as ft_joints did before; its end joints take the brace stiffness.
- **Head:** the hurrySCAN (5.8 kg) and the LINOS f = 254 mm lens (1.34 kg), 7.14 kg, as one rigid body with its rotary inertia on both support plates (as ft_joints). The collimator, fiber and cables are not in it; the laser rows add them as a point mass at the collimator's center.
- **Jobs on each mesh:** a modal job (6 modes) and a static job with unit forces and moments on the head body (its 6 x 6 compliance at the center of mass) and one gravity step (frame weight plus the head). Any load on the head is then a product with that matrix: a fiber's pull at the collimator boot's end (z 572 mm, the collimator's axis is vertical) and the weight of a mass at the collimator's center (z 488 mm). The spot shift is the horizontal motion of the focus 297 mm under the lens, because the collimator rides on the head and the whole beam path moves with it.
- **Mount options:** `asdrawn` (machined MK-09 with the fix), `fullgussets` (three full triangles, MK-09 before PR 364), `nogussets` (a bound), `flat` (flat/README.md's stock thicknesses: flange plate and top flange 1/2 in., gussets 3/8 in., far-side plate 3/8 in., brackets from bought 1-1/2 x 1 x 3/16 in. angle, the plate's outer face 0.7 mm further -x), and `split` (the flat mount's pieces meshed apart and joined at the T-nut slots by springs of their own class).
- **Frames:** g3 as drawn, and g4b (g3 plus a low front diagonal and a back portal diagonal, struct.md's recommendation).
- **Solver:** CalculiX 2.21, SPOOLES, one core. 82 cases finished; meshes of 7, 9, 12, 16 mm. Every reported number uses h = 12 mm: g3 bolted: 95,040 to 98,137 nodes; g4b bolted: 108,303 to 111,400 nodes (the mount option changes the count a little).

### The split flat mount

The split flat mount (its pieces meshed apart and joined by springs at each slot) gives 49.6 Hz on g3, against 48.6 Hz for the same flat mount as one fused piece, and the slot springs hardly matter: even springs 1,000 times softer than the loose case give 49.52 Hz and 9.48 µm of lens drop (a new 53 Hz mode of the loosely held pieces appears, so the springs are connected and do carry load). The difference from the fused model is in how the joint model ties the mount to the beams, not in the slots. ft_joints joins each pair of touching parts with one spring set (one bracket's stiffness) at the center of their contact patch. Fused, the mount meets each cross-beam once, through one patch that spans the brackets and the top flange. Split, the flange plate with its brackets gets its own set at the brackets, and the top flange another; the plate's own set alone already gives 49.5 Hz with the top flange almost loose, so the gain comes from where and how the plate is tied to the beams in the model. The split model's shorter flange plate is not the cause: the fused mount with the same short plate gives 48.73 Hz. Which tie is closer to the bolted part is not known without a tap test; the fused model is used for both the machined and the flat mount, so the machined-against-flat comparison is like for like, and the absolute first frequency carries about 1 Hz of this joint-model uncertainty.

## Configurations

| Id | What it is |
|---|---|
| `FT-1-machined` | machined MK-09 as the model draws it now, with PR 364's gusset fix (the two gussets over the input stack are trapezoids that stop above it, the third is a full triangle) |
| `FT-1-machined-fullgussets` | machined MK-09 with three full triangular gussets (MK-09 before PR 364's fix) |
| `FT-1-flat` | flat-cut MK-09 at the stock thicknesses of flat/README.md, with PR 364's gusset fix carried over (the integration run chose the fix, so the flat gussets take the same trapezoid outline) |
| `FT-1-flat-fullgussets` | flat-cut MK-09 at stock thicknesses with three full triangular gussets, as flat/README.md draws it (before PR 364's fix) |
| `FT-0`, `FT-1-d40`, `FT-1T3`, `FT-1V` | carry FT-1's g3 gantry and the machined MK-09 (cad/README.md: g3 is the default in FT-0, FT-1 and FT-1V), so they repeat `FT-1-machined`'s records. FT-1V has no g4b record: g4b's back diagonal runs through its cube |
| `PR266` | a different frame; no record here |
| laser ids (`L1` ... `L1v9`) | the machined mount with the laser's head-load class from `lasers.csv` (below) |

## Joint stiffness classes

Per joint, as in struct.md round 3 (2026-11-28) and `ft_joints.SWEEP`; the single-bracket range was estimated there from Huth's bolt-flexibility formula for one 80/20 corner bracket with two M6 screws.

| Case | Rotation, kN m/rad | Translation, kN/mm | Feet | Used for |
|---|---:|---:|---|---|
| soft | 1 | 10 | fixed | low end of the single-bracket range |
| mid | 3 | 20 | fixed | the headline (struct.md treats it as realistic for g3 as drawn) |
| stiff end | 10 | 50 | fixed | high end of the range |
| rigid | rigid springs | rigid springs | fixed | the joint model's stiff end |
| bonded | one fused mesh | | fixed | upper bound |
| g4b br_thick | 3 (brace ends 100) | 20 (brace ends 100) | on 12-15 mm plates, 100 kN m/rad and 100 kN/mm | struct.md's 61.6 Hz case |
| T-nut slot (split mount) | 1 / 3 / 10 / 100 / rigid | 10 / 20 / 50 / 100 / rigid | as the frame case | the flat mount's own joints |

## Head-load classes of the lasers

| Class | Mass at the collimator, kg | Fiber pull, N | Basis |
|---|---:|---:|---|
| light | 0.64 | 2 | an affixed collimator in MK-22b: 0.64 kg (cad/vendor/laser-optics/FIDELITY.md); fiber pull 2 N (estimate: a bare fiber held on its riser, keepouts.md) |
| medium | 1 | 5 | a separate collimator module (HLC-8 or unknown) with its adapter: 1.0 kg (estimate); fiber pull 5 N (estimate) |
| heavy | 2 | 10 | a QBH collimator with its armored cable's end: 2.0 kg (estimate); fiber pull 10 N (estimate: the stiffer, heavier armored cable) |

The mode-1 frequency of a laser row is read between the modal runs at 0, 0.5, 1 and 2 kg; its spot shift from the fiber is the simulated compliance (worst direction) times the assumed pull, so it is an estimate.


## Convergence checks

- **g3 as drawn, bolted joints (middle), as found by ft_joints at each mesh size:** h = 16, 12, 9 mm, 69,759, 97,742, 162,269 nodes; mode 1 48.63, 48.74, 49.68 Hz.
  From 12 to 9 mm: mode 1 +1.92 %, lens sag under gravity -3.3 %, spot shift under gravity +7.8 %, spot shift per newton of fiber pull -6.3 %. Verdict: **not settled**.
- **g3 as drawn, bolted (middle), touches under 10 nodes left out:** h = 16, 12, 9, 7 mm, 69,759, 97,742, 162,269, 264,007 nodes; mode 1 48.63, 48.74, 48.74, 48.56 Hz.
  From 12 to 7 mm: mode 1 -0.39 %, lens sag under gravity +0.5 %, spot shift under gravity +3.4 %, spot shift per newton of fiber pull -0.4 %. Verdict: **settled**.
- **flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out:** h = 16, 12, 9 mm, 68,684, 96,715, 159,524 nodes; mode 1 48.53, 48.65, 48.64 Hz.
  From 12 to 9 mm: mode 1 -0.02 %, lens sag under gravity +0.4 %, spot shift under gravity +0.7 %, spot shift per newton of fiber pull -1.0 %. Verdict: **settled**.
- **g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out:** h = 16, 12, 9 mm, 83,022, 111,097, 179,504 nodes; mode 1 62.31, 62.01, 61.87 Hz.
  From 12 to 9 mm: mode 1 -0.23 %, lens sag under gravity +0.5 %, spot shift under gravity -2.1 %, spot shift per newton of fiber pull -0.5 %. Verdict: **settled**.
- **g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 42.95, 43.12 Hz.
  From 16 to 12 mm: mode 1 +0.38 %, lens sag under gravity -1.5 %, spot shift under gravity -3.1 %. Checked against the coarser mesh only.
- **g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out:** h = 16, 12 mm, 83,022, 111,097 nodes; mode 1 55.61, 55.43 Hz.
  From 16 to 12 mm: mode 1 -0.31 %, lens sag under gravity -0.7 %, spot shift under gravity -2.4 %. Checked against the coarser mesh only.
- **g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out:** h = 16, 12 mm, 69,966, 98,137 nodes; mode 1 48.49, 48.63 Hz.
  From 16 to 12 mm: mode 1 +0.28 %, lens sag under gravity -1.6 %, spot shift under gravity -3.6 %. Checked against the coarser mesh only.
- **g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out:** h = 16, 12, 9 mm, 83,022, 111,097, 179,504 nodes; mode 1 61.43, 61.49, 61.47 Hz.
  From 12 to 9 mm: mode 1 -0.04 %. Verdict: **settled**.
- **g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out:** h = 16, 12 mm, 83,022, 111,097 nodes; mode 1 59.85, 59.96 Hz.
  From 16 to 12 mm: mode 1 +0.18 %. Checked against the coarser mesh only.
- **g3 as drawn, soft joints, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 43.61, 43.67 Hz.
  From 16 to 12 mm: mode 1 +0.14 %, lens sag under gravity -1.4 %, spot shift under gravity -3.6 %. Checked against the coarser mesh only.
- **g3 as drawn, stiff-end joints, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 54.52, 54.74 Hz.
  From 16 to 12 mm: mode 1 +0.39 %, lens sag under gravity -1.7 %, spot shift under gravity -3.2 %. Checked against the coarser mesh only.
- **g3 as drawn, rigid joints, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 64.28, 64.53 Hz.
  From 16 to 12 mm: mode 1 +0.40 %, lens sag under gravity -2.3 %, spot shift under gravity -1.7 %. Checked against the coarser mesh only.
- **g3 bolted (middle), collimator 0.5 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 47.66, 47.81 Hz.
  From 16 to 12 mm: mode 1 +0.30 %. Checked against the coarser mesh only.
- **g3 bolted (middle), collimator 1 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 46.74, 46.89 Hz.
  From 16 to 12 mm: mode 1 +0.32 %. Checked against the coarser mesh only.
- **g3 bolted (middle), collimator 2 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 69,759, 97,834 nodes; mode 1 45.02, 45.19 Hz.
  From 16 to 12 mm: mode 1 +0.36 %. Checked against the coarser mesh only.
- **g4b bolted (stiff brace ends, thick foot plates), collimator 0.5 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 83,022, 111,097 nodes; mode 1 61.22, 60.94 Hz.
  From 16 to 12 mm: mode 1 -0.46 %. Checked against the coarser mesh only.
- **g4b bolted (stiff brace ends, thick foot plates), collimator 1 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 83,022, 111,097 nodes; mode 1 60.17, 59.90 Hz.
  From 16 to 12 mm: mode 1 -0.44 %. Checked against the coarser mesh only.
- **g4b bolted (stiff brace ends, thick foot plates), collimator 2 kg added, touches under 10 nodes left out:** h = 16, 12 mm, 83,022, 111,097 nodes; mode 1 58.13, 57.92 Hz.
  From 16 to 12 mm: mode 1 -0.37 %. Checked against the coarser mesh only.
- **g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied:** h = 16, 12 mm, 68,827, 95,854 nodes; mode 1 49.54, 49.65 Hz.
  From 16 to 12 mm: mode 1 +0.21 %, lens sag under gravity -1.2 %, spot shift under gravity -5.0 %. Checked against the coarser mesh only.
- **g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied:** h = 16, 12 mm, 68,827, 95,854 nodes; mode 1 49.54, 49.64 Hz.
  From 16 to 12 mm: mode 1 +0.21 %, lens sag under gravity -1.2 %, spot shift under gravity -4.8 %. Checked against the coarser mesh only.

The 9 mm mesh finds a joint the coarser meshes do not: knee brace 5 / head mount, far side (support plate and brackets) (3 and 3 nodes). On the finer surface mesh, a few nodes of that front knee brace fall within ft_joints' contact tolerance of the far-side plate, and ft_joints then ties them with a full bracket spring set. That extra tie stiffens the frame, so this series mixes mesh refinement with a change of model. A second series (`CFG_JMIN=10`) leaves touches of fewer than 10 nodes a side out, so it shows the mesh effect alone. Whether the brace and the plate actually touch or nearly touch is worth a look in the CAD.


Flat-stacked less machined mount, mode 1 on g3 bolted (middle), at each mesh size (small touches left out in both):

| Element size, mm | Flat less machined, Hz |
|---:|---:|
| 16 | -0.096 |
| 12 | -0.098 |
| 9 | -0.103 |


Cases run on one mesh only (h 12 mm), so with no convergence row of their own (36): `cur_g3_asdrawn_h12_mid_mv+c0.5`, `cur_g3_asdrawn_h12_mid_mv+c1`, `cur_g3_asdrawn_h12_mid_mv+c2`, `cur_g3_asdrawn_h12_mid_plate`, `cur_g3_asdrawn_h12_mid_thick`, `cur_g3_asdrawn_h12_rigid_mv`, `cur_g3_asdrawn_h12_stiffend_mv`, `cur_g3_flat-far12_h12_mid`, `cur_g3_flat-fullgussets_h12_mid`, `cur_g3_flat-short_h12_mid`, `cur_g3_flat-split_h12_mid_tnut1e3`, `cur_g3_flat-split_h12_mid_tnut1e7`, `cur_g3_flat-split_h12_mid_tnut1e8`, `cur_g3_flat-split_h12_mid_tnut3e6`, `cur_g3_flat_h12_mid_mv`, `cur_g3_flat_h12_rigid`, `cur_g3_flat_h12_soft`, `cur_g3_flat_h12_stiffend`, `cur_g3_nogussets_h12_mid`, `cur_g4b_asdrawn_h12_br`, `cur_g4b_asdrawn_h12_br_plate`, `cur_g4b_asdrawn_h12_br_thick_mv+c0.5`, `cur_g4b_asdrawn_h12_br_thick_mv+c1`, `cur_g4b_asdrawn_h12_br_thick_mv+c2`, `cur_g4b_asdrawn_h12_rigid_mv`, `cur_g4b_flat-far12_h12_br_thick`, `cur_g4b_flat-fullgussets_h12_br_thick`, `cur_g4b_flat-short_h12_br_thick`, `cur_g4b_flat-split_h12_br_thick_tnut1e6`, `cur_g4b_flat-split_h12_br_thick_tnut1e7`, `cur_g4b_flat-split_h12_br_thick_tnut3e6`, `cur_g4b_flat-split_h12_br_thick_tnutrigid`, `cur_g4b_flat_h12_br_thick`, `cur_g4b_flat_h12_br_thick_mv`, `cur_g4b_flat_h12_br_thick_mv+c2`, `cur_g4b_fullgussets_h12_br_thick`.

Cases without a check of their own use the same 12 mm mesh as a checked case of the same frame. gmsh does not give the same mesh twice: two meshes of the same 12 mm model had 97,742 and 97,834 nodes, and mode 1 agreed to 0.01 Hz.

## Limits

- Joint stiffness is the largest uncertainty: mode 1 spans the soft-to-rigid range above, far more than the mesh or the mount. Only a tap test on the built frame (struct.md 4c) fixes it.
- The head is a rigid body; the scan head's own housing and mirror mounts do not deform. Spot shift is a rigid-body result of the head's motion.
- The collimator masses for the medium and heavy classes and every fiber pull are estimates; the cable's own stiffness and damping are not modeled.
- The feet are fixed unless a case says otherwise; the bench under them is rigid.
- The flat mount is modeled as one bonded piece unless it is the `split` model, which brackets the T-nut-slot joints between 1 kN m/rad and rigid.
- Gravity offsets are static and removed by focusing and calibration; only the fiber pull and the modes act during a build.
- No damping, no forced response: the 60 Hz minimum is the repo's criterion, not a computed spot vibration.
- **The fully bonded model did not mesh** on the current CAD: gmsh's HXT and Delaunay meshers both stop on overlapping surface facets where the pivoted braces are run on into the posts, and the frontal fallback in ft_struct.py returns no elements. The stiff end of the range is therefore the rigid-spring case; the repo's bonded result on the model before PR 364 was 61.9 Hz (struct-joints.json), 2.7 Hz under its rigid-spring case.
