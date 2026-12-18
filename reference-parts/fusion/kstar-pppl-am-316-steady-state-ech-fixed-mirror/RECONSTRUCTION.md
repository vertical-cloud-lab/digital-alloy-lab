# KSTAR ECH launcher: PPPL printed 316 stainless steady-state fixed mirror (water-cooled; copper face brazed on): reconstruction

Water-cooled fixed mirror of a KSTAR electron cyclotron heating launcher, printed in 316 stainless steel.

Catalog row `kstar-pppl-am-316-steady-state-ech-fixed-mirror` in [`../catalog.md`](../catalog.md). Process metal powder-bed printing (laser, est.), material 316L. **Fidelity C**: the 8 mm channels, the 0.75 mm copper face and the print accuracy are stated in S1; the 76 x 114 mm face is from PPPL's 2013 design (S3) checked against S1 fig. 4's rule; the channel count and pitch, the back rib and the stubs are scaled from S1 figs. 3-4.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kstar-pppl-am-316-steady-state-ech-fixed-mirror.step` and `kstar-pppl-am-316-steady-state-ech-fixed-mirror.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Steady-State Mirrors for the KSTAR ECH Launchers (PPPL-5157; SOFE 2015)](https://bp-pub.pppl.gov/pub_report/2015/PPPL-5157%20REPORT.pdf) (Princeton Plasma Physics Laboratory, 2015) | US government work (DOE contract report) | sec. IV-V: printed 316 block with 8 mm channels, 0.75 mm brazed Cu face, 84 W/cm2 peak, 305 cm/s water, 10.6 psi drop; accuracy 0.2 mm internal and 0.4 mm overall; fig. 3 printed and sectioned blocks (six bores); fig. 4 block and finished weldment beside a 12 in rule; shipped to NFRI 2014 |
| S2 | [Design of ECH launcher for KSTAR advanced tokamak operation (Fusion Eng. Des. 151, 111395)](https://doi.org/10.1016/j.fusengdes.2019.111395) (National Fusion Research Institute (now KFE) and partners, 2020) | copyrighted, cited only | launcher mirrors described as copper brazed with stainless steel; 157 C predicted peak; 316L |
| S3 | [Development of Steady-State Mirrors for the KSTAR ECH Launchers (PPPL-4916; SOFE 2013)](https://bp-pub.pppl.gov/pub_report/2013/PPPL-4916.pdf) (Princeton Plasma Physics Laboratory, 2013) | US government work (DOE contract report) | fixed-mirror face 3.00 x 4.50 in; six series channels; 0.24 cm minimum wall between coolant and surface |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 114.3 x 76.2 x 19 mm steel block with six 8 mm channels across it at 12 mm pitch, 2.4 mm under the face, joined in series by U-turns at alternating ends, so the inlet and outlet both leave one short side through two 150 mm tube stubs. A sloped rib along one long edge of the back sets the launcher tilt; four tapped holes mount it. The 0.75 mm brazed copper sheet is not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 114.3 mm | est.: 4.50 in face length of PPPL's 2013 design of the same mirror (S3), consistent with S1 fig. 4's rule | +-10 |
| `wid` | 76.2 mm | est.: 3.00 in face width (S3), consistent with S1 fig. 4 | +-8 |
| `thk` | 19 mm | est.: S1 fig. 3 sectioned block, about 2.4 channel diameters | +-5 |
| `ch_d` | 8 mm | S1 sec. IV: 8 mm [0.31 in] coolant flow path | +-0 |
| `ch_n` | 6 count | est.: six bores on the sectioned block in S1 fig. 3; six series channels in S3 | +-0 |
| `ch_pitch` | 12 mm | est.: S1 fig. 3, six bores across about 76 mm | +-3 |
| `web` | 2.4 mm | est.: S3's 0.24 cm minimum wall between coolant and face | +-1 |
| `end` | 7 mm | est.: channel ends and U-turns inside the block's short edges | +-3 |
| `wedge_h` | 40 mm | est.: S1 figs. 3-4, sloped rear rib rising behind the plate | +-10 |
| `wedge_base` | 34 mm | est.: S1 figs. 3-4 | +-10 |
| `wedge_top` | 8 mm | est.: flat top of the rib | +-4 |
| `stub_od` | 9.5 mm | est.: 3/8 in tube, S1 fig. 4 against the 12 in rule | +-2 |
| `stub_id` | 7.5 mm | est. | +-1.5 |
| `stub_len` | 150 mm | est.: S1 fig. 4 against the 12 in rule | +-20 |
| `tap` | 4.2 mm | est.: M5 tap drill for the mounting holes on the back (S1 fig. 3) | +-1 |

## What the evidence pins down

- printed 316 stainless block with 8 mm water channels inside; 0.75 mm copper face brazed on and machined (S1)
- 84 W/cm2 peak; 305 cm/s water; 10.6 psi drop; accuracy 0.2 mm inside, 0.4 mm overall (S1)
- shipped to NFRI in 2014 for KSTAR's ECH launchers (S1)

## Still guessed

- the face curvature
- the back saddle's shape
- the series routing
- **Plausible, not from evidence:** six straight channels in series with U-turns at alternating ends
- **Plausible, not from evidence:** full-length sloped rib on the back
- **Plausible, not from evidence:** inlet and outlet stubs leaving the same short side
- **Plausible, not from evidence:** four tapped holes on the back
- **Plausible, not from evidence:** flat face (the real face focuses the beam; its curvature is not published)

## Model and FT-1

- Bounding box 114.3 × 226.2 × 59.0 mm, volume 249.2 cm³ (1981.5 g in 316L by handbook density; 665.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.186x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.186 (up axis z, height 59.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.146 (up axis z, height 59.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0891 (up axis x, height 114.3 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 47 x 11 mm slab of the face side with the six channels

## Printing it on FT-1

Print a full-size 11 mm slab of the face side (the 2.4 mm web over six 8 mm channels and two U-turns), face down, on T3; 316L is FT-1's second powder and the same family as the original.
