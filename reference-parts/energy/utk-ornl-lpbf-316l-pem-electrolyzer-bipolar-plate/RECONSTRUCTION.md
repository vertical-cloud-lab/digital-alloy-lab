# UTK/ORNL LPBF 316L PEM-electrolyzer cathode bipolar plate, parallel flow field, 5 cm2 active area: reconstruction

Cathode bipolar plate of a 5 cm2 PEM water-electrolyzer test cell: it feeds water and carries away hydrogen and current. The LPBF plate replaced a machined one and reached 83.4% efficiency at 2 A/cm2 (S1).

Catalog row `utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw AM250), material 316L. **Fidelity D**: S1 and S2 (read through the Edison answer) state the process, the alloy, the 5 cm2 active area and, for the integrated plate, about 148 g; no dimensioned drawing was read. The plate outline, channel width and depth, ports and bolt ring are estimates, with the plate thickness tuned to the stated mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.step`](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.step), [`utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.stl`](utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufactured bipolar plate for high-efficiency hydrogen production in proton exchange membrane electrolyzer cells (Yang et al.)](https://doi.org/10.1016/j.ijhydene.2017.04.100) (Int. J. Hydrogen Energy 42:14734-14740, 2017) | copyrighted, cited only | 316L LPBF cathode plate on a Renishaw AM250 (200 W, 50 um layers), 5 cm2 active area, 80 C test: 2.0 A/cm2 at 1.779 V, 83.4%; milled, polished, ultrasonically cleaned; read through the Edison literature answer |
| S2 | [Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion and storage (dissertation)]() (University of Tennessee (as cited by the Edison answer), 2018) | copyrighted, cited only | integrated plate (plate, pin flow field, LGDL, gasket and current distributor in one part), about 148 g, 86.48%; three plates in about 1.6 h |
| S3 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 316L LPBF, a 5 cm2 active area and cell results; S2 gives about 148 g for the integrated plate.
2. The active area is taken as a 22.4 mm square carrying 11 parallel channels, 1.0 mm wide and deep on a 2.0 mm pitch,
   between two header grooves that lead to two 4 mm ports.
3. The plate is 60 mm square with six bolt holes; its thickness (5.4 mm) was tuned so that the plain plate lands near
   148 g (the stated mass is for the integrated design, so this is only a plausibility anchor).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `active_area` | 5 cm2 | S1 (stated) | 0 |
| `field_side` | 22.4 mm | S1: 5 cm2 active area taken as a square (sqrt(5) = 2.24 cm) | +-2 |
| `plate_w` | 60 mm | est.: 5 cm2 cell hardware with a bolt ring | +-10 |
| `plate_t` | 5.4 mm | est.: tuned so the plate lands near S2's 148 g (that mass is for the integrated design) | +-1.5 |
| `chan_w` | 1 mm | plausible: typical parallel-channel plate | +-0.4 |
| `chan_d` | 1 mm | plausible | +-0.4 |
| `chan_pitch` | 2 mm | plausible (1 mm channel, 1 mm land) | +-0.5 |
| `port_dia` | 4 mm | est. | +-1 |
| `bolt_dia` | 4.5 mm | est. | +-1 |

## What the evidence pins down

- 316L LPBF on a Renishaw AM250, 200 W, 50 um layers (S1)
- 5 cm2 active area (S1)
- integrated plate about 148 g, replacing plate, LGDL, gasket and current distributor (S2)
- 2.0 A/cm2 at 1.779 V, 83.4% efficiency at 80 C (S1)

## Still guessed

- plate outline and thickness
- channel count, width, depth and land
- port and bolt layout
- whether the real field is serpentine or parallel at this pitch
- **Plausible, not from evidence:** 60 mm square plate with six bolt holes
- **Plausible, not from evidence:** 11 parallel channels 1.0 mm wide and 1.0 mm deep on a 2.0 mm pitch
- **Plausible, not from evidence:** header and feed grooves to two 4 mm ports
- **Plausible, not from evidence:** plate thickness tuned to 148 g (the integrated plate's stated mass, not this plain plate's)

## Model and FT-1

- Bounding box 60.0 × 60.0 × 5.4 mm, volume 18.4 cm³ (146.2 g in 316L by handbook density; 49.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.783x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.783 (up axis z, height 5.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.422 (up axis z, height 5.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.25 (up axis x, height 60.0 mm)
- Fine features: smallest channel/hole 0.783 mm at 0.783 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 47 x 47 mm square through the flow field, full size, on the T3 plate (11 mm build height not needed: 5.4 mm tall)

## Printing it on FT-1

The plate is 60 x 60 x 5.4 mm, wider than T3's usable 47 mm, so print a 46 x 46 mm cut through the channel field
(about 20 channels worth of ribs) or the whole plate at 0.78 scale. 1.0 mm channels with 1.0 mm lands are within FT-1's
resolution; print flat with the grooves up (open to the top: no roofs to support). 316L is an FT-1 alloy target.
