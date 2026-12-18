# Replacement bow-thruster propeller blade in NAB, wire-arc printed for the gas carrier Epic Salina (Pelagus 3D, Kawasaki Heavy Industries): reconstruction

One blade of the controllable-pitch bow thruster of the gas carrier Epic Salina, printed as a spare and bolted to the existing hub alongside three cast blades (S1).

Catalog row `pelagus-khi-epic-salina-waam-nab-blade` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material NAB (C95800). **Fidelity D**: no dimension is published; outline, palm, bolt pockets, hub ratio and blade width are proportioned from the S1 photos, but the absolute size (1.5 m thruster) is an estimate for a small gas carrier's bow thruster.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `pelagus-khi-epic-salina-waam-nab-blade.step` and `pelagus-khi-epic-salina-waam-nab-blade.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Kawasaki Heavy Industries installs 3D printed propeller blade from Pelagus 3D](https://www.tctmagazine.com/kawasaki-heavy-industries-installs-3d-printed-propeller-blade-pelagus-3d/) (TCT Magazine, 2024-11-06) | copyrighted, cited only | NAB, WAAM, delivered in six weeks, 'WAAM propeller blade and sleeve of the bow thruster'; photo (Pelagus 3D/KHI): top, the machined blade on its palm with three bolt pockets; bottom, the four-blade thruster propeller in its tunnel with the printed blade fitted (used for every proportion) |
| S2 | [Additive Manufacturing for the Maritime Industry](https://www.tovima.com/finance/additive-manufacturing-for-the-maritime-industry/) (To Vima, 2026-05-31) | copyrighted, cited only | thruster blade; DNV-ST-B203 AMC 2 with an EN 10204 3.2 certificate witnessed by DNV; in service as of 2025 |
| S3 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | chord distribution and section conventions used for the blade (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The blade is a loft of `_section_wire()` sections from `_lib/marine_shapes.py` (flat face, circular-arc back, wrapped on cylinders, skew growing with the square of the radius) on a circular palm with bolt holes, like `cpp_blade()` but with the chord shape of a tunnel-thruster blade read off S1's outline: narrow on the palm (1.2 palm diameters), widest near 0.8 R and broad at the tip. S1's bottom photo looks down the thruster tunnel: in a 2x crop the tip circle is about 680 px across, the hub about 195 px (0.29 D) and the widest blade about 250 px (0.37 D). S1's top photo of the blade alone gives the palm (about 117 px) against the blade from palm to tip (about 300 px) and shows three counterbored bolt pockets on the face side. Nothing in either photo has a known size, so the diameter is set at 1.5 m, a typical bow thruster for a gas carrier of this size, and every length scales with it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 1500 mm | est.: controllable-pitch bow thruster of a small gas carrier (tunnel about 1.5-1.8 m); no size is published | +-30 % |
| `Z` | 4 blades | S1 bottom photo (four blades in the tunnel) | exact |
| `hub_d` | 435 mm | S1 bottom photo: hub about 97 px across a 340 px tip circle, so 0.29 D | +-15 % |
| `palm_d` | 200 mm | S1 top photo: palm about 117 px against about 300 px of blade from palm to tip (about 0.33 D), so 0.13 D | +-25 % |
| `palm_t` | 45 mm | est.: blade-foot flange of a thruster blade (edge seen in S1 top photo, about 0.2 palm diameters) | +-15 mm |
| `n_bolts` | 6 bolts | S1 top photo shows three bolt pockets on the face side; three more assumed behind the root | +-2 |
| `bolt_d` | 30 mm | S1 top photo: center pocket about 20 px across a 117 px palm, so 0.15 palm diameters | +-8 mm |
| `bolt_circle` | 125 mm | S1 top photo: side pockets about 0.43 palm radii off center horizontally; drawn as an even circle of 0.62 palm diameters | +-25 mm |
| `c_max` | 555 mm | S1 bottom photo: widest blade about 250 px of a 680 px tip circle (2x crop), 0.37 D (blades seen near zero pitch) | +-15 % |
| `c_root` | 235 mm | S1 top photo: blade root about 140 px wide where it meets the 117 px palm, so 1.2 palm diameters | +-20 % |
| `pitch_ratio` | 0.9  | est.: full-pitch P/D of a controllable-pitch thruster (the blade turns about its spindle in service) | +-0.2 |
| `skew` | 25 deg | S1 photos: the outline leans well over to one side at mid-span (balanced skew, as on CPP thruster blades) | +-10 |
| `t_root` | 60 mm | est.: 0.04 D at the root, typical of a thruster blade that takes reversing loads | +-15 mm |
| `t_tip` | 8 mm | est. | +-3 mm |

## What the evidence pins down

- one bolted blade with a circular palm and counterbored bolt pockets, from a four-blade controllable-pitch bow thruster (S1 photos)
- NAB, WAAM, six-week delivery, DNV AMC 2 with a 3.2 certificate, in service since 2024 (S1, S2)
- hub about 0.29 D, widest chord about 0.37 D, strong skew (S1 bottom photo)

## Still guessed

- absolute size
- pitch, section shape and thickness
- palm thickness and bolt pattern
- **Plausible, not from evidence:** propeller diameter 1.5 m (scales every length)
- **Plausible, not from evidence:** flat-face, circular-arc-back sections (a reversible thruster blade often has symmetric sections)
- **Plausible, not from evidence:** six palm bolts on an even circle (three pockets are visible)
- **Plausible, not from evidence:** constant pitch P/D 0.9 at full pitch

## Model and FT-1

- Bounding box 208.1 × 682.9 × 505.1 mm, volume 5927.4 cm³ (45285.6 g in NAB (C95800) by handbook density; 15826.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0529x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0529 (up axis x, height 208.11 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0457 (up axis x, height 208.11 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0297 (up axis z, height 505.09 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 45 x 11 mm slab across the outer blade (about 0.85 R, 10-20 mm thick) fits T3 at full size

## Printing it on FT-1

One blade is about 0.55 m long at the estimated size; FT-1 prints it whole only at about 0.08x on T3 (laid flat). The useful full-size piece is a T3 slab across the thin outer blade, which tests NAB's leading-edge definition and porosity where cavitation erosion starts; a D40 coupon of the palm's bolt pocket tests a counterbore in NAB.

## Notes

The vessel manager quoted in S1 mentions a printed 'sleeve of the bow thruster' as well; only the blade is modeled.
