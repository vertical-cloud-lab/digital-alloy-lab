# MT-LB armored personnel carrier fuel valve handle (square-drive key), LPBF printed by the Finnish Defence Forces: reconstruction

Handle (key) for a fuel valve of the MT-LB armored personnel carrier, turned on the valve's square stem. One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study (S1).

Catalog row `fdf-mt-lb-fuel-valve-handle-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF (SLM280 Twin or EOS M290), material Maraging 300. **Fidelity D**: the shape is read from S1's Picture 3(d): a flat bar with rounded ends and raised grip faces, and a round hub with a square drive hole. No dimension is published and the picture has no scale, so the size is set by an assumed 12 mm square drive (+-30 %). S1 names two alloys for the five parts without saying which part used which; maraging steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fdf-mt-lb-fuel-valve-handle-lpbf.step`](fdf-mt-lb-fuel-valve-handle-lpbf.step), [`fdf-mt-lb-fuel-valve-handle-lpbf.stl`](fdf-mt-lb-fuel-valve-handle-lpbf.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): 23-36, Rautio and Valtonen)](https://doi.org/10.2478/jms-2022-0003) (National Defence University (Finland) and Aalto University, in the Journal of Military Studies, 2022) | CC BY-NC-ND 4.0 (not committed) | Picture 3(d) 'Fuel valve handle' (a render of the part's model: shape and proportions); the five parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read as 316L), examined and installed |
| S2 | [Simulation analysis of additive manufacturing support for military maintenance during operations (J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)](https://doi.org/10.1177/15485129261473305) (National Defence University (Finland), in SAGE's JDMS, 2026-08-27) | CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3) | the MT-LB fleet and its printable spares |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1 and S2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Picture 3(d) is a render of the handle's model: a flat bar about 10.9 times as long as its square drive hole,
   with a round hub about 2.4 times the square, arms about three quarters of the hub's width with rounded ends and
   slightly raised grip faces, and smooth fillets where the hub meets the arms.
2. No dimension is given anywhere, so the square is set at 12 mm across flats (est.), and the rest scale with it:
   131 mm long, 6.6 mm thick.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `square` | 12 mm | est.: across-flats of the square drive, a common size for a hand-operated fuel cock stem; S1 gives no size — sets the scale; the rest are fractions of it read from S1 Picture 3(d) | +-30 % |
| `length` | 131 mm | S1 Picture 3(d): overall length about 10.9 times the square (1035 of 95 px) | +-10 % relative (+-33 % absolute) |
| `hub_d` | 28.4 mm | S1 Picture 3(d): round hub about 2.37 times the square | +-10 % relative |
| `arm_w` | 21 mm | S1 Picture 3(d): arm width about 0.74 of the hub (the top faces' foreshortened heights) | +-15 % relative |
| `thick` | 6.6 mm | S1 Picture 3(d): side face about 0.47 of the square once the about 30 deg elevation is corrected | +-25 % relative |
| `pad` | 1 mm | S1 Picture 3(d): the arms' grip faces stand a little proud of the hub (est.) | +-0.5 mm |
| `end_r` | 4 mm | S1 Picture 3(d): rounded arm ends | +-2 mm |

## What the evidence pins down

- a two-armed key: a square drive hole in a round hub, two flat arms with rounded ends and slightly raised grip faces (S1 Picture 3(d))
- printed in metal by LPBF, examined and installed in an MT-LB (S1)

## Still guessed

- every dimension
- which alloy
- which valve it turns (S1 says only 'fuel valve')
- **Plausible, not from evidence:** the absolute size (the square drive)
- **Plausible, not from evidence:** the pad height
- **Plausible, not from evidence:** the fillet radii

## Model and FT-1

- Bounding box 131.0 × 28.4 × 7.6 mm, volume 19.6 cm³ (156.6 g in Maraging 300 by handbook density; 52.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.833x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.833 (up axis z, height 7.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.273 (up axis y, height 28.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.159 (up axis y, height 28.4 mm)
- Fine features: none flagged
- Full-size section that fits: the whole handle at about 0.8x on the T3 plate, or a full-size 104 x 47 x 8 mm piece (the hub with its square drive and most of both arms)

## Printing it on FT-1

At about 131 x 28 x 8 mm (an estimated size) the handle fits the T3 plate's 47 mm width and 11 mm height but not its
108 mm length; whole, it fits at about 0.8x, lying flat. At full size, a 104 mm piece centered on the hub keeps the
square drive and most of both arms. LPBF in maraging steel or 316L, so a 316L print on FT-1 matches the process.
