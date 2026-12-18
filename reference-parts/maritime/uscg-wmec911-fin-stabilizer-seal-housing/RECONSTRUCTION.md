# Fin stabilizer seal housing, USCGC Forward (WMEC 911): stainless steel LPBF (Navy AM Center of Excellence): reconstruction

Seal housing where the fin stabilizer's shaft passes through the hull of a 270 ft Coast Guard medium endurance cutter; it keeps seawater out around the fin, and a failure means a three-week dry docking (S1).

Catalog row `uscg-wmec911-fin-stabilizer-seal-housing` in [`../catalog.md`](../catalog.md). Process LPBF (Navy AM Center of Excellence), machined, material 316L. **Fidelity C**: the 15 in OD is stated (S1); the collar, bore and heights are scaled from the build-plate photo and the screw circle from the installed photo (S1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `uscg-wmec911-fin-stabilizer-seal-housing.step` and `uscg-wmec911-fin-stabilizer-seal-housing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CGC Forward to the Future: The First 'Critical' Metal Additively Manufactured (AM) Part](https://www.dcms.uscg.mil/Gear-Grit-Blog-View/Article/4165725/cgc-forward-to-the-future-the-first-critical-metal-additively-manufactured-am-p/) (US Coast Guard DCMS (Gear & Grit blog), 2025-04-24) | US-gov public domain | '15-inch stainless steel seal housing', LPBF at the Navy's AM CoE, installed 20 Jan 2025; photo 250424-G-IF123-1000 (the part on its build plate, 3024 x 4032 px) for the collar, bore and heights; photo 250424-G-IF123-1001 (installed in the hull, 2826 x 3355 px) for the face, the bore ratio and the 12 countersunk screws |

Committed reference images (public domain or openly licensed only):

- [`ref-on-build-plate.jpg`](ref-on-build-plate.jpg): the as-printed housing on its build plate, collar up (S1; US-gov public domain (US Coast Guard photo 250424-G-IF123-1000, cropped))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The 15 in figure (S1) is taken as the flange OD. In photo 1000 (0.75x crop) the flange is 713 px across, so 0.534 mm/px; the collar is 600 px (320 mm), the bore 482 px (257 mm). The camera is about 24 deg above the plate (the collar's top ellipse is 245 x 600 px), so heights are divided by 0.91: collar about 80 px (47 mm), flange edge about 45 px (26 mm). Photo 1001 shows the flange face flush with the hull, face OD / bore = 600 / 395 px = 1.52 (the model has 1.48), with about 12 countersunk socket screws whose centers sit about 25 px inside the 650 px face edge, so a 352 mm screw circle.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 381 mm | S1 (stated: '15-inch seal housing'), taken as the flange OD | +-3 mm |
| `collar_od` | 320.6 mm | S1 photo 1000: collar 600 px across at 0.534 mm/px | +-8 mm |
| `bore` | 257.6 mm | S1 photo 1000: bore 482 px across; photo 1001 gives face OD / bore = 1.52, which agrees (381 / 257 = 1.48) | +-8 mm |
| `collar_h` | 47 mm | S1 photo 1000: collar's front face about 80 px tall, /0.91 for the view angle | +-8 mm |
| `flange_t` | 26.4 mm | S1 photo 1000: flange edge about 45 px tall, /0.91 | +-6 mm |
| `n_screws` | 12 screws | S1 photo 1001: about 12 countersunk socket screws around the face | +-1 |
| `screw_bc` | 352 mm | S1 photo 1001: screw centers about 25 px inside the 650 px face edge (0.92 of the OD) | +-8 mm |
| `screw_hole` | 11 mm | est.: M10 clearance; the heads are about 30 px (18 mm) in photo 1001 | +-2 mm |
| `csk_d` | 20 mm | est.: 90 deg countersink for an M10 flat socket head | +-3 mm |

## What the evidence pins down

- stepped ring: wide flange and a narrower collar with a large through bore, printed collar-up (S1 photo 1000)
- flange face flush with the hull plating around the fin shaft, about 12 countersunk screws (S1 photo 1001)
- 15 in, stainless steel, LPBF, installed 20 Jan 2025, the first NAVSEA-'critical' AM part on a military surface ship (S1)

## Still guessed

- seal grooves, lands and any internal step in the bore
- screw size and whether the holes are drilled after printing
- **Plausible, not from evidence:** M10 countersunk screws (head size scaled, thread assumed)
- **Plausible, not from evidence:** 316L (S1 says stainless steel only)
- **Plausible, not from evidence:** plain bore: seal grooves or lands inside it are not visible and not drawn

## Model and FT-1

- Bounding box 380.8 × 380.9 × 73.4 mm, volume 2943.1 cm³ (23397.9 g in 316L by handbook density; 7858.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.123x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.123 (up axis z, height 73.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.094 (up axis z, height 73.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0546 (up axis z, height 73.4 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 45 mm arc of the ring at full height (73 mm) is too tall for T3's 11 mm; an 11 mm slice of the flange with two countersunk holes (100 x 45 x 11 mm) fits T3

## Printing it on FT-1

The housing is 381 mm across and 73 mm tall, far beyond FT-1. Print the whole ring at about 0.1x on D40 (37 mm), or a full-size 100 x 45 x 11 mm slice of the flange with two countersunk screw holes on T3, which tests the 316L sealing face and countersinks that meet seawater.

## Notes

The Coast Guard's photos are US-government works; one is committed, cropped. The part was to be checked at the ship's next dry docking (S1).
