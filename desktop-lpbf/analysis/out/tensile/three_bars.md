# Three sub-size E8 bars a build: layouts, powder, time, optics and the smallest loads

Written by `analysis/tensile/three_bars.py` (issue #338, 2026-12-09). Blanks 104 × 13 × 8 mm (flat, XY), 104 × 8 × 13 (on edge, XZ) or 13 × 8 × 104 (upright, ZX); 3 mm from the plate's edge; three-bar layouts 3 mm apart (two-bar layouts 2 mm). Powder: 2.41 g dosed per cm³ of bed. Smallest load = dosed + 0.5 mm of levelling doses + the heel left in the dosing path (estimated from the CAD). Time: the full machine at 1.1 m/s and 182 µm hatch, FT-1 at 1.25 m/s and 100 µm with no heat dwell, 30 µm layers, 8 s recoat.

## Layouts

| Layout | Bars | Plate | Build height | Dosed | Smallest load (heel) | Hopper or reservoir it needs | Build time | Laser on, share of each layer |
|---|---|---|---|---|---|---|---|---|
| Full B (two bars, as studied) | 2 XY | 112 × 34 | 11 mm | 101 g | 125 g (19 g) | M, outlet 45 mm (104 g at 80 %) | 2.2 h | 62 % |
| Full B3 (three bars) | 3 XY | 112 × 51 | 11 mm | 152 g | 187 g (29 g) | L, outlet 70 mm (250 g at 80 %) | 2.9 h | 71 % |
| Full B, three bars on edge | 3 XZ | 112 × 34 | 16 mm | 147 g | 205 g (54 g) | L, outlet 45 mm (250 g at 80 %) | 3.1 h | 60 % |
| Full C on the L75 (six upright, as studied) | 6 ZX | Ø75.8 | 107 mm | 1165 g | – | side reservoir with an auger | 11.2 h | 28 % |
| Full C on the M50 (three upright, one row) | 3 ZX | Ø50.5 | 107 mm | 517 g | – | side reservoir with an auger | 9.7 h | 16 % |
| Full C on the M50 (six upright) | 6 ZX | Ø50.5 | 107 mm | 517 g | – | side reservoir with an auger | 11.2 h | 28 % |
| FT-1T (two bars, as studied) | 2 XY | 112 × 34 | 11 mm | 101 g | 110 g (4 g) | 82 cm³ hopper | 3.0 h | 73 % |
| FT-1T3 (three bars) | 3 XY | 112 × 51 | 11 mm | 152 g | 164 g (5 g) | 122 cm³ hopper | 4.1 h | 80 % |
| FT-1T, three bars on edge | 3 XZ | 112 × 34 | 15 mm | 138 g | 147 g (4 g) | 109 cm³ hopper | 3.9 h | 71 % |

## Scan angles and the beam at the lid or window stack

Full machine (f = 160, basiCube 20 ±0.35 rad, lens field ±55.3 mm a side). The beam's x × y footprint and the round opening that would pass it, the largest over k 0.33–0.62, < 0.1 % clipped:

| Opening | Drawn Ø | Full B (two bars, as studied) | Full B3 (three bars) | Full B, three bars on edge |
|---|---|---|---|---|
| lid bore | 56 | 81 × 24; Ø84 | 81 × 37; Ø88 | 81 × 24; Ø84 |
| drawer opening | 46 | 80 × 24; Ø83 | 80 × 36; Ø87 | 80 × 24; Ø83 |
| cover slide clear aperture (Edmund 36-299) | 42.5 | 80 × 24; Ø82 | 80 × 36; Ø87 | 80 × 24; Ø82 |
| field stop (S25, L75; M50 insert Ø41) | 36 | 79 × 24; Ø82 | 79 × 36; Ø86 | 79 × 24; Ø82 |
| window flange bore | 42 | 78 × 23; Ø81 | 78 × 36; Ø85 | 78 × 23; Ø81 |
| window clear aperture (Edmund 38-990) | 45.72 | 76 × 23; Ø79 | 76 × 35; Ø83 | 76 × 23; Ø79 |
| window retaining ring | 44 | 74 × 23; Ø77 | 74 × 34; Ø80 | 74 × 23; Ø77 |

| Layout | Scan x / y (rad) | Far corner r (mm) | Inside the galvos and the lens field | Fits / inside the lid stack as drawn (r 22.5, k 0.33) |
|---|---|---|---|---|
| Full B (two bars, as studied) | 0.325 / 0.087 | 53.9 | yes | – |
| Full B3 (three bars) | 0.325 / 0.141 | 56.7 | yes | – |
| Full B, three bars on edge | 0.325 / 0.087 | 53.9 | yes | – |
| Full C on the L75 (six upright, as studied) | 0.087 / 0.087 | 19.8 | yes | yes / yes |
| Full C on the M50 (three upright, one row) | 0.094 / 0.041 | 16.3 | yes | yes / yes |
| Full C on the M50 (six upright) | 0.094 / 0.091 | 20.9 | yes | yes / yes |

FT-1 (f = 254.4, galvo 1 ±0.26 rad on x, galvo 2 ±0.40 on y, LINOS field 157 × 157 mm; the lens axis 30 mm in front of the Ø40's center; PR 294's model, k 0.58–0.86, the beam to 2w). Margin against the stack as drawn (negative: clipped) and the diameter each opening needs if centered on the beam:

| Layout | Scan x / y (rad) | Nearest / farthest from the lens axis (mm) | Cover-slide holder Ø44 | Window CA Ø45.72 | Beam tube Ø54 (z est.) | Beam at the window, x × y; its center |
|---|---|---|---|---|---|---|
| FT-1T (two bars, as studied) | 0.204 / 0.173 | 16 / 68 | -19.0; Ø81 | -15.5; Ø76 | -10.5; Ø73 | 74 × 25; y -15.7 |
| FT-1T3 (three bars) | 0.204 / 0.240 | 16 / 80 | -24.3; Ø85 | -20.0; Ø80 | -15.6; Ø77 | 74 × 36; y -11.5 |
| FT-1T, three bars on edge | 0.204 / 0.173 | 16 / 68 | -19.0; Ø81 | -15.5; Ø76 | -10.5; Ø73 | 74 × 25; y -15.7 |

## The small plates: the smallest powder load for a build of density cubes

A 10 mm build, plus 0.5 mm of levelling doses and the dosing path's heel.

| Plate | g per mm of build | Dosed, 10 mm | Heel (est.) | Smallest load | Reservoir or hopper | Its 80 % fill | Build one fill covers |
|---|---|---|---|---|---|---|---|
| Full S25 (Ø25.2) | 1.20 | 12 g | 14 g | **26 g** | S | 41 g | 22 mm |
| Full M50 (Ø50.5) | 4.83 | 48 g | 19 g | **70 g** | M | 104 g | 17 mm |
| Full L75 (Ø75.8) | 10.88 | 109 g | 24 g | **138 g** | L | 250 g | 20 mm |
| FT-1 Ø40 (Ø39.8, as designed) | 3.00 | 30 g | 4 g | **36 g** | hopper | – | – |
| FT-1 Ø25 sleeve in the Ø40 well (Ø24.8) | 1.17 | 12 g | 3 g | **15 g** | hopper | – | – |
