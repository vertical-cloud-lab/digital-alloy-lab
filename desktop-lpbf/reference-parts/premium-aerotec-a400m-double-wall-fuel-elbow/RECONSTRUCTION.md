# Premium Aerotec A400M double-walled titanium fuel pipe elbow (LPBF, serial production from 2016): reconstruction

A double-walled elbow in the fuel system of the Airbus A400M transport: an inner fuel line inside a sealed outer jacket. Premium Aerotec began serial production of the printed titanium part at Varel in January 2016, replacing an assembly of individual castings welded together (S1).

Catalog row `premium-aerotec-a400m-double-wall-fuel-elbow` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: the sources name the part, the material family and the process line but give no dimension; the elbow is sized as a 2 in double-walled fuel line.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`premium-aerotec-a400m-double-wall-fuel-elbow.step`](premium-aerotec-a400m-double-wall-fuel-elbow.step), [`premium-aerotec-a400m-double-wall-fuel-elbow.stl`](premium-aerotec-a400m-double-wall-fuel-elbow.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Premium Aerotec starts series production of 3D-printed metal components (Varel)](https://optics.org/news/7/3/45) (optics.org, 2016-03-30) | copyrighted, cited only | double-walled pipe elbow for the A400M fuel system, previously welded cast parts, Concept Laser, January 2016 |
| S2 | [Premium Aerotec to additively produce first flight-critical metal parts for the Airbus A350](https://www.voxelmatters.com/premium-aerotec-additively-produce-first-flight-critical-metal-parts-airbus-a350/) (VoxelMatters, 2018) | copyrighted, cited only | titanium A400M parts; 2016 qualifications |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No dimension is published. The elbow is drawn as a 2 in (50.8 mm) inner tube in a 70 mm jacket, both 1.2 mm
   walls, swept through 90 deg on a 105 mm bend radius.
2. Annular end closures seal the space between the walls; 25 mm inner-tube stubs with beads take couplings; a small
   boss carries a 4 mm drain port (all plausible).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `inner_od` | 50.8 mm | est.: 2 in fuel line | +-15 mm |
| `inner_wall` | 1.2 mm | est. | +-0.4 mm |
| `outer_od` | 70 mm | est.: jacket leaving a 8 mm annulus | +-15 mm |
| `outer_wall` | 1.2 mm | est. | +-0.4 mm |
| `bend_r` | 105 mm | est.: 1.5 x jacket diameter | +-30 mm |
| `stub` | 25 mm | est.: inner tube stub beyond each jacket end | +-10 mm |
| `end_t` | 3 mm | est.: annular end closure joining the walls | +-1 mm |
| `port_dia` | 4 mm | est.: leak-detection drain port bore in the jacket | +-1.5 mm |

## What the evidence pins down

- a double-walled elbow in the A400M fuel system, printed in titanium as one part instead of welded castings (S1, S2)

## Still guessed

- size, bend angle and end fittings
- internal spacers between the walls
- **Plausible, not from evidence:** every dimension (2 in line, 90 deg, 1.5D bend)
- **Plausible, not from evidence:** sealed annulus with end closures and a drain port
- **Plausible, not from evidence:** inner-tube stubs with beads for hose or coupling joints
- **Plausible, not from evidence:** Ti-6Al-4V: sources say titanium

## Model and FT-1

- Bounding box 165.0 × 70.0 × 165.0 mm, volume 94.4 cm³ (418.2 g in Ti-6Al-4V by handbook density; 252.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.163x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis y, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.163 (up axis y, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0947 (up axis y, height 70.0 mm)
- Fine features: smallest wall 0.195 mm at 0.163 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.652 mm at 0.163 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm ring slice of the double wall (70 mm OD) on the T3 plate

## Printing it on FT-1

The elbow (about 0.14 m each way, est.) is beyond FT-1 whole. A full-size 11 mm ring slice of the double wall
(70 mm across) fits the T3 plate and shows the 1.2 mm walls and the annulus; printing the inner wall needs no
supports when the axis is vertical.
