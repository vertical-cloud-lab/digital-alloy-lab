# Five-blade propeller with WAAM-printed blades, French Navy minehunter Andromede (M643), Naval Group and Centrale Nantes: reconstruction

Main propeller of a Tripartite-class minehunter, the first printed propeller used on a military ship in normal service; the five blades are the printed parts, bolted to the hub (S1, S2).

Catalog row `naval-group-andromede-m643-waam-propeller` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED) blades on Yaskawa robot cells, machined; bolted to the hub, material NAB (C95800). **Fidelity C**: span, blade count and blade mass stated (S1); hub, palm, maximum chord and skew scaled from Naval Group photos (S2); sections, pitch and thickness are a B-series blade of the stated mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `naval-group-andromede-m643-waam-propeller.step` and `naval-group-andromede-m643-waam-propeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Naval Group equips a French Navy ship with a 3D printed propeller](https://naval-group.com/en/presse/naval-group-equips-french-navy-ship-3d-printed-propeller) (Naval Group, 2021-01) | copyrighted, cited only | five blades of 200 kg, 2.5 m, WAAM, sea trials December 2020, in service January 2021 |
| S2 | [Naval Group Equips a French Navy Ship With a 3D Printed Propeller](https://www.navalnews.com/naval-news/2021/01/naval-group-equips-a-french-navy-ship-with-a-3d-printed-propeller/) (Naval News, 2021-01) | copyrighted, cited only | photo 1: the assembled propeller lifted at Andromede's stern (span and hub scaled); photo 3: one machined blade with its circular palm on a fixture (palm and outline scaled); photo 4: the propeller on its shaft |
| S3 | [Naval Group prints first propeller for powering French warship](https://www.defensenews.com/global/europe/2021/01/13/naval-group-prints-first-propeller-for-powering-french-warship/) (Defense News, 2021-01-13) | copyrighted, cited only | propeller about 1 t; Yaskawa robots |
| S4 | [Largest metal 3D printed propeller certified by Bureau Veritas](https://www.maritime-executive.com/article/largest-metal-3d-printed-propeller-certified-by-bureau-veritas) (The Maritime Executive, 2021) | copyrighted, cited only | Bureau Veritas qualification plan, witnessed manufacture and tests |
| S5 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | chord distribution and section conventions (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Blades are built with `cpp_blade()` in `_lib/marine_shapes.py`: a circular palm and a lofted blade (sections wrapped on cylinders, B-series chords, skew growing with the square of the radius). In S2 photo 1 the tip circle spans about 120 px for 2.5 m (20.8 mm/px) and the hub about 29 px (600 mm). In photo 3 the blade's radial length (about 950 mm from palm to tip) spans about 300 px, so the palm (about 100 px) is about 320 mm and the widest chord (255 px) about 810 mm, which with five blades gives a blade area ratio near 0.74. Root thickness was chosen so one blade with its palm weighs about 200 kg in NAB (the model's blades come to about 190 kg each). The hollow hub and five blades are kept as one compound of solids.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 2500 mm | S1, S2 (stated: 2.5 m span) | +-25 mm |
| `Z` | 5 blades | S1 (stated: five blades) | exact |
| `blade_mass` | 200 kg | S1 (stated; 220 kg in another report) | +-10 % |
| `hub_d` | 600 mm | S2 photo 1, scaled from the 2.5 m span (tip circle about 120 px, hub about 29 px) | +-120 mm |
| `hub_len` | 750 mm | est.: about 1.25 hub diameters, a bolted-blade (controllable-pitch) hub as in S2 photo 4 | +-200 mm |
| `hub_wall` | 50 mm | est.: hollow hub (not printed) | +-20 mm |
| `palm_d` | 320 mm | S2 photo 3, scaled from the blade's radial length (950 mm over about 300 px; palm about 100 px) | +-60 mm |
| `palm_t` | 50 mm | est.: blade foot flange thickness | +-15 mm |
| `n_bolts` | 6 bolts | est.: bolts through the palm (not visible in S2) | +-2 |
| `bolt_d` | 30 mm | est. | +-8 mm |
| `bar` | 0.74  | S2 photo 3: maximum chord about 255 px = 810 mm, so BAR = 810 x 5 / (2.187 x 2500) | +-0.1 |
| `pitch_ratio` | 1  | est.: design pitch of a slow minehunter propeller (not published) | +-0.3 |
| `skew` | 25 deg | S2 photo 3: the blade outline leans toward one side (moderate skew, as on low-noise minehunter blades) | +-10 |
| `t_root` | 85 mm | est.: about 0.034 D at the root; with the palm this makes each blade about 200 kg in NAB (S1) | +-20 mm |
| `t_tip` | 10 mm | est. | +-4 mm |

## What the evidence pins down

- 2.5 m, five printed blades of about 200 kg, about 1 t assembled, WAAM, Bureau Veritas certified, in service since January 2021 (S1, S3, S4)
- each blade is printed separately with a circular palm and bolted on (S2 photo 3)

## Still guessed

- pitch, rake and section thickness
- palm bolt pattern
- hub geometry
- **Plausible, not from evidence:** B-series chord distribution and circular-arc sections
- **Plausible, not from evidence:** constant pitch P/D 1.0
- **Plausible, not from evidence:** six palm bolts
- **Plausible, not from evidence:** hub length and taper (the real hub is the ship's existing controllable-pitch or built-up hub, not printed)
- **Plausible, not from evidence:** NAB as the alloy (the sources say only metal wire; Naval Group's 2018 demonstrator was aluminum bronze)

## Model and FT-1

- Bounding box 750.0 × 2563.2 × 2575.9 mm, volume 181191.3 cm³ (1384301.4 g in NAB (C95800) by handbook density; 483780.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0147x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0147 (up axis x, height 750.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0131 (up axis x, height 750.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0076 (up axis x, height 750.0 mm)
- Fine features: smallest wall 0.147 mm at 0.0147 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.441 mm at 0.0147 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 108 x 47 x 11 mm slab across the outer blade (trailing edge to leading edge at about 0.8 R) fits T3 at full size

## Printing it on FT-1

The propeller is 2.5 m across; FT-1 can print it whole only at about 0.014x. The useful full-size piece is a T3 slab (108 x 47 x 11 mm) cut across the outer blade, where the section is 10-25 mm thick: it tests a bronze section's thin trailing edge, which is where cavitation erosion and casting porosity usually show up.
