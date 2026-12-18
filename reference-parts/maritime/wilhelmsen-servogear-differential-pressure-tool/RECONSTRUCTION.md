# Servogear differential-pressure tool for the propulsion system (Wilhelmsen printed spare): reconstruction

A tool used to measure or apply a differential pressure on the controllable-pitch propulsion system (Servogear), printed as an on-demand spare (S1).

Catalog row `wilhelmsen-servogear-differential-pressure-tool` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: envelope stated on the slide (S1: 28 x 50 x 52 mm, AlSi, LPBF) and the slide shows a CAD render of this part; the turned body, faceted square flange, banded cylinder, foot and side stub are scaled from the render using the stated 50 mm as the vertical scale (11.9 px/mm at 28 deg elevation) and cross-checked against the 28 mm flange and 52 mm span.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-servogear-differential-pressure-tool.step` and `wilhelmsen-servogear-differential-pressure-tool.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 8: Servogear tool for differential pressure on the propulsion system, LPBF, AlSi aluminum, 28 x 50 x 52 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Slide 8 states the size (28 x 50 x 52 mm) and shows a CAD render of the part (335 x 424 px, isometric, about 28 deg elevation). The stated 50 mm is the vertical scale (about 11.9 px/mm after the elevation correction); the turned body is a revolved profile, the flange a loft from the round body to a 28 mm square, and the stub a cylinder along -X. The flange diagonal and the horizontal span cross-check the scale (8 % and 4 %).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 50 mm | S1 slide 8 (stated): 28 x 50 x 52 mm; 50 mm taken as the vertical axis (the render's vertical extent is the scale: 522 px between the flange-top and foot-bottom axis points on the 2x enlargement = 50 mm x cos(28 deg elevation) x 11.9 px/mm) | +-3 mm |
| `L` | 52 mm | S1 slide 8 (stated): 52 mm taken along the side stub, from stub end to the far flange side; render check: horizontal span 595 px / 11.9 px/mm = 50 mm projected | +-3 mm |
| `Wf` | 28 mm | S1 slide 8 (stated): 28 mm taken as the square flange side; render check: flange diagonal 435 px / 11.9 = 36.6 mm vs 39.6 mm predicted for a 28 mm square (8 % low) | +-3 mm |
| `body_r` | 12.2 mm | S1 render, scaled: body width 280 px / 11.9 px/mm = 23.5 to 24 mm diameter | +-1.5 mm |
| `bore_d` | 19 mm | S1 render, scaled: top opening 220 px wide / 11.9 = 18.5 mm | +-2 mm |
| `z_cone_top` | 20 mm | S1 render, scaled: lower cylinder bottom edge 20 mm above the foot | +-3 mm |
| `z_band_top` | 30.5 mm | S1 render, scaled: top of the lower (banded) cylinder | +-3 mm |
| `z_pyr` | 39 mm | S1 render, scaled: start of the square-to-round faceted transition under the flange | +-3 mm |
| `z_flange` | 46 mm | S1 render, scaled: flat flange rim from 46 to 50 mm | +-3 mm |
| `neck_r` | 3.5 mm | S1 render, scaled: neck 85 px wide / 11.9 = 7 mm diameter | +-1 mm |
| `foot_r` | 6.2 mm | S1 render, scaled: foot 145 px wide / 11.9 = 12 mm diameter | +-1 mm |
| `stub_d` | 16 mm | S1 render, scaled: side stub end cap about 190 px / 11.9 = 16 mm | +-2 mm |
| `stub_bore` | 10 mm | est.: pressure-line passage in the stub (not visible) | +-30 % |
| `stub_z` | 41.5 mm | S1 render, scaled: stub axis just below the flange top (its top flush with the 50 mm envelope) | +-3 mm |

## What the evidence pins down

- 28 x 50 x 52 mm, LPBF, AlSi aluminum alloy, tool for differential pressure on a Servogear propulsion system (S1)
- outer form from the slide render: round foot, neck, cone, banded cylinder, square flange with faceted transition, side stub (S1)

## Still guessed

- the interior (bore depth, passages)
- the small rectangular windows on the cylinder, not modeled
- **Plausible, not from evidence:** the axis assignment of 28, 50 and 52 mm (50 vertical, 52 along the stub, 28 the flange side)
- **Plausible, not from evidence:** the stub passage and the bore depth (inside is not visible)
- **Plausible, not from evidence:** AlSi10Mg as the alloy (S1: an AlSi alloy)

## Model and FT-1

- Bounding box 52.0 × 28.0 × 50.0 mm, volume 13.3 cm³ (35.4 g in AlSi10Mg by handbook density; 35.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.532x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis y, height 28.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.532 (up axis y, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.309 (up axis y, height 28.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the ports (28 x 52 mm) fits T3; the whole tool at 0.30x fits D40

## Printing it on FT-1

The tool is 50 mm tall in the printed orientation, too tall for D40 (15 mm) and T3 (11 mm). Print a full-size 11 mm slice through the stub on T3 (28 x 52 mm fits), or the whole tool at about 0.53x on D40 lying on its side (0.30x standing up, limited by the 50 mm height against 15 mm).

## Notes

The assignment of 28, 50 and 52 to axes is inferred from the render, which shows a tall turned body with a side stub.
