# MT-LB armored personnel carrier rear door interior handle (bell-crank lever), LPBF printed by the Finnish Defence Forces: reconstruction

Interior handle of the MT-LB's rear (troop) doors: the crew's lever on the latch shaft. One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study, picked with the vehicle's mechanics from the spare parts catalog (S1).

Catalog row `fdf-mt-lb-rear-door-interior-handle-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF (SLM280 Twin or EOS M290), material Maraging 300. **Fidelity D**: the shape is read from S1's Picture 3(a), a render of the scanned handle: a hub on a keyed shaft, a long arm ending in a grip pin and a short arm ending in a boss and a small tab, at about 100 deg. No dimension is published and the picture has no scale, so the size is a typical door lever's (130 mm hub to pin, +-35 %). S1 names two alloys for the five parts without saying which part used which; maraging steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fdf-mt-lb-rear-door-interior-handle-lpbf.step`](fdf-mt-lb-rear-door-interior-handle-lpbf.step), [`fdf-mt-lb-rear-door-interior-handle-lpbf.stl`](fdf-mt-lb-rear-door-interior-handle-lpbf.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): 23-36, Rautio and Valtonen)](https://doi.org/10.2478/jms-2022-0003) (National Defence University (Finland) and Aalto University, in the Journal of Military Studies, 2022) | CC BY-NC-ND 4.0 (not committed) | Picture 3(a) 'Rear door interior handle' (a render of the scanned part: shape and proportions); the five parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read as 316L), examined and installed; 'the average size of APC spare parts was 87.77 cm3' |
| S2 | [Simulation analysis of additive manufacturing support for military maintenance during operations (J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)](https://doi.org/10.1177/15485129261473305) (National Defence University (Finland), in SAGE's JDMS, 2026-08-27) | CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3) | the MT-LB fleet and its printable spares (300 metal parts), 20 metal parts printed |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1 and S2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Picture 3(a) is a render of the scanned handle seen from above at an angle: a round hub with a keyed bore and
   a small cross hole, a long flat arm ending in an upright round pin, and a shorter arm at about 100-105 deg ending in
   a boss with a small tab beyond it.
2. No dimension is given anywhere, so the long arm is set at 130 mm (hub to pin), a typical hand lever for a door
   latch; the rest are fractions of it read from the picture. The five printed parts are said to average 87.77 cm3
   (S1, if that figure is their mean); this handle models at about 40 cm3.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arm_len` | 130 mm | est.: hub to grip-pin centers of a hand lever for an armored door latch; S1 gives no size — sets the scale; the other sizes are fractions of it read from S1 Picture 3(a) | +-35 % |
| `hub_od` | 29.5 mm | S1 Picture 3(a): hub about 0.23 of the long arm | +-20 % |
| `hub_h` | 18 mm | S1 Picture 3(a): hub taller than the arm, about 1.8 arm thicknesses (est.) | +-30 % |
| `bore` | 16 mm | S1 Picture 3(a): keyed bore about 0.55 of the hub | +-20 % |
| `key_w` | 4 mm | S1 Picture 3(a): a key notch at the bore's edge | +-1.5 mm |
| `arm_w` | 20 mm | S1 Picture 3(a): long arm about 0.15 of its length wide, tapering a little | +-25 % |
| `arm_t` | 10 mm | est.: arm thickness (the picture's view hides it); a flat forged-lever section | +-30 % |
| `pin_d` | 14 mm | S1 Picture 3(a): a round pin standing on the long arm's end, about 0.11 of the arm | +-25 % |
| `pin_h` | 10 mm | S1 Picture 3(a): the pin stands about as tall as the arm is thick | +-35 % |
| `short_len` | 55 mm | S1 Picture 3(a): the short arm, hub to its end boss, about 0.4 of the long arm (seen foreshortened) | +-30 % |
| `short_ang` | 100 deg | S1 Picture 3(a): angle between the arms, about 105 deg in the oblique view | +-15 deg |
| `cross_hole` | 4 mm | S1 Picture 3(a): a small cross hole in the hub next to the long arm (taper pin, est.) | +-1.5 mm |

## What the evidence pins down

- a bell-crank: keyed hub, long arm with an upright pin at its end, short arm with an end boss and tab (S1 Picture 3(a))
- printed in metal by LPBF, examined and installed in an MT-LB (S1)

## Still guessed

- every dimension
- which alloy
- how it links to the door latch
- **Plausible, not from evidence:** the absolute size
- **Plausible, not from evidence:** the arm thickness and section (the scan shows a shallow trough along the long arm's top, not modeled)
- **Plausible, not from evidence:** the cross and split-pin holes
- **Plausible, not from evidence:** the stop tab's shape

## Model and FT-1

- Bounding box 156.0 × 81.7 × 20.0 mm, volume 42.0 cm³ (336.0 g in Maraging 300 by handbook density; 112.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.55x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.213 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.133 (up axis y, height 81.75 mm)
- Fine features: none flagged
- Full-size section that fits: the whole handle at about 0.55x on the T3 plate, or a full-size 72 x 47 x 11 mm piece with the hub (cut at 11 mm), its keyed bore and both arm roots

## Printing it on FT-1

At about 156 x 82 x 20 mm (an estimated size) the handle fits FT-1 whole only at reduced scale: about 0.55x on the
T3 plate, lying flat. At full size, a 72 x 47 mm piece with the hub cut at 11 mm, its keyed bore and both arm roots
fits the T3 plate. The real part
was printed by LPBF in maraging steel or 316L, so a 316L print on FT-1 matches the process.
