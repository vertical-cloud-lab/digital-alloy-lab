# JT-60SA enhanced W divertor: CEA LPBF CuCrZr hypervapotron heat-sink mock-up 'HV Chevron' (260 mm, HADES-tested to 25 MW/m2): reconstruction

Hypervapotron heat sink for a flat-tile tungsten divertor target, printed in CuCrZr with self-supporting chevron fins.

Catalog row `jt60sa-lpbf-cucrzr-flat-tile-heat-sink` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity B**: S3 figs. 1 and 3 are dimensioned drawings of the printed part (section, lengths, fin layout); the transition lofts, the aperture height and the apex flat are scaled from S3 fig. 3.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `jt60sa-lpbf-cucrzr-flat-tile-heat-sink.step` and `jt60sa-lpbf-cucrzr-flat-tile-heat-sink.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor (IAEA FEC 2025 pre-print, IAEA-CN-316/3023)](https://conferences.iaea.org/event/392/contributions/35734/) (CEA IRFM, CEA LITEN, IPP, FZJ, F4E and partners, 2025) | copyrighted, cited only | sec. 3: LPBF CuCrZr chevron and diagonal mock-ups, HIP, HADES up to 24 MW/m2 without CHF; fig. 7 mock-ups |
| S2 | [Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)](https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf) (CEA IRFM for EUROfusion WPDIV, 2024-10-15) | copyrighted, cited only | enhanced flat-tile concept; 15 MW/m2 target; earlier 98 x 98 mm LPBF mock-up |
| S3 | [Promising cooling concepts for enhanced JT-60SA tungsten actively cooled divertor (Nucl. Mater. Energy, 102030)](https://doi.org/10.1016/j.nme.2025.102030) (CEA IRFM, CEA LITEN, F4E, Universidad Politecnica de Madrid (EUROfusion WPDIV), 2025) | CC BY 4.0 | fig. 1 fin layouts (21 mm channel, 18 mm fins span, 1.5 mm side slots, 3 mm fins and gaps, 4 mm tall, R1.5 roots, 60 deg chevron); fig. 3a section (32 x 32.7 mm, 5.5 mm walls, 55 deg roof, 9 mm heated wall); fig. 3b lengths 32 + 25 + 146 + 25 + 32 mm and 5 mm apertures; table 2 LPBF parameters; fig. 6 hardness; fig. 7 HADES |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 260 mm prism of S3's pentagonal section. Inside, the 146 mm finned channel (21 mm wide at the fin tops, 55 deg walls to an apex 5.5 mm under the top) sits on a 4 mm fin layer over a 9 mm heated wall; the fin layer has two 1.5 mm side slots and V grooves 3 mm wide with round roots at 12 mm axial pitch, leaving 3 mm chevron fins. Ruled lofts take the channel to an 11 mm round section over 25 mm at each end, and 5 mm apertures run through the 32 mm solid ends.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 260 mm | S3 fig. 3b: 260 mm overall (32 + 25 + 146 + 25 + 32) | +-0 |
| `end_len` | 32 mm | S3 fig. 3b: 32 mm solid end each side | +-0 |
| `trans_len` | 25 mm | S3 fig. 3b: 25 mm transition each side | +-0 |
| `fin_len` | 146 mm | S3 fig. 3b: 146 mm finned length | +-0 |
| `width` | 32 mm | S3 fig. 3a: 32 mm wide | +-0 |
| `height` | 32.7 mm | S3 fig. 3a: 32.7 mm high | +-0 |
| `wall` | 5.5 mm | S3 text and fig. 3a: 5.5 mm walls | +-0 |
| `roof` | 55 deg | S3 fig. 3a: 55 deg roof faces (self-supporting) | +-0 |
| `heated` | 9 mm | S3 fig. 3a: 9 mm from the heated face to the groove roots | +-0 |
| `ch_w` | 21 mm | S3 fig. 1: 21 mm channel at the fins | +-0 |
| `fin_span` | 18 mm | S3 fig. 1: 18 mm finned width | +-0 |
| `fin_t` | 3 mm | S3 fig. 1: 3 mm fins, normal to the fin | +-0 |
| `gap` | 3 mm | S3 fig. 1: 3 mm grooves, normal to the fin | +-0 |
| `fin_h` | 4 mm | S3 fig. 1d: 4 mm fin height | +-0 |
| `arm` | 30 deg | S3 fig. 1a: 60 deg included angle, so arms 30 deg from the axis (S3's text says 60 deg to the flow; the figure is followed) | +-2 |
| `apex_z` | 27.2 mm | derived: 32.7 - 5.5; inner apex flattened there | +-0.5 |
| `ap_d` | 5 mm | S3 fig. 3b: 5 mm apertures through the ends | +-0 |
| `ap_z` | 18 mm | est.: aperture height above the heated face, scaled from S3 fig. 3a | +-1 |
| `tr_d` | 11 mm | est.: small end of each transition, S3 fig. 3a | +-1.5 |

## What the evidence pins down

- 260 x 32 x 32.7 mm pentagonal bar, 5.5 mm walls, 55 deg self-supporting roof, 9 mm heated wall (S3)
- chevron fins: 60 deg included, 3 mm fins and grooves, 4 mm tall, R1.5 roots, 18 mm span, 1.5 mm side slots, 146 mm long (S3)
- FS271M; HIP 980 C/2 h, 150 C/min gas quench, 580 C/2 h age; 99.6 % dense (S3)
- HADES: 100 cycles each at 10 and 15 MW/m2; 25 MW/m2 in the second flow direction (S3)

## Still guessed

- the transition shape
- the machined outer shape after HIP (2.5 mm stock on each face)
- **Plausible, not from evidence:** ruled lofts from a 11 mm round end to the channel section
- **Plausible, not from evidence:** aperture axis 18 mm above the heated face
- **Plausible, not from evidence:** flat apex at 27.2 mm

## Model and FT-1

- Bounding box 260.0 × 32.0 × 32.7 mm, volume 175.1 cm³ (1557.0 g in CuCrZr by handbook density; 467.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.344x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis y, height 32.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.137 (up axis z, height 32.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0794 (up axis z, height 32.7 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 32 x 11 mm piece of the heated wall and fin layer, face down

## Printing it on FT-1

Print a full-size 100 mm piece of the finned channel, heated face down, on T3 (32 mm wide, cut to 11 mm tall it keeps the 9 mm heated wall and the fin roots), or the whole bar's middle 100 mm standing on D40 at reduced height. The chevron grooves and the 55 deg roof are the features to check.
