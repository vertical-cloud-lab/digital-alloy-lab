# Aerojet Rocketdyne AR1 additively manufactured main-injector element (single-element hot-fire article, SLM): reconstruction

AR1 was Aerojet Rocketdyne's 500,000 lbf-class LOX/kerosene oxygen-rich staged-combustion booster engine (a US alternative to the RD-180; it did not enter service). In 2015 the company hot-fired single main-injector elements made by selective laser melting at over 2,000 psi to compare element designs and fabrication methods (S2). (The 70 % cost and four-month claims often attached to it belong to a 2013 LOX/hydrogen SLM injector that NASA Glenn fired for Aerojet Rocketdyne, S3.)

Catalog row `aerojet-ar1-am-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity D**: the sources say only that single AR1 main-injector elements were printed by SLM and fired above 2,000 psi (S2); the element and its test body are plausible shapes sized from AR1-class flows.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-ar1-am-injector.step`](aerojet-ar1-am-injector.step), [`aerojet-ar1-am-injector.stl`](aerojet-ar1-am-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of rocket engine components: AR1 injector (review, as cited in the catalog row)]() ((Edison answer), 2023) | copyrighted, cited only | 70 % cost reduction; about one year to four months; hot fire at NASA Glenn |
| S2 | [Aerojet Rocketdyne hot-fire tests additive manufactured components for the AR1 engine to maintain 2019 delivery](https://www.spacefoundation.org/2015/03/16/aerojet-rocketdyne-hot-fire-tests-additive-manufactured-components-for-the-ar1-engine-to-maintain-2019-delivery/) (Space Foundation (Aerojet Rocketdyne release), 2015-03-16) | copyrighted, cited only | single-element main-injector hot-fire tests of several element designs and fabrication methods, selective laser melting, above 2,000 psi, at Sacramento |
| S3 | [NASA, industry test additively manufactured rocket engine injector](https://www.nasa.gov/news-release/nasa-industry-test-additively-manufactured-rocket-engine-injector) (NASA, 2013-07) | US-gov public domain (text) | Glenn firings for Aerojet Rocketdyne of a LOX/gaseous-hydrogen SLM injector assembly (not AR1 hardware); more than a year conventionally against under four months, 70 % lower cost |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. AR1 is 500,000 lbf class (S2). At an assumed sea-level Isp of 311 s the flow is about
   730 kg/s; in an oxygen-rich staged-combustion engine about 72 % of it reaches the main
   injector as oxygen-rich turbine gas.
2. With an estimated 450 elements that is about 1.2 kg/s of gas per element; at about
   110 kg/m3 and 100 m/s the post bore is about 12 mm.
3. The element is drawn as a swirl-coaxial post with a 1 mm kerosene annulus fed by four tangential holes from a
   manifold ring, inside a 60 mm single-element test body with a bolted flange. All estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `engine_thrust` | 500000 lbf | catalog row / S2: AR1 is a 500,000 lbf-class LOX/kerosene ORSC booster engine | class |
| `engine_flow` | 730 kg/s | est.: 2.22 MN / (311 s x 9.81) at an assumed sea-level Isp of 311 s | +-10 % |
| `elements` | 450 count | est.: main-injector element count of a 500 klbf ORSC engine (RD-180 class, per chamber) | 300-600 |
| `gas_bore` | 12 mm | est.: about 1.2 kg/s of oxygen-rich gas per element at about 110 kg/m3 and 100 m/s | +-3 |
| `post_wall` | 1.5 mm | est. | +-0.5 |
| `fuel_gap` | 1 mm | est.: kerosene swirl annulus around the post tip | +-0.4 |
| `swirl_holes` | 4 count | est.: tangential kerosene inlets | +-2 |
| `swirl_hole_d` | 1.6 mm | est. | +-0.5 |
| `recess` | 4 mm | est.: post recess behind the face | +-2 |
| `body_od` | 60 mm | est.: single-element test body | +-15 |
| `body_len` | 70 mm | est. | +-20 |
| `manifold_id` | 20 mm | est.: kerosene manifold round the post | +-5 |
| `manifold_od` | 40 mm | est. | +-8 |
| `manifold_h` | 10 mm | est. | +-4 |
| `fuel_port_bore` | 6 mm | est.: radial kerosene inlet | +-2 |
| `flange_od` | 90 mm | est.: bolted to the test chamber | +-15 |
| `flange_t` | 10 mm | est. | +-3 |
| `flange_bolts` | 6 count | est. | +-2 |
| `bolt_hole` | 6.6 mm | est.: M6 clearance | +-1 |

## What the evidence pins down

- AR1-class flow: about 730 kg/s, of which about 72 % is oxygen-rich gas, so about 1.2 kg/s per element across an estimated 450 elements
- single-element hot fires above 2,000 psi of SLM-built elements, several designs (S2)

## Still guessed

- element type and every dimension
- the alloy
- the full-scale main injector is not drawn
- **Plausible, not from evidence:** a swirl-coaxial element: oxygen-rich turbine gas through a 12 mm post, kerosene swirled in through four tangential holes into a 1 mm annulus
- **Plausible, not from evidence:** the test body, kerosene manifold, radial inlet and bolted flange
- **Plausible, not from evidence:** IN625: the alloy is not published (oxygen-rich service favors nickel alloys)

## Model and FT-1

- Bounding box 90.1 × 90.1 × 70.1 mm, volume 214.4 cm³ (1809.8 g in IN625 by handbook density; 572.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.214x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
- Fine features: smallest wall 0.321 mm at 0.214 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.343 mm at 0.214 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole element body fits the D40 plate at 0.4x; a full-size 15 mm slice through the swirl plane (90 mm flange) does not fit, but the body without its flange (60 mm) fits the T3 plate as an 11 mm slice

## Printing it on FT-1

The test body is 90 mm across the flange and 70 mm long: too big for FT-1 whole. An 11 mm-thick full-size slice
through the swirl plane (60 mm body, without the flange) on the T3 plate shows the 1.6 mm tangential holes and the
1 mm annulus, both printable at 76 um spot size; or print the whole body at 0.4x on the D40 plate.
