# NASA MSFC MET1 1K lbf LOX/methane regeneratively cooled chamber (one-piece LPBF GRCop-84, welded inlet manifold): reconstruction

1,000 lbf LOX/liquid-methane regeneratively cooled chamber, a scaled-down META4 for small in-space engines or clusters: the methane coolant enters a welded-on aft inlet manifold, runs forward through integral channels and feeds a 32-element SLM Inconel 625 shear-coax injector. First unit PH127: 5 starts, 30 s in 2017; the fuel did not heat enough, so a scalloped hot-wall version followed (S2).

Catalog row `nasa-met1-1k-lox-ch4-chamber` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity C**: bore (3 in), chamber pressure (350 psia) and thrust (1K lbf) are stated in S2 Table 1 and text; the throat follows with an estimated Cf; L*, nozzle, channels and manifolds are typical or plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-met1-1k-lox-ch4-chamber.step`](nasa-met1-1k-lox-ch4-chamber.step), [`nasa-met1-1k-lox-ch4-chamber.stl`](nasa-met1-1k-lox-ch4-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA 2018-4625)](https://doi.org/10.2514/6.2018-4625) (AIAA (NASA MSFC authors), 2018) | copyrighted, cited only | MET1 chamber figures pp. 16-19 (the same text as the NTRS copy S2) |
| S2 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625, NTRS copy)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1: PH127 (MET1) injector, Inconel 625, 32 shear-coax elements, Dc 3 in, 350 psia; MET1 text; Fig. 18 |
| S3 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | MET1 text and Fig. 21 concept image: one-piece chamber, SLM Inconel 625 injector |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S2 Table 1): Dc 3 in, 350 psia, 32 shear-coax elements; 1K lbf class (S2, S3).
2. Throat from At = F / (Cf Pc) with Cf 1.40 (estimate for a short sea-level nozzle at 350 psia).
3. Barrel length for L* = 40 in (typical LOX/CH4), 30 deg convergence, Rao throat radii, 80 % bell to area ratio 3.
4. One-piece body with an aft inlet manifold (separately printed and welded in the real part), forward manifold and
   injector flange; sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 1000 lbf | S2/S3: 1K lbf class (stated) | nominal |
| `Dc` | 76.2 mm | S2 Table 1, PH127 (MET1) injector: Dc 3 in (stated) | +-0.05 in |
| `pc` | 350 psia | S2 Table 1, PH127 (stated) | nominal |
| `cf` | 1.4 - | est.: sea-level test at 350 psia, short nozzle | +-0.07 |
| `Dt` | 40.94 mm | derived: At = F / (Cf Pc) | +-3 % (from Cf) |
| `Lstar` | 1016 mm | est.: typical LOX/CH4 L* | 35-50 in |
| `eps` | 3 - | est.: short sea-level nozzle | +-1 |
| `bell_theta_n` | 28 deg | est. |  |
| `bell_theta_e` | 12 deg | est. |  |
| `bell_len_frac` | 0.8 - | est.: 80 % bell |  |
| `conv_half_angle` | 30 deg | est.: typical; the NASA photos show a short, steep convergence | +-5 deg |
| `R1_over_Rt` | 1 - | est.: barrel-to-cone blend radius over throat radius | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `hot_wall` | 0.9 mm | est. | +-0.3 |
| `chan_h` | 2.5 mm | est. | unknown |
| `outer_wall` | 2.5 mm | est. | +-1 |
| `chan_w_barrel` | 1.8 mm | est.: narrows to about 1.1 mm at the throat | unknown |
| `chan_count` | 48 count | plausible, not published | unknown |
| `manifold_w` | 12 mm | est. | +-4 |
| `manifold_h` | 9 mm | est. | +-3 |
| `fwd_flange_od` | 139.7 mm | est.: injector flange | +-0.75 in |
| `fwd_flange_t` | 15.24 mm | est. | +-0.2 in |
| `aft_flange_od` | 118.9 mm | est.: welded inlet-manifold ring, exit OD + 24 mm | +-8 |
| `aft_flange_t` | 10 mm | est. | +-4 |
| `bolts` | 12 count | est. | +-4 |
| `bolt_hole` | 8.382 mm | est.: 5/16 in bolts |  |
| `L_cyl` | 266.8 mm | derived from the L* above on this contour | follows L* |

## What the evidence pins down

- bore 3.0 in at 350 psia and 1,000 lbf: throat 1.61 in, contraction ratio 3.46
- one piece, 356 mm long with L* 40 in: short enough to print in one piece (S2), unlike META4
- the inlet manifold is a separate GRCop-84 print welded on (S2)

## Still guessed

- Cf (so the throat, +-3 %)
- L* and all lengths
- channel count and sizes
- **Plausible, not from evidence:** 48 channels (1.8 mm wide at the barrel, about 1.1 mm at the throat, 2.5 mm tall, 0.9 mm hot wall); the later scalloped hot wall (S2) is not drawn
- **Plausible, not from evidence:** manifold sections, flange sizes and bolt counts
- **Plausible, not from evidence:** nozzle area ratio 3 and bell shape

## Model and FT-1

- Bounding box 139.8 × 139.9 × 356.1 mm, volume 652.5 cm³ (5748.5 g in GRCop-84 by handbook density; 1742.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0945x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0788 (up axis x, height 139.57 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0945 (up axis y, height 139.63 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0549 (up axis y, height 139.63 mm)
- Fine features: smallest wall 0.0851 mm at 0.0945 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0954 mm at 0.0945 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall slice of the throat wall (a 120 deg arc) on the T3 plate

## Printing it on FT-1

About 150 mm across and 0.3 m long: beyond FT-1 whole (scale about 0.1). A full-size 10 mm slice of the throat wall
with its 1.1 mm channels fits the T3 plate; a 90 deg sector of the inlet manifold with its channel ends is a good
powder-removal test. GRCop-84 stand-in: 316L or AlSi10Mg.
