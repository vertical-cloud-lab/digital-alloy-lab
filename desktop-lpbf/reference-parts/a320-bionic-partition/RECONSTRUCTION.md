# A320 bionic cabin partition (outline and lattice from the Autodesk render, size estimated): reconstruction

Cabin partition between the passenger cabin and the galley of an A320, carrying a fold-down seat for two cabin attendants and leaving a cutout for emergency stretcher access (S2); printed in Scalmalloy in many pieces and about 45 % (30 kg) lighter than the standard partition (S1, S4).

Catalog row `a320-bionic-partition` in [`../catalog.md`](../catalog.md). Process LPBF, material Scalmalloy. **Fidelity D**: the outline (straight aisle edge, curved outboard edge, short top edge), the seat-height cross member and the fanning strut pattern follow Autodesk's exploded render (S4), but no dimension is published and the render has no scale; height and width are estimates for an A320 cabin.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a320-bionic-partition.step`](a320-bionic-partition.step), [`a320-bionic-partition.stl`](a320-bionic-partition.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pioneering bionic 3D printing](https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing) (Airbus, 2016-03-03) | copyrighted, cited only | Scalmalloy; 45 % (30 kg) lighter than current designs; photos (not reachable from the runner) |
| S2 | [Search summaries (Autodesk Research, Aircraft Interiors International)](https://www.research.autodesk.com/projects/bionic-partition/) (various, 2016) | copyrighted, cited only | a cutout for emergency stretcher access and a fold-down seat for cabin attendants; mass figures |
| S3 | [Bionic Partition by Bucher Leichtbau installed by Airbus in A320](https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/aircraft-airframe-accessories/interiors/press-release/21219379/bucher-leichtbau-bionic-partition-by-bucher-leichtbau-installed-successfully-by-airbus-in-a320) (Bucher Leichtbau / AviationPros, 2018) | copyrighted, cited only | context and stated facts only; no image committed |
| S4 | [Autodesk and Airbus show the future of aerospace design and manufacture in pioneering generatively designed 3D printed partition](https://adsknews.autodesk.com/en/news/autodesk-and-airbus-show-the-future-of-aerospace-design-and-manufacture-in-pioneering-generatively-d/) (Autodesk, 2015-12-01) | copyrighted, cited only | exploded render of the partition structure, cover and cabin attendant seat (the outline, cross member and lattice pattern; private copy, not committed); 45 % (30 kg) lighter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Outline, cross member and strut pattern from Autodesk's exploded render (S4): the structure is a full-height panel with a straight aisle edge, a convex curved outboard edge following the fuselage and a short top edge; a cross member at about 0.42 of the height; struts fan up from floor-line nodes to the cross member and from it to the top and curved edges. 2. Proportions read from the render (foreshortened, about +-25 %). 3. Size assumed: 1.95 m tall and 1.4 m wide for an A320 cabin (no published value). 4. Mass check: 35 kg of Scalmalloy is 13.1 L, more than this rim-and-strut model holds, so the published mass includes the cover, connectors and smaller members.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 1950 mm | est.: floor to about the overhead-bin line of an A320 cabin; S4's render shows a full-height panel | +-15 % |
| `width` | 1400 mm | est.: the double cabin attendant seat (about 0.9 m, est.) covers about two thirds of the width in S4's render | +-20 % |
| `top_w` | 0.42 fraction | est.: proportion read from S4's exploded render (no scale): top edge as a fraction of the width | +-25 % |
| `curve_mid_x` | 0.86 fraction | est.: proportion read from S4's exploded render (no scale): a point on the curved outboard edge, fraction of the width | +-0.08 |
| `curve_mid_z` | 0.6 fraction | est.: proportion read from S4's exploded render (no scale): the same point, fraction of the height | +-0.08 |
| `curve_low` | 0.12 fraction | est.: proportion read from S4's exploded render (no scale): height (fraction) where the curved edge meets the short vertical outboard edge | +-0.06 |
| `seat_beam_z` | 0.42 fraction | est.: proportion read from S4's exploded render (no scale): cross member at seat height (fraction of height) | +-0.06 |
| `depth` | 30 mm | est.: plausible, no published value | +-30 % |
| `rim_w` | 40 mm | est.: plausible, no published value | +-30 % |
| `beam_h` | 60 mm | est.: plausible, no published value: seat cross member | +-30 % |
| `strut_r` | 7 mm | est.: plausible, no published value | +-40 % |
| `struts` | 25 count | est.: proportion read from S4's exploded render (no scale): about 25 main struts drawn (the render shows many smaller members, not drawn) | +-30 % |

## What the evidence pins down

- full-height panel with a straight aisle edge, a curved outboard edge and a short top edge; a cross member at seat height carrying the fold-down cabin attendant seat; struts fanning up from the floor line (S4)
- 45 % (30 kg) lighter than current designs; Scalmalloy (S1, S4)

## Still guessed

- height and width
- strut sizes and the exact generative pattern
- connector and cover details
- **Plausible, not from evidence:** overall size (1.95 x 1.4 m assumed)
- **Plausible, not from evidence:** strut count, layout and cross-sections (about 25 main struts of 14 mm drawn; the render shows many smaller members)
- **Plausible, not from evidence:** rim width and panel depth
- **Plausible, not from evidence:** the stretcher cutout (S2) is not located in the render and is not drawn

## Model and FT-1

- Bounding box 1400.0 × 30.0 × 1950.0 mm, volume 12452.6 cm³ (33248.4 g in Scalmalloy by handbook density; 33248.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0336x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0336 (up axis y, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0149 (up axis y, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0107 (up axis x, height 1400.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 45 mm patch where two struts meet the rim, 11 mm deep, at full size on T3

## Printing it on FT-1

The partition is about 1.4 x 1.95 m, so a whole print would be about 0.03 scale (14 mm struts become 0.4 mm): pointless. Print a full-size rim-and-strut node cut from the model on T3. Scalmalloy is not an FT-1 alloy; AlSi10Mg stands in.
