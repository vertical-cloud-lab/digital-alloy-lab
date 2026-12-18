# Three-blade 316L replacement propeller, wire-arc printed from a 3D scan (JOME Engineering, Dubai, on a Caracol Vipra AM): reconstruction

Replacement propeller for a client's small vessel, rebuilt from a scan of the damaged original because no drawings existed; described as the UAE's first printed marine propeller (S1).

Catalog row `jome-caracol-316l-waam-propeller-dubai` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED) blades on a machined boss, about 100 h CNC machining, hand grinding, pitch check, balancing, material 316L. **Fidelity C**: diameter, blade count and finished mass stated (S1); hub and blade outline proportioned from S1's photos, scaled from the stated diameter; sections, pitch and thickness are a B-series blade matched to the stated mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `jome-caracol-316l-waam-propeller-dubai.step` and `jome-caracol-316l-waam-propeller-dubai.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [JOME Engineering 3D prints marine propeller from a scan, cutting lead time by about 60%](https://3dprintingindustry.com/news/jome-engineering-3d-prints-marine-propeller-from-a-scan-cutting-lead-time-by-about-60-255801/) (3D Printing Industry, 2026-10-20) | copyrighted, cited only | specification table (Vipra AM XP, WAAM, SS316L, 26 kg, 685 mm, 20 h print, 100 h machining); Caracol photos of the finished propeller on the machining fixture (hub and blade outline) and of deposition (blade width, skew) |
| S2 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | chord distribution and section conventions (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The propeller generator in `_lib/marine_shapes.py` lofts planar blade sections at 11 radii on a constant-pitch helix and unions three blades on a tapered hub. Diameter, blade count and mass are stated in S1's specification table. In S1's photo of the finished propeller on its fixture, the hub's top end is about 100 px across and the blade nearest the image plane reaches about 372 px from the shaft axis, so the hub is about 0.13-0.18 D; 0.175 D is used for its larger end. The blades are broad and elliptic with tips trailing to one side, so a B-series chord shape with BAR 0.6 and 20 deg of skew was used. Root and tip thickness were then set so the model weighs about 26 kg in 316L (7.95 g/cm3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 685 mm | S1 (stated) | +-2 mm |
| `Z` | 3 blades | S1 (stated; photos) | exact |
| `mass` | 26 kg | S1 (stated final weight) | +-1 kg |
| `hub_d` | 120 mm | S1 photo 1: hub top about 100 px against a blade about 372 px from the shaft axis to the tip; drawn as 0.175 D, the hub's larger end | +-20 mm |
| `hub_len` | 140 mm | S1 photo 1: hub about 1.25 hub-top diameters long above the fixture | +-25 mm |
| `bore_d` | 55 mm | est.: shaft of a 0.7 m workboat propeller (a taper bore in reality, drawn straight) | +-10 mm |
| `bar` | 0.6  | S1 photos: broad elliptic blades that overlap in projection near the hub | +-0.1 |
| `pitch_ratio` | 0.9  | est.: typical P/D of a small workboat propeller (not published) | +-0.2 |
| `skew` | 20 deg | S1 photos: the blade tips trail toward one side (moderate skew) | +-8 |
| `t_root` | 25 mm | est.: set with t_tip so the model weighs the stated 26 kg in 316L | +-5 mm |
| `t_tip` | 3.5 mm | est.: machined tip edge | +-1.5 mm |

## What the evidence pins down

- 685 mm, three blades, 26 kg, 316L, WAAM on a machined boss, 20 h printing and 100 h machining (S1)
- broad elliptic, moderately skewed blades on a short tapered hub (S1 photos)

## Still guessed

- pitch, rake and section thickness (thickness set by the mass)
- hub length and bore
- **Plausible, not from evidence:** B-series chord distribution with flat-face, circular-arc sections
- **Plausible, not from evidence:** constant pitch P/D 0.9
- **Plausible, not from evidence:** straight bore drawn for the real taper bore and keyway

## Model and FT-1

- Bounding box 207.0 × 640.2 × 630.4 mm, volume 3232.8 cm³ (25700.5 g in 316L by handbook density; 8631.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0531x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0531 (up axis x, height 206.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0489 (up axis x, height 206.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0284 (up axis x, height 206.97 mm)
- Fine features: smallest wall 0.186 mm at 0.0531 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 100 x 45 x 11 mm slab across the outer blade (about 0.8 R, 5-10 mm thick) fits T3 at full size

## Printing it on FT-1

At 685 mm the propeller fits FT-1 only at about 0.06x (D40). The useful full-size piece is a T3 slab across the outer blade, where the 316L section is 5-10 mm thick: it compares LPBF 316L with the WAAM-and-machined original at the thin trailing edge.
