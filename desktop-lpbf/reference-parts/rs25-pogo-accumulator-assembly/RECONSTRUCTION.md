# RS-25 pogo accumulator assembly (accumulator and Z-baffle), LPBF Alloy 718, Aerojet Rocketdyne: reconstruction

Pogo suppressor on each RS-25: a gas-charged accumulator on the LOX duct ahead of the high-pressure oxidizer turbopump that adds compliance to the feed line so it cannot couple with the vehicle's structural modes. The printed assembly (accumulator plus Z-baffle, Alloy 718) removed more than 100 welds, cut cost nearly 35 % and production time more than 80 %, and was first hot-fired on development engine E0528 at Stennis on 2017-12-13 (S1).

Catalog row `rs25-pogo-accumulator-assembly` in [`../catalog.md`](../catalog.md). Process LPBF, then HIP and machining, material IN718. **Fidelity D**: envelope only: a 'beachball-sized' sphere (S1) sized from the Shuttle baseline 0.6 ft3 gas volume (S12) and a rough scale from a copyrighted photo with a hand for scale; the neck, flange, Z-baffle, overflow standpipe and charge boss are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rs25-pogo-accumulator-assembly.step`](rs25-pogo-accumulator-assembly.step), [`rs25-pogo-accumulator-assembly.stl`](rs25-pogo-accumulator-assembly.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA Tests 3-D Printed Rocket Part to Reduce Future SLS Engine Costs](https://www.nasa.gov/humans-in-space/nasa-tests-3-d-printed-rocket-part-to-reduce-future-sls-engine-costs/) (NASA, 2017-12-21) | US-gov public domain (text); the photo of the part on Engine 0528 is credited to Aerojet Rocketdyne (copyrighted, cited only) | 'beachball-sized'; regulates LOX movement; more than 100 welds eliminated; photo of the installed part with a technician's hand on it (used for a rough scale, 25-35 cm) |
| S12 | [Analysis of pogo on the space shuttle: accumulator design guidelines and planar multiengine model development (NASA CR, Aerospace Corp.)](https://ntrs.nasa.gov/citations/19770006184) (NASA / The Aerospace Corporation, 1977) | NASA contractor report (cited only) | baseline shuttle accumulator: 0.017 m3 (0.6 ft3) helium-charged, located two line diameters ahead of the HPOTP inlet flange (prime contractor's recommendation) |
| S11 | [Design Analysis of the Ares I Pogo Accumulator](https://ntrs.nasa.gov/citations/20090034946) (NASA, 2009) | US government work (cited only) | the Shuttle accumulator sits between the low- and high-pressure oxidizer turbopumps, is precharged with helium then fed GO2 from the heat exchanger, and holds its liquid level with overflow ports on a multi-holed pipe penetrating to the accumulator's center |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Size: NASA calls the part beachball-sized (S1). The 1977 Shuttle pogo study (S12) gives the baseline accumulator
   gas volume as 0.6 ft3, which fills a 319 mm sphere; S1's photo (credited to Aerojet Rocketdyne, cited only)
   shows a sphere roughly 25-35 cm across under a technician's hand. A 330 mm OD sphere is drawn (+-50 mm).
2. Layout from S11: a branch accumulator on the LOX duct ahead of the HPOTP, with a multi-holed overflow pipe
   reaching its center to hold the liquid level, and a charge inlet at the high point.
3. Everything else (neck, flange, bolt pattern, Z-baffle form, standpipe size, wall) is plausible only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `sphere_od` | 330 mm | S1 'beachball-sized'; S12 baseline gas volume 0.6 ft3 = a 319 mm sphere ID (derived); S1 photo, about 25-35 cm against the technician's hand — sphere holding 0.6 ft3: 319 mm | +-50 mm |
| `shell_wall` | 4 mm | plausible for a LOX-pressure Alloy 718 shell of this size, not published | unknown |
| `neck_od` | 200 mm | plausible: opening to the LOX duct, not published | unknown |
| `neck_len` | 70 mm | plausible, not published | unknown |
| `flange_od` | 260 mm | plausible, not published | unknown |
| `flange_thk` | 16 mm | plausible, not published | unknown |
| `flange_bolts` | 24 count | plausible, not published | unknown |
| `bolt_hole` | 9 mm | plausible (5/16 in bolts), not published | unknown |
| `baffle_thk` | 3 mm | plausible Z-baffle plate, not published | unknown |
| `baffle_hole` | 8 mm | plausible perforation, not published | unknown |
| `standpipe_od` | 25 mm | plausible; S11 says a multi-holed overflow pipe reaches the accumulator's center | unknown |
| `standpipe_wall` | 2 mm | plausible, not published | unknown |
| `standpipe_hole` | 5 mm | plausible overflow ports, not published | unknown |
| `port_boss_od` | 50 mm | plausible GO2 / helium charge boss at the top (S1 photo shows fittings there) | unknown |
| `port_bore` | 12 mm | plausible, not published | unknown |

## What the evidence pins down

- function and location: a gas-charged branch accumulator on the LOX duct between the low- and high-pressure oxidizer turbopumps, helium-precharged then fed GO2 from the heat exchanger (S11)
- size class: beachball-sized (S1); the baseline Shuttle gas volume 0.6 ft3 fills a 319 mm sphere (S12)

## Still guessed

- every dimension (+-15 % on the sphere at best)
- whether the printed shell is a sphere or an ellipsoid and how it meets the duct
- the Z-baffle's real form and perforation
- **Plausible, not from evidence:** the neck, mating flange and bolt pattern to the LOX duct
- **Plausible, not from evidence:** the Z-baffle drawn as two offset perforated half-plates joined by a web (S1 names a 'pogo-z baffle'; its form is not published)
- **Plausible, not from evidence:** the overflow standpipe's size, port count and position (S11 says a multi-holed pipe reaches the center)
- **Plausible, not from evidence:** the shell wall (4 mm) and the top charge boss

## Model and FT-1

- Bounding box 334.6 × 368.2 × 352.6 mm, volume 1855.5 cm³ (15196.5 g in IN718 by handbook density; 4954.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0455x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0334 (up axis x, height 329.51 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0455 (up axis x, height 329.51 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0455 (up axis x, height 329.51 mm)
- Fine features: smallest wall 0.091 mm at 0.0455 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.227 mm at 0.0455 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall slice of the perforated Z-baffle plates and web (about 100 x 45 mm) on the T3 plate

## Printing it on FT-1

At about 335 x 368 x 353 mm the assembly is far beyond FT-1's beds (best whole-part scale 0.046, on the D40
plate). Print a full-size 11 mm-tall slice through the Z-baffle (perforated plates with 8 mm holes, 3 mm plate,
the connecting web) on the T3 plate as a perforated-baffle coupon, or the whole assembly at 0.046x as a shape check
only (the shell wall would then be 0.18 mm, below FT-1's resolution). Alloy 718 is not an FT-1 alloy yet; 316L
stands in.
