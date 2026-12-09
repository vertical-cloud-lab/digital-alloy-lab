# Scan reach and lid-stack openings for a 100 mm sub-size bar (full machine)

Written by `analysis/tensile/optics_reach.py` (issue #338). Machine: full machine (PR #266): FTH160-1064, basiCube 20, IPG 2.5 mm collimator; spot 96 µm. Method as `analysis/optics/beam_path.py` section D: Gaussian beam on the chief ray, k = chief-ray angle at the plate / optical scan angle, < 0.1 % clipped. ✗ = the drawn opening clips it.

**bar blank (105 x 14), corner** (r = 53.0 mm; optical scan angle 19.0° = 0.331 rad; inside the galvo's range: yes; inside the lens's field along an axis: yes)

| Opening | Drawn Ø | Needed Ø, k 0.33 | Needed Ø, k 0.48 | Needed Ø, k 0.62 |
|---|---|---|---|---|
| lid bore | 56 | 82.5 ✗ | 70.4 ✗ | 58.9 ✗ |
| drawer opening | 46 | 81.5 ✗ | 68.8 ✗ | 56.9 ✗ |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 81.2 ✗ | 68.3 ✗ | 56.2 ✗ |
| field stop (S25, L75; M50 insert Ø41) | 36 | 80.4 ✗ | 67.2 ✗ | 54.6 ✗ |
| window flange bore | 42 | 79.4 ✗ | 65.7 ✗ | 52.7 ✗ |
| window clear aperture (Edmund 38-990) | 45.72 | 77.4 ✗ | 62.6 ✗ | 48.6 ✗ |
| window retaining ring | 44 | 75.4 ✗ | 59.5 ✗ | 44.5 ✗ |
| angle of incidence at the plate (spot elongation) | | 6.3° (0.6 %) | 9.1° (1.3 %) | 11.8° (2.1 %) |

**bar to net shape (100 x 10), corner** (r = 50.2 mm; optical scan angle 18.0° = 0.314 rad; inside the galvo's range: yes; inside the lens's field along an axis: yes)

| Opening | Drawn Ø | Needed Ø, k 0.33 | Needed Ø, k 0.48 | Needed Ø, k 0.62 |
|---|---|---|---|---|
| lid bore | 56 | 78.5 ✗ | 67.0 ✗ | 56.1 ✗ |
| drawer opening | 46 | 77.5 ✗ | 65.5 ✗ | 54.2 ✗ |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 77.2 ✗ | 65.0 ✗ | 53.5 ✗ |
| field stop (S25, L75; M50 insert Ø41) | 36 | 76.4 ✗ | 63.9 ✗ | 52.1 ✗ |
| window flange bore | 42 | 75.5 ✗ | 62.5 ✗ | 50.2 ✗ |
| window clear aperture (Edmund 38-990) | 45.72 | 73.6 ✗ | 59.6 ✗ | 46.3 ✗ |
| window retaining ring | 44 | 71.7 ✗ | 56.7 ✗ | 42.5 |
| angle of incidence at the plate (spot elongation) | | 5.9° (0.5 %) | 8.6° (1.1 %) | 11.2° (1.9 %) |

**Ø120 plate edge** (r = 60.0 mm; optical scan angle 21.5° = 0.375 rad; inside the galvo's range: NO; inside the lens's field along an axis: NO)

| Opening | Drawn Ø | Needed Ø, k 0.33 | Needed Ø, k 0.48 | Needed Ø, k 0.62 |
|---|---|---|---|---|
| lid bore | 56 | 93.1 ✗ | 79.3 ✗ | 66.2 ✗ |
| drawer opening | 46 | 91.9 ✗ | 77.5 ✗ | 63.8 ✗ |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 91.5 ✗ | 76.9 ✗ | 63.0 ✗ |
| field stop (S25, L75; M50 insert Ø41) | 36 | 90.6 ✗ | 75.6 ✗ | 61.2 ✗ |
| window flange bore | 42 | 89.5 ✗ | 73.9 ✗ | 59.0 ✗ |
| window clear aperture (Edmund 38-990) | 45.72 | 87.1 ✗ | 70.3 ✗ | 54.3 ✗ |
| window retaining ring | 44 | 84.8 ✗ | 66.8 ✗ | 49.7 ✗ |
| angle of incidence at the plate (spot elongation) | | 7.1° (0.8 %) | 10.3° (1.6 %) | 13.3° (2.8 %) |

Reach of each opening as drawn (largest field radius passed, mm):

| Opening | k 0.33 | k 0.48 | k 0.62 |
|---|---|---|---|
| lid bore | 35.3 | 41.6 | 50.1 |
| drawer opening | 29.0 | 34.5 | 42.1 |
| cover slide clear aperture (Edmund 36-299) | 26.7 | 31.9 | 39.1 |
| field stop (S25, L75; M50 insert Ø41) | 22.5 | 27.1 | 33.5 |
| window flange bore | 26.9 | 32.8 | 41.3 |
| window clear aperture (Edmund 38-990) | 30.2 | 37.7 | 49.5 |
| window retaining ring | 29.7 | 38.1 | 52.2 |
