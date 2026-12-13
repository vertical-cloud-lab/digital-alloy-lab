# University of Akron HORNET 800 lbf N2O/ethanol regeneratively cooled thrust chamber (LPBF GRCop-42): reconstruction

Student-built (Akronauts, with NASA Pathways help) sounding-rocket-class thrust chamber: ethanol cools the GRCop-42 chamber and truncated-ideal nozzle through integral rectangular channels before a one-piece printed injector that replaced a two-part, three-O-ring design; 800 lbf at 400 psia and MR 3.2, sized for a 15 s burn (S1). HIP, machined sealing faces, flow test, grit blast.

Catalog row `akron-hornet-grcop42-tca` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity D**: thrust, chamber pressure, mixture ratio and L* are stated in S1 and give the throat and chamber volume; the contraction ratio, nozzle truncation, channels and manifolds are estimates within S1's stated ranges; S1's Fig. 2 render has no scale.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`akron-hornet-grcop42-tca.step`](akron-hornet-grcop42-tca.step), [`akron-hornet-grcop42-tca.stl`](akron-hornet-grcop42-tca.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of a GRCop-42 Regeneratively Cooled Thrust Chamber Assembly and Feed System (AIAA R3 paper)](https://ntrs.nasa.gov/citations/20230002374) (University of Akron / NASA, 2023) | NTRS public release (student paper with NASA support; cited, no figure committed) | design text: 800 lbf at sea level, Pc 400 psia, MR 3.2, L* about 30 in, subsonic area ratio 2-5, truncated ideal contour nozzle, rectangular channels of varying width and height; Fig. 2 render; Fig. 4 CT slice of the printed chamber (52 coolant channels counted, evenly spaced) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1): 800 lbf at sea level, Pc 400 psia, MR 3.2, L* close to 30 in, subsonic area ratio within 2-5,
   truncated ideal contour nozzle.
2. Throat from S1's Eq. 6 (At = F / (Pc Cf)) with Cf 1.45 (our estimate of the CEA value).
3. Contraction ratio 3.0 (estimate in S1's range); barrel length solved for L* = 30 in on a 30 deg convergence with
   Rao throat radii; a truncated bell to area ratio 3.6.
4. 52 channels, counted in S1 Fig. 4's CT slice (evenly spaced, 6.9 deg apart), about 1.3 mm wide at the barrel
   (scaled from the slice against the derived chamber radius); their height, the manifolds and the flanges are
   plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 800 lbf | S1 (stated, sea level) | nominal |
| `pc` | 400 psia | S1 (stated) | nominal |
| `cf` | 1.45 - | est.: near-ideal expansion at sea level for 400 psia N2O/ethanol (S1 used CEA's Cf) | +-0.05 |
| `Dt` | 33.66 mm | derived: S1 Eq. 6, At = F / (Pc Cf) | +-2 % |
| `CR` | 3 - | est.: S1 says the subsonic area ratio fell within the recommended 2-5 | 2-5 |
| `Dc` | 58.3 mm | derived from Dt and CR |  |
| `Lstar` | 762 mm | S1: 'characteristic length ... kept close to 30 in' (stated) | +-2 in |
| `eps` | 3.6 - | est.: truncated ideal contour, a little under the ideal 4.0 for 400 psia at sea level (S1 says truncated twice) | +-0.5 |
| `bell_theta_n` | 25 deg | est. |  |
| `bell_theta_e` | 10 deg | est. |  |
| `bell_len_frac` | 0.75 - | est.: truncated |  |
| `conv_half_angle` | 30 deg | est.: typical; the NASA photos show a short, steep convergence | +-5 deg |
| `R1_over_Rt` | 1 - | est.: barrel-to-cone blend radius over throat radius | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `hot_wall` | 0.9 mm | est. | +-0.3 |
| `chan_h` | 2 mm | est. | unknown |
| `outer_wall` | 2 mm | est. | +-1 |
| `chan_w_barrel` | 1.3 mm | S1 Fig. 4 CT slice: channels about 0.046 of the bore radius across (scaled from the derived chamber radius); narrows toward the throat (S1: width and height varied) | +-0.4 |
| `chan_count` | 52 count | S1 Fig. 4 CT slice of the printed chamber: 52 channels counted, evenly spaced (6.9 deg) | exact (count) |
| `manifold_w` | 10 mm | est. | +-4 |
| `manifold_h` | 8 mm | est. | +-3 |
| `fwd_flange_od` | 114.3 mm | est.: injector flange | +-0.75 in |
| `fwd_flange_t` | 12.7 mm | est. | +-0.2 in |
| `aft_flange_od` | 103.9 mm | est.: inlet-manifold ring at the nozzle exit, exit OD + 20 mm | +-8 |
| `aft_flange_t` | 8 mm | est. | +-3 |
| `bolts` | 8 count | est. | +-2 |
| `bolt_hole` | 6.858 mm | est.: 1/4 in bolts |  |
| `L_cyl` | 233.6 mm | derived from the L* above on this contour | follows L* |

## What the evidence pins down

- throat 1.33 in (33.7 mm) from 800 lbf, 400 psia and Cf 1.45 (S1 Eq. 6)
- barrel 234 mm for the stated L* of 30 in at a contraction ratio of 3.0
- truncated ideal contour nozzle, regen channels of varying width and height (S1)
- 52 evenly spaced coolant channels, counted in S1 Fig. 4's CT slice of the printed chamber

## Still guessed

- contraction ratio (S1: between 2 and 5)
- nozzle exit area ratio
- channel height and the width profile along the chamber
- **Plausible, not from evidence:** the channels' rectangular section and 2 mm height (the count, 52, is from S1 Fig. 4; the 1.3 mm width is scaled from the CT slice)
- **Plausible, not from evidence:** contraction ratio 3.0
- **Plausible, not from evidence:** flange and manifold sizes
- **Plausible, not from evidence:** the one-piece injector is not drawn

## Model and FT-1

- Bounding box 114.2 × 114.2 × 308.5 mm, volume 383.2 cm³ (3372.5 g in GRCop-42 by handbook density; 1023.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.109x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0963 (up axis x, height 114.19 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.109 (up axis y, height 114.25 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0636 (up axis y, height 114.25 mm)
- Fine features: smallest wall 0.0985 mm at 0.109 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.78 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.0853 mm at 0.109 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall slice of the throat wall (half the circumference) on the T3 plate

## Printing it on FT-1

About 115 mm across and 0.3 m long: beyond FT-1 whole. A full-size 10 mm slice of the throat with 1 mm channels
fits the T3 plate. GRCop-42 stand-in: 316L or AlSi10Mg.
