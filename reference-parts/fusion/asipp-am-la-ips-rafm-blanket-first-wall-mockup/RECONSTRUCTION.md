# ASIPP small-scale breeding-blanket mock-up printed in LA-IPS low-activation steel, U-shaped first wall with cooling channels (stand-in): reconstruction

First wall and box of a water-cooled breeding-blanket module: the plasma-facing wall carries the cooling channels, and the box holds the ceramic breeder and beryllide multiplier.

Catalog row `asipp-am-la-ips-rafm-blanket-first-wall-mockup` in [`../catalog.md`](../catalog.md). Process Metal AM (process for the mock-up not stated; ASIPP lists L-PBF for blanket steel parts), material LA-IPS RAFM steel. **Fidelity D**: S1 shows the mock-up's CAD and a photo of the printed part but gives no dimension; the model is a stand-in with that layout and assumed sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `asipp-am-la-ips-rafm-blanket-first-wall-mockup.step` and `asipp-am-la-ips-rafm-blanket-first-wall-mockup.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [R&D Status in Manufacturing and Assembly of Tritium Breeding Blanket Component (IAEA Technical Meeting on Tritium Breeding Blankets and Associated Neutronics, 2025, abstract and slides)](https://conferences.iaea.org/event/406/contributions/37069/) (Institute of Plasma Physics, Chinese Academy of Sciences (ASIPP), 2025) | abstract and slides, cited only | an additive manufacturing route for blanket modules (integrated forming of steel parts, then W coating); LA-IPS steel designed for AM, with tensile, creep and He-irradiation data; large LA-IPS parts printed crack-free with substrate heating and post-fusion heat treatment; a small-scale mock-up printed with the optimized process (slide 28); an L-PBF machine (2 x 2 x 2.5 m) for large blanket RAFM parts and EB-PBF for W coating; WCCB coolant water at 15.5 MPa, 285/325 C; 2 mm W armor |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Stand-in after slide 28 of S1: a 120 x 110 x 100 mm box whose 20 mm first wall wraps the front and both sides with 25 mm outer corners, a 20 mm back plate and floor, and an 80 x 70 mm breeder cavity open at the top. Three U-shaped loops of 8 mm square channel run 6 mm under the first wall's face, 20 mm apart, and exit through the back plate as six ports. Every size is assumed.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 120 mm | est.: mock-up width (not published) | +-60 |
| `depth` | 110 mm | est.: front-to-back depth (not published) | +-60 |
| `height` | 100 mm | est.: height (not published) | +-60 |
| `fw_t` | 20 mm | est.: U-shaped first-wall thickness | +-8 |
| `back_t` | 20 mm | est.: back plate with the channel ports | +-8 |
| `floor_t` | 20 mm | est.: floor under the breeder cavity | +-8 |
| `corner_r` | 25 mm | est.: outer radius where the first wall turns from front to side (slide 28 of S1) | +-10 |
| `chan` | 8 mm | est.: square cooling channel (S1 says the blanket's channels are square; size not given) | +-4 |
| `chan_in` | 6 mm | est.: steel between a channel and the plasma-side face | +-3 |
| `chan_z` | 30 mm | est.: height of the lowest of three channel loops (loops 20 mm apart) | +-10 |

## What the evidence pins down

- a small-scale blanket mock-up printed in LA-IPS low-activation RAFM steel by ASIPP (S1, slide 28)
- its layout: a box with a first wall wrapping the front and sides, serpentine cooling channels inside, and ports at the back (S1, slide 28)
- large LA-IPS parts printed crack-free with substrate heating and post-fusion heat treatment (S1, slide 27)
- the WCCB blanket's coolant (water at 15.5 MPa, 285/325 C) and 2 mm tungsten armor (S1)

## Still guessed

- every dimension
- the channels' number, shape, size and routing (the CAD shows serpentines)
- whether the mock-up carries a tungsten layer or any test
- **Plausible, not from evidence:** a 120 x 110 x 100 mm box with a 20 mm U-shaped first wall and 25 mm outer corners
- **Plausible, not from evidence:** three U-shaped loops of 8 mm square channel in the first wall, 6 mm under its face, open at the back
- **Plausible, not from evidence:** an 80 x 70 mm breeder cavity, open at the top, over a 20 mm floor

## Model and FT-1

- Bounding box 120.0 × 110.0 × 100.0 mm, volume 790.9 cm³ (None g in LA-IPS RAFM steel by handbook density; 2111.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.15x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.11 (up axis z, height 100.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.15 (up axis z, height 100.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.136 (up axis z, height 100.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of one first-wall corner through a channel loop

## Printing it on FT-1

About 120 x 110 x 100 mm, so it does not fit FT-1 whole. A full-size 11 mm slice of one first-wall corner is cut (print/): the 20 mm wall turning a 25 mm corner with one 8 mm channel opened as a groove by the cut. FT-1 would print it in 316L, not LA-IPS; the sizes are stand-ins.
