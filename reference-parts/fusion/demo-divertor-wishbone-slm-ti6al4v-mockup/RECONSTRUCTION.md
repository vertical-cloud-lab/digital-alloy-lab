# EU-DEMO divertor cassette 'wishbone' attachment: SLM Ti-6Al-4V ELI mock-up: reconstruction

Titanium spring-like fixture that holds a divertor cassette to the vacuum vessel while letting it expand.

Catalog row `demo-divertor-wishbone-slm-ti6al4v-mockup` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: the shape is read from S1's photo of the printed and milled mock-ups and scaled from the 15 cm rule in the same photo (+-20 % or more, since the parts sit behind the rule); no drawing dimensions are published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `demo-divertor-wishbone-slm-ti6al4v-mockup.step` and `demo-divertor-wishbone-slm-ti6al4v-mockup.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Experiences of additive manufacturing for nuclear fusion applications: the case of the wishbone of the divertor of DEMO project (JCM 2022, Springer)](https://doi.org/10.1007/978-3-031-15928-2_90) (University of Trieste, University of Udine, Consorzio CREATE, IPP, 2023) | publisher copyright, cited only | Concept Laser M2 Cusing; Ti-6Al-4V ELI; 840 C / 2 h stress relief; fig. 2b design, fig. 6 photo with a 15 cm rule |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Side profile (the head, the slot and the hooked arm, a solid column on the far side) extruded through the depth, trimmed to the stadium-shaped plan seen in the photo, with the two pin bores and the lug bore drilled. Sizes come from the 15 cm rule in S1 fig. 6.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 115 mm | S1 fig. 6: stadium-shaped top about 115 mm long (scaled from the 15 cm rule) | +-20 % |
| `wid` | 65 mm | S1 fig. 6: about 65 mm deep (scaled, foreshortened) | +-25 % |
| `height` | 120 mm | S1 fig. 6: about 120 mm tall (scaled, foreshortened) | +-25 % |
| `top_h` | 45 mm | S1 fig. 6: upper block with the two pin bores | +-25 % |
| `bore` | 30 mm | S1 fig. 6: two pin bores about 30 mm across | +-20 % |
| `bore_pitch` | 56 mm | S1 fig. 6: bore spacing | +-20 % |
| `slot_h` | 18 mm | S1 fig. 6: slot between the upper block and the hooked arm | +-30 % |
| `arm_h` | 26 mm | S1 fig. 6: hooked arm thickness | +-30 % |
| `lug_bore` | 17 mm | S1 fig. 6: lug bore about 17 mm | +-25 % |
| `column_w` | 42 mm | S1 fig. 6: solid right-hand column joining the top and the base | +-30 % |

## What the evidence pins down

- SLM Ti-6Al-4V ELI on a Concept Laser M2 Cusing, stress-relieved at 840 C for 2 h (S1)
- two pin bores in a stadium-shaped head and a hooked arm with a third bore (S1 fig. 6)
- a milled twin from forged Ti-6Al-4V ELI for comparison (S1)

## Still guessed

- every size to +-20 % or more
- the arm's exact curve
- **Plausible, not from evidence:** the arc of the hooked arm
- **Plausible, not from evidence:** the column width
- **Plausible, not from evidence:** bores drawn straight through

## Model and FT-1

- Bounding box 115.0 × 65.0 × 120.0 mm, volume 571.5 cm³ (2531.6 g in Ti-6Al-4V by handbook density; 1525.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.215x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.169 (up axis y, height 65.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.215 (up axis y, height 65.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.13 (up axis x, height 115.0 mm)
- Fine features: none flagged
- Full-size section that fits: the head's middle 47 mm, 11 mm tall, with both bores, full size

## Printing it on FT-1

About 115 x 65 x 120 mm, so the whole part fits FT-1 only at about 0.2x. Better: a full-size 11 mm slice of the head with both 30 mm bores, trimmed to the middle 47 mm of its depth so it fits T3 (about 108 x 47 x 11 mm), in Ti-6Al-4V's place AlSi10Mg or 316L.
