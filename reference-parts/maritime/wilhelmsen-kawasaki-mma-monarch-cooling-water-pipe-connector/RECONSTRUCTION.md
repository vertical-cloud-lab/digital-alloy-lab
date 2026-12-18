# Cooling water pipe connector, Kawasaki engine on an MMA Offshore vessel (Wilhelmsen printed spare): reconstruction

Joins two sections of the engine's cooling-water piping; an obsolete part replaced by a printed one (S1, S3).

Catalog row `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector` in [`../catalog.md`](../catalog.md). Process AM (process not stated), material Bronze (C90300). **Fidelity D**: the sources show a photo of the connector but give no dimension, process or material; the form is a typical short flanged cooling-water connector at DN50 size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector.step` and `wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Kawasaki's 3D printed spare part flown to ship via drone](https://3dprint.com/281008/kawasakis-3d-printed-spare-part-flown-to-ship-via-drone/) (3DPrint.com, 2021-04-27) | copyrighted, cited only | photo 'The 3D printed cooling water pipe connector' (credit Wilhelmsen); no dimensions |
| S2 | [Wilhelmsen: 3D printing, a stronger and more resilient supply chain for spare parts](https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/) (Wilhelmsen, n.d.) | copyrighted, cited only | photo captioned '3D Printed Cooling Water Pipe Connector' |
| S3 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 3: obsolete legacy part with a 135-day lead time |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a 70 mm tube along X with a 125 mm four-bolt flange at each end (`flange()` from `_lib`), a central bead and a 10 mm port, 46 mm bore. No dimension is published and the photos were not scaled; the part is drawn at DN50 size.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 110 mm | est.: a connector between two engine cooling-water pipes; no size published | +-40 % |
| `pipe_od` | 60.3 mm | est.: DN50 pipe (ASME B36.10, 2 in), a usual cooling-water line on a medium-speed engine | +-30 % |
| `bore` | 46 mm | est.: pipe OD less two 7 mm walls | +-30 % |
| `fl_od` | 125 mm | est.: DN50 PN10 flange OD per EN 1092-1 (165 mm) reduced to a compact 125 mm connector flange | +-30 % |
| `fl_t` | 14 mm | est.: flange thickness | +-30 % |
| `bc` | 95 mm | est.: bolt circle for the 125 mm flange | +-20 % |
| `bolt` | 13.5 mm | est.: four M12 clearance holes | +-10 % |
| `body_od` | 70 mm | est.: connector body OD with a 12 mm wall | +-30 % |
| `mid_od` | 90 mm | est.: a raised central bead (sensor or drain boss, assumed) | +-30 % |

## What the evidence pins down

- a printed cooling water pipe connector, a legacy part with a 135-day lead time, delivered by drone to a vessel in 2021 (S1, S3)

## Still guessed

- all dimensions
- material and process
- flange or threaded ends
- **Plausible, not from evidence:** flanged two-way connector, DN50 class
- **Plausible, not from evidence:** a central bead with a small port
- **Plausible, not from evidence:** bronze as the alloy (not stated; the row notes the part may not be metal)

## Model and FT-1

- Bounding box 110.0 × 125.0 × 125.0 mm, volume 525.0 cm³ (4620.2 g in Bronze (C90300) by handbook density; 1401.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.136x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.1 (up axis x, height 110.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.136 (up axis x, height 110.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.136 (up axis x, height 110.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole connector at 0.3x fits D40 (36 mm long), or a full-size 11 mm slice through one flange and the pipe wall on T3

## Printing it on FT-1

Full size (110 x 125 x 80 mm) is too wide for T3 and too tall for D40. Print at 0.35x on D40 for the form, or an 11 mm flange slice on T3.

## Notes

The row flags that the material is not stated and may not be metal; the model assumes bronze for the density only.
