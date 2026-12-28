# Pangea Aerospace DemoP1 dual regeneratively cooled LOX/methane aerospike (LPBF GRCop-42, two pieces, Aenium, 2021): reconstruction

Pangea Aerospace's first aerospike demonstrator: an annular LOX/methane combustor exhausting along a central spike, with both the outer wall and the spike regeneratively cooled by the propellants, printed in GRCop-42 by Aenium in two pieces (S1, S2) and hot-fired at DLR Lampoldshausen in 2021 (S3). It led to the ARCOS flight aerospike.

Catalog row `pangea-demop1-grcop42-aerospike` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity D**: the sources give the topology (annular chamber, spike, both regeneratively cooled), the alloy and the two-piece split, but no dimension or thrust; the engine is drawn at an assumed 20 kN class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`pangea-demop1-grcop42-aerospike.step`](pangea-demop1-grcop42-aerospike.step), [`pangea-demop1-grcop42-aerospike.stl`](pangea-demop1-grcop42-aerospike.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pangea Aerospace successfully hot fires AM aerospike engine](https://www.metal-am.com/pangea-aerospace-successfully-hot-fires-am-aerospike-engine/) (Metal AM magazine, 2021) | copyrighted, cited only | dual regenerative cooling with LOX and methane; GRCop-42 by Aenium; two printed pieces |
| S2 | [A 3D Printed Aerospike Nozzle Rocket Engine Ready to Take Flight](https://www.3dnatives.com/en/a-3d-printed-aerospike-engine-ready-to-take-flight-170620214/) (3Dnatives, 2021-06-17) | copyrighted, cited only | Pangea/Aenium partnership, LOX/methane, GRCop-42 |
| S3 | [MethaLox aerospike engine during a hot-run test](https://www.dlr.de/en/images/2021/4/la-pangea-aerospike-hot-run-test) (DLR, 2021) | copyrighted, cited only | hot run on the P8 test stand (photo credit Pangea Aerospace) |
| S4 | [Aerospike engine design drawing](https://www.dlr.de/en/images/2021/3/aerospike-engine-design-drawing) (DLR, 2021) | copyrighted, cited only | design drawing: annular chamber around a spike, GRCop42 walls cooled by the propellants |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S1 and S4: an annular chamber around a spike; propellants cool both walls; two printed pieces.
2. No size is published in the sources read. A 20 kN, 3 MPa engine needs about 4,400 mm2 of throat; with a 56 mm
   spike radius at the throat the cowl lip radius is about 68 mm.
3. The annular combustor runs 70 mm between 55 and 80 mm radii; the spike is truncated 165 mm below the throat at
   20 mm radius. Walls are a 1.5 mm liner over a 2.5 mm coolant annulus (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 20 kN | est.: assumed 20 kN class (not in the sources read) | +-50 % |
| `pc` | 3 MPa | est. | +-40 % |
| `throat_area` | 4444 mm2 | derived: F / (Cf 1.5 x Pc) | +-50 % |
| `spike_r` | 56 mm | est.: spike radius at the annular throat | +-20 mm |
| `lip_r` | 67.5 mm | derived: annular throat area around the 56 mm spike | +-20 % |
| `chamber_ri` | 55 mm | est.: annular chamber inner wall radius | +-20 mm |
| `chamber_ro` | 80 mm | est.: annular chamber outer wall radius | +-20 mm |
| `chamber_len` | 70 mm | est.: annular combustor length | +-25 mm |
| `spike_len` | 165 mm | est.: truncated spike length below the throat | +-50 mm |
| `tip_r` | 20 mm | est.: truncated (base) radius of the spike | +-10 mm |
| `liner` | 1.5 mm | est.: hot wall | +-0.5 mm |
| `gap` | 2.5 mm | est.: coolant passage (drawn as a continuous annulus) | +-1 mm |
| `head_od` | 220 mm | est.: injector head flange | +-30 mm |
| `orifice` | 1.5 mm | est.: 48 injector orifices on one ring | +-0.5 mm |

## What the evidence pins down

- annular combustor around a central spike, both cooled by the cryogenic propellants (S1, S4)
- GRCop-42 printed by Aenium in two pieces (S1, S2)

## Still guessed

- size and thrust
- spike contour and truncation
- cooling channel layout
- injector pattern
- **Plausible, not from evidence:** every dimension (20 kN and 3 MPa assumed)
- **Plausible, not from evidence:** the split into a head-plus-cowl piece and a spike piece
- **Plausible, not from evidence:** continuous coolant annuli in place of channels
- **Plausible, not from evidence:** one ring of 48 injector orifices and two inlet bosses

## Model and FT-1

- Bounding box 219.9 × 219.9 × 315.0 mm, volume 1425.5 cm³ (12544.4 g in GRCop-42 by handbook density; 3806.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.05 (up axis x, height 219.86 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0682 (up axis x, height 219.86 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0633 (up axis y, height 219.93 mm)
- Fine features: smallest wall 0.102 mm at 0.0682 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.102 mm at 0.0682 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice through the cowl lip and spike at the throat (about 150 mm across, so 0.7x on the T3 plate), or the spike tip region full size on the D40 plate

## Printing it on FT-1

The whole engine (220 mm across, about 0.38 m long, est.) is beyond FT-1. The throat region is the interesting
section: a 0.7x, 11 mm slice fits the T3 plate. FT-1 prints AlSi10Mg; GRCop-42 is a copper alloy, so a print is a
shape check only.
