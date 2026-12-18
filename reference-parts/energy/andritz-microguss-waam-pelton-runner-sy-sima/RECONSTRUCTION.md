# Andritz MicroGuss Pelton runner for Sy-Sima, 5,020 mm (WAAM buckets on a forged disc): reconstruction

Runner of a vertical Pelton turbine at the Sy-Sima power plant in Norway: water jets from the nozzles hit the buckets at 885 m head and spin the 38 t wheel at 300 rpm, driving two 315 MW generators. Andritz's MicroGuss process deposits the bucket material by automated wire-arc welding onto a forged disc, so about a third of the mass is AM (S1, S2).

Catalog row `andritz-microguss-waam-pelton-runner-sy-sima` in [`../catalog.md`](../catalog.md). Process WAAM (MicroGuss automated arc welding), material Steel (grade not stated). **Fidelity D**: Only the OD (5,020 mm), mass (38 t), head, speed and rating are published; the disc, 22 buckets and their shape are sized from standard Pelton proportions to give the stated OD.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`andritz-microguss-waam-pelton-runner-sy-sima.step`](andritz-microguss-waam-pelton-runner-sy-sima.step), [`andritz-microguss-waam-pelton-runner-sy-sima.stl`](andritz-microguss-waam-pelton-runner-sy-sima.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sy-Sima, Norway: world's largest MicroGuss Pelton runner](https://www.andritz.com/hydro-en/hydronews/hn33/sy-sima-norway) (ANDRITZ Hydro, Hydro News 33, 2019) | copyrighted, cited only | 5,020 mm OD, 630 MW (2 x 315 MW), 885 m head, 300 rpm, made at Ravensburg, June 2019 (catalog row) |
| S2 | [Cutting edge: manufacturing for a demanding market](https://andritz.com/hydro-en/hydronews/hn-europe/manufacturing) (ANDRITZ Hydro, Hydro News Europe, n.d.) | copyrighted, cited only | MicroGuss as wire-arc additive welding; 38 t per runner, about one third by AM (via search summary; page timed out) |
| S3 | [Welding Pelton runners](https://www.renewableenergyworld.com/?p=728919718) (Renewable Energy World, n.d.) | copyrighted, cited only | MicroGuss since 1992; more than 370 runners in operation (via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives OD, rating, head and speed; S2 the 38 t mass and the AM share.
2. A revolved forged disc (350 mm hub radius, thin web, 2,000 mm rim radius) carries 22 buckets of 780 mm width on a
   5,020 mm OD. Each bucket is a block with two spherical cups (300 mm), a splitter ridge and a tip notch. The bucket
   count and shape follow standard Pelton proportions for the 257 mm jet that 315 MW at 885 m implies.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 5020 mm | S1 (stated): runner outer diameter 5,020 mm | stated |
| `mass` | 38000 kg | S2: 38 t per runner (about one third deposited by AM) | stated |
| `buckets` | 22 count | est.: typical Pelton with a ~4.4 m pitch circle at 885 m | +-4 |
| `jet_dia` | 257 mm | est.: from 315 MW per unit, 885 m, 6 jets (Q about 39 m3/s, v about 127 m/s) | +-25 % |
| `bucket_width` | 780 mm | est.: about 3.2 x jet diameter (standard Pelton proportion) | +-20 % |
| `bucket_depth` | 460 mm | est.: radial depth of the bucket | +-25 % |
| `bucket_thick` | 400 mm | est.: tangential extent incl. the bucket back | +-25 % |
| `cup_radius` | 300 mm | est. | +-25 % |
| `disc_rim_r` | 2000 mm | est.: radius where the buckets meet the disc | +-10 % |
| `hub_r` | 350 mm | est. | +-20 % |
| `disc_web` | 110 mm | est.: web thickness | +-30 % |

## What the evidence pins down

- 5,020 mm outer diameter, 630 MW (2 x 315 MW) at 885 m head, 300 rpm, made at Ravensburg 2019 (S1)
- MicroGuss as wire-arc additive welding; 38 t per runner; about one third by AM (S2)
- MicroGuss since 1992, more than 370 runners in operation (S3)

## Still guessed

- bucket count, size and shape
- disc profile
- the steel grade
- which volume is deposited
- **Plausible, not from evidence:** 22 buckets of 780 mm width with two cups, a splitter and a tip notch
- **Plausible, not from evidence:** a forged disc with a 700 mm bore and a thin web
- **Plausible, not from evidence:** bucket count (not stated)
- **Plausible, not from evidence:** 13Cr4Ni martensitic stainless steel (est.; 7.85 g/cm3 handbook density used here)

## Model and FT-1

- Bounding box 5020.0 × 5025.8 × 780.0 mm, volume 4883951.2 cm³ (38339016.9 g in Steel (grade not stated) by handbook density; 13040149.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0094x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0094 (up axis z, height 780.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0071 (up axis z, height 780.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0041 (up axis z, height 780.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 mm arc slice of one bucket's lip, 11 mm thick, cut from the model at full size; the bucket's splitter ridge and cup edge on the T3 plate

## Printing it on FT-1

A 5 m wheel is far beyond FT-1. A full-size 11 mm slab of a bucket lip (splitter and notch edge) fits the T3 plate.
