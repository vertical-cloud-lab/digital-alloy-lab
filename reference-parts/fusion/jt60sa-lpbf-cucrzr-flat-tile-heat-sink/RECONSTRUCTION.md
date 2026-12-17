# JT-60SA alternative W divertor target: LPBF CuCrZr flat-tile heat sink with finned rectangular channel (98 mm mock-up): reconstruction

Heat sink of a flat-tile tungsten divertor target designed for more than 15 MW/m2 in JT-60SA.

Catalog row `jt60sa-lpbf-cucrzr-flat-tile-heat-sink` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity D**: the 98 x 98 mm footprint, the 3 mm W / 1 mm interlayer stack and the channel-width variants are on S2's slides; the heights, fins and roof are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `jt60sa-lpbf-cucrzr-flat-tile-heat-sink.step` and `jt60sa-lpbf-cucrzr-flat-tile-heat-sink.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor (IAEA FEC 2025 synopsis)](https://conferences.iaea.org/event/392/contributions/35734/attachments/19767/33819/RICHOU_TECH.pdf) (CEA IRFM and partners, 2025) | copyrighted, cited only | flat-tile alternative for > 15 MW/m2, AM heat sink; fig. 2 right (98 mm mock-up) |
| S2 | [Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)](https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf) (CEA IRFM for EUROfusion WPDIV, 2024-10-15) | copyrighted, cited only | 98 x 98 mm mock-up; flat tile with rectangular + fin channel; W 3 mm; interlayer 1 mm; channel widths 27/40/50 mm (HV27/HV40/HV50); 98.2 % dense; 20 bar, 7 m/s, 40 C |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Square CuCrZr block with a 40 mm wide rectangular channel; transverse fins hang from the channel roof on the heated side, as in hypervapotron designs. The 1 mm Cu interlayer and 3 mm W tiles sit on top (not modeled).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `size` | 98 mm | S2: 98 x 98 mm mock-up | +-0 |
| `hs_h` | 30 mm | S2 sketch: heat sink about 30 mm (est. reading) | +-5 |
| `ch_w` | 40 mm | S2: channel width variants 27, 40 and 50 mm; the 40 mm one modeled | +-0 |
| `ch_h` | 7 mm | est.: channel height (bulk flow plus fins) | +-2 |
| `fin_h` | 3 mm | est.: hypervapotron-type fins | +-1 |
| `fin_pitch` | 5 mm | est. | +-2 |
| `fin_t` | 2 mm | est. | +-1 |
| `roof` | 4 mm | est.: CuCrZr between fin roots and the interlayer | +-1.5 |
| `w_thk` | 3 mm | S2: W armor 3 mm (not modeled) | +-0 |
| `cu_thk` | 1 mm | S2: interlayer 1 mm (not modeled) | +-0 |

## What the evidence pins down

- 98 x 98 mm LPBF CuCrZr mock-up, 98.2 % dense (S2)
- flat tile concept with a rectangular finned channel for more than 15 MW/m2 (S1, S2)
- cooling 20 bar, 7 m/s, 40 C (S2)

## Still guessed

- the internal fin geometry
- the water connections
- **Plausible, not from evidence:** fin height, pitch and thickness
- **Plausible, not from evidence:** the 30 mm heat-sink height
- **Plausible, not from evidence:** the channel running straight through

## Model and FT-1

- Bounding box 98.0 × 98.0 × 30.0 mm, volume 265.2 cm³ (2358.0 g in CuCrZr by handbook density; 708.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.367x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.258 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.153 (up axis x, height 98.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 98 x 45 x 11 mm top slice across the channel (roof and fins)

## Printing it on FT-1

98 mm square does not fit T3 (47 mm deep); print a 45 mm wide full-size slice across the channel, 11 mm tall from the top: the roof, fins and channel side walls.
