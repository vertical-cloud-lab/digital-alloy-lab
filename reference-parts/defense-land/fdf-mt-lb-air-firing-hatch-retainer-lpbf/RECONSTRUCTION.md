# MT-LB armored personnel carrier air-firing hatch retainer (latch arm), LPBF printed by the Finnish Defence Forces: reconstruction

Retainer (latch) of one of the MT-LB's air-firing hatches, the roof hatches the troops open to fire upward; it holds the hatch in place. A hatch fitting, not part of any weapon. One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study (S1).

Catalog row `fdf-mt-lb-air-firing-hatch-retainer-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF (SLM280 Twin or EOS M290), material Maraging 300. **Fidelity D**: the shape is read from S1's Picture 3(c), a render of the scanned retainer: a flat latch arm with a pivot eye, a second hole, a bent end with a small hole and a catch tooth. No dimension is published and the picture has no scale, so the size is a typical hatch latch's (180 mm long, +-35 %). S1 names two alloys for the five parts without saying which part used which; maraging steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fdf-mt-lb-air-firing-hatch-retainer-lpbf.step`](fdf-mt-lb-air-firing-hatch-retainer-lpbf.step), [`fdf-mt-lb-air-firing-hatch-retainer-lpbf.stl`](fdf-mt-lb-air-firing-hatch-retainer-lpbf.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): 23-36, Rautio and Valtonen)](https://doi.org/10.2478/jms-2022-0003) (National Defence University (Finland) and Aalto University, in the Journal of Military Studies, 2022) | CC BY-NC-ND 4.0 (not committed) | Picture 3(c) 'Air Firing Hatch Retainer' (a render of the scanned part: shape and proportions); the five parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read as 316L), examined and installed |
| S2 | [Simulation analysis of additive manufacturing support for military maintenance during operations (J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)](https://doi.org/10.1177/15485129261473305) (National Defence University (Finland), in SAGE's JDMS, 2026-08-27) | CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3) | the MT-LB fleet and its printable spares |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1 and S2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Picture 3(c) is a render of the scanned retainer seen from above at an angle: a flat arm with a round pivot
   eye at one end and a second hole about a third of the way along, running straight for about 60 % of its length,
   then bending down about 27 deg to a chisel tip, with a small hole just past the bend and a catch tooth hanging
   under the bent end.
2. No dimension is given anywhere, so the overall length is set at 180 mm, a typical latch arm for a roof hatch; the
   rest are fractions of it read from the picture, and the thickness is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 180 mm | est.: overall length of a latch arm for a roof hatch; S1 gives no size — sets the scale; the rest are fractions of it read from S1 Picture 3(c) | +-35 % |
| `eye_od` | 29 mm | S1 Picture 3(c): pivot eye about 0.16 of the length across | +-20 % |
| `eye_hole` | 13.6 mm | S1 Picture 3(c): pivot hole about 0.47 of the eye | +-20 % |
| `arm_w0` | 24 mm | S1 Picture 3(c): arm width next to the eye | +-25 % |
| `arm_w1` | 17 mm | S1 Picture 3(c): arm width at the bend | +-25 % |
| `bend_x` | 110 mm | S1 Picture 3(c): the arm runs straight for about 0.61 of the length, then bends down | +-10 % |
| `bend_ang` | 27 deg | S1 Picture 3(c): the end bends down about 25-30 deg | +-8 deg |
| `thick` | 12 mm | est.: plate thickness (the oblique render shows the side face at about half the arm's width) | +-30 % |
| `mid_hole` | 8.8 mm | S1 Picture 3(c): a hole in the straight arm at about 0.32 of the length | +-25 % |
| `bend_hole` | 6.8 mm | S1 Picture 3(c): a smaller hole just past the bend | +-25 % |
| `tooth` | 14 mm | S1 Picture 3(c): a catch tooth hanging from the bent end's lower edge, about 0.08 of the length | +-30 % |

## What the evidence pins down

- a flat latch arm: pivot eye, a hole at about a third of its length, a bend of about 27 deg, a small hole past the bend and a catch tooth under the bent end (S1 Picture 3(c))
- printed in metal by LPBF, examined and installed in an MT-LB (S1)

## Still guessed

- every dimension
- which alloy
- how it engages the hatch
- **Plausible, not from evidence:** the absolute size and thickness
- **Plausible, not from evidence:** the tooth's exact shape and the chisel tip
- **Plausible, not from evidence:** a plain flat plate (the scan shows small surface undulations)

## Model and FT-1

- Bounding box 179.1 × 55.8 × 12.0 mm, volume 35.3 cm³ (282.5 g in Maraging 300 by handbook density; 94.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.625x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.625 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.2 (up axis y, height 55.75 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis y, height 55.75 mm)
- Fine features: none flagged
- Full-size section that fits: the whole retainer at about 0.6x on the T3 plate, or the bent end with its tooth and hole (about 75 x 47 x 11 mm) at full size

## Printing it on FT-1

At about 179 x 56 x 12 mm (an estimated size) the retainer fits FT-1 whole only at about 0.6x on the T3 plate,
lying flat. At full size, the bent end with the catch tooth and the small hole (about 75 x 47 mm, cut to 11 mm thick)
fits the T3 plate; the tooth's root is where a latch takes its load. LPBF in maraging steel or 316L, so a 316L print
on FT-1 matches the process.
