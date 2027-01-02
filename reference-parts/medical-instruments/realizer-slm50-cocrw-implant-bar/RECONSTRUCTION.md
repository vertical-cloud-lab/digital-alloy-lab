# SLM CoCrW dental implant bar with hollow round-tack attachments (Realizer SLM 50; precision framework study): reconstruction

An implant-supported bar with attachments that carries a removable denture. S1 uses it to show that micro-scale SLM can make a thin-walled hollow tack and hold the implant seat to within 15 um.

Catalog row `realizer-slm50-cocrw-implant-bar` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCrW. **Fidelity D**: S1 states no dimension. The plan outline is traced from Fig. 8 and the height from its side view, but the scale rests on an assumed 5 mm tack flange, so every length is an estimate; the bar section, tube bore and flange are estimated. The overall layout (arched bar, two hollow tacks on flanges, flared end wings) is from the figures. D rather than C because no stated length scales the photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`realizer-slm50-cocrw-implant-bar.step`](realizer-slm50-cocrw-implant-bar.step), [`realizer-slm50-cocrw-implant-bar.stl`](realizer-slm50-cocrw-implant-bar.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Realization of a Dental Framework by 3D Printing in Material Cobalt-Chromium with Superior Precision and Fitting Accuracy (Materials 13(23):5390)](https://doi.org/10.3390/ma13235390) (Edelmann A, Riedel L, Hellmann R, 2020-11-27) | CC BY 4.0 (cited only; no figure reproduced) | Fig. 1 (photo) and Fig. 8 (top and side deviation maps): a short arched bar with two raised hollow round-tack cylinders on flanges and flared end wings; Realizer SLM 50, 55 W, 50 um layers, CoCrW; text: 'thin walled hollow cylinder attachment', deviations <= 0.25 mm overall and <= 15 um at the implant fixture areas. No dimension is stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 8 top view gives the bar's plan: two wings flaring up from the tacks, a short straight central segment
   lower down. The outline is traced as a 6-point polyline and scaled with an assumed 5 mm tack flange.
2. The bar is a 2.0 x 5.0 mm wall extruded along that polyline, with rounded joints.
3. Each tack is a 2.6 mm tube rising 8 mm from the plate, with a 5 mm flange 0.8 mm thick at the bar top and a 1.6 mm
   bore from 1 mm above the base.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 5 mm | est.: tack flange diameter, assumed (a 4 mm implant platform plus a rim); sets the scale of the Fig. 8 trace | +-1.0 mm |
| `tack_spacing` | 23.5 mm | S1 Fig. 8 top view, scaled from the assumed 5 mm flange (1080 px between the tack centers at 46 px/mm) | +-4 mm |
| `wing_end_x` | 16.3 mm | S1 Fig. 8 top view, scaled the same way: bar end 16.3 mm from the midline | +-3 mm |
| `wing_end_y` | 5.4 mm | S1 Fig. 8, scaled: ends sit 5.4 mm behind the tack line | +-1.5 mm |
| `mid_x` | 3.6 mm | S1 Fig. 8, scaled: the straight central bar segment runs +-3.6 mm | +-1 mm |
| `mid_y` | -4.3 mm | S1 Fig. 8, scaled: central segment 4.3 mm in front of the tack line | +-1 mm |
| `bar_w` | 2 mm | S1 Fig. 8, scaled: bar thickness in plan | +-0.5 mm |
| `bar_h` | 5 mm | S1 Fig. 8 side view, scaled: bar height | +-1.0 mm |
| `tube_od` | 2.6 mm | S1 Fig. 8, scaled: tack tube outer diameter (about half the flange) | +-0.5 mm |
| `tube_bore` | 1.6 mm | est.: round-tack bore; S1 says thin walled, so a 0.5 mm wall | +-0.3 mm |
| `tube_top` | 8 mm | S1 Fig. 1, scaled: tube top about 3 mm above the bar top | +-1.5 mm |
| `flange_t` | 0.8 mm | est.: flange thickness | +-0.3 mm |

## What the evidence pins down

- layout: a polyline bar with a straight central segment, two upright hollow tacks on flanges, and flared ends (S1 Figs. 1, 8)
- CoCrW (Co 62.4, Cr 27.5, W 8.1 wt%), Realizer SLM 50 at 55 W, 50 um layers (S1)

## Still guessed

- every length
- the tack's inner profile and thread
- build orientation and supports
- **Plausible, not from evidence:** the whole scale, from an assumed 5 mm flange
- **Plausible, not from evidence:** 2 x 5 mm bar section with square edges; the flared end wings drawn as plain bar ends
- **Plausible, not from evidence:** tube bore 1.6 mm and flange thickness 0.8 mm

## Model and FT-1

- Bounding box 34.6 × 11.7 × 8.0 mm, volume 0.4 cm³ (3.8 g in CoCrW by handbook density; 1.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.03 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.601 (up axis z, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bar at full size (about 35 x 12 x 8 mm), on any FT-1 bed

## Printing it on FT-1

At about 35 x 12 x 8 mm the whole bar fits the D40 plate or the T3 plate at full size. The tack walls are 0.5 mm,
above FT-1's 0.40 mm line but only just, and the 1.6 mm bore is clear of the hole limit. Print upright (tacks up),
as S1's photos suggest. CoCrW is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
