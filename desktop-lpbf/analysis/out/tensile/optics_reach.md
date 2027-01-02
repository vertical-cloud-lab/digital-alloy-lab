# Scan reach and lid-stack openings for a 100 mm sub-size bar (full machine)

Written by `analysis/tensile/optics_reach.py` (issue #338). Machine: full machine (PR #266): FTH160-1064, basiCube 20, IPG 2.5 mm collimator; spot 96 µm. Method as `analysis/optics/beam_path.py` section D: Gaussian beam on the chief ray, k = chief-ray angle at the plate / optical scan angle, < 0.1 % clipped. ✗ = the drawn opening clips it.

**bar blank (104 x 13), corner** (r = 52.4 mm; optical scan angle 18.8° = 0.328 rad; inside the galvo's range: yes; inside the lens's field along an axis: yes)

| Opening | Drawn Ø | Needed Ø, k 0.33 | Needed Ø, k 0.48 | Needed Ø, k 0.62 |
|---|---|---|---|---|
| lid bore | 56 | 81.7 ✗ | 69.7 ✗ | 58.4 ✗ |
| drawer opening | 46 | 80.7 ✗ | 68.2 ✗ | 56.3 ✗ |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 80.3 ✗ | 67.7 ✗ | 55.7 ✗ |
| field stop (S25, L75; M50 insert Ø41) | 36 | 79.6 ✗ | 66.5 ✗ | 54.1 ✗ |
| window flange bore | 42 | 78.6 ✗ | 65.0 ✗ | 52.2 ✗ |
| window clear aperture (Edmund 38-990) | 45.72 | 76.6 ✗ | 62.0 ✗ | 48.1 ✗ |
| window retaining ring | 44 | 74.6 ✗ | 59.0 ✗ | 44.1 ✗ |
| angle of incidence at the plate (spot elongation) | | 6.2° (0.6 %) | 9.0° (1.2 %) | 11.6° (2.1 %) |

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

## Options A and B: the beam's footprint at each opening (mm)

x × y extent of the beam over the bar blanks, < 0.1 % clipped, the largest over k 0.33–0.62, and the round opening that would pass it (centered on the lens axis).

| Opening | Drawn Ø | B: two 104 x 13 blanks on 112 x 34: x × y; round Ø | A: three 104 x 13 blanks on Ø120: x × y; round Ø |
|---|---|---|---|
| lid bore | 56 | 81 × 24; 84 | 81 × 35; 87 |
| drawer opening | 46 | 80 × 24; 83 | 80 × 35; 86 |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 80 × 24; 82 | 80 × 35; 86 |
| field stop (S25, L75; M50 insert Ø41) | 36 | 79 × 24; 82 | 79 × 35; 85 |
| window flange bore | 42 | 78 × 23; 81 | 78 × 34; 84 |
| window clear aperture (Edmund 38-990) | 45.72 | 76 × 23; 79 | 76 × 34; 82 |
| window retaining ring | 44 | 74 × 23; 77 | 74 × 33; 80 |

# FT-1 (PR 294): scan angles and the window stack

f = 254.4 mm (LINOS F-Theta-Ronar, flat field ±78.5 mm), hurrySCAN 25 (galvo 1 on x ±0.26 rad, galvo 2 on y ±0.40 rad), 5 mm beam. PR 294's model: the chief ray from an exit pupil on the lens axis f/k above the focus, k 0.58–0.86, the beam counted to 2w. Checked against PR 294 at the Ø40 plate's edge: the cover-slide holder 3.3 mm to spare here, 2.8 mm in its CAD distance; the window's clear aperture 5.2 mm here, 5.4 mm in its analytic check.

| Case | Scan x / y (rad) | Farthest / nearest point from the lens axis (mm) | Cover-slide holder Ø44: margin (mm); Ø needed if centered on the beam | Window CA Ø45.72: margin; Ø needed | Beam tube Ø54: margin; Ø needed | Beam footprint at the window, x × y (mm) |
|---|---|---|---|---|---|---|
| FT-1 today: Ø40 plate | 0.079 / 0.197 | 50 / 10 | +3.3; 33 | +5.2; 33 | +6.5; 38 | 32 × 33 |
| FT-1 today: Ø30 build area | 0.059 / 0.177 | 45 / 15 | +6.8; 26 | +7.5; 26 | +8.9; 33 | 26 × 26 |
| FT-1 B: two 104 x 13 blanks on a 112 x 34 plate (axis 30 mm in front) | 0.204 / 0.173 | 68 / 16 | -19.0; 81 | -15.5; 76 | -10.5; 73 | 74 × 25 |
| FT-1 B: the whole 112 x 34 plate (axis 30 mm in front) | 0.220 / 0.185 | 73 / 13 | -22.4; 87 | -18.6; 83 | -13.4; 78 | 79 × 29 |
| FT-1 A: two 104 x 13 blanks at y +/-22.5 on a Ø126 plate (axis on the center) | 0.204 / 0.114 | 60 / 16 | -22.4; 89 | -19.0; 84 | -12.2; 78 | 74 × 44 |
| FT-1 A: the whole Ø126 plate (axis on the center) | 0.248 / 0.248 | 63 / 0 | -24.9; 94 | -21.3; 88 | -14.3; 83 | 88 × 88 |

Negative margin: the drawn opening clips the beam. For the Ø126 plate the lens axis is on the plate center, so the whole plate's nearest point is 0 mm; the bars are kept 16 mm or more off it (PR 294's back-reflection rule, process/README.md R3.1).
