# Reduced-size LPBF CuCrZr 'Hyperlens' acceleration-grid prototype for a neutral beam injector (DTT NBI R&D): reconstruction

Water-cooled copper-alloy grid that accelerates the ion beam in a neutral beam injector.

Catalog row `dtt-nbi-am-acceleration-grid` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity D**: only a photo is published (S1 fig. 3): a plate with tube stubs along two edges. Size, channels and thickness are estimated; beam apertures are not visible in the as-built part and are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `dtt-nbi-am-acceleration-grid.step` and `dtt-nbi-am-acceleration-grid.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laser powder bed fusion of CuCrZr for nuclear fusion acceleration components (IPAC 2023, THPM024)](https://doi.org/10.18429/jacow-ipac2023-thpm024) (INFN Padova, Consorzio RFX, University of Padova, 2023) | CC BY 4.0 (JACoW); cited only | EOS M280, 400 W fiber laser, N2; >99 % dense; 550 C / 60 min age: 165 HV0.3, ~320 W/(m K); fig. 3 reduced-dimension Hyperlens grid |
| S2 | [The implementation of the metal additive manufacturing for the DTT experiment](https://doi.org/10.1016/j.fusengdes.2025.115238) (Consorzio RFX and partners, 2025) | copyrighted, cited only | DTT AM programme |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plate with five tube stubs along the top edge and five along one side, as in the photo, each feeding a blind channel through the plate's mid-thickness. The two channel sets cross in the model; the real routing is not published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `l` | 110 mm | est.: plate length, from the photo's proportions | +-30 |
| `h` | 70 mm | est.: plate height | +-20 |
| `t` | 8 mm | est.: plate thickness | +-3 |
| `n_top` | 5 count | S1 fig. 3: five tube stubs along the top edge | +-0 |
| `n_side` | 5 count | S1 fig. 3: five tube stubs along the side edge | +-1 |
| `stub_od` | 7 mm | est. | +-2 |
| `stub_id` | 3 mm | est.: cooling channel bore | +-1 |
| `stub_l` | 6 mm | est. | +-2 |

## What the evidence pins down

- LPBF CuCrZr on an EOS M280 (400 W fiber laser, nitrogen), > 99 % dense (S1)
- aged 550 C for 60 min: 165 HV0.3 and ~320 W/(m K) (S1)
- printed upright, slight overheating at the top; to be machined and tested (S1)

## Still guessed

- the grid's size, channels and any apertures
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** the internal channel routing

## Model and FT-1

- Bounding box 116.0 × 8.0 × 76.0 mm, volume 58.1 cm³ (516.3 g in CuCrZr by handbook density; 155.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.618x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.618 (up axis y, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.274 (up axis y, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 76.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top 11 mm strip with the five stubs, full size

## Printing it on FT-1

About 116 x 8 x 76 mm. Printed upright like the original, a full-size 11 mm tall strip of the top edge (stubs and channel starts) fits T3.
