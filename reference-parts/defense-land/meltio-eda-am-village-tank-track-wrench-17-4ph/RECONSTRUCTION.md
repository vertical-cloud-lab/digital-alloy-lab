# Tank track wrench, wire-laser DED printed in 17-4PH at the EDA AM Village 2026: reconstruction

Special maintenance tool used to remove the tracks of a tank (S1). At the EDA AM Village a Meltio team printed it on demand from its digital file in under an hour, as a substitute for a machined tool that wears and needs frequent replacement. The square end presumably engages the track or track-adjuster hardware, and a bar through the cross bore gives leverage (our reading).

Catalog row `meltio-eda-am-village-tank-track-wrench-17-4ph` in [`../catalog.md`](../catalog.md). Process Wire-laser DED (Meltio), shaft, drive and bore machined, material 17-4PH. **Fidelity C**: shape and proportions read from Meltio's photo of the tool held in a bare hand (S1, two views), scaled from the fingers (about 19 mm wide) behind it; the tool is nearer the camera than the fingers, so the scale is uncertain (+-20 %). No dimension or mass is published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`meltio-eda-am-village-tank-track-wrench-17-4ph.step`](meltio-eda-am-village-tank-track-wrench-17-4ph.step), [`meltio-eda-am-village-tank-track-wrench-17-4ph.stl`](meltio-eda-am-village-tank-track-wrench-17-4ph.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Point of need manufacturing: Metal Additive Manufacturing in Defense](https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/) (Meltio, 2026-05-26) | copyrighted, cited only (photos kept out of the repo) | section 'On-demand tooling: Tank track wrench': 'a specialized tool used to remove tank tracks', 'conventionally manufactured by machining with excessive material waste', 'Print time: 58m 52s in SS 17-4PH'; uncaptioned photo beside that section: the wrench held in a bare hand, two views (octagonal head with a machined cross bore, a ridged cylindrical stub on one side, a machined shaft with a square drive end on the other) |
| S2 | [EDA boosts defence capabilities with major 3D printing workshop in Spain](https://eda.europa.eu/news-and-events/news/2026/03/18/eda-boosts-defence-capabilities-with-major-3d-printing-workshop-in-spain) (European Defence Agency, 2026-03-18) | copyrighted, cited only | event context: third AM Village, 16-20 March 2026, Albacete-Los Llanos Air Base |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo (two views in a bare hand) gives the topology and the ratios to the head width: cross bore 0.5,
   stub 0.53 across and 0.6 tall, shaft 0.42 across and 0.75 long, square drive 0.33 across and 0.37 long.
2. The head width (70 mm) comes from the fingers behind the tool (about 19 mm each), allowing for the tool being
   nearer the camera than the hand.
3. The head is an octagon with flats on top and bottom; the bore runs through its thickness.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_af` | 70 mm | S1 photo: the head spans about 135 px; the fingers behind it (about 19 mm wide) span about 32-36 px, and the tool is held nearer the camera than the fingers (est. 0.52 mm/px) — sets the scale; every other length is a ratio read from the same photo | +-20 % |
| `head_t` | 36 mm | S1 right-hand view: the head's side face is about half its width deep (est.) | +-25 % |
| `bore` | 36 mm | S1, the machined cross bore is about 0.5 of the head width | +-15 % |
| `stub_d` | 38 mm | S1, the ridged stub is about 0.53 of the head width across | +-15 % |
| `stub_l` | 42 mm | S1, the stub stands about 0.6 of the head width above it (foreshortened in both views) | +-25 % |
| `shaft_d` | 30 mm | S1, the machined shaft is about 0.42 of the head width across | +-15 % |
| `shaft_l` | 52 mm | S1, the round part of the shaft is about 0.75 of the head width long | +-20 % |
| `sq` | 23 mm | S1, the square drive end is slightly narrower than the shaft (about 0.33 of the head width) | +-20 % |
| `sq_l` | 26 mm | S1, the square drive is about 0.37 of the head width long | +-25 % |

## What the evidence pins down

- the topology: octagonal head with a machined cross bore, a stub on one side and a machined shaft with a square drive end on the other (S1)
- 17-4PH, printed in 58 min 52 s on demand at the AM Village (S1)

## Still guessed

- absolute size (hand scale)
- the square drive size, which must match the track hardware
- whether the shaft is printed or a bar-stock insert the head was printed onto
- **Plausible, not from evidence:** a regular octagon head (S1's head is close to regular)
- **Plausible, not from evidence:** the head thickness (only the oblique view shows it)
- **Plausible, not from evidence:** the stub drawn as a plain cylinder (S1 shows fine ridges: as-deposited layers or a thread)
- **Plausible, not from evidence:** end chamfers

## Model and FT-1

- Bounding box 70.0 × 38.0 × 190.0 mm, volume 207.7 cm³ (1620.2 g in 17-4PH by handbook density; 554.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.29x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.29 (up axis y, height 37.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.186 (up axis x, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis x, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: the head with its cross bore: an 11 mm slice through the bore axis, about 70 x 36 mm, on T3

## Printing it on FT-1

At about 70 x 36 x 190 mm the whole wrench needs about 0.25x to lie flat on the T3 plate within the 11 mm build
height, or print the head alone at full size as an 11 mm slice across the bore (about 70 x 36 mm). 17-4PH is
printable by LPBF as is.
