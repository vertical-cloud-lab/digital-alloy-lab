# NASA GRX-810 LPBF regeneratively cooled truncated-ideal-contour nozzle SN04 (ORCA, LOX/LCH4): reconstruction

Fuel-cooled nozzle of NASA's ORCA LOX/liquid-methane test assembly on MSFC Test Stand 115, behind a GRX-810 pentad injector with a center torch igniter and a copper chamber; GRX-810 is NASA Glenn's oxide-dispersion-strengthened NiCoCr alloy for parts that run above 1,000 C. SN04 glowed orange to yellow as the coolant flow was cut back and finished 91 starts with no erosion (S3).

Catalog row `nasa-grx-810-regen-nozzle-sn04` in [`../catalog.md`](../catalog.md). Process LPBF, material GRX-810. **Fidelity D**: only the test pressures, mixture ratios and the nozzle type (truncated ideal contour, integral manifolds and channels, L-PBF) are published (S3); thrust and every dimension are estimates, so this is a plausible envelope with the right topology.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grx-810-regen-nozzle-sn04.step`](nasa-grx-810-regen-nozzle-sn04.step), [`nasa-grx-810-regen-nozzle-sn04.stl`](nasa-grx-810-regen-nozzle-sn04.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S3 | [Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid Rocket Engines (AIAA-2024-0997, NTRS copy)](https://ntrs.nasa.gov/citations/20230017675) (NASA MSFC / GRC, 2024) | US-gov public domain | Table 1 (SN04 91 starts, 2,309.4 s, 542-756 psia, MR 2.68-3.11); text: truncated ideal contour, L-PBF with integral manifolds and channels, powder removal by shaker table, CT and cryogenic shock; Figs. 7, 10-12 |
| S1 | [Extreme temperature additively manufactured GRX-810 alloy development and hot-fire testing for liquid rocket engines (AIAA 2024-0997)](https://doi.org/10.2514/6.2024-0997) (AIAA (NASA authors), 2024) | copyrighted, cited only | publisher version of S3 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Published: test pressures (542-756 psia), mixture ratios, starts and duration (S3 Table 1); nozzle type.
2. Assumed a 2,000 lbf TS115 subscale class at 700 psia with Cf 1.5 for the throat (1.55 in).
3. Attach area ratio 3.5 and exit 10 with a 110 mm quadratic-Bezier bell (truncated ideal contour stand-in).
4. Plausible channels, integral forward and aft manifolds, bolted forward flange.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 2000 lbf | est.: TS115 subscale class (S3 gives pressures, not thrust) | +-50 % |
| `pc` | 700 psia | S3 Table 1: SN04 ran 542-756 psia (stated range; 700 taken) | +-8 % |
| `cf` | 1.5 - | est. | +-0.1 |
| `Dt` | 39.56 mm | derived: At = F / (Cf Pc) | +-25 % (from thrust) |
| `eps_attach` | 3.5 - | est.: nozzle bolted aft of the throat (S3 Fig. 10 TCA render) | +-1 |
| `eps_exit` | 10 - | est.: truncated ideal contour (S3) | +-4 |
| `inlet_angle` | 26 deg | est. | +-5 deg |
| `exit_angle` | 10 deg | est. | +-4 deg |
| `length` | 110 mm | est. | +-30 |
| `hot_wall` | 0.8 mm | est. | +-0.2 |
| `chan_h` | 1.8 mm | est. | unknown |
| `outer_wall` | 1.5 mm | est. | +-0.5 |
| `chan_w_inlet` | 1 mm | est. | unknown |
| `chan_count` | 64 count | plausible, not published | unknown |
| `manifold_w` | 9 mm | est. | +-3 |
| `manifold_h` | 7 mm | est. | +-3 |
| `flange_od` | 110 mm | est. | +-20 |
| `flange_t` | 9 mm | est. | +-3 |
| `bolts` | 12 count | est. | +-4 |
| `bolt_hole` | 6.6 mm | est. |  |

## What the evidence pins down

- L-PBF GRX-810 with integral manifolds and channels, no welding or brazing (S3)
- truncated ideal contour; fuel (LCH4) cooled, dumped to a flare stack (S3)
- SN04: 91 starts, 2,309.4 s at 542-756 psia, MR 2.68-3.11; local wall above 1,000 C (S3)

## Still guessed

- all dimensions
- **Plausible, not from evidence:** 2,000 lbf class and therefore the throat
- **Plausible, not from evidence:** attach area ratio 3.5, exit 10, 110 mm length
- **Plausible, not from evidence:** 64 channels (1.0 mm at the inlet, 1.8 mm deep, 0.8 mm hot wall)
- **Plausible, not from evidence:** integral manifolds' sizes, flange and bolts

## Model and FT-1

- Bounding box 143.8 × 143.9 × 110.0 mm, volume 186.4 cm³ (1565.9 g in GRX-810 by handbook density; 497.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.136x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.1 (up axis z, height 110.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.136 (up axis z, height 110.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.136 (up axis z, height 110.0 mm)
- Fine features: smallest wall 0.109 mm at 0.136 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.136 mm at 0.136 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the forward 11 mm of the nozzle (inlet ring with flange and manifold) as a 120 deg sector on the T3 plate

## Printing it on FT-1

About 125 mm across the exit and 110 mm long: a 0.14x whole-part print fits the D40 plate; a full-size 11 mm slice of
the inlet with 1.0 mm channels fits T3. GRX-810 is not an FT-1 alloy; use 316L or Inconel stand-ins.
