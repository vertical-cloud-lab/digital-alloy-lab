# A320 bionic cabin partition (lattice frame envelope): reconstruction

Cabin partition between the passenger cabin and the galley, in some layouts carrying crew jump seats. About 45 % lighter than the standard partition.

Catalog row `a320-bionic-partition` in [`../catalog.md`](../catalog.md). Process LPBF, material Scalmalloy. **Fidelity D**: the published figures are the mass (about 35 kg against about 65 kg) and the material; the outline is estimated from a standard A320 galley partition and the lattice is drawn to match the look of the Autodesk renders.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a320-bionic-partition.step`](a320-bionic-partition.step), [`a320-bionic-partition.stl`](a320-bionic-partition.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pioneering bionic 3D printing](https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing) (Airbus, 2016-03-03) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Search summaries (Autodesk Research, Aircraft Interiors International)](https://www.research.autodesk.com/projects/bionic-partition/) (various, 2016) | copyrighted, cited only | context and stated facts only; no image committed |
| S3 | [Bionic Partition by Bucher Leichtbau installed by Airbus in A320](https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/aircraft-airframe-accessories/interiors/press-release/21219379/bucher-leichtbau-bionic-partition-by-bucher-leichtbau-installed-successfully-by-airbus-in-a320) (Bucher Leichtbau / AviationPros, 2018) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The stated mass gives a check: 35 kg in Scalmalloy (2.67 g/cm3) is 13.1 L of metal, which in a 1.3 x 1.0 x 0.03 m envelope would be a 34 % fill, far more than a lattice frame, so the 35 kg must include panels, titanium connectors and skins, and the printed Scalmalloy is a smaller part of it. The model is a rim and a lattice only, and its own mass is about 17 kg (see the model block), roughly half of the 35 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 1300 mm | est.: A320 cabin partition, about 1.3 m (S2 gives no size) | +-15 % |
| `height` | 1000 mm | est.: half-height partition with jump-seat mount, S2 gives no size | +-20 % |
| `depth` | 30 mm | est.: plausible, no published value | +-30 % |
| `rim_w` | 35 mm | est.: plausible, no published value | +-30 % |
| `strut_r` | 5 mm | est.: plausible, no published value | +-40 % |
| `nodes_x` | 7 mm | est.: plausible, no published value | +-20 % |
| `nodes_z` | 6 mm | est.: plausible, no published value | +-20 % |

## What the evidence pins down

- 35 kg (printed partition with its panels and connectors) against about 65 kg standard; Scalmalloy; 112 or 122 printed pieces joined by about 40 titanium connectors (S2, counts differ)

## Still guessed

- overall size (a 1.3 x 1.0 m outline is assumed), strut cross-sections, node layout
- **Plausible, not from evidence:** the lattice topology (a randomized triangulated grid of 5 mm-radius struts), rim width and depth

## Model and FT-1

- Bounding box 1300.0 × 30.0 × 1000.0 mm, volume 6290.6 cm³ (16795.8 g in Scalmalloy by handbook density; 16795.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.047x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.047 (up axis y, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0218 (up axis y, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.015 (up axis z, height 1000.0 mm)
- Fine features: smallest wall 0.235 mm at 0.047 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm patch of the lattice (rim and four struts) at full size on T3, 11 mm deep, to test thin-strut printing

## Printing it on FT-1

The full partition is 1.3 m wide, so it needs about 0.04 scale on T3, which makes 5 mm struts 0.2 mm: pointless. Print a lattice patch at full size (rim plus several nodes), cut from the model, instead. Scalmalloy is not an FT-1 alloy; AlSi10Mg stands in.
