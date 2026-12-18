# MT-LB armored personnel carrier fastener (angle bracket), LPBF printed in a batch of 20 by the Finnish Defence Forces: reconstruction

A bracket ('fastener' in S1) from the MT-LB armored personnel carrier's spare parts catalog, one of five spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study; chosen with the vehicle's mechanics, and the one part printed as a batch (20 in one build, no supports) to measure print time for maintenance simulations (S1, S2).

Catalog row `fdf-mt-lb-fastener-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF (SLM280 Twin or EOS M290), 20 per build, no supports, material Maraging 300. **Fidelity C**: shape read from the photo of the 20 printed fasteners on the build plate (S1 Picture 3(b)) and sized so the model's volume equals the stated 20.6 cm3 per fastener (S1). The photo is oblique, so the proportions carry +-15-30 %. S1 names two alloys for the five parts, maraging steel 18Ni(300) and 316L, without saying which part used which; maraging steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fdf-mt-lb-fastener-lpbf.step`](fdf-mt-lb-fastener-lpbf.step), [`fdf-mt-lb-fastener-lpbf.stl`](fdf-mt-lb-fastener-lpbf.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): 23-36, Rautio and Valtonen)](https://doi.org/10.2478/jms-2022-0003) (National Defence University (Finland) and Aalto University, in the Journal of Military Studies, 2022) | CC BY-NC-ND 4.0 (not committed) | Picture 3(b), '20 printed Fasteners' on the build plate (shape and proportions); 'The fastener has optimal size and dimensions for AM. It was possible to build 20 parts at the same time. The printing volume of all these spare parts was 20 x 20.6 cm3', no supports, 2 h + 33 h + 2 h; SLM280 Twin and EOS M290; maraging steel 18Ni(300) and stainless steel ('361L', read as 316L); parts examined and installed |
| S2 | [Simulation analysis of additive manufacturing support for military maintenance during operations (J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)](https://doi.org/10.1177/15485129261473305) (National Defence University (Finland), in SAGE's JDMS, 2026-08-27) | CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3) | the MT-LB fleet of a mechanized battalion (77 vehicles); 18.5 % of the spare parts catalog judged printable, 300 metal and 30 plastic parts found suitable on closer inspection, 20 metal parts printed (1-67 h) |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1 and S2, and S2's text excerpts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Picture 3(b) shows the 20 fasteners standing on the build plate after printing: a thick base with two
   counterbored holes, an upright back wall with rounded top corners and two small holes, and a center rib from the
   base to about half the wall's height. The front row is seen at about 35 deg from above; heights and depths are
   corrected for that.
2. Every dimension is a fraction of the width W, and W is set so the model's volume is the stated 20.6 cm3 (S1). The
   result, about 43 mm wide, makes the bolt holes about M6 clearance, a plausible check.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `volume` | 20.6 cm3 | S1 'The printing volume of all these spare parts was 20 x 20.6 cm3' (stated, per fastener) | +-0.1 cm3 (stated); the model is scaled to it |
| `W` | 42.05 mm | set so the model's volume is the stated 20.6 cm3 (S1), with the proportions below from S1 Picture 3(b) — base and wall width; every other dimension is a fraction of it | +-12 % (from the proportions' uncertainty) |
| `base_h` | 12.61 mm | S1 Picture 3(b): base block about 0.30 of the width tall (front face, corrected for the camera's about 35 deg elevation) | +-20 % |
| `depth` | 26.91 mm | S1 Picture 3(b): base about 0.64 of the width deep, wall included (top face corrected for the elevation) | +-20 % |
| `wall_t` | 6.31 mm | S1 Picture 3(b): back wall about 0.15 of the width thick (its top face) | +-30 % |
| `wall_h` | 27.33 mm | S1 Picture 3(b): wall about 0.65 of the width above the base | +-15 % |
| `bolt_hole` | 7.15 mm | S1 Picture 3(b): through hole about 0.17 of the width (about M6 clearance) | +-20 % |
| `cbore` | 10.09 mm | S1 Picture 3(b): counterbore about 0.24 of the width, shallow | +-20 % |
| `hole_pitch` | 23.55 mm | S1 Picture 3(b): bolt holes about 0.56 of the width apart | +-10 % |
| `wall_hole` | 2.73 mm | S1 Picture 3(b): two small holes near the wall's top corners | +-30 % |
| `rib_w` | 6.73 mm | S1 Picture 3(b): center rib about 0.16 of the width, reaching about half the wall's height | +-30 % |

## What the evidence pins down

- an angle bracket: a thick base with two counterbored holes, an upright wall with two small holes near its rounded top corners and a center rib (S1 Picture 3(b))
- 20.6 cm3 each, 20 per build, no supports, 2 h + 33 h + 2 h (S1)
- examined and installed on an MT-LB (S1)

## Still guessed

- which alloy
- the bolt size (about M6 from the scaled hole)
- where on the MT-LB it goes and what it fastens (S1 does not say)
- **Plausible, not from evidence:** the rib's exact slope
- **Plausible, not from evidence:** the hole positions in depth
- **Plausible, not from evidence:** fillet radii
- **Plausible, not from evidence:** the hidden back face (plain)

## Model and FT-1

- Bounding box 42.0 × 26.9 × 39.9 mm, volume 20.6 cm³ (164.8 g in Maraging 300 by handbook density; 55.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.557x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.409 (up axis y, height 26.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.557 (up axis y, height 26.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.376 (up axis y, height 26.91 mm)
- Fine features: none flagged
- Full-size section that fits: the back 11 mm of the bracket lying on its back (the wall with its two holes and the root of the rib, about 43 x 40 x 11 mm), full size on the T3 plate

## Printing it on FT-1

At about 43 x 28 x 41 mm the bracket does not fit FT-1 whole at full size (both build heights are under its
smallest side); whole, it fits at about 0.55x on the D40 plate lying on its back. At full size, the back 11 mm (the
wall with its two holes and the root of the rib, lying on its back) fits the T3 plate. The real part was LPBF in
maraging steel or 316L; 316L on FT-1 is the closer match.
