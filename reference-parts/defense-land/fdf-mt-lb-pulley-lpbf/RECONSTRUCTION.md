# MT-LB armored personnel carrier pulley (single groove, dished, long hub), LPBF printed by the Finnish Defence Forces: reconstruction

A pulley from the MT-LB armored personnel carrier's spare parts catalog (S1 does not say what it drives). One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study (S1).

Catalog row `fdf-mt-lb-pulley-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF (SLM280 Twin or EOS M290), material Maraging 300. **Fidelity D**: the shape is read from S1's Picture 3(e): a pulley with one groove around its rim, a dished front face and a hub tube standing proud of it. No dimension is published, the picture has no scale and S1 does not say what the pulley drives, so the size is a typical small pulley's (100 mm, +-35 %). The back face is hidden; it is drawn dished like the front. S1 names two alloys for the five parts without saying which part used which; maraging steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fdf-mt-lb-pulley-lpbf.step`](fdf-mt-lb-pulley-lpbf.step), [`fdf-mt-lb-pulley-lpbf.stl`](fdf-mt-lb-pulley-lpbf.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): 23-36, Rautio and Valtonen)](https://doi.org/10.2478/jms-2022-0003) (National Defence University (Finland) and Aalto University, in the Journal of Military Studies, 2022) | CC BY-NC-ND 4.0 (not committed) | Picture 3(e) 'Pulley' (a render of the part's model: shape and proportions); the five parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read as 316L), examined and installed |
| S2 | [Simulation analysis of additive manufacturing support for military maintenance during operations (J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)](https://doi.org/10.1177/15485129261473305) (National Defence University (Finland), in SAGE's JDMS, 2026-08-27) | CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3) | the MT-LB fleet and its printable spares |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1 and S2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Picture 3(e) is a render of the pulley's model seen at about 43 deg to its axis: a wide rim with one groove a
   little behind its middle, a front face that is an annulus out to the rim and dished inside, and a hub tube that
   stands about a third of the diameter proud of the face.
2. No dimension is given anywhere, so the outside diameter is set at 100 mm (est.); the rest are fractions of it read
   from the picture once the view angle is undone. The hidden back is drawn dished like the front, leaving a 9 mm
   web.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 100 mm | est.: outside diameter of a small belt or cable pulley; S1 gives no size and does not say what the pulley drives — sets the scale; the rest are fractions of it read from S1 Picture 3(e) | +-35 % |
| `rim_w` | 35 mm | S1 Picture 3(e): rim about 0.35 of the diameter wide, once the about 43 deg view angle is undone | +-25 % relative |
| `dish_d` | 63 mm | S1 Picture 3(e): the front face is an annulus out to the rim, dished inside about 0.63 of the diameter | +-10 % relative |
| `dish_depth` | 14 mm | S1 Picture 3(e): the web sits well back from the front face (est. 0.4 of the rim width) | +-40 % |
| `web_t` | 9 mm | est.: web thickness behind the dish | +-40 % |
| `groove_w` | 12 mm | S1 Picture 3(e): one groove around the rim, a little behind its middle | +-30 % |
| `groove_depth` | 7 mm | est.: V-groove depth for a small belt or rope | +-40 % |
| `hub_od` | 30 mm | S1 Picture 3(e): hub tube about 0.30 of the diameter | +-15 % relative |
| `bore` | 18 mm | S1 Picture 3(e): bore about 0.6 of the hub tube | +-15 % relative |
| `hub_out` | 33 mm | S1 Picture 3(e): the hub tube stands about 0.33 of the diameter proud of the front face | +-30 % relative |

## What the evidence pins down

- a single-groove pulley: wide rim, dished front face, hub tube proud of the face (S1 Picture 3(e))
- printed in metal by LPBF, examined and installed in an MT-LB (S1)

## Still guessed

- every dimension
- which alloy
- what it drives (belt or cable) and where it sits
- **Plausible, not from evidence:** the absolute size
- **Plausible, not from evidence:** the groove's profile (a V with a flat bottom)
- **Plausible, not from evidence:** the dished back
- **Plausible, not from evidence:** no keyway or set-screw hole (none shows in the picture)

## Model and FT-1

- Bounding box 100.0 × 100.0 × 68.0 mm, volume 203.7 cm³ (1629.4 g in Maraging 300 by handbook density; 543.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.221x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.162 (up axis z, height 68.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.221 (up axis z, height 68.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis z, height 68.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole pulley at about 0.22x standing on the D40 plate, or a full-size 11 mm slice just off the axis (about 98 x 46 mm: the whole rim and the root of the hub tube) on the T3 plate

## Printing it on FT-1

At about 100 mm across and 68 mm long (an estimated size) the pulley fits FT-1 whole only at about 0.22x, standing on
the D40 plate (its length sets the limit). At full size, an 11 mm slice just off the axis (y 9.6 to 20.4 mm, clear of
the 18 mm bore so the piece stays in one) and cut to the back 46 mm lies flat on the T3 plate as a 98 x 46 mm piece:
the groove profile, the dish, the web and the hub tube's wall in section. LPBF in maraging steel or 316L, so a 316L
print on FT-1 matches the process.
