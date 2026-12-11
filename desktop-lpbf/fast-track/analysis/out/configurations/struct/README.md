# Structure (CalculiX): gantry and head mount, by configuration

## Tables (written by `struct_report.py` from the finished cases)

### Modes 1 / 2 / 3 and the head under gravity, 12 mm mesh

| Configuration | Frame and joints | Modes 1 / 2 / 3, Hz | Lens sag, µm | Lens tilt, µrad | Spot shift under gravity, µm | Spot shift per N of fiber pull: along / across, µm/N |
|---|---|---|---:|---:|---:|---|
| `FT-1-machined` | g3, bolted (middle), feet fixed | 48.7 / 69.0 / 128.7 | 10.5 | 24 | 9.1 | 0.440 / 0.712 |

### g3 as drawn (`FT-1-machined`): the joint-stiffness range, 12 mm mesh

| Joints | Modes 1 / 2 / 3, Hz |
|---|---|
| single brackets, middle (3 kN m/rad, 20 kN/mm), feet fixed | 48.7 / 69.0 / 128.7 |

### Added mass at the collimator (mode 1, Hz) and the spot shift from its weight (µm)

| Frame and joints | Payload | +0 kg | +0.5 kg | +1 kg | +2 kg |
|---|---|---:|---:|---:|---:|
| g3 bolted | 7.14 kg (the FEA's head and lens) | 48.74 Hz (0.00 µm) | – Hz (2.16 µm) | – Hz (4.32 µm) | – Hz (8.64 µm) |

### Fiber pull at the collimator boot's end: spot shift, µm

| Frame and joints | Direction | 5 N | 10 N | 20 N |
|---|---|---:|---:|---:|
| g3 bolted | along beam axis | 2.20 | 4.40 | 8.81 |
| g3 bolted | across x | 3.56 | 7.12 | 14.24 |
| g3 bolted | across y | 2.40 | 4.81 | 9.61 |

### The model before PR 364: the repo's numbers and this wrapper's re-run (12 mm mesh)

| Metric | Hz | Status |
|---|---:|---|
| gantry_f1_bonded | 61.91 | from repo |
| gantry_f1 | 48.76 | from repo |
| gantry_f1_g4b | 61.61 | from repo |

Written 2026-12-11 19:36 UTC; 1 cases; model commit bd13fb26.
